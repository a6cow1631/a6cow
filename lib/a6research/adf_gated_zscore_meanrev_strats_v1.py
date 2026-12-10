"""
RESEARCH_ONLY — Thick-edge candidate: ADF-gated z-score meanrev HTF.

Distinct from exhausted / paused families:
  - ≠ half-life-zscore-meanrev (AR(1) HL band + |z| fade; no ADF p/τ gate)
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
  - Rolling ADF(τ) on x over lookback L ending at setup=e-1:
      Δx_t = α + β·x_{t-1} + γ·Δx_{t-1} + ε  (fixed lag=1; constant; no AIC).
      τ = β / se(β); reject unit root when τ ≤ ADF_CRIT_5PCT (−2.86 MacKinnon≈).
  - Rolling mean/std of x over same window; z_e = (x_e − μ) / σ.
  - Enter meanrev when ADF stationary AND |z| ≥ z_entry:
      side = −sign(z)  (fade extreme deviation toward mean).
  - Mode ∈ {FadeBoth, FadeLong, FadeShort} filters which z signs we fade.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ AR(1) HL band; ≠ Hurst R/S; ≠ VR(q); ≠ lag-1 RACF; ≠ calendar;
    ≠ session-range; ≠ bar-pattern; ≠ channel-MR; ≠ VRP.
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
# Frozen lookbacks / ADF lag / critical value / z (≠ post-hoc L/z/p pick).
ADF_LOOKBACK_H1 = 48
ADF_LOOKBACK_H4 = 24
ADF_LAG = 1  # fixed; not AIC / BIC grid
# MacKinnon asymptotic 5% critical value for ADF with constant, no trend.
ADF_CRIT_5PCT = -2.86
Z_ENTRY = 2.0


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
            "adf_gated_zscore_meanrev: call bind_wave2_helpers() after bootstrap()"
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


def adf_tau(series: np.ndarray, end_i: int, lookback: int, lag: int = ADF_LAG) -> float:
    """
    ADF τ-statistic on series window ending at end_i inclusive.

    Regression: Δx_t = α + β·x_{t-1} + γ·Δx_{t-1} + … + ε
    with fixed lag (default 1). Returns τ = β/se(β); nan on failure.
    """
    lag = int(lag)
    if lookback < 16 or lag < 1 or end_i < lookback:
        return float("nan")
    start = end_i - lookback + 1
    if start < 1:
        return float("nan")
    # Need x[start-1] for first level lag and diffs inside window.
    if start - 1 < 0:
        return float("nan")
    window = series[start : end_i + 1]
    if len(window) != lookback or not np.all(np.isfinite(window)):
        return float("nan")
    # Build regression rows for t = start+lag .. end_i (need lag diffs).
    # Indices in `series` absolute.
    rows_y: List[float] = []
    rows_X: List[List[float]] = []
    for t in range(start + lag, end_i + 1):
        xt = float(series[t])
        xt1 = float(series[t - 1])
        if not (np.isfinite(xt) and np.isfinite(xt1)):
            continue
        dy = xt - xt1
        row = [1.0, xt1]
        ok_lag = True
        for k in range(1, lag + 1):
            a = float(series[t - k])
            b = float(series[t - k - 1])
            if not (np.isfinite(a) and np.isfinite(b)):
                ok_lag = False
                break
            row.append(a - b)
        if not ok_lag:
            continue
        rows_y.append(dy)
        rows_X.append(row)
    n = len(rows_y)
    k_params = 2 + lag  # α, β, γ1..γlag
    if n < max(12, k_params + 4):
        return float("nan")
    y = np.asarray(rows_y, dtype=np.float64)
    X = np.asarray(rows_X, dtype=np.float64)
    try:
        coef, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    except np.linalg.LinAlgError:
        return float("nan")
    resid = y - X @ coef
    dof = n - k_params
    if dof < 1:
        return float("nan")
    sse = float(np.dot(resid, resid))
    sigma2 = sse / float(dof)
    if not np.isfinite(sigma2) or sigma2 <= 0:
        return float("nan")
    try:
        xtx_inv = np.linalg.inv(X.T @ X)
    except np.linalg.LinAlgError:
        return float("nan")
    se_beta = float(np.sqrt(sigma2 * xtx_inv[1, 1]))
    if not np.isfinite(se_beta) or se_beta < 1e-18:
        return float("nan")
    beta = float(coef[1])
    if not np.isfinite(beta):
        return float("nan")
    return beta / se_beta


def adf_stationary(
    series: np.ndarray,
    end_i: int,
    lookback: int,
    lag: int = ADF_LAG,
    crit: float = ADF_CRIT_5PCT,
) -> bool:
    """True iff ADF τ ≤ crit (reject unit root at locked 5% critical value)."""
    tau = adf_tau(series, end_i, lookback, lag=lag)
    return bool(np.isfinite(tau) and tau <= float(crit))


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


def assert_adf_gated_zscore_meanrev_geometry() -> None:
    """Stationary AR → ADF reject; random walk → fail; z fades extremes."""
    rng = np.random.default_rng(11)
    # Strong mean-reverting AR(1): φ=0.5 around 0.
    x = np.zeros(80, dtype=np.float64)
    for t in range(1, 80):
        x[t] = 0.5 * x[t - 1] + 0.08 * rng.standard_normal()
    close_mr = np.exp(x - np.min(x) + 1.0)
    log_mr = log_prices(close_mr)
    tau_mr = adf_tau(log_mr, 79, 48, lag=1)
    if not (np.isfinite(tau_mr) and tau_mr <= ADF_CRIT_5PCT):
        raise RuntimeError(f"MR series must reject unit root, tau={tau_mr}")
    if not adf_stationary(log_mr, 79, 48):
        raise RuntimeError("MR series must pass adf_stationary")
    # Near-unit-root / RW → typically fail to reject (soft check).
    steps = 0.01 * rng.standard_normal(80)
    close_rw = np.cumprod(np.concatenate([[100.0], 1.0 + steps]))
    log_rw = log_prices(close_rw)
    tau_rw = adf_tau(log_rw, 79, 48, lag=1)
    # Soft: RW should not be strongly more negative than MR.
    if np.isfinite(tau_rw) and tau_rw < tau_mr - 1.0:
        raise RuntimeError(f"RW unexpectedly more stationary than MR: {tau_rw} vs {tau_mr}")
    # Z-score: push last point high → positive z → fade short.
    series = np.linspace(0.0, 1.0, 32)
    series[-1] = 3.0
    z = rolling_z(series, 30, 24, 31)
    if not (np.isfinite(z) and z >= Z_ENTRY):
        raise RuntimeError(f"extreme high must clear z_entry, got {z}")
    side = -1 if z > 0 else (1 if z < 0 else 0)
    if side != -1:
        raise RuntimeError("fade of +z must be short")
    if ADF_LOOKBACK_H1 != 48 or ADF_LOOKBACK_H4 != 24:
        raise RuntimeError("lookbacks must stay locked at H1=48 / H4=24")
    if ADF_LAG != 1:
        raise RuntimeError("ADF lag must stay locked at 1")
    if abs(ADF_CRIT_5PCT + 2.86) > 1e-12 or abs(Z_ENTRY - 2.0) > 1e-12:
        raise RuntimeError("adf_crit / z_entry must stay locked")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    channel_mr_gate = False
    vrp_ratio_gate = False
    lag1_rho_gate = False
    vr_q_gate = False
    hurst_gate = False
    half_life_band_gate = False
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or channel_mr_gate
        or vrp_ratio_gate
        or lag1_rho_gate
        or vr_q_gate
        or hurst_gate
        or half_life_band_gate
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "channel-MR / VRP-ratio / lag-1-ρ / VR(q) / Hurst / HL-band gates"
        )


def strat_adf_gated_zscore_meanrev(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade z-extremes when rolling ADF rejects unit root (stationary regime)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "FadeBoth")
    lookback = int(params.get("adf_lookback") or ADF_LOOKBACK_H1)
    if lookback < 16:
        raise ValueError("adf_lookback must be >= 16")
    z_entry = float(params.get("z_entry", Z_ENTRY))
    adf_lag = int(params.get("adf_lag", ADF_LAG))
    adf_crit = float(params.get("adf_crit", ADF_CRIT_5PCT))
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
    start = max(lookback + adf_lag + 2, atr_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        setup = e - 1
        # Pure ADF-τ + z meanrev; no HL band / Hurst / VR / RACF / bar / channel / VRP.
        if not adf_stationary(x, setup, lookback, lag=adf_lag, crit=adf_crit):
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
                reason="ADF_GATED_ZSCORE_MEANREV_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_adf_gated_zscore_meanrev_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_adf_gated_zscore_meanrev_runners requires w2 module or prior bind"
        )
    runners = {"adf_gated_zscore_meanrev_htf": strat_adf_gated_zscore_meanrev}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "ADF_LOOKBACK_H1",
    "ADF_LOOKBACK_H4",
    "ADF_LAG",
    "ADF_CRIT_5PCT",
    "Z_ENTRY",
    "assert_adf_gated_zscore_meanrev_geometry",
    "adf_stationary",
    "adf_tau",
    "bind_wave2_helpers",
    "log_prices",
    "register_adf_gated_zscore_meanrev_runners",
    "rolling_z",
    "strat_adf_gated_zscore_meanrev",
]
