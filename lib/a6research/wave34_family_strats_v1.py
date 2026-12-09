"""
RESEARCH_ONLY — Wave34 Donchian trend family (not mean-reversion, not session ORB).

Mechanism (frozen before any Wave34 result):
  - Resample cached M5 into M15 or H1. No new broker fetch. No oil symbols.
  - Entry: bar close breaks the prior N-bar high (long) or low (short).
  - The channel excludes the signal bar. One new trade per UTC day. Both sides.
  - Stop = max(2 * ATR, the harness ATR-matched cost floor).
  - Take = precommitted RR * stop. Time stop is in bars of that timeframe.

ENABLE=false. This file does not read OOS results to pick N, RR, or timeframe.
"""
from __future__ import annotations

from typing import Any, List, Optional, Callable

import numpy as np

_Trade = None
_hour_utc: Optional[Callable] = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _hour_utc, _simulate_exits, _sma, _true_range, _ymd_utc
    _Trade = w2.Trade
    _hour_utc = w2._hour_utc
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc


def _require_helpers() -> None:
    if _simulate_exits is None or _ymd_utc is None or _sma is None or _true_range is None:
        raise RuntimeError("wave34 strats: call bind_wave2_helpers() after bootstrap()")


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


def prior_channel(high: np.ndarray, low: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Prior N-bar high/low at index i, excluding bar i. NaN until i==n."""
    length = int(len(high))
    ph = np.full(length, np.nan, dtype=np.float64)
    pl = np.full(length, np.nan, dtype=np.float64)
    if n < 2 or length <= n:
        return ph, pl
    windows_h = np.lib.stride_tricks.sliding_window_view(np.asarray(high, dtype=np.float64), n)
    windows_l = np.lib.stride_tricks.sliding_window_view(np.asarray(low, dtype=np.float64), n)
    # windows[k] covers [k, k+n). For signal i, prior window is [i-n, i) = windows[i-n].
    ph[n:] = windows_h[:-1].max(axis=1)
    pl[n:] = windows_l[:-1].min(axis=1)
    return ph, pl


def assert_channel_geometry() -> None:
    high = np.array([1.0, 3.0, 2.0, 4.0, 0.5], dtype=np.float64)
    low = np.array([0.5, 2.0, 1.0, 3.0, 0.0], dtype=np.float64)
    ph, pl = prior_channel(high, low, 3)
    if not (np.isnan(ph[0]) and np.isnan(ph[2])):
        raise RuntimeError("donchian channel warmup failed")
    # index 3 prior bars 0..2 → high max 3, low min 0.5
    if abs(float(ph[3]) - 3.0) > 1e-9 or abs(float(pl[3]) - 0.5) > 1e-9:
        raise RuntimeError(f"donchian channel mismatch ph={ph[3]} pl={pl[3]}")
    # index 4 prior bars 1..3 → high max 4, low min 1
    if abs(float(ph[4]) - 4.0) > 1e-9 or abs(float(pl[4]) - 1.0) > 1e-9:
        raise RuntimeError(f"donchian channel shift mismatch ph={ph[4]} pl={pl[4]}")


def resample_ohlc(bars: np.ndarray, minutes: int, min_children: int) -> np.ndarray:
    """Bucket M5 bars into a higher timeframe. Drop buckets thinner than min_children.

    Time stamp is the bucket open (UTC epoch). Spread is the max child spread
    (conservative). Incomplete last prints are kept only when they meet min_children.
    """
    if minutes < 5:
        raise ValueError("resample minutes must be >= 5")
    if len(bars) == 0:
        return np.zeros(0, dtype=bars.dtype)
    bucket = int(minutes) * 60
    t = bars["time"].astype(np.int64)
    key = (t // bucket) * bucket
    if len(bars) == 1:
        cuts = np.array([0], dtype=np.int64)
    else:
        cuts = np.flatnonzero(np.diff(key)) + 1
    starts = np.concatenate((np.array([0], dtype=np.int64), cuts))
    ends = np.concatenate((cuts, np.array([len(bars)], dtype=np.int64)))
    rows = []
    for s, e in zip(starts.tolist(), ends.tolist()):
        if e - s < int(min_children):
            continue
        sl = bars[s:e]
        rows.append(
            (
                int(key[s]),
                float(sl["open"][0]),
                float(np.max(sl["high"])),
                float(np.min(sl["low"])),
                float(sl["close"][-1]),
                int(np.sum(sl["tick_volume"])),
                int(np.max(sl["spread"])),
                int(np.sum(sl["real_volume"])),
            )
        )
    if not rows:
        return np.zeros(0, dtype=bars.dtype)
    return np.array(rows, dtype=bars.dtype)


def strat_donchian_trend(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Rolling Donchian breakout continuation. Not a session opening range."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    n_chan = int(params.get("donchian_n") or 0)
    if n_chan < 2:
        raise ValueError("donchian_n must be >= 2")
    time_stop = int(params.get("time_stop_bars", n_chan))
    atr_len = int(params.get("atr_len", 14))
    rr = float(params.get("rr_overlay") or 2.0)
    side_mode = str(params.get("side_mode", "both"))
    injected = float(params.get("stop_distance_price") or 0.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    atr = _atr(bars, atr_len)
    ph, pl = prior_channel(bars["high"], bars["low"], n_chan)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    start = max(n_chan, atr_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        hi_ch = float(ph[e])
        lo_ch = float(pl[e])
        c = float(bars["close"][e])
        a = float(atr[e])
        if not (np.isfinite(hi_ch) and np.isfinite(lo_ch) and np.isfinite(a) and a > 0):
            continue
        if hi_ch <= lo_ch:
            continue
        side = 0
        if side_mode in ("both", "long") and c > hi_ch:
            side = 1
        elif side_mode in ("both", "short") and c < lo_ch:
            side = -1
        if side == 0:
            continue
        stop_dist = max(atr_mult * a, injected, 1e-12)
        take_dist = stop_dist * rr
        t = _simulate_exits(
            bars, e, side, c, float(stop_dist), float(take_dist), time_stop, n - 1
        )
        t = _Trade(
            entry_i=t.entry_i,
            exit_i=t.exit_i,
            side=t.side,
            entry_px=t.entry_px,
            exit_px=t.exit_px,
            stop_distance=t.stop_distance,
            take_distance=t.take_distance,
            reason="DONCHIAN_TREND",
        )
        trades.append(t)
        last_day = day
    return _dedup(trades)


def register_wave34_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError("register_wave34_runners requires w2 module or prior bind")
    runners = {"donchian_trend": strat_donchian_trend}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_channel_geometry",
    "bind_wave2_helpers",
    "prior_channel",
    "register_wave34_runners",
    "resample_ohlc",
    "strat_donchian_trend",
]
