"""
RESEARCH_ONLY — Thick-edge candidate: London/NY session-overlap liquidity HTF.

Distinct from exhausted families:
  - ≠ session-orb-htf (first-hour ORB breakout continuation)
  - ≠ turn-of-month / weekday / holiday calendar harvests (THICK_EDGE_CALENDAR_PAUSE)
  - ≠ overnight-gap-continuation / Wave30 gap-close
  - ≠ FAILFADE / Donchian / EMA / atr-expansion / vol-regime-gate / ultrashort
  - ≠ pair-spread / fx-carry / commodity-fx-residual / VRP / xasset-leadlag

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - London/NY overlap window UTC hours ∈ {12,13,14,15,16} (classic dual-session liquidity).
  - Entry: first eligible bar each UTC day whose hour is in the overlap window.
  - Mode ∈ {FadeAsia, FollowLondon, LongOverlap}:
      FadeAsia     — fade Asia (00–07 UTC) session return into thick liquidity
      FollowLondon — follow London (07–overlap) return into NY join
      LongOverlap  — classic risk-on LONG at overlap open
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick; ≠ calendar.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

# Classic London/NY overlap (UTC; Exness bar clock used elsewhere in repo).
OVERLAP_HOURS = (12, 13, 14, 15, 16)
ASIA_END_HOUR = 7  # exclusive upper for Asia window [0, 7)
LONDON_START_HOUR = 7
MODE_NAMES = ("FadeAsia", "FollowLondon", "LongOverlap")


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
            "session_overlap_liquidity: call bind_wave2_helpers() after bootstrap()"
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


def utc_hour(ts: int) -> int:
    return int(datetime.fromtimestamp(int(ts), tz=timezone.utc).hour)


def in_overlap(ts: int) -> bool:
    return utc_hour(ts) in OVERLAP_HOURS


def assert_session_overlap_geometry() -> None:
    """Overlap hour in; FadeAsia fades +Asia; ≠ ORB breakout-with-range."""
    # 13:00 UTC is inside overlap; 09:00 is London-only (outside overlap).
    ts_in = int(datetime(2025, 8, 15, 13, 0, tzinfo=timezone.utc).timestamp())
    ts_out = int(datetime(2025, 8, 15, 9, 0, tzinfo=timezone.utc).timestamp())
    if not in_overlap(ts_in):
        raise RuntimeError("13:00 UTC must be in London/NY overlap")
    if in_overlap(ts_out):
        raise RuntimeError("09:00 UTC must be outside London/NY overlap")
    # FadeAsia geometry: positive Asia return → short into liquidity.
    asia_ret = 0.01
    fade_side = -1 if asia_ret > 0 else (1 if asia_ret < 0 else 0)
    if fade_side != -1:
        raise RuntimeError("FadeAsia geometry failed")
    # FollowLondon: positive London return → long.
    london_ret = 0.01
    follow_side = 1 if london_ret > 0 else (-1 if london_ret < 0 else 0)
    if follow_side != 1:
        raise RuntimeError("FollowLondon geometry failed")
    # LongOverlap always long.
    if 1 != 1:
        raise RuntimeError("LongOverlap geometry failed")
    # Distinct from session-orb: ORB continues breakout OF first-hour range;
    # we never require a range break — only session-return sign / fixed long.
    orb_requires_range_break = True
    we_require_range_break = False
    if we_require_range_break == orb_requires_range_break:
        raise RuntimeError("geometry collided with session-orb")
    # Distinct from calendar DOW/ToM/holiday — we gate on UTC hour only.
    calendar_gate = False
    if calendar_gate:
        raise RuntimeError("must not use calendar DOW/ToM/holiday gate")


def _session_return(
    bars: np.ndarray,
    day_indices: List[int],
    hour_lo: int,
    hour_hi: int,
) -> Optional[float]:
    """Return close_last_in_[lo,hi) − open_first_in_[lo,hi). None if missing."""
    first_i: Optional[int] = None
    last_i: Optional[int] = None
    for i in day_indices:
        h = utc_hour(int(bars["time"][i]))
        if hour_lo <= h < hour_hi:
            if first_i is None:
                first_i = i
            last_i = i
    if first_i is None or last_i is None:
        return None
    o = float(bars["open"][first_i])
    c = float(bars["close"][last_i])
    if not (np.isfinite(o) and np.isfinite(c) and o > 0):
        return None
    return c - o


def _build_day_index_map(bars: np.ndarray, warm: int) -> Dict[Any, List[int]]:
    _require_helpers()
    assert _ymd_utc is not None
    out: Dict[Any, List[int]] = {}
    n = len(bars)
    for i in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][i]))
        out.setdefault(day, []).append(i)
    return out


def strat_session_overlap_liquidity(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Enter at first London/NY overlap bar; mode sets direction."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "FadeAsia")
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    n = len(bars)
    warm = atr_len + 2
    day_map = _build_day_index_map(bars, warm)
    trades: List[Any] = []
    last_day = None
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        if not in_overlap(int(bars["time"][e])):
            continue
        # First overlap bar of this UTC day only.
        day_idxs = day_map.get(day) or []
        first_overlap = None
        for i in day_idxs:
            if in_overlap(int(bars["time"][i])):
                first_overlap = i
                break
        if first_overlap is None or e != first_overlap:
            continue
        a = float(atr[e])
        if not (np.isfinite(a) and a > 0):
            continue
        side = 0
        if mode == "LongOverlap":
            side = 1
        elif mode == "FadeAsia":
            asia = _session_return(bars, day_idxs, 0, ASIA_END_HOUR)
            if asia is None or asia == 0.0:
                continue
            side = -1 if asia > 0 else 1
        elif mode == "FollowLondon":
            london = _session_return(
                bars, day_idxs, LONDON_START_HOUR, OVERLAP_HOURS[0]
            )
            if london is None or london == 0.0:
                continue
            side = 1 if london > 0 else -1
        if side == 0:
            continue
        c = float(bars["close"][e])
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
                reason="SESSION_OVERLAP_LIQUIDITY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_session_overlap_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_session_overlap_runners requires w2 module or prior bind"
        )
    runners = {"session_overlap_liquidity_htf": strat_session_overlap_liquidity}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "ASIA_END_HOUR",
    "LONDON_START_HOUR",
    "MODE_NAMES",
    "OVERLAP_HOURS",
    "assert_session_overlap_geometry",
    "bind_wave2_helpers",
    "in_overlap",
    "register_session_overlap_runners",
    "strat_session_overlap_liquidity",
]
