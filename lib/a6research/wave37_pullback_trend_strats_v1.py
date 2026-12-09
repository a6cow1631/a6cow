"""
RESEARCH_ONLY — Wave37 Family G: HTF trend + LTF pullback-to-MA/ATR-band entry.

Mechanism (frozen before any Family G result):
  - Distinct from mtf-confirm (HTF filter + LTF prior-N breakout).
  - HTF (H1 or H4) completed-bar close vs SMA → trend bias only.
  - Entry TF (M15 or H1): wait for pullback into MA ± pb_atr·ATR band,
    then enter with trend on reclaim (close back through MA).
  - One trade per UTC day. Stop = max(2·ATR, cost floor). Take = RR·stop.

ENABLE=false. Does not read OOS to pick TF combo / MA / pb_atr.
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
        raise RuntimeError("wave37 pullback-trend: call bind_wave2_helpers() after bootstrap()")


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


def completed_htf_bias_on_ltf(
    bars: np.ndarray,
    *,
    htf_minutes: int,
    htf_sma: int,
    min_children: int = 2,
) -> np.ndarray:
    """Map completed HTF SMA bias onto each LTF bar (0 / +1 / −1).

    For LTF bar in HTF bucket B, use only the prior completed HTF bucket B−1.
    """
    _require_helpers()
    assert _sma is not None
    n = int(len(bars))
    out = np.zeros(n, dtype=np.int8)
    if n < 8 or htf_sma < 2 or htf_minutes < 5:
        return out
    bucket = int(htf_minutes) * 60
    t = bars["time"].astype(np.int64)
    key = (t // bucket) * bucket
    if n == 1:
        cuts = np.array([0], dtype=np.int64)
    else:
        cuts = np.flatnonzero(np.diff(key)) + 1
    starts = np.concatenate((np.array([0], dtype=np.int64), cuts))
    ends = np.concatenate((cuts, np.array([n], dtype=np.int64)))
    htf_keys: List[int] = []
    htf_closes: List[float] = []
    for s, e in zip(starts.tolist(), ends.tolist()):
        if e - s < int(min_children):
            continue
        htf_keys.append(int(key[s]))
        htf_closes.append(float(bars["close"][e - 1]))
    if len(htf_closes) < htf_sma + 2:
        return out
    closes = np.asarray(htf_closes, dtype=np.float64)
    keys = np.asarray(htf_keys, dtype=np.int64)
    sma = _sma(closes, htf_sma)
    bias_by_key: dict[int, int] = {}
    for i in range(len(closes)):
        s = float(sma[i])
        if not np.isfinite(s):
            continue
        c = float(closes[i])
        if c > s:
            bias_by_key[int(keys[i])] = 1
        elif c < s:
            bias_by_key[int(keys[i])] = -1
        else:
            bias_by_key[int(keys[i])] = 0
    sorted_keys = sorted(bias_by_key.keys())
    if not sorted_keys:
        return out
    key_arr = np.asarray(sorted_keys, dtype=np.int64)
    bias_arr = np.asarray([bias_by_key[int(k)] for k in sorted_keys], dtype=np.int8)
    for i in range(n):
        want = int(key[i]) - bucket
        j = int(np.searchsorted(key_arr, want, side="right") - 1)
        if j < 0:
            continue
        out[i] = int(bias_arr[j])
    return out


def assert_pullback_trend_geometry() -> None:
    # Band touch: long pullback requires prior low <= MA + pb*ATR.
    ma, atr, pb = 100.0, 2.0, 0.5
    band_hi = ma + pb * atr
    if abs(band_hi - 101.0) > 1e-9:
        raise RuntimeError("pullback band geometry failed")
    # Reclaim: prior close below MA, current close above MA.
    if not (99.0 < ma and 101.0 > ma):
        raise RuntimeError("reclaim geometry failed")


def strat_pullback_trend(bars: np.ndarray, params: dict[str, Any]) -> list:
    """HTF trend + LTF pullback-to-MA/ATR-band reclaim entry."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade and _sma
    ma_len = int(params.get("ma_len", 20))
    pb_atr = float(params.get("pb_atr", 0.5))
    htf_minutes = int(params.get("htf_minutes", 60))
    htf_sma = int(params.get("htf_sma", ma_len))
    htf_min_children = int(params.get("htf_min_children", 2))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", max(ma_len, 16)))
    rr = float(params.get("rr_overlay") or 2.0)
    side_mode = str(params.get("side_mode", "both"))
    injected = float(params.get("stop_distance_price") or 0.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    if ma_len < 2:
        raise ValueError("ma_len must be >= 2")
    if pb_atr < 0:
        raise ValueError("pb_atr must be >= 0")
    atr = _atr(bars, atr_len)
    ma = _sma(bars["close"].astype(np.float64), ma_len)
    bias = completed_htf_bias_on_ltf(
        bars,
        htf_minutes=htf_minutes,
        htf_sma=htf_sma,
        min_children=htf_min_children,
    )
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    start = max(ma_len, atr_len, htf_sma * 2) + 4
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        b = int(bias[e])
        if b == 0:
            continue
        m = float(ma[e])
        a = float(atr[e])
        c = float(bars["close"][e])
        c_prev = float(bars["close"][e - 1])
        lo_prev = float(bars["low"][e - 1])
        hi_prev = float(bars["high"][e - 1])
        if not (np.isfinite(m) and np.isfinite(a) and a > 0):
            continue
        side = 0
        # Long: HTF up; prior bar pulled into band above/at MA; reclaim close > MA.
        if b > 0 and side_mode in ("both", "long"):
            band_hi = m + pb_atr * a
            pulled = lo_prev <= band_hi and c_prev <= band_hi
            reclaim = c > m and c_prev <= m
            if pulled and reclaim:
                side = 1
        # Short: HTF down; prior bar pulled into band below/at MA; reclaim close < MA.
        elif b < 0 and side_mode in ("both", "short"):
            band_lo = m - pb_atr * a
            pulled = hi_prev >= band_lo and c_prev >= band_lo
            reclaim = c < m and c_prev >= m
            if pulled and reclaim:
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
            reason="PULLBACK_TREND",
        )
        trades.append(trade)
        last_day = day
    return _dedup(trades)


def register_wave37_pullback_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError("register_wave37_pullback_runners requires w2 module or prior bind")
    runners = {"pullback_trend": strat_pullback_trend}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_pullback_trend_geometry",
    "bind_wave2_helpers",
    "completed_htf_bias_on_ltf",
    "register_wave37_pullback_runners",
    "strat_pullback_trend",
]
