"""
RESEARCH_ONLY — Wave37 Family H: HTF range mean-reversion under vol contraction.

Mechanism (frozen before any Family H result):
  - Distinct from exhausted M5 atr-band meanrev.
  - Trade on H1 or H4 bars resampled from cached M5. No oil.
  - Range = prior N-bar high/low (exclude bar i).
  - Vol contraction: ATR(14) / ATR(long) < shrink_max.
  - Enter mean-reversion at range extremes (close in top/bottom fringe).
  - Invalidation exit: stop beyond range extreme (+ buffer); take toward mid.

ENABLE=false. Does not read OOS to pick TF / N / shrink.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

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
        raise RuntimeError("wave37 range-meanrev-htf: call bind_wave2_helpers() after bootstrap()")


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


def assert_range_meanrev_htf_geometry() -> None:
    high = np.array([1.0, 3.0, 2.0, 4.0, 0.5, 5.0], dtype=np.float64)
    low = np.array([0.5, 2.0, 1.0, 3.0, 0.0, 4.0], dtype=np.float64)
    ph, pl = prior_channel(high, low, 3)
    if not (np.isnan(ph[0]) and np.isnan(ph[2])):
        raise RuntimeError("range channel warmup failed")
    if abs(float(ph[3]) - 3.0) > 1e-9 or abs(float(pl[3]) - 0.5) > 1e-9:
        raise RuntimeError(f"range channel mismatch ph={ph[3]} pl={pl[3]}")
    # Extreme fringe: top 15% of range → short candidate.
    rh, rl = 10.0, 0.0
    width = rh - rl
    if not (9.0 >= rh - 0.15 * width):
        raise RuntimeError("fringe geometry failed")


def strat_range_meanrev_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """HTF range mean-reversion under ATR contraction; breakout invalidates."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    range_n = int(params.get("range_n", 20))
    if range_n < 5:
        raise ValueError("range_n must be >= 5")
    atr_len = int(params.get("atr_len", 14))
    atr_long = int(params.get("atr_long", 56))
    shrink_max = float(params.get("shrink_max", 0.65))
    fringe = float(params.get("fringe", 0.15))
    time_stop = int(params.get("time_stop_bars", range_n))
    rr = float(params.get("rr_overlay") or 1.5)
    side_mode = str(params.get("side_mode", "both"))
    injected = float(params.get("stop_distance_price") or 0.0)
    inv_buf_atr = float(params.get("invalidate_atr_buf", 0.25))
    atr_s = _atr(bars, atr_len)
    atr_l = _atr(bars, atr_long)
    ph, pl = prior_channel(bars["high"], bars["low"], range_n)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    start = max(range_n, atr_long) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        hi = float(ph[e])
        lo = float(pl[e])
        a_s = float(atr_s[e])
        a_l = float(atr_l[e])
        c = float(bars["close"][e])
        if not (
            np.isfinite(hi)
            and np.isfinite(lo)
            and np.isfinite(a_s)
            and np.isfinite(a_l)
            and a_s > 0
            and a_l > 0
            and hi > lo
        ):
            continue
        shrink = a_s / a_l
        if not (np.isfinite(shrink) and shrink < shrink_max):
            continue
        width = hi - lo
        if width <= 0:
            continue
        side = 0
        # Top fringe → fade short; bottom fringe → fade long.
        if side_mode in ("both", "short") and c >= hi - fringe * width:
            side = -1
        elif side_mode in ("both", "long") and c <= lo + fringe * width:
            side = 1
        if side == 0:
            continue
        mid = 0.5 * (hi + lo)
        # Invalidation: stop beyond range extreme + ATR buffer.
        if side > 0:
            stop_px = lo - inv_buf_atr * a_s
            stop_dist = max(c - stop_px, injected, 1e-12)
            take_dist = max(mid - c, stop_dist * 0.5, 1e-12)
            # Prefer mid target; also allow RR overlay as upper bound on take.
            take_dist = min(take_dist, stop_dist * rr) if rr > 0 else take_dist
        else:
            stop_px = hi + inv_buf_atr * a_s
            stop_dist = max(stop_px - c, injected, 1e-12)
            take_dist = max(c - mid, stop_dist * 0.5, 1e-12)
            take_dist = min(take_dist, stop_dist * rr) if rr > 0 else take_dist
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
            reason="RANGE_MEANREV_HTF",
        )
        trades.append(trade)
        last_day = day
    return _dedup(trades)


def register_wave37_range_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError("register_wave37_range_runners requires w2 module or prior bind")
    runners = {"range_meanrev_htf": strat_range_meanrev_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_range_meanrev_htf_geometry",
    "bind_wave2_helpers",
    "prior_channel",
    "register_wave37_range_runners",
    "strat_range_meanrev_htf",
]
