"""
RESEARCH_ONLY — Wave35/36 Family D: H1 direction filter + M15 entry (mtf-confirm).

Mechanism (frozen before any Family D result):
  - Trade on M15 bars resampled from cached M5. No broker fetch. No oil symbols.
  - Build H1 closes by hour-bucketing M15; direction = sign(H1 close − SMA(h1_n)).
  - Use only the last *completed* H1 bar (strictly prior hour) → no same-hour lookahead.
  - M15 entry: close breaks prior N-bar high (long) / low (short) *and* matches H1 bias.
  - One new trade per UTC day. Both sides allowed only when HTF agrees.
  - Stop = max(2 * ATR, harness ATR-matched cost floor).
  - Take = precommitted RR * stop. Time stop = M15 channel N (not searched).

ENABLE=false. This file does not read OOS results to pick h1_n, m15_n, or RR.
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
        raise RuntimeError("wave35 mtf-confirm: call bind_wave2_helpers() after bootstrap()")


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


def h1_completed_bias_on_m15(bars: np.ndarray, h1_sma: int) -> np.ndarray:
    """Align completed-H1 SMA bias onto each M15 bar (0 / +1 / −1; 0 = unknown).

    For M15 bar at time t (hour bucket H), use H1 bar of hour H−1 only.
    Forming same-hour H1 is never used.
    """
    _require_helpers()
    assert _sma is not None
    n = int(len(bars))
    out = np.zeros(n, dtype=np.int8)
    if n < 8 or h1_sma < 2:
        return out
    t = bars["time"].astype(np.int64)
    hour_key = (t // 3600) * 3600
    # Build H1 OHLC from M15 children (min 2 children to accept bucket).
    if n == 1:
        cuts = np.array([0], dtype=np.int64)
    else:
        cuts = np.flatnonzero(np.diff(hour_key)) + 1
    starts = np.concatenate((np.array([0], dtype=np.int64), cuts))
    ends = np.concatenate((cuts, np.array([n], dtype=np.int64)))
    h1_keys: List[int] = []
    h1_closes: List[float] = []
    for s, e in zip(starts.tolist(), ends.tolist()):
        if e - s < 2:
            continue
        h1_keys.append(int(hour_key[s]))
        h1_closes.append(float(bars["close"][e - 1]))
    if len(h1_closes) < h1_sma + 2:
        return out
    closes = np.asarray(h1_closes, dtype=np.float64)
    keys = np.asarray(h1_keys, dtype=np.int64)
    sma = _sma(closes, h1_sma)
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
    # Map each M15 bar → prior completed hour key.
    sorted_keys = sorted(bias_by_key.keys())
    if not sorted_keys:
        return out
    key_arr = np.asarray(sorted_keys, dtype=np.int64)
    bias_arr = np.asarray([bias_by_key[int(k)] for k in sorted_keys], dtype=np.int8)
    for i in range(n):
        want = int(hour_key[i]) - 3600
        # rightmost key <= want
        j = int(np.searchsorted(key_arr, want, side="right") - 1)
        if j < 0:
            continue
        out[i] = int(bias_arr[j])
    return out


def assert_mtf_confirm_geometry() -> None:
    high = np.array([1.0, 3.0, 2.0, 4.0, 0.5, 5.0], dtype=np.float64)
    low = np.array([0.5, 2.0, 1.0, 3.0, 0.0, 4.0], dtype=np.float64)
    ph, pl = prior_channel(high, low, 3)
    if not (np.isnan(ph[0]) and np.isnan(ph[2])):
        raise RuntimeError("mtf-confirm channel warmup failed")
    if abs(float(ph[3]) - 3.0) > 1e-9 or abs(float(pl[3]) - 0.5) > 1e-9:
        raise RuntimeError(f"mtf-confirm channel mismatch ph={ph[3]} pl={pl[3]}")


def strat_mtf_confirm(bars: np.ndarray, params: dict[str, Any]) -> list:
    """H1 SMA direction filter + M15 prior-N breakout entry."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    n_chan = int(params.get("m15_channel_n") or params.get("channel_n") or 0)
    if n_chan < 2:
        raise ValueError("m15_channel_n must be >= 2")
    h1_sma = int(params.get("h1_sma", 50))
    if h1_sma < 2:
        raise ValueError("h1_sma must be >= 2")
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", n_chan))
    rr = float(params.get("rr_overlay") or 2.0)
    side_mode = str(params.get("side_mode", "both"))
    injected = float(params.get("stop_distance_price") or 0.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    atr = _atr(bars, atr_len)
    ph, pl = prior_channel(bars["high"], bars["low"], n_chan)
    bias = h1_completed_bias_on_m15(bars, h1_sma)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    start = max(n_chan, atr_len, h1_sma * 4) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        b = int(bias[e])
        if b == 0:
            continue
        hi_ch = float(ph[e])
        lo_ch = float(pl[e])
        c = float(bars["close"][e])
        a = float(atr[e])
        if not (
            np.isfinite(hi_ch)
            and np.isfinite(lo_ch)
            and np.isfinite(a)
            and a > 0
            and hi_ch > lo_ch
        ):
            continue
        side = 0
        if b > 0 and side_mode in ("both", "long") and c > hi_ch:
            side = 1
        elif b < 0 and side_mode in ("both", "short") and c < lo_ch:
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
            reason="MTF_CONFIRM",
        )
        trades.append(trade)
        last_day = day
    return _dedup(trades)


def register_wave35_mtf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError("register_wave35_mtf_runners requires w2 module or prior bind")
    runners = {"mtf_confirm": strat_mtf_confirm}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_mtf_confirm_geometry",
    "bind_wave2_helpers",
    "h1_completed_bias_on_m15",
    "prior_channel",
    "register_wave35_mtf_runners",
    "strat_mtf_confirm",
]
