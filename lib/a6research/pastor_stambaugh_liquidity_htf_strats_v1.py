"""
RESEARCH_ONLY — Thick-edge candidate: pastor-stambaugh-liquidity HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ amihud-illiquidity-htf — Amihud (2002) unsigned |r|/V ILLIQ average (no lag γ).
  - ≠ fht-zero-return-spread-htf — FHT (2017) zero-return z×σ latent S (no volume).
  - ≠ abdi-ranaldo-spread-htf — Abdi–Ranaldo (2017) mid-range vs close S.
  - ≠ corwin-schultz-spread-htf — Corwin–Schultz (2012) two-bar HL α → S.
  - ≠ roll-effective-spread-htf — Roll (1984) serial-cov S=2√max(−γ₁,0).
  - ≠ vpin-toxicity-proxy-htf — equal-VOLUME-bucket τ=|Σs|/ΣV climax→fade.
  - ≠ kyle-lambda-proxy-htf — λ=|ΔP|/|Σs| price-impact climax (needs |Σs|).
  - ≠ absorption-delta-htf — same-bar |s| effort AND compressed range dual gate.
  - ≠ volume-delta-exhaustion-htf — |signed-vol| CLIMAX then FADE (mag on s).
  - ≠ order-flow-imbalance-htf — rolling FIXED-BAR-WINDOW |OFI| LEVEL extreme.
  - ≠ cum-delta-divergence-htf — price HH/LL vs cum_delta path divergence.
  - ≠ signed-volume-persistence-htf — same-sign RUN LENGTH ≥RUN_MIN.
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL intensity (V/meanV; no γ).
  - ≠ volume-imbalance-htf — body-gap FILL FADE (no signed vol).
  - ≠ jump/skew/kurtosis / MEANREV_STAT / CROSS_RESIDUAL_ISO / fake leverage

Mechanism (frozen before any cell result) — Pastor–Stambaugh (2003) liquidity γ:
  - Per bar t: r_t = ln(C_t / C_{t−1}); V_t = unsigned tick_volume (FX-safe).
  - Signed volume x_t = sign(r_t) · V_t (zero when |r|≈0).
  - Rolling OLS (causal, no peek): over PS_WIN completed pairs ending at i,
      r_{j+1} = θ + φ r_j + γ x_j + ε   (j = i−W … i−1; y uses r up to i only).
  - γ_i = OLS coefficient on x; illiquidity proxy L_i = −γ_i
    (PS: more negative γ ⇒ poorer liquidity / stronger signed-volume reversal).
  - ≠ Amihud: not |r|/V level; is lagged interaction slope.
  - ≠ Kyle: denominator not |Σs|; uses unsigned V × sign(r) as regressor.
  - Direction d = sign(Δclose) at climax bar.
  - Climax when L[j] ≥ CLIMAX_MULT · mean(L[j−LOOK+1 … j]) and L[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, L[i] ≤ FADE_FRAC · climax_L
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - PsFade → −d; PsWith → +d; PsBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.amihud_illiquidity_htf_strats_v1 import log_returns, one_bar_delta
from a6research.order_flow_imbalance_htf_strats_v1 import volume_series
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("PsFade", "PsWith", "PsBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Rolling PS regression window (3 params θ,φ,γ; ≠ Amihud W=12 mean |r|/V).
PS_WIN = 20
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
            "pastor_stambaugh_liquidity_htf: call bind_wave2_helpers() after bootstrap()"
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


def signed_volume(bars: np.ndarray) -> np.ndarray:
    """x_t = sign(r_t) · V_t; 0 when |r|≈0 or non-finite."""
    r = log_returns(bars)
    vol = volume_series(bars)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        ri = float(r[i])
        vi = float(vol[i])
        if not (np.isfinite(ri) and np.isfinite(vi)):
            continue
        if abs(ri) <= EPS or vi <= EPS:
            out[i] = 0.0
            continue
        out[i] = (1.0 if ri > 0.0 else -1.0) * vi
    return out


def _ols_gamma(y: np.ndarray, r_lag: np.ndarray, x: np.ndarray) -> float:
    """
    OLS γ from y = θ + φ r_lag + γ x + ε.
    Returns NaN if singular / too few finite rows.
    """
    mask = np.isfinite(y) & np.isfinite(r_lag) & np.isfinite(x)
    if int(np.count_nonzero(mask)) < 8:
        return float("nan")
    yy = y[mask].astype(np.float64)
    rr = r_lag[mask].astype(np.float64)
    xx = x[mask].astype(np.float64)
    n = len(yy)
    # Design: [1, r, x]
    xtx00 = float(n)
    xtx01 = float(np.sum(rr))
    xtx02 = float(np.sum(xx))
    xtx11 = float(np.sum(rr * rr))
    xtx12 = float(np.sum(rr * xx))
    xtx22 = float(np.sum(xx * xx))
    xty0 = float(np.sum(yy))
    xty1 = float(np.sum(rr * yy))
    xty2 = float(np.sum(xx * yy))
    # Solve 3x3 via Cramer's / explicit inverse for SPD-ish Gram
    a00, a01, a02 = xtx00, xtx01, xtx02
    a10, a11, a12 = xtx01, xtx11, xtx12
    a20, a21, a22 = xtx02, xtx12, xtx22
    det = (
        a00 * (a11 * a22 - a12 * a21)
        - a01 * (a10 * a22 - a12 * a20)
        + a02 * (a10 * a21 - a11 * a20)
    )
    if not np.isfinite(det) or abs(det) < 1e-18:
        return float("nan")
    # γ = β2 via Cramer
    # Replace col2 with xty
    det2 = (
        a00 * (a11 * xty2 - xty1 * a21)
        - a01 * (a10 * xty2 - xty1 * a20)
        + xty0 * (a10 * a21 - a11 * a20)
    )
    g = float(det2 / det)
    if not np.isfinite(g):
        return float("nan")
    return g


def pastor_stambaugh_gamma(bars: np.ndarray, win: int = PS_WIN) -> np.ndarray:
    """
    Causal rolling PS γ_i from r_{j+1} ~ θ + φ r_j + γ sign(r_j)·V_j
    using W pairs ending at j=i-1 (y up to r_i only). Index < win → NaN.
    """
    if win < 8:
        raise ValueError("ps win must be >= 8")
    r = log_returns(bars)
    x = signed_volume(bars)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(win, n):
        # pairs j = i-win … i-1
        j0 = i - win
        j1 = i  # exclusive end for j; y = r[j+1] uses indices j0+1 … i
        r_lag = r[j0:j1]
        xx = x[j0:j1]
        yy = r[j0 + 1 : j1 + 1]
        out[i] = _ols_gamma(yy, r_lag, xx)
    return out


def ps_illiquidity(bars: np.ndarray, win: int = PS_WIN) -> np.ndarray:
    """
    Illiquidity proxy L_i = −γ_i (Pastor–Stambaugh: negative γ ⇒ illiquid).
    """
    g = pastor_stambaugh_gamma(bars, win=win)
    out = np.full(len(g), np.nan, dtype=np.float64)
    for i, v in enumerate(g):
        if np.isfinite(v):
            out[i] = -float(v)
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


def is_ps_climax(l_i: float, mean_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(l_i) and np.isfinite(mean_i)):
        return False
    if l_i <= EPS or mean_i <= EPS:
        return False
    return float(l_i) >= float(climax_mult) * float(mean_i)


def find_ps_fade(
    illiq: np.ndarray,
    signs: np.ndarray,
    mean_illiq: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search L climax in [i-fade_max, i) then require L[i] ≤ fade_frac·climax.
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
        if not is_ps_climax(float(illiq[j]), float(mean_illiq[j]), climax_mult):
            continue
        sj = float(illiq[j])
        if sj > best_s:
            best_s = sj
            best_j = j
    if best_j < 0 or best_s <= EPS:
        return 0, -1
    if not np.isfinite(illiq[i]) or float(illiq[i]) > float(fade_frac) * best_s:
        return 0, -1
    if is_ps_climax(float(illiq[i]), float(mean_illiq[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def ps_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "PsWith":
        return d
    if mode == "PsFade":
        return -d
    return -d  # PsBoth prefers Fade


def assert_pastor_stambaugh_liquidity_htf_geometry() -> None:
    # Handcrafted L path: climax then fade
    illiq = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_i = rolling_mean_mag(illiq, look=4)
    side, j = find_ps_fade(
        illiq, signs, mean_i, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected ps fade at j=4 sign=+1 got side={side} j={j}")
    if ps_side(1, "PsFade") != -1:
        raise RuntimeError("PsFade must fade up-bounce")
    if ps_side(1, "PsWith") != 1:
        raise RuntimeError("PsWith must follow up-bounce")
    if ps_side(1, "PsBoth") != -1:
        raise RuntimeError("PsBoth prefers fade")
    side2, _ = find_ps_fade(
        illiq, signs, mean_i, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire ps fade")
    if not is_ps_climax(5.0, 2.0, 2.0):
        raise RuntimeError("ps climax gate broken")

    # Synthetic: signed-volume reversal regime → negative γ → positive L
    n = 80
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
    rng = np.random.default_rng(42)
    for i in range(n):
        bars["time"][i] = i
        # Induce reversal: up move on volume tends to reverse next bar
        shock = float(rng.normal(0.0, 0.002))
        if i > 0 and i % 3 == 0:
            shock = abs(shock) * (1.0 if rng.random() > 0.5 else -1.0)
        if i > 0 and i % 3 == 1:
            # reverse previous shock direction roughly
            shock = -float(np.sign(bars["close"][i - 1] - bars["close"][max(0, i - 2)])) * abs(
                float(rng.normal(0.0, 0.003))
            )
        px = max(px * float(np.exp(shock)), 1e-6)
        bars["open"][i] = px
        bars["high"][i] = px * 1.001
        bars["low"][i] = px * 0.999
        bars["close"][i] = px
        bars["tick_volume"][i] = float(50 + abs(rng.normal(0.0, 20.0)))
    g = pastor_stambaugh_gamma(bars, win=PS_WIN)
    L = ps_illiquidity(bars, win=PS_WIN)
    finite_g = g[np.isfinite(g)]
    finite_L = L[np.isfinite(L)]
    if len(finite_g) < 10:
        raise RuntimeError("PS γ must produce finite estimates on synthetic")
    if len(finite_L) < 10:
        raise RuntimeError("PS L=-γ must be finite on synthetic")
    # L = -γ identity
    for i in range(n):
        if np.isfinite(g[i]) and np.isfinite(L[i]):
            if abs(float(L[i]) + float(g[i])) > 1e-9:
                raise RuntimeError("L must equal -γ")
    # Causal: first win bars NaN
    if np.any(np.isfinite(g[:PS_WIN])):
        raise RuntimeError("γ before win must be NaN (causal)")
    # ≠ Amihud |r|/V: changing only unsigned V scale without sign structure
    # should change γ path; signed volume zero when flat returns
    bars_flat = bars.copy()
    bars_flat["close"][:] = 100.0
    bars_flat["open"][:] = 100.0
    bars_flat["high"][:] = 100.1
    bars_flat["low"][:] = 99.9
    x0 = signed_volume(bars_flat)
    finite_x = x0[np.isfinite(x0)]
    if len(finite_x) and float(np.max(np.abs(finite_x))) > 1e-15:
        raise RuntimeError("flat returns must yield zero signed volume")


def strat_pastor_stambaugh_liquidity_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "PsFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    ps_win = int(params.get("ps_win", PS_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or ps_win != PS_WIN:
        raise ValueError("look/fade_max/ps_win invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    illiq = ps_illiquidity(bars, win=ps_win)
    illiq_fill = np.nan_to_num(illiq, nan=0.0)
    mean_i = rolling_mean_mag(illiq_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, ps_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_ps_fade(
            illiq, signs, mean_i, e, fade_max, climax_mult, fade_frac
        )
        side = ps_side(bounce_sign, mode)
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
                reason="PASTOR_STAMBAUGH_LIQUIDITY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_pastor_stambaugh_liquidity_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_pastor_stambaugh_liquidity_htf_runners requires w2 or prior bind"
        )
    runners = {"pastor_stambaugh_liquidity_htf": strat_pastor_stambaugh_liquidity_htf}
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
    "PS_WIN",
    "assert_pastor_stambaugh_liquidity_htf_geometry",
    "bind_wave2_helpers",
    "signed_volume",
    "pastor_stambaugh_gamma",
    "ps_illiquidity",
    "bounce_signs",
    "is_ps_climax",
    "find_ps_fade",
    "ps_side",
    "register_pastor_stambaugh_liquidity_htf_runners",
    "strat_pastor_stambaugh_liquidity_htf",
]
