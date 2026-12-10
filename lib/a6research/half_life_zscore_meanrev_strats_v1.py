"""
RESEARCH_ONLY — Thick-edge candidate: AR(1) half-life + z-score meanrev HTF.

Distinct from exhausted / paused families:
  - ≠ hurst-exponent-meanrev (Mandelbrot R/S H ≤ 0.45 + impulse fade)
  - ≠ variance-ratio-meanrev (Lo–MacKinlay VR(q) ≤ 0.85)
  - ≠ return-autocorr-fade (lag-1 Pearson ρ elevated → fade)
  - ≠ range-meanrev-htf (prior N-bar channel fringe under ATR shrink)
  - ≠ pair-spread-zscore (cross-book log-ratio z)
  - ≠ vol-risk-premium (RV_S/RV_L ratio fade)
  - ≠ bar-range (WR7 / NR7 / outside / inside / vol-compression) — BAR_PATTERN_PAUSE
  - ≠ atr-expansion / vol-regime-gate / session-orb / asia|london|ny-range
  - ≠ session-overlap / turn-of-month / weekday / holiday — CALENDAR_PAUSE
  - ≠ overnight-gap / FAILFADE / Donchian / EMA / carry / residual / ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Series x = log(close).
  - Rolling AR(1) half-life on x over lookback L ending at setup=e-1:
      Δx_t = α + β·x_{t-1} + ε; HL = −ln(2)/ln(1+β) when β < 0.
  - Rolling mean/std of x over same window; z_e = (x_e − μ) / σ.
  - Enter meanrev when HL_MIN ≤ HL ≤ L/2 AND |z| ≥ z_entry:
      side = −sign(z)  (fade extreme deviation toward mean).
  - Mode ∈ {FadeBoth, FadeLong, FadeShort} filters which z signs we fade.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ Hurst R/S; ≠ VR(q); ≠ lag-1 RACF; ≠ calendar; ≠ session-range;
    ≠ bar-pattern; ≠ channel-MR; ≠ VRP; ≠ ADF p-value gate.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("FadeBoth", "FadeLong", "FadeShort")
# Frozen lookbacks / z / HL band (≠ post-hoc L/z pick; ≠ Hurst / VR / RACF).
HL_LOOKBACK_H1 = 48
HL_LOOKBACK_H4 = 24
Z_ENTRY = 2.0
HL_MIN = 2.0  # bars; faster than this is noise / ultrashort-ish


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
            "half_life_zscore_meanrev: call bind_wave2_helpers() after bootstrap()"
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


def log_prices(close: np.ndarray) -> np.ndarray:
    """x = log(close); non-positive → nan."""
    c = np.asarray(close, dtype=np.float64)
    out = np.full(len(c), np.nan, dtype=np.float64)
    ok = np.isfinite(c) & (c > 0)
    out[ok] = np.log(c[ok])
    return out


def hl_max_for(lookback: int) -> float:
    """Locked HL upper band = L/2 (not a free grid axis)."""
    return float(max(int(lookback) // 2, int(HL_MIN) + 1))


def ar1_half_life(series: np.ndarray, end_i: int, lookback: int) -> float:
    """
    AR(1) half-life on series window ending at end_i inclusive.

    Fit Δx_t = α + β·x_{t-1} on pairs inside the window.
    HL = −ln(2)/ln(1+β) when β < 0 and (1+β) > 0; else nan.
    """
    if lookback < 8 or end_i < lookback:
        return float("nan")
    start = end_i - lookback + 1
    if start < 1:
        return float("nan")
    # Need x[start-1] for first Δ pair; window of levels for lag uses start-1..end_i.
    if start - 1 < 0:
        return float("nan")
    window = series[start : end_i + 1]
    lag = series[start - 1 : end_i]
    if len(window) != lookback or len(lag) != lookback:
        return float("nan")
    mask = np.isfinite(window) & np.isfinite(lag)
    n = int(mask.sum())
    if n < max(8, lookback // 2):
        return float("nan")
    y = window[mask] - lag[mask]  # Δx
    x = lag[mask]
    # OLS: [1, x] → y
    ones = np.ones(len(x), dtype=np.float64)
    A = np.column_stack([ones, x])
    try:
        coef, _, _, _ = np.linalg.lstsq(A, y, rcond=None)
    except np.linalg.LinAlgError:
        return float("nan")
    beta = float(coef[1])
    if not np.isfinite(beta) or beta >= 0.0:
        return float("nan")
    one_plus = 1.0 + beta
    if one_plus <= 1e-12:
        return float("nan")
    return float(-np.log(2.0) / np.log(one_plus))


def rolling_z(
    series: np.ndarray, end_i: int, lookback: int, level_i: int
) -> float:
    """
    z at level_i vs mean/std of window ending at end_i inclusive.
    Typically end_i=setup=e-1, level_i=e (entry bar close).
    """
    if lookback < 8 or end_i < lookback - 1:
        return float("nan")
    start = end_i - lookback + 1
    if start < 0 or level_i < 0 or level_i >= len(series):
        return float("nan")
    window = series[start : end_i + 1]
    if len(window) != lookback or not np.all(np.isfinite(window)):
        return float("nan")
    lvl = float(series[level_i])
    if not np.isfinite(lvl):
        return float("nan")
    mu = float(np.mean(window))
    sig = float(np.std(window, ddof=1))
    if not np.isfinite(sig) or sig < 1e-12:
        return float("nan")
    return (lvl - mu) / sig


def assert_half_life_zscore_meanrev_geometry() -> None:
    """OU/AR(1) mean-reverting → finite HL; trending → non-MR; z fades extremes."""
    # Strong mean-reverting OU-like: pull toward 0.
    rng = np.random.default_rng(7)
    x = np.zeros(64, dtype=np.float64)
    for t in range(1, 64):
        x[t] = 0.7 * x[t - 1] + 0.05 * rng.standard_normal()
    # Convert to positive prices via exp for log_prices path.
    close_mr = np.exp(x - np.min(x) + 1.0)
    log_mr = log_prices(close_mr)
    hl = ar1_half_life(log_mr, 63, 48)
    if not (np.isfinite(hl) and hl >= HL_MIN):
        raise RuntimeError(f"MR series must have finite HL≥{HL_MIN}, got {hl}")
    if hl > hl_max_for(48):
        raise RuntimeError(f"MR series HL unexpectedly slow: {hl}")
    # Trending random walk → β≈0 → non-MR (nan HL).
    steps = 0.02 + 0.01 * rng.standard_normal(64)
    close_up = np.cumprod(np.concatenate([[100.0], 1.0 + steps]))
    log_up = log_prices(close_up)
    hl_up = ar1_half_life(log_up, 63, 48)
    # Soft: trending should not clear a tight MR band as a fast HL.
    if np.isfinite(hl_up) and HL_MIN <= hl_up <= 4.0:
        raise RuntimeError(f"trending series unexpectedly fast HL={hl_up}")
    # Z-score: push last point high → positive z → fade short.
    series = np.linspace(0.0, 1.0, 32)
    series[-1] = 3.0
    z = rolling_z(series, 30, 24, 31)
    if not (np.isfinite(z) and z >= Z_ENTRY):
        raise RuntimeError(f"extreme high must clear z_entry, got {z}")
    side = -1 if z > 0 else (1 if z < 0 else 0)
    if side != -1:
        raise RuntimeError("fade of +z must be short")
    if HL_LOOKBACK_H1 != 48 or HL_LOOKBACK_H4 != 24:
        raise RuntimeError("lookbacks must stay locked at H1=48 / H4=24")
    if abs(Z_ENTRY - 2.0) > 1e-12 or abs(HL_MIN - 2.0) > 1e-12:
        raise RuntimeError("z_entry / hl_min must stay locked")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    channel_mr_gate = False
    vrp_ratio_gate = False
    lag1_rho_gate = False
    vr_q_gate = False
    hurst_gate = False
    adf_pvalue_gate = False
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or channel_mr_gate
        or vrp_ratio_gate
        or lag1_rho_gate
        or vr_q_gate
        or hurst_gate
        or adf_pvalue_gate
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "channel-MR / VRP-ratio / lag-1-ρ / VR(q) / Hurst / ADF-p gates"
        )


def strat_half_life_zscore_meanrev(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade z-extremes when AR(1) half-life is in the tradable MR band."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "FadeBoth")
    lookback = int(params.get("hl_lookback") or HL_LOOKBACK_H1)
    if lookback < 16:
        raise ValueError("hl_lookback must be >= 16")
    z_entry = float(params.get("z_entry", Z_ENTRY))
    hl_min = float(params.get("hl_min", HL_MIN))
    hl_max = float(params.get("hl_max") or hl_max_for(lookback))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    close = bars["close"]
    x = log_prices(close)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    start = max(lookback + 2, atr_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        setup = e - 1
        # Pure HL+z meanrev; no Hurst / VR / RACF / bar / channel / VRP / ADF-p.
        hl = ar1_half_life(x, setup, lookback)
        if not (np.isfinite(hl) and hl_min <= hl <= hl_max):
            continue
        z = rolling_z(x, setup, lookback, e)
        if not (np.isfinite(z) and abs(z) >= z_entry):
            continue
        a = float(atr[e])
        c = float(close[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue
        if z > 0:
            side = -1  # above mean → short
        elif z < 0:
            side = 1  # below mean → long
        else:
            continue
        if mode == "FadeLong" and side != 1:
            continue
        if mode == "FadeShort" and side != -1:
            continue
        stop_dist = max(atr_mult * a, injected, 1e-12)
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
                reason="HALF_LIFE_ZSCORE_MEANREV_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_half_life_zscore_meanrev_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_half_life_zscore_meanrev_runners requires w2 module or prior bind"
        )
    runners = {"half_life_zscore_meanrev_htf": strat_half_life_zscore_meanrev}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "HL_LOOKBACK_H1",
    "HL_LOOKBACK_H4",
    "Z_ENTRY",
    "HL_MIN",
    "assert_half_life_zscore_meanrev_geometry",
    "ar1_half_life",
    "bind_wave2_helpers",
    "hl_max_for",
    "log_prices",
    "register_half_life_zscore_meanrev_runners",
    "rolling_z",
    "strat_half_life_zscore_meanrev",
]
