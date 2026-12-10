"""
RESEARCH_ONLY — Thick-edge candidate: corwin-schultz-spread HTF.

Distinct from exhausted / paused / below-target families:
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

Mechanism (frozen before any cell result) — Corwin–Schultz (2012) HL spread:
  - Two consecutive bars t−1, t:
      β = [ln(H_t/L_t)]² + [ln(H_{t−1}/L_{t−1})]²
      γ = [ln(max(H_t,H_{t−1}) / min(L_t,L_{t−1}))]²
      α = (√(2β)−√β)/(3−2√2) − √(γ/(3−2√2))
      S = 2(e^α−1)/(1+e^α); non-finite or S<0 → 0
  - Direction d = sign(Δclose) at climax bar (≠ Roll bounce from cov; ≠ VPIN Σs).
  - Climax when S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j]) and S[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, S[i] ≤ FADE_FRAC · climax_S
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - CSFade → −d; CSWith → +d; CSBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
  - ≠ Roll: no serial cov of Δp; pure two-bar high-low estimator.
  - ≠ VPIN/Kyle/amihud: no volume / |Σs| / |r|/V in measure.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("CSFade", "CSWith", "CSBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Two consecutive bars for Corwin–Schultz β/γ; cell_id W tag (≠ Roll COV_WIN=12).
CS_PAIR = 2
EPS = 1e-12
_SQRT2 = float(np.sqrt(2.0))
_DENOM = 3.0 - 2.0 * _SQRT2  # 3 − 2√2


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
            "corwin_schultz_spread_htf: call bind_wave2_helpers() after bootstrap()"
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


def corwin_schultz_spread(bars: np.ndarray) -> np.ndarray:
    """
    Corwin–Schultz (2012) two-bar high-low effective spread S_t.
    Negative / non-finite estimates → 0 (common CS floor). Index 0 stays NaN.
    """
    high = bars["high"].astype(np.float64)
    low = bars["low"].astype(np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        h0 = float(high[i - 1])
        l0 = float(low[i - 1])
        h1 = float(high[i])
        l1 = float(low[i])
        if not all(np.isfinite(v) for v in (h0, l0, h1, l1)):
            continue
        if l0 <= 0.0 or l1 <= 0.0 or h0 <= 0.0 or h1 <= 0.0:
            out[i] = 0.0
            continue
        if h0 < l0 or h1 < l1:
            out[i] = 0.0
            continue
        # Avoid ln(1)=0 pathologies when H≈L (zero-range bar)
        r0 = h0 / max(l0, EPS)
        r1 = h1 / max(l1, EPS)
        if r0 <= 1.0 + EPS and r1 <= 1.0 + EPS:
            out[i] = 0.0
            continue
        beta = (np.log(r1) ** 2) + (np.log(r0) ** 2)
        h2 = max(h0, h1)
        l2 = min(l0, l1)
        if l2 <= 0.0 or h2 < l2:
            out[i] = 0.0
            continue
        gamma = float(np.log(h2 / max(l2, EPS)) ** 2)
        if not (np.isfinite(beta) and np.isfinite(gamma)) or beta < 0.0 or gamma < 0.0:
            out[i] = 0.0
            continue
        # α = (√(2β)−√β)/k − √(γ/k), k=3−2√2
        k = _DENOM
        if k <= EPS:
            out[i] = 0.0
            continue
        alpha = (np.sqrt(2.0 * beta) - np.sqrt(beta)) / k - np.sqrt(gamma / k)
        if not np.isfinite(alpha):
            out[i] = 0.0
            continue
        # S = 2(e^α−1)/(1+e^α)
        ea = float(np.exp(alpha))
        if not np.isfinite(ea) or ea <= 0.0:
            out[i] = 0.0
            continue
        s = 2.0 * (ea - 1.0) / (1.0 + ea)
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


def is_cs_climax(s_i: float, mean_s_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(s_i) and np.isfinite(mean_s_i)):
        return False
    if s_i <= EPS or mean_s_i <= EPS:
        return False
    return float(s_i) >= float(climax_mult) * float(mean_s_i)


def find_cs_fade(
    spread: np.ndarray,
    signs: np.ndarray,
    mean_s: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search CS S climax in [i-fade_max, i) then require S[i] ≤ fade_frac·climax_S.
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
        if not is_cs_climax(float(spread[j]), float(mean_s[j]), climax_mult):
            continue
        sj = float(spread[j])
        if sj > best_s:
            best_s = sj
            best_j = j
    if best_j < 0 or best_s <= EPS:
        return 0, -1
    if not np.isfinite(spread[i]) or float(spread[i]) > float(fade_frac) * best_s:
        return 0, -1
    if is_cs_climax(float(spread[i]), float(mean_s[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def cs_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "CSWith":
        return d
    if mode == "CSFade":
        return -d
    return -d  # CSBoth prefers Fade


def assert_corwin_schultz_spread_htf_geometry() -> None:
    # Handcrafted S path: climax then fade
    spread = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_s = rolling_mean_mag(spread, look=4)
    side, j = find_cs_fade(
        spread, signs, mean_s, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected cs fade at j=4 sign=+1 got side={side} j={j}")
    if cs_side(1, "CSFade") != -1:
        raise RuntimeError("CSFade must fade up-bounce")
    if cs_side(1, "CSWith") != 1:
        raise RuntimeError("CSWith must follow up-bounce")
    if cs_side(1, "CSBoth") != -1:
        raise RuntimeError("CSBoth prefers fade")
    side2, _ = find_cs_fade(
        spread, signs, mean_s, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire cs fade")
    if not is_cs_climax(5.0, 2.0, 2.0):
        raise RuntimeError("cs climax gate broken")
    # Synthetic OHLC: wide two-bar range → positive CS S
    n = 8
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
    for i in range(n):
        bars["time"][i] = i
        bars["open"][i] = 100.0
        bars["close"][i] = 100.0 + (0.5 if i % 2 == 0 else -0.5)
        # Alternate tight / wide HL so CS can fire on wide bars
        if i % 2 == 0:
            bars["high"][i] = 100.5
            bars["low"][i] = 99.5
        else:
            bars["high"][i] = 103.0
            bars["low"][i] = 97.0
    s = corwin_schultz_spread(bars)
    if not np.any(np.isfinite(s) & (s > 0)):
        raise RuntimeError("CS spread must be positive on wide HL synthetic")
    # Zero-range bars → S≈0
    bars2 = bars.copy()
    bars2["high"][:] = 100.0
    bars2["low"][:] = 100.0
    s2 = corwin_schultz_spread(bars2)
    finite = s2[np.isfinite(s2)]
    if len(finite) and float(np.max(finite)) > 1e-6:
        raise RuntimeError("zero-range bars must yield near-zero CS S")


def strat_corwin_schultz_spread_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "CSFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    cs_pair = int(params.get("cs_pair", CS_PAIR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or cs_pair != CS_PAIR:
        raise ValueError("look/fade_max/cs_pair invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    spread = corwin_schultz_spread(bars)
    spread_fill = np.nan_to_num(spread, nan=0.0)
    mean_s = rolling_mean_mag(spread_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, cs_pair) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_cs_fade(
            spread, signs, mean_s, e, fade_max, climax_mult, fade_frac
        )
        side = cs_side(bounce_sign, mode)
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
                reason="CORWIN_SCHULTZ_SPREAD_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_corwin_schultz_spread_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_corwin_schultz_spread_htf_runners requires w2 or prior bind"
        )
    runners = {"corwin_schultz_spread_htf": strat_corwin_schultz_spread_htf}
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
    "CS_PAIR",
    "assert_corwin_schultz_spread_htf_geometry",
    "bind_wave2_helpers",
    "one_bar_delta",
    "corwin_schultz_spread",
    "bounce_signs",
    "is_cs_climax",
    "find_cs_fade",
    "cs_side",
    "register_corwin_schultz_spread_htf_runners",
    "strat_corwin_schultz_spread_htf",
]
