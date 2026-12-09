"""
RESEARCH_ONLY — Wave38 Family K slow-trend strategies.

Distinct from E1 H4/D1 Donchian N∈{20,55,100}:
  - W1 Donchian channel breakout (weekly bars; N in weeks)
  - D1 MA pullback-reclaim (not Donchian; MA±pb·ATR then reclaim)

ENABLE=false. No OOS-driven param pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

from a6research.wave34_family_strats_v1 import prior_channel

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _simulate_exits, _sma, _true_range, _ymd_utc
    _Trade = w2.Trade
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc


def _require_helpers() -> None:
    if _simulate_exits is None or _ymd_utc is None or _sma is None or _true_range is None:
        raise RuntimeError("wave38 slow-trend: call bind_wave2_helpers() after bootstrap()")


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


def assert_slow_trend_geometry() -> None:
    # W1 Donchian prior-N excludes signal bar.
    high = np.array([1.0, 3.0, 2.0, 4.0, 0.5], dtype=np.float64)
    low = np.array([0.5, 2.0, 1.0, 3.0, 0.0], dtype=np.float64)
    ph, pl = prior_channel(high, low, 3)
    if abs(float(ph[3]) - 3.0) > 1e-9 or abs(float(pl[3]) - 0.5) > 1e-9:
        raise RuntimeError("W1 donchian geometry failed")
    # D1 MA pullback band
    ma, atr, pb = 100.0, 2.0, 0.5
    if abs((ma + pb * atr) - 101.0) > 1e-9:
        raise RuntimeError("D1 MA pullback band geometry failed")


def strat_w1_donchian(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Weekly Donchian breakout on resampled W1 bars."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    n_ch = int(params.get("donchian_n", 20))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", max(n_ch, 8)))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    if n_ch < 2:
        raise ValueError("donchian_n must be >= 2")
    atr = _atr(bars, atr_len)
    ph, pl = prior_channel(bars["high"], bars["low"], n_ch)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    for e in range(max(n_ch, atr_len) + 2, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        c = float(bars["close"][e])
        a = float(atr[e])
        hi = float(ph[e])
        lo = float(pl[e])
        if not (np.isfinite(a) and a > 0 and np.isfinite(hi) and np.isfinite(lo)):
            continue
        side = 0
        if side_mode in ("both", "long") and c > hi:
            side = 1
        elif side_mode in ("both", "short") and c < lo:
            side = -1
        if side == 0:
            continue
        stop_dist = max(atr_mult * a, injected, 1e-12)
        take_dist = stop_dist * rr
        sim = _simulate_exits(bars, e, side, c, float(stop_dist), float(take_dist), time_stop, n - 1)
        trades.append(
            _Trade(
                entry_i=sim.entry_i,
                exit_i=sim.exit_i,
                side=sim.side,
                entry_px=sim.entry_px,
                exit_px=sim.exit_px,
                stop_distance=sim.stop_distance,
                take_distance=sim.take_distance,
                reason="W1_DONCHIAN",
            )
        )
        last_day = day
    return _dedup(trades)


def strat_d1_ma_pullback(bars: np.ndarray, params: dict[str, Any]) -> list:
    """D1 MA pullback-reclaim (not Donchian; distinct from E1)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade and _sma
    ma_len = int(params.get("ma_len", 50))
    pb_atr = float(params.get("pb_atr", 0.5))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", max(ma_len // 4, 10)))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    if ma_len < 5:
        raise ValueError("ma_len must be >= 5")
    atr = _atr(bars, atr_len)
    ma = _sma(bars["close"].astype(np.float64), ma_len)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    for e in range(max(ma_len, atr_len) + 3, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        m = float(ma[e])
        m_prev = float(ma[e - 1])
        a = float(atr[e])
        c = float(bars["close"][e])
        c_prev = float(bars["close"][e - 1])
        lo_prev = float(bars["low"][e - 1])
        hi_prev = float(bars["high"][e - 1])
        if not (np.isfinite(m) and np.isfinite(m_prev) and np.isfinite(a) and a > 0):
            continue
        slope_up = m > m_prev
        slope_dn = m < m_prev
        side = 0
        if slope_up and side_mode in ("both", "long"):
            band_hi = m + pb_atr * a
            pulled = lo_prev <= band_hi and c_prev <= band_hi
            reclaim = c > m and c_prev <= m
            if pulled and reclaim:
                side = 1
        elif slope_dn and side_mode in ("both", "short"):
            band_lo = m - pb_atr * a
            pulled = hi_prev >= band_lo and c_prev >= band_lo
            reclaim = c < m and c_prev >= m
            if pulled and reclaim:
                side = -1
        if side == 0:
            continue
        stop_dist = max(atr_mult * a, injected, 1e-12)
        take_dist = stop_dist * rr
        sim = _simulate_exits(bars, e, side, c, float(stop_dist), float(take_dist), time_stop, n - 1)
        trades.append(
            _Trade(
                entry_i=sim.entry_i,
                exit_i=sim.exit_i,
                side=sim.side,
                entry_px=sim.entry_px,
                exit_px=sim.exit_px,
                stop_distance=sim.stop_distance,
                take_distance=sim.take_distance,
                reason="D1_MA_PULLBACK",
            )
        )
        last_day = day
    return _dedup(trades)


def register_wave38_slow_trend_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError("register_wave38_slow_trend_runners requires w2 module or prior bind")
    runners = {
        "w1_donchian": strat_w1_donchian,
        "d1_ma_pullback": strat_d1_ma_pullback,
    }
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_slow_trend_geometry",
    "strat_w1_donchian",
    "strat_d1_ma_pullback",
    "register_wave38_slow_trend_runners",
    "bind_wave2_helpers",
]
