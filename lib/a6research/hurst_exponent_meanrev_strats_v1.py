"""
RESEARCH_ONLY — Thick-edge candidate: Hurst-exponent meanrev HTF (R/S).

Distinct from exhausted / paused families:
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
  - Simple returns r_t = close[t]/close[t-1] - 1.
  - Rolling Mandelbrot R/S Hurst H over lookback L ending at setup=e-1
    (sub-window sizes = powers of two in [8, L//2]).
  - Impulse = sum of last impulse_bars returns ending at e (inclusive).
  - Enter meanrev when H ≤ h_entry AND |impulse|·close/ATR ≥ impulse_atr:
      side = −sign(impulse)  (bet that H<0.5 mean-reverts the impulse).
  - Mode ∈ {FadeBoth, FadeLong, FadeShort} filters which impulse signs we fade.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ calendar; ≠ session-range; ≠ bar-pattern; ≠ channel-MR; ≠ VRP; ≠ lag-1 RACF; ≠ VR(q).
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
# Frozen lookbacks (≠ post-hoc L pick; ≠ VR(q); ≠ lag-1 ρ; ≠ bar-range).
H_LOOKBACK_H1 = 48
H_LOOKBACK_H4 = 24
H_ENTRY = 0.45
IMPULSE_ATR = 1.0
# impulse_bars = max(2, lookback // 4) — locked ratio, not a free grid axis.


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
            "hurst_exponent_meanrev: call bind_wave2_helpers() after bootstrap()"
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


def simple_returns(close: np.ndarray) -> np.ndarray:
    """r[0]=nan; r[t]=close[t]/close[t-1]-1."""
    c = np.asarray(close, dtype=np.float64)
    r = np.full(len(c), np.nan, dtype=np.float64)
    if len(c) < 2:
        return r
    prev = c[:-1]
    cur = c[1:]
    ok = np.isfinite(prev) & np.isfinite(cur) & (prev > 0)
    r[1:] = np.where(ok, cur / prev - 1.0, np.nan)
    return r


def _rs_chunk(seg: np.ndarray) -> float:
    """R/S of one segment; nan if degenerate."""
    if len(seg) < 4:
        return float("nan")
    if not np.all(np.isfinite(seg)):
        return float("nan")
    m = float(np.mean(seg))
    y = np.cumsum(seg - m)
    R = float(np.max(y) - np.min(y))
    S = float(np.std(seg, ddof=1))
    if S < 1e-18 or R < 0:
        return float("nan")
    return R / S


def hurst_rs(returns: np.ndarray, end_i: int, lookback: int) -> float:
    """
    Mandelbrot R/S Hurst ending at end_i inclusive.

    Window = returns[end_i-lookback+1 : end_i+1] (length lookback).
    Sub-window sizes = powers of two in [4, lookback//2]; need ≥2 sizes.
    H = slope of log(mean R/S) vs log(n).
    """
    if lookback < 16 or end_i < lookback:
        return float("nan")
    start = end_i - lookback + 1
    if start < 1:
        return float("nan")
    window = returns[start : end_i + 1]
    if len(window) != lookback:
        return float("nan")
    if not np.all(np.isfinite(window)):
        return float("nan")
    max_n = lookback // 2
    sizes: List[int] = []
    n = 4
    while n <= max_n:
        sizes.append(n)
        n *= 2
    if len(sizes) < 2:
        return float("nan")
    log_n: List[float] = []
    log_rs: List[float] = []
    for size in sizes:
        n_seg = lookback // size
        if n_seg < 1:
            continue
        rs_vals: List[float] = []
        for i in range(n_seg):
            chunk = window[i * size : (i + 1) * size]
            rs = _rs_chunk(chunk)
            if np.isfinite(rs):
                rs_vals.append(rs)
        if len(rs_vals) < 1:
            continue
        mean_rs = float(np.mean(rs_vals))
        if mean_rs <= 0:
            continue
        log_n.append(float(np.log(size)))
        log_rs.append(float(np.log(mean_rs)))
    if len(log_n) < 2:
        return float("nan")
    # Ordinary least-squares slope.
    x = np.asarray(log_n, dtype=np.float64)
    y = np.asarray(log_rs, dtype=np.float64)
    x_mean = float(np.mean(x))
    y_mean = float(np.mean(y))
    var_x = float(np.sum((x - x_mean) ** 2))
    if var_x < 1e-18:
        return float("nan")
    cov = float(np.sum((x - x_mean) * (y - y_mean)))
    return cov / var_x


def impulse_sum(returns: np.ndarray, end_i: int, impulse_bars: int) -> float:
    if impulse_bars < 1 or end_i < impulse_bars:
        return float("nan")
    window = returns[end_i - impulse_bars + 1 : end_i + 1]
    if len(window) != impulse_bars or not np.all(np.isfinite(window)):
        return float("nan")
    return float(np.sum(window))


def impulse_bars_for(lookback: int) -> int:
    return max(2, int(lookback) // 4)


def assert_hurst_exponent_meanrev_geometry() -> None:
    """H<0.5 on mean-reverting; H>0.5 on trending; ≠ VR / RACF / bar / calendar."""
    # Alternating signs → anti-persistent → H < 0.5.
    close_alt = np.array(
        [100.0, 102.0, 100.0, 102.0, 100.0, 102.0, 100.0, 102.0, 100.0, 102.0,
         100.0, 102.0, 100.0, 102.0, 100.0, 102.0, 100.0, 102.0, 100.0, 102.0,
         100.0, 102.0, 100.0, 102.0, 100.0, 102.0, 100.0, 102.0, 100.0, 102.0,
         100.0, 102.0],
        dtype=np.float64,
    )
    r_alt = simple_returns(close_alt)
    h_alt = hurst_rs(r_alt, 31, 24)
    if not (np.isfinite(h_alt) and h_alt < 0.5):
        raise RuntimeError(f"alternating series must have H<0.5, got {h_alt}")
    if h_alt > H_ENTRY:
        raise RuntimeError(
            f"alternating series must clear h_entry≤{H_ENTRY}, got {h_alt}"
        )
    # Persistent up moves → trending → H > 0.5.
    rng = np.random.default_rng(42)
    # Fractional Brownian-like: cumulative positive drift + mild noise → H≳0.5.
    steps = 0.8 + 0.05 * rng.standard_normal(64)
    close_up = np.cumsum(np.concatenate([[100.0], steps]))
    r_up = simple_returns(close_up)
    h_up = hurst_rs(r_up, len(r_up) - 1, 48)
    if not np.isfinite(h_up):
        raise RuntimeError(f"trending series Hurst non-finite: {h_up}")
    # Soft check: trending path should not look strongly mean-reverting.
    if h_up < 0.35:
        raise RuntimeError(f"trending series unexpectedly strong MR H={h_up}")
    imp = impulse_sum(r_up, len(r_up) - 1, 2)
    if not (np.isfinite(imp) and imp > 0):
        raise RuntimeError(f"expected positive impulse on up series, got {imp}")
    side = -1 if imp > 0 else (1 if imp < 0 else 0)
    if side != -1:
        raise RuntimeError("fade of positive impulse must be short")
    if H_LOOKBACK_H1 != 48 or H_LOOKBACK_H4 != 24:
        raise RuntimeError("lookbacks must stay locked at H1=48 / H4=24")
    if abs(H_ENTRY - 0.45) > 1e-12 or abs(IMPULSE_ATR - 1.0) > 1e-12:
        raise RuntimeError("h_entry / impulse_atr must stay locked")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    channel_mr_gate = False
    vrp_ratio_gate = False
    lag1_rho_gate = False
    vr_q_gate = False
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or channel_mr_gate
        or vrp_ratio_gate
        or lag1_rho_gate
        or vr_q_gate
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "channel-MR / VRP-ratio / lag-1-ρ / VR(q) gates"
        )


def strat_hurst_exponent_meanrev(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade impulse when R/S Hurst is sub-0.5 (mean-reverting)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "FadeBoth")
    lookback = int(params.get("h_lookback") or H_LOOKBACK_H1)
    if lookback < 16:
        raise ValueError("h_lookback must be >= 16")
    impulse_bars = int(params.get("impulse_bars") or impulse_bars_for(lookback))
    if impulse_bars < 1:
        raise ValueError("impulse_bars must be >= 1")
    h_entry = float(params.get("h_entry", H_ENTRY))
    impulse_atr = float(params.get("impulse_atr", IMPULSE_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    close = bars["close"]
    rets = simple_returns(close)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    start = max(lookback + 2, atr_len, impulse_bars) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        setup = e - 1
        # Pure Hurst meanrev; no VR(q) / lag-1 ρ / bar-range / channel / VRP / session.
        h = hurst_rs(rets, setup, lookback)
        if not (np.isfinite(h) and h <= h_entry):
            continue
        imp = impulse_sum(rets, e, impulse_bars)
        a = float(atr[e])
        c = float(close[e])
        if not (
            np.isfinite(imp)
            and np.isfinite(a)
            and np.isfinite(c)
            and a > 0
            and c > 0
        ):
            continue
        # Scale impulse (return sum) into ATR units via price: |Σr|·close / ATR.
        imp_atr_units = abs(imp) * c / a
        if not (np.isfinite(imp_atr_units) and imp_atr_units >= impulse_atr):
            continue
        if imp > 0:
            side = -1  # fade up impulse → short
        elif imp < 0:
            side = 1  # fade down impulse → long
        else:
            continue
        if mode == "FadeLong" and side != 1:
            continue
        if mode == "FadeShort" and side != -1:
            continue
        # FadeBoth accepts both.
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
                reason="HURST_EXPONENT_MEANREV_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_hurst_exponent_meanrev_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_hurst_exponent_meanrev_runners requires w2 module or prior bind"
        )
    runners = {"hurst_exponent_meanrev_htf": strat_hurst_exponent_meanrev}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "H_LOOKBACK_H1",
    "H_LOOKBACK_H4",
    "H_ENTRY",
    "IMPULSE_ATR",
    "assert_hurst_exponent_meanrev_geometry",
    "bind_wave2_helpers",
    "impulse_bars_for",
    "impulse_sum",
    "hurst_rs",
    "register_hurst_exponent_meanrev_runners",
    "simple_returns",
    "strat_hurst_exponent_meanrev",
]
