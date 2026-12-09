"""
RESEARCH_ONLY — Wave35 E2 ATR-expansion breakout (≠ pure Donchian).

Mechanism (frozen before any E2 result):
  - Resample cached M5 into M15 or H1. No new broker fetch. No oil symbols.
  - ATR(n) must sit at/above the q-quantile of the prior K ATR prints
    (signal bar excluded from the percentile window).
  - AND bar close breaks the prior N-bar high (long) or low (short).
  - One new trade per UTC day. Both sides.
  - Stop = max(2 * ATR, harness ATR-matched cost floor).
  - Take = precommitted RR * stop. Time stop = channel N (not searched).

ENABLE=false. This file does not read OOS results to pick N, atr_n, q, or TF.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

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
        raise RuntimeError("wave35 atr-expansion: call bind_wave2_helpers() after bootstrap()")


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
    ph[n:] = windows_h[:-1].max(axis=1)
    pl[n:] = windows_l[:-1].min(axis=1)
    return ph, pl


def atr_prior_quantile(atr: np.ndarray, k: int, q: float) -> np.ndarray:
    """At i, q-quantile of atr[i-k:i] (prior K only). NaN until i>=k."""
    length = int(len(atr))
    out = np.full(length, np.nan, dtype=np.float64)
    if k < 2 or length <= k:
        return out
    arr = np.asarray(atr, dtype=np.float64)
    windows = np.lib.stride_tricks.sliding_window_view(arr, k)
    # windows[j] = atr[j:j+k]; for signal i, prior is atr[i-k:i] = windows[i-k]
    out[k:] = np.quantile(windows[:-1], q, axis=1)
    return out


def assert_atr_expansion_geometry() -> None:
    high = np.array([1.0, 3.0, 2.0, 4.0, 0.5, 5.0], dtype=np.float64)
    low = np.array([0.5, 2.0, 1.0, 3.0, 0.0, 4.0], dtype=np.float64)
    ph, pl = prior_channel(high, low, 3)
    if not (np.isnan(ph[0]) and np.isnan(ph[2])):
        raise RuntimeError("atr-exp channel warmup failed")
    if abs(float(ph[3]) - 3.0) > 1e-9 or abs(float(pl[3]) - 0.5) > 1e-9:
        raise RuntimeError(f"atr-exp channel mismatch ph={ph[3]} pl={pl[3]}")
    atr = np.array([1.0, 2.0, 3.0, 4.0, 10.0, 5.0], dtype=np.float64)
    thr = atr_prior_quantile(atr, 3, 0.7)
    if not np.isnan(thr[2]):
        raise RuntimeError("atr quantile warmup failed")
    # prior atr[0:3]=1,2,3 → np.quantile linear 0.7 = 2.4
    if abs(float(thr[3]) - 2.4) > 1e-9:
        raise RuntimeError(f"atr quantile mismatch thr[3]={thr[3]}")
    # prior atr[2:5]=3,4,10 → np.quantile linear 0.7 = 6.4
    if abs(float(thr[5]) - 6.4) > 1e-9:
        raise RuntimeError(f"atr quantile mismatch thr[5]={thr[5]}")


def strat_atr_expansion(bars: np.ndarray, params: dict[str, Any]) -> list:
    """ATR percentile expansion + prior-N breakout. Not pure Donchian."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    n_chan = int(params.get("donchian_n") or params.get("channel_n") or 0)
    if n_chan < 2:
        raise ValueError("channel_n/donchian_n must be >= 2")
    atr_len = int(params.get("atr_len", 14))
    atr_k = int(params.get("atr_pct_k", 100))
    atr_q = float(params.get("atr_pct_q", 0.7))
    if atr_k < 2:
        raise ValueError("atr_pct_k must be >= 2")
    if not (0.0 < atr_q < 1.0):
        raise ValueError("atr_pct_q must be in (0,1)")
    time_stop = int(params.get("time_stop_bars", n_chan))
    rr = float(params.get("rr_overlay") or 2.0)
    side_mode = str(params.get("side_mode", "both"))
    injected = float(params.get("stop_distance_price") or 0.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    atr = _atr(bars, atr_len)
    ph, pl = prior_channel(bars["high"], bars["low"], n_chan)
    thr = atr_prior_quantile(atr, atr_k, atr_q)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    start = max(n_chan, atr_len, atr_k) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        hi_ch = float(ph[e])
        lo_ch = float(pl[e])
        c = float(bars["close"][e])
        a = float(atr[e])
        t = float(thr[e])
        if not (
            np.isfinite(hi_ch)
            and np.isfinite(lo_ch)
            and np.isfinite(a)
            and np.isfinite(t)
            and a > 0
            and t > 0
        ):
            continue
        if a < t:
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
        sim = _simulate_exits(
            bars, e, side, c, float(stop_dist), float(take_dist), time_stop, n - 1
        )
        trade = _Trade(
            entry_i=sim.entry_i,
            exit_i=sim.exit_i,
            side=sim.side,
            entry_px=sim.entry_px,
            exit_px=sim.exit_px,
            stop_distance=sim.stop_distance,
            take_distance=sim.take_distance,
            reason="ATR_EXPANSION",
        )
        trades.append(trade)
        last_day = day
    return _dedup(trades)


def register_wave35_atr_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError("register_wave35_atr_runners requires w2 module or prior bind")
    runners = {"atr_expansion": strat_atr_expansion}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_atr_expansion_geometry",
    "atr_prior_quantile",
    "bind_wave2_helpers",
    "prior_channel",
    "register_wave35_atr_runners",
    "strat_atr_expansion",
]
