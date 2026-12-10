"""
RESEARCH_ONLY — Thick-edge candidate: fht-zero-return-spread HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ abdi-ranaldo-spread-htf — Abdi–Ranaldo (2017) mid-range vs close S.
  - ≠ corwin-schultz-spread-htf — Corwin–Schultz (2012) two-bar HL α → S.
  - ≠ roll-effective-spread-htf — Roll (1984) serial-cov S=2√max(−γ₁,0).
  - ≠ vpin-toxicity-proxy-htf — equal-VOLUME-bucket τ=|Σs|/ΣV climax→fade.
  - ≠ kyle-lambda-proxy-htf — λ=|ΔP|/|Σs| price-impact climax (needs |Σs|).
  - ≠ amihud |r|/V — UNSIGNED return / UNSIGNED volume illiquidity.
  - ≠ absorption-delta-htf — same-bar |s| effort AND compressed range dual gate.
  - ≠ volume-delta-exhaustion-htf — |signed-vol| CLIMAX then FADE (mag on s).
  - ≠ order-flow-imbalance-htf — rolling FIXED-BAR-WINDOW |OFI| LEVEL extreme.
  - ≠ cum-delta-divergence-htf — price HH/LL vs cum_delta path divergence.
  - ≠ signed-volume-persistence-htf — same-sign RUN LENGTH ≥RUN_MIN.
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL intensity.
  - ≠ volume-imbalance-htf — body-gap FILL FADE (no signed vol).
  - ≠ jump/skew/kurtosis / MEANREV_STAT / CROSS_RESIDUAL_ISO / fake leverage

Mechanism (frozen before any cell result) — Fong–Holden–Trzcinka (2017) zero-return
latent liquidity effective-spread proxy (FHT):
  - Per bar i with rolling window FHT_WIN=12 of log-returns
      r_t = ln(C_t / C_{t−1})
      z = fraction of |r| ≤ ZERO_EPS in window   # zero-return proportion
      σ = sample std of r in window (ddof=1; need ≥2 finite)
      clamp z ∈ [0, 1 − 1/(2·W)] so Φ⁻¹ finite
      S = 2 · σ · Φ⁻¹((1+z)/2)     # FHT percent-cost / latent spread
      z=0 → S=0; non-finite → 0
  - Direction d = sign(Δclose) at climax bar (≠ AR mid-range; ≠ CS α; ≠ Roll cov).
  - Climax when S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j]) and S[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, S[i] ≤ FADE_FRAC · climax_S
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - FHTFade → −d; FHTWith → +d; FHTBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
  - ≠ AR: no close vs mid-range product; uses zero-return frequency × σ.
  - ≠ CS: no two-bar β/γ/α HL estimator.
  - ≠ Roll: no serial cov of Δp.
  - ≠ VPIN/Kyle/amihud: no volume / |Σs| / |r|/V in measure (σ from returns only).
"""
from __future__ import annotations

import math
from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("FHTFade", "FHTWith", "FHTBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Rolling zero-return window for FHT estimator (≠ AR_PAIR=2; ≠ CS_PAIR; tag W=12).
FHT_WIN = 12
ZERO_EPS = 1e-12
EPS = 1e-12


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _simulate_exits, _sma, _true_range, _ymd_utc
    _Trade = w2.Trade
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc


def _require_helpers() -> None:
    if _simulate_exits is None or _ymd_utc is None or _sma is None or _true_range is None:
        raise RuntimeError(
            "fht_zero_return_spread_htf: call bind_wave2_helpers() after bootstrap()"
        )


def _atr(bars: np.ndarray, atr_len: int) -> np.ndarray:
    _require_helpers()
    assert _true_range is not None and _sma is not None
    tr = _true_range(bars["high"], bars["low"], bars["close"])
    return _sma(tr, atr_len)


def _dedup(trades: List[Any]) -> List[Any]:
    seen = set()
    out: List[Any] = []
    for t in trades:
        if t.entry_i in seen:
            continue
        seen.add(t.entry_i)
        out.append(t)
    return out


def _norm_ppf(p: float) -> float:
    """Standard normal inverse CDF Φ⁻¹(p). Prefers scipy; Acklam fallback."""
    if not (0.0 < p < 1.0):
        return float("nan")
    try:
        from scipy.stats import norm  # type: ignore

        return float(norm.ppf(p))
    except Exception:
        pass
    # Peter J. Acklam rational approximation
    a = (
        -3.969683028665376e01,
        2.209460984245205e02,
        -2.759285104469687e02,
        1.383577459334756e02,
        -3.066479806614716e01,
        2.506628277459239e00,
    )
    b = (
        -5.447609879822406e01,
        1.615858368580409e02,
        -1.556989798598866e02,
        6.680131188771972e01,
        -1.328068155288572e01,
    )
    c = (
        -7.784894002430293e-03,
        -3.223964580411365e-01,
        -2.400758277161838e00,
        -2.549732539343734e00,
        4.374664141464968e00,
        2.938163459698898e00,
    )
    d = (
        7.784695709041462e-03,
        3.224671290700398e-01,
        2.445134137142996e00,
        3.754408661907416e00,
    )
    plow = 0.02425
    phigh = 1.0 - plow
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        return (
            (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5])
            / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
        )
    if p > phigh:
        q = math.sqrt(-2.0 * math.log(1.0 - p))
        return -(
            (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5])
            / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
        )
    q = p - 0.5
    r = q * q
    return (
        (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5])
        * q
        / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)
    )


