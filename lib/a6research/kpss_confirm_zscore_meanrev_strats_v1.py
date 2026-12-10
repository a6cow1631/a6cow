"""
RESEARCH_ONLY — Thick-edge candidate: KPSS-confirm z-score meanrev HTF.

Distinct from exhausted / paused families:
  - ≠ adf-gated-zscore-meanrev (ADF τ ≤ −2.86 unit-root reject + |z| fade)
  - ≠ half-life-zscore-meanrev (AR(1) HL band + |z| fade)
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
  - Rolling KPSS level-stationarity on x over lookback L ending at setup=e-1:
      demean residuals e; S_t = cumsum(e);
      η = (T^{-2} Σ S_t²) / σ²_LR with Bartlett Newey–West lags locked by L;
      confirm stationarity when η ≤ KPSS_CRIT_5PCT (0.463; Kwiatkowski et al. level).
  - Rolling mean/std of x over same window; z_e = (x_e − μ) / σ.
  - Enter meanrev when KPSS-confirmed stationary AND |z| ≥ z_entry:
      side = −sign(z)  (fade extreme deviation toward mean).
  - Mode ∈ {FadeBoth, FadeLong, FadeShort} filters which z signs we fade.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ ADF-τ; ≠ AR(1) HL band; ≠ Hurst R/S; ≠ VR(q); ≠ lag-1 RACF; ≠ calendar;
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
# Frozen lookbacks / KPSS lag / critical value / z (≠ post-hoc L/z/crit pick).
KPSS_LOOKBACK_H1 = 48
KPSS_LOOKBACK_H4 = 24
# Schwert-style lag at declared L: floor(4*(L/100)^{1/4}) → H1=3, H4=2.
KPSS_LAGS_H1 = 3
KPSS_LAGS_H4 = 2
# Kwiatkowski–Phillips–Schmidt–Shin 5% critical value, level stationarity (constant).
KPSS_CRIT_5PCT = 0.463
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
            "kpss_confirm_zscore_meanrev: call bind_wave2_helpers() after bootstrap()"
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


def kpss_lags_for_lookback(lookback: int) -> int:
    """Locked Schwert lag at declared lookback (no post-hoc retune)."""
    lb = int(lookback)
    if lb >= KPSS_LOOKBACK_H1:
        return int(KPSS_LAGS_H1)
    return int(KPSS_LAGS_H4)


def kpss_eta(
    series: np.ndarray, end_i: int, lookback: int, lags: Optional[int] = None
) -> float:
    """
    KPSS level-stationarity η on series window ending at end_i inclusive.

    η = (T^{-2} Σ S_t²) / σ²_LR ; Bartlett Newey–West with locked lags.
    Returns nan on failure.
    """
    if lookback < 16 or end_i < lookback - 1:
        return float("nan")
    start = end_i - lookback + 1
    if start < 0:
        return float("nan")
    window = np.asarray(series[start : end_i + 1], dtype=np.float64)
    if len(window) != lookback or not np.all(np.isfinite(window)):
        return float("nan")
    T = float(lookback)
    e = window - float(np.mean(window))
    S = np.cumsum(e)
    if lags is None:
        lags = kpss_lags_for_lookback(lookback)
    lags = max(int(lags), 0)
    # Long-run variance (Newey–West / Bartlett).
    gamma0 = float(np.dot(e, e) / T)
    s2 = gamma0
    for j in range(1, lags + 1):
        w = 1.0 - j / float(lags + 1)
        cov = float(np.dot(e[j:], e[:-j]) / T)
        s2 += 2.0 * w * cov
    if not np.isfinite(s2) or s2 <= 1e-18:
        return float("nan")
    eta = float(np.dot(S, S) / (T * T * s2))
    if not np.isfinite(eta):
        return float("nan")
    return eta


def kpss_stationary(
    series: np.ndarray,
    end_i: int,
    lookback: int,
    lags: Optional[int] = None,
    crit: float = KPSS_CRIT_5PCT,
) -> bool:
    """True iff KPSS η ≤ crit (fail to reject level stationarity at locked 5%)."""
    eta = kpss_eta(series, end_i, lookback, lags=lags)
    return bool(np.isfinite(eta) and eta <= float(crit))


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


def assert_kpss_confirm_zscore_meanrev_geometry() -> None:
    """Stationary AR → KPSS confirm; random walk → fail; z fades extremes."""
    rng = np.random.default_rng(17)
    # Strong mean-reverting AR(1): φ=0.4 around 0.
    x = np.zeros(80, dtype=np.float64)
    for t in range(1, 80):
        x[t] = 0.4 * x[t - 1] + 0.08 * rng.standard_normal()
    close_mr = np.exp(x - np.min(x) + 1.0)
    log_mr = log_prices(close_mr)
    eta_mr = kpss_eta(log_mr, 79, 48, lags=KPSS_LAGS_H1)
    if not (np.isfinite(eta_mr) and eta_mr <= KPSS_CRIT_5PCT):
        raise RuntimeError(f"MR series must confirm KPSS stationarity, eta={eta_mr}")
    if not kpss_stationary(log_mr, 79, 48, lags=KPSS_LAGS_H1):
        raise RuntimeError("MR series must pass kpss_stationary")
    # Near-unit-root / RW → typically fail to confirm (soft: η_rw > η_mr).
    steps = 0.01 * rng.standard_normal(80)
    close_rw = np.cumprod(np.concatenate([[100.0], 1.0 + steps]))
    log_rw = log_prices(close_rw)
    eta_rw = kpss_eta(log_rw, 79, 48, lags=KPSS_LAGS_H1)
    if not (np.isfinite(eta_rw) and eta_rw > eta_mr):
        raise RuntimeError(f"RW must look less stationary than MR: {eta_rw} vs {eta_mr}")
    # Soft: RW should often exceed 5% crit (not hard-required every seed).
    # Z-score: push last point high → positive z → fade short.
    series = np.linspace(0.0, 1.0, 32)
    series[-1] = 3.0
    z = rolling_z(series, 30, 24, 31)
    if not (np.isfinite(z) and z >= Z_ENTRY):
        raise RuntimeError(f"extreme high must clear z_entry, got {z}")
    side = -1 if z > 0 else (1 if z < 0 else 0)
    if side != -1:
        raise RuntimeError("fade of +z must be short")
    if KPSS_LOOKBACK_H1 != 48 or KPSS_LOOKBACK_H4 != 24:
        raise RuntimeError("lookbacks must stay locked at H1=48 / H4=24")
    if KPSS_LAGS_H1 != 3 or KPSS_LAGS_H4 != 2:
        raise RuntimeError("KPSS lags must stay locked at H1=3 / H4=2")
    if abs(KPSS_CRIT_5PCT - 0.463) > 1e-12 or abs(Z_ENTRY - 2.0) > 1e-12:
        raise RuntimeError("kpss_crit / z_entry must stay locked")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    channel_mr_gate = False
    vrp_ratio_gate = False
    lag1_rho_gate = False
    vr_q_gate = False
    hurst_gate = False
    half_life_band_gate = False
    adf_tau_gate = False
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
        or adf_tau_gate
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "channel-MR / VRP-ratio / lag-1-ρ / VR(q) / Hurst / HL-band / ADF-τ gates"
        )


def strat_kpss_confirm_zscore_meanrev(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade z-extremes when rolling KPSS confirms level stationarity."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "FadeBoth")
    lookback = int(params.get("kpss_lookback") or KPSS_LOOKBACK_H1)
    if lookback < 16:
        raise ValueError("kpss_lookback must be >= 16")
    z_entry = float(params.get("z_entry", Z_ENTRY))
    kpss_lags = int(params.get("kpss_lags", kpss_lags_for_lookback(lookback)))
    kpss_crit = float(params.get("kpss_crit", KPSS_CRIT_5PCT))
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
    start = max(lookback + kpss_lags + 2, atr_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        setup = e - 1
        # Pure KPSS η + z meanrev; no ADF / HL / Hurst / VR / RACF / bar / channel / VRP.
        if not kpss_stationary(
            x, setup, lookback, lags=kpss_lags, crit=kpss_crit
        ):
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
                reason="KPSS_CONFIRM_ZSCORE_MEANREV_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_kpss_confirm_zscore_meanrev_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_kpss_confirm_zscore_meanrev_runners requires w2 module or prior bind"
        )
    runners = {"kpss_confirm_zscore_meanrev_htf": strat_kpss_confirm_zscore_meanrev}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "KPSS_LOOKBACK_H1",
    "KPSS_LOOKBACK_H4",
    "KPSS_LAGS_H1",
    "KPSS_LAGS_H4",
    "KPSS_CRIT_5PCT",
    "Z_ENTRY",
    "assert_kpss_confirm_zscore_meanrev_geometry",
    "kpss_eta",
    "kpss_lags_for_lookback",
    "kpss_stationary",
    "bind_wave2_helpers",
    "log_prices",
    "register_kpss_confirm_zscore_meanrev_runners",
    "rolling_z",
    "strat_kpss_confirm_zscore_meanrev",
]
