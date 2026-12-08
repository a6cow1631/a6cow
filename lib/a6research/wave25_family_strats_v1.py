"""
RESEARCH_ONLY — Wave25 new strategy families (NOT FAILFADE clone).

Families:
  1) SESSION_ORB_CONTINUATION — opening-range breakout continuation (momentum)
  2) ATR_BAND_MEANREV — fade extremes vs SMA±z·ATR inside a session window

Measurable discrete books only (no continuous grid). ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

# Lazily bound to wave2 helpers after full bootstrap (cost_screen must load first)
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
    if _simulate_exits is None or _hour_utc is None or _sma is None:
        raise RuntimeError("wave25 strats: call bind_wave2_helpers() after bootstrap()")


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


def strat_session_orb_continuation(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Opening-range breakout continuation (momentum; opposite of FAILFADE).

    Rules (discrete):
      - Build OR from first `orb_bars` M5 bars whose UTC hour ∈ orb_hours
      - During entry_hours same UTC day: break OR high → long; OR low → short
      - side_mode: both|long|short
      - Stop = max(OR width, stop_distance_price); take = RR * stop or take_distance
      - One trade per UTC day; time_stop_bars hard exit
    """
    _require_helpers()
    assert _hour_utc and _ymd_utc and _simulate_exits and _Trade
    k = float(params.get("k_beyond_atr", 0.0))
    stop = float(params.get("stop_distance_price") or 0.0)
    take = float(params.get("take_distance_price") or 0.0)
    time_stop = int(params.get("time_stop_bars", 72))
    atr_len = int(params.get("atr_len", 14))
    rr = float(params.get("rr_overlay") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    orb_hours = list(params.get("orb_hours") or [7, 8])
    entry_hours = list(params.get("entry_hours") or [8, 9, 10, 11])
    orb_bars = int(params.get("orb_bars", 6))  # 30m of M5
    atr = _atr(bars, atr_len)
    n = len(bars)
    trades: List[Any] = []
    i = atr_len + 2
    while i < n - 2:
        day = _ymd_utc(int(bars["time"][i]))
        # collect OR bars for this day
        or_idx: List[int] = []
        j = i
        while j < n and _ymd_utc(int(bars["time"][j])) == day:
            h = _hour_utc(int(bars["time"][j]))
            if h in orb_hours and len(or_idx) < orb_bars:
                or_idx.append(j)
            j += 1
        if len(or_idx) < max(2, orb_bars // 2):
            i = j if j > i else i + 1
            continue
        or_hi = float(np.max(bars["high"][or_idx]))
        or_lo = float(np.min(bars["low"][or_idx]))
        or_w = max(or_hi - or_lo, 1e-12)
        traded = False
        # scan entry window after OR complete
        start_e = or_idx[-1] + 1
        end_e = j
        for e in range(start_e, end_e):
            if traded:
                break
            h = _hour_utc(int(bars["time"][e]))
            if h not in entry_hours:
                continue
            a = float(atr[e]) if np.isfinite(atr[e]) else or_w
            pad = k * a
            hi = float(bars["high"][e])
            lo = float(bars["low"][e])
            c = float(bars["close"][e])
            side = 0
            if side_mode in ("both", "long") and hi > or_hi + pad:
                side = 1
                entry = max(c, or_hi + pad)
            elif side_mode in ("both", "short") and lo < or_lo - pad:
                side = -1
                entry = min(c, or_lo - pad)
            if side == 0:
                continue
            stop_dist = stop if stop > 0 else or_w
            stop_dist = max(stop_dist, a * 0.5, or_w * 0.5)
            if take > 0:
                take_dist = take
            elif rr > 0:
                take_dist = stop_dist * rr
            else:
                take_dist = stop_dist * 2.0
            t = _simulate_exits(
                bars, e, side, float(entry), float(stop_dist), float(take_dist), time_stop, n - 1
            )
            t = _Trade(
                entry_i=t.entry_i,
                exit_i=t.exit_i,
                side=t.side,
                entry_px=t.entry_px,
                exit_px=t.exit_px,
                stop_distance=t.stop_distance,
                take_distance=t.take_distance,
                reason="ORB_CONTINUATION",
            )
            trades.append(t)
            traded = True
        i = j if j > i else i + 1
    return _dedup(trades)


def strat_atr_band_meanrev(bars: np.ndarray, params: dict[str, Any]) -> list:
    """ATR-band mean reversion (fade SMA±z·ATR extremes inside session hours).

    Rules (discrete):
      - mid = SMA(close, mid_len); band = z_k * ATR
      - In signal_hours: close < mid - band → long; close > mid + band → short
      - Entry next bar open (approx close); stop beyond extreme by stop_atr_mult*ATR
      - Take toward mid (distance to mid) or RR overlay if set
      - Max one new entry per UTC day
    """
    _require_helpers()
    assert _hour_utc and _ymd_utc and _simulate_exits and _Trade and _sma
    stop = float(params.get("stop_distance_price") or 0.0)
    take = float(params.get("take_distance_price") or 0.0)
    time_stop = int(params.get("time_stop_bars", 48))
    atr_len = int(params.get("atr_len", 14))
    mid_len = int(params.get("mid_len", 48))
    z_k = float(params.get("z_k", 1.5))
    stop_atr_mult = float(params.get("stop_atr_mult", 1.0))
    rr = float(params.get("rr_overlay") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    signal_hours = list(params.get("signal_hours") or [8, 9, 10, 11, 12])
    atr = _atr(bars, atr_len)
    mid = _sma(bars["close"].astype(np.float64), mid_len)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    for e in range(max(atr_len, mid_len) + 2, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        h = _hour_utc(int(bars["time"][e]))
        if h not in signal_hours:
            continue
        a = float(atr[e])
        m = float(mid[e])
        c = float(bars["close"][e])
        if not (np.isfinite(a) and np.isfinite(m) and a > 0):
            continue
        band = z_k * a
        side = 0
        if side_mode in ("both", "long") and c < m - band:
            side = 1
        elif side_mode in ("both", "short") and c > m + band:
            side = -1
        if side == 0:
            continue
        entry = c
        dist_to_mid = abs(m - c)
        stop_dist = stop if stop > 0 else max(stop_atr_mult * a, band * 0.5)
        if take > 0:
            take_dist = take
        elif rr > 0:
            take_dist = stop_dist * rr
        else:
            # mean-revert target ≈ back to mid
            take_dist = max(dist_to_mid, a * 0.25)
        t = _simulate_exits(
            bars, e, side, float(entry), float(stop_dist), float(take_dist), time_stop, n - 1
        )
        t = _Trade(
            entry_i=t.entry_i,
            exit_i=t.exit_i,
            side=t.side,
            entry_px=t.entry_px,
            exit_px=t.exit_px,
            stop_distance=t.stop_distance,
            take_distance=t.take_distance,
            reason="ATR_BAND_MEANREV",
        )
        trades.append(t)
        last_day = day
    return _dedup(trades)


def register_wave25_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    """Inject new-family runners into wave19 RUNNERS map (research only)."""
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError("register_wave25_runners requires w2 module or prior bind")
    runners = {
        "session_orb_continuation": strat_session_orb_continuation,
        "atr_band_meanrev": strat_atr_band_meanrev,
    }
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "strat_session_orb_continuation",
    "strat_atr_band_meanrev",
    "register_wave25_runners",
    "bind_wave2_helpers",
]