def one_bar_delta(bars: np.ndarray) -> np.ndarray:
    """Δclose_t = close[t] − close[t−1]; NaN at t=0. Direction only (not in S)."""
    close = bars["close"].astype(np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(close[i])
        b = float(close[i - 1])
        if np.isfinite(a) and np.isfinite(b):
            out[i] = a - b
    return out


def log_returns(bars: np.ndarray) -> np.ndarray:
    """r_t = ln(C_t / C_{t−1}); NaN at t=0 or non-positive prices."""
    close = bars["close"].astype(np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(close[i])
        b = float(close[i - 1])
        if not (np.isfinite(a) and np.isfinite(b) and a > 0.0 and b > 0.0):
            continue
        out[i] = float(np.log(a / b))
    return out


def fht_zero_return_spread(bars: np.ndarray, win: int = FHT_WIN) -> np.ndarray:
    """
    Fong–Holden–Trzcinka (2017) rolling zero-return latent spread S_i.

    z = P(|r|≤ε) in window; σ = sample std(r); S = 2 σ Φ⁻¹((1+z)/2).
    Index < win stays NaN; invalid windows → 0.
    """
    if win < 4:
        raise ValueError("fht win must be >= 4")
    r = log_returns(bars)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    z_cap = 1.0 - 1.0 / (2.0 * float(win))
    for i in range(win, n):
        window = r[i - win + 1 : i + 1]
        finite = window[np.isfinite(window)]
        if len(finite) < 2:
            out[i] = 0.0
            continue
        zeros = 0
        for v in finite:
            if abs(float(v)) <= ZERO_EPS:
                zeros += 1
        z = float(zeros) / float(len(finite))
        if z <= 0.0:
            out[i] = 0.0
            continue
        if z > z_cap:
            z = z_cap
        # sample std (ddof=1)
        mu = float(np.mean(finite))
        var = float(np.sum((finite - mu) ** 2) / float(len(finite) - 1))
        if not np.isfinite(var) or var <= 0.0:
            out[i] = 0.0
            continue
        sigma = math.sqrt(var)
        ppf = _norm_ppf(0.5 * (1.0 + z))
        if not np.isfinite(ppf) or ppf <= 0.0:
            out[i] = 0.0
            continue
        s = 2.0 * sigma * ppf
        if not np.isfinite(s) or s < 0.0:
            out[i] = 0.0
        else:
            out[i] = float(s)
    return out


def bounce_signs(dp: np.ndarray) -> np.ndarray:
    """sign(Δclose) for direction at climax bar."""
    out = np.zeros(len(dp), dtype=np.int8)
    for i, v in enumerate(dp):
        if not np.isfinite(v) or abs(float(v)) <= EPS:
            out[i] = 0
        elif float(v) > 0:
            out[i] = 1
        else:
            out[i] = -1
    return out


def is_fht_climax(s_i: float, mean_s_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(s_i) and np.isfinite(mean_s_i)):
        return False
    if s_i <= EPS or mean_s_i <= EPS:
        return False
    return float(s_i) >= float(climax_mult) * float(mean_s_i)


def find_fht_fade(
    spread: np.ndarray,
    signs: np.ndarray,
    mean_s: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search FHT S climax in [i-fade_max, i) then require S[i] ≤ fade_frac·climax_S.
    Returns (bounce_sign_at_climax, climax_index) or (0, -1).
    """
    if i < 1 or fade_max < 1:
        return 0, -1
    lo = max(0, i - fade_max)
    best_j = -1
    best_s = -1.0
    for j in range(lo, i):
        if int(signs[j]) == 0:
            continue
        if not is_fht_climax(float(spread[j]), float(mean_s[j]), climax_mult):
            continue
        sj = float(spread[j])
        if sj > best_s:
            best_s = sj
            best_j = j
    if best_j < 0 or best_s <= EPS:
        return 0, -1
    if not np.isfinite(spread[i]) or float(spread[i]) > float(fade_frac) * best_s:
        return 0, -1
    if is_fht_climax(float(spread[i]), float(mean_s[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def fht_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "FHTWith":
        return d
    if mode == "FHTFade":
        return -d
    return -d  # FHTBoth prefers Fade


def assert_fht_zero_return_spread_htf_geometry() -> None:
    # Handcrafted S path: climax then fade
    spread = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_s = rolling_mean_mag(spread, look=4)
    side, j = find_fht_fade(
        spread, signs, mean_s, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected fht fade at j=4 sign=+1 got side={side} j={j}")
    if fht_side(1, "FHTFade") != -1:
        raise RuntimeError("FHTFade must fade up-bounce")
    if fht_side(1, "FHTWith") != 1:
        raise RuntimeError("FHTWith must follow up-bounce")
    if fht_side(1, "FHTBoth") != -1:
        raise RuntimeError("FHTBoth prefers fade")
    side2, _ = find_fht_fade(
        spread, signs, mean_s, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire fht fade")
    if not is_fht_climax(5.0, 2.0, 2.0):
        raise RuntimeError("fht climax gate broken")
    # Synthetic: mix of flat closes (zeros) and noisy moves → positive FHT S
    n = 40
    dtype = np.dtype(
        [
            ("time", "i8"),
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("spread", "f8"),
            ("real_volume", "f8"),
        ]
    )
    bars = np.zeros(n, dtype=dtype)
    px = 100.0
    rng = np.random.default_rng(7)
    for i in range(n):
        bars["time"][i] = i
        if i > 0 and (i % 3 != 0):
            # zero-return bars (sticky close)
            pass
        else:
            px = px * float(np.exp(rng.normal(0.0, 0.01)))
        bars["open"][i] = px
        bars["high"][i] = px * 1.001
        bars["low"][i] = px * 0.999
        bars["close"][i] = px
    s = fht_zero_return_spread(bars, win=12)
    if not np.any(np.isfinite(s) & (s > 0)):
        raise RuntimeError("FHT spread must be positive on zero-heavy synthetic")
    # All-moving bars (no zeros) → S≈0
    bars2 = bars.copy()
    px2 = 100.0
    for i in range(n):
        px2 = px2 * (1.0 + 0.001 * (1.0 if i % 2 == 0 else -1.0))
        bars2["close"][i] = px2
        bars2["open"][i] = px2
        bars2["high"][i] = px2 * 1.001
        bars2["low"][i] = px2 * 0.999
    s2 = fht_zero_return_spread(bars2, win=12)
    finite = s2[np.isfinite(s2)]
    if len(finite) and float(np.max(finite)) > 1e-9:
        raise RuntimeError("no-zero-return bars must yield near-zero FHT S")
    # Φ⁻¹ sanity
    if abs(_norm_ppf(0.75) - 0.67448975) > 1e-4:
        raise RuntimeError("norm_ppf(0.75) mismatch")


def strat_fht_zero_return_spread_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "FHTFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    fht_win = int(params.get("fht_win", FHT_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or fht_win != FHT_WIN:
        raise ValueError("look/fade_max/fht_win invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    spread = fht_zero_return_spread(bars, win=fht_win)
    spread_fill = np.nan_to_num(spread, nan=0.0)
    mean_s = rolling_mean_mag(spread_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, fht_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_fht_fade(
            spread, signs, mean_s, e, fade_max, climax_mult, fade_frac
        )
        side = fht_side(bounce_sign, mode)
        if side == 0:
            continue
        stop_dist = max(atr_mult * aa, injected, 1e-12)
        take_dist = stop_dist * rr
        sim = _simulate_exits(
            bars, e, side, c, float(stop_dist), float(take_dist), time_stop, n - 1
        )
        trades.append(
            _Trade(
                entry_i=sim.entry_i,
                exit_i=sim.exit_i,
                side=sim.side,
                entry_px=sim.entry_px,
                exit_px=sim.exit_px,
                stop_distance=sim.stop_distance,
                take_distance=sim.take_distance,
                reason="FHT_ZERO_RETURN_SPREAD_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_fht_zero_return_spread_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_fht_zero_return_spread_htf_runners requires w2 or prior bind"
        )
    runners = {"fht_zero_return_spread_htf": strat_fht_zero_return_spread_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "CLIMAX_MULT",
    "FADE_FRAC",
    "LOOK_H1",
    "LOOK_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "MODE_NAMES",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "FHT_WIN",
    "ZERO_EPS",
    "assert_fht_zero_return_spread_htf_geometry",
    "bind_wave2_helpers",
    "one_bar_delta",
    "log_returns",
    "fht_zero_return_spread",
    "bounce_signs",
    "is_fht_climax",
    "find_fht_fade",
    "fht_side",
    "register_fht_zero_return_spread_htf_runners",
    "strat_fht_zero_return_spread_htf",
]
