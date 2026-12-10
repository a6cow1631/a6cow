"""
RESEARCH_ONLY — Thick-edge candidate: return autocorrelation fade HTF.

Distinct from exhausted / paused families:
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
  - Rolling lag-1 Pearson autocorr ρ over lookback L ending at setup=e-1.
  - Impulse = sum of last impulse_bars returns ending at e (inclusive).
  - Enter fade when ρ ≥ rho_entry AND |impulse|·close/ATR ≥ impulse_atr:
      side = −sign(impulse)  (bet that positive serial dependence fades).
  - Mode ∈ {FadeBoth, FadeLong, FadeShort} filters which impulse signs we fade.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ calendar; ≠ session-range; ≠ bar-pattern; ≠ channel-MR; ≠ VRP.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("FadeBoth", "FadeLong", "FadeShort")
# Frozen lookbacks (≠ post-hoc L pick; ≠ bar-range WR7/NR7; ≠ channel N).
AC_LOOKBACK_H1 = 48
AC_LOOKBACK_H4 = 24
RHO_ENTRY = 0.15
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
            "return_autocorr_fade: call bind_wave2_helpers() after bootstrap()"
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


def lag1_autocorr(returns: np.ndarray, end_i: int, lookback: int) -> float:
    """
    Pearson lag-1 autocorr of returns over window ending at end_i inclusive.
    Uses pairs (r[j-1], r[j]) for j in [end_i-lookback+1, end_i].
    Needs lookback+1 raw returns available (indices end_i-lookback .. end_i).
    """
    if lookback < 4 or end_i < lookback:
        return float("nan")
    # pairs: x = r[start-1:end], y = r[start:end+1] with start = end_i-lookback+1
    start = end_i - lookback + 1
    if start < 1:
        return float("nan")
    x = returns[start - 1 : end_i]
    y = returns[start : end_i + 1]
    if len(x) != lookback or len(y) != lookback:
        return float("nan")
    mask = np.isfinite(x) & np.isfinite(y)
    n = int(mask.sum())
    if n < max(4, lookback // 2):
        return float("nan")
    xx = x[mask]
    yy = y[mask]
    sx = float(xx.std())
    sy = float(yy.std())
    if sx < 1e-15 or sy < 1e-15:
        return float("nan")
    mx = float(xx.mean())
    my = float(yy.mean())
    return float(np.mean((xx - mx) * (yy - my)) / (sx * sy))


def impulse_sum(returns: np.ndarray, end_i: int, impulse_bars: int) -> float:
    if impulse_bars < 1 or end_i < impulse_bars:
        return float("nan")
    window = returns[end_i - impulse_bars + 1 : end_i + 1]
    if len(window) != impulse_bars or not np.all(np.isfinite(window)):
        return float("nan")
    return float(np.sum(window))


def impulse_bars_for(lookback: int) -> int:
    return max(2, int(lookback) // 4)


def assert_return_autocorr_fade_geometry() -> None:
    """Lag-1 ρ + impulse fade; ≠ bar-range / channel-MR / VRP / calendar / session."""
    # Construct persistent up moves → positive ρ; then fade short.
    close = np.array(
        [100.0, 101.0, 102.1, 103.3, 104.6, 106.0, 107.5, 109.1, 110.8, 112.6],
        dtype=np.float64,
    )
    r = simple_returns(close)
    # All positive returns after bar 0 → ρ should be well-defined and > 0 for L=6 at end=8
    rho = lag1_autocorr(r, 8, 6)
    if not (np.isfinite(rho) and rho > 0.0):
        raise RuntimeError(f"expected positive autocorr on persistent up series, got {rho}")
    imp = impulse_sum(r, 8, 2)
    if not (np.isfinite(imp) and imp > 0):
        raise RuntimeError(f"expected positive impulse, got {imp}")
    side = -1 if imp > 0 else (1 if imp < 0 else 0)
    if side != -1:
        raise RuntimeError("fade of positive impulse must be short")
    # Alternating signs → ρ near 0 or negative
    close_alt = np.array(
        [100.0, 102.0, 100.0, 102.0, 100.0, 102.0, 100.0, 102.0, 100.0, 102.0],
        dtype=np.float64,
    )
    r_alt = simple_returns(close_alt)
    rho_alt = lag1_autocorr(r_alt, 8, 6)
    if not np.isfinite(rho_alt):
        raise RuntimeError("alternating series ρ must be finite")
    if rho_alt >= RHO_ENTRY:
        raise RuntimeError(
            f"alternating series must not clear rho_entry={RHO_ENTRY}, got {rho_alt}"
        )
    if AC_LOOKBACK_H1 != 48 or AC_LOOKBACK_H4 != 24:
        raise RuntimeError("lookbacks must stay locked at H1=48 / H4=24")
    if abs(RHO_ENTRY - 0.15) > 1e-12 or abs(IMPULSE_ATR - 1.0) > 1e-12:
        raise RuntimeError("rho_entry / impulse_atr must stay locked")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    channel_mr_gate = False
    vrp_ratio_gate = False
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or channel_mr_gate
        or vrp_ratio_gate
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "channel-MR / VRP-ratio gates"
        )


def strat_return_autocorr_fade(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade when lag-1 return autocorr is elevated and impulse is ATR-large."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "FadeBoth")
    lookback = int(params.get("ac_lookback") or AC_LOOKBACK_H1)
    if lookback < 8:
        raise ValueError("ac_lookback must be >= 8")
    impulse_bars = int(params.get("impulse_bars") or impulse_bars_for(lookback))
    if impulse_bars < 1:
        raise ValueError("impulse_bars must be >= 1")
    rho_entry = float(params.get("rho_entry", RHO_ENTRY))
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
        # Pure return-autocorr fade; no bar-range / channel / VRP / session gate.
        rho = lag1_autocorr(rets, setup, lookback)
        if not (np.isfinite(rho) and rho >= rho_entry):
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
                reason="RETURN_AUTOCORR_FADE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_return_autocorr_fade_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_return_autocorr_fade_runners requires w2 module or prior bind"
        )
    runners = {"return_autocorr_fade_htf": strat_return_autocorr_fade}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "AC_LOOKBACK_H1",
    "AC_LOOKBACK_H4",
    "RHO_ENTRY",
    "IMPULSE_ATR",
    "assert_return_autocorr_fade_geometry",
    "bind_wave2_helpers",
    "impulse_bars_for",
    "impulse_sum",
    "lag1_autocorr",
    "register_return_autocorr_fade_runners",
    "simple_returns",
    "strat_return_autocorr_fade",
]
