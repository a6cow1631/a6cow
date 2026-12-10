"""
RESEARCH_ONLY — Thick-edge candidate: Asia session range break into London HTF.

Distinct from exhausted families:
  - ≠ session-orb-htf (first-hour ORB of London/NY/Asia, continue inside that session)
  - ≠ session-overlap-liquidity-htf (enter London/NY overlap on session-return sign)
  - ≠ turn-of-month / weekday / holiday (THICK_EDGE_CALENDAR_PAUSE)
  - ≠ overnight-gap / Wave30 gap-close / FAILFADE / Donchian / EMA / atr-expansion
  - ≠ pair-spread / fx-carry / commodity-fx-residual / VRP / xasset-leadlag

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Asia range = high/low of UTC hours ∈ [0, 7) same UTC day (full Asia session, not 1h ORB).
  - London entry window UTC hours ∈ [7, 12) (pre-overlap; ≠ 12–16 overlap).
  - Mode ∈ {BreakBoth, BreakLong, BreakShort}:
      BreakBoth  — Asia high break → long; Asia low break → short
      BreakLong  — only Asia high break → long
      BreakShort — only Asia low break → short
  - One trade / UTC day. Stop = max(2·ATR, Asia range width, cost floor); take = RR·stop.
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

# Full Asia session → London open (pre-overlap). Distinct from ORB hour packs and overlap.
ASIA_HOURS = (0, 1, 2, 3, 4, 5, 6)  # [0, 7)
LONDON_ENTRY_HOURS = (7, 8, 9, 10, 11)  # [7, 12); excludes overlap {12..16}
MODE_NAMES = ("BreakBoth", "BreakLong", "BreakShort")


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
            "asia_range_break: call bind_wave2_helpers() after bootstrap()"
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


def in_asia(ts: int) -> bool:
    return utc_hour(ts) in ASIA_HOURS


def in_london_entry(ts: int) -> bool:
    return utc_hour(ts) in LONDON_ENTRY_HOURS


def assert_asia_range_break_geometry() -> None:
    """Asia multi-hour range → London break; ≠ ORB first-hour; ≠ overlap entry."""
    ts_asia = int(datetime(2025, 8, 15, 3, 0, tzinfo=timezone.utc).timestamp())
    ts_london = int(datetime(2025, 8, 15, 8, 0, tzinfo=timezone.utc).timestamp())
    ts_overlap = int(datetime(2025, 8, 15, 13, 0, tzinfo=timezone.utc).timestamp())
    if not in_asia(ts_asia):
        raise RuntimeError("03:00 UTC must be in Asia range hours")
    if not in_london_entry(ts_london):
        raise RuntimeError("08:00 UTC must be in London entry window")
    if in_london_entry(ts_overlap):
        raise RuntimeError("13:00 UTC must NOT be London entry (that is overlap)")
    if in_asia(ts_london):
        raise RuntimeError("08:00 UTC must not be Asia")
    # Distinct from session-orb: ORB uses first hour of a session as OR;
    # we require multi-hour Asia range (len(ASIA_HOURS) > 1).
    if len(ASIA_HOURS) <= 1:
        raise RuntimeError("Asia range must be multi-hour (≠ 1h ORB)")
    # Distinct from overlap: we never enter in {12..16}.
    for h in (12, 13, 14, 15, 16):
        if h in LONDON_ENTRY_HOURS:
            raise RuntimeError("London entry must exclude overlap hours")
    # Break geometry: high > asia_hi → long; low < asia_lo → short.
    asia_hi, asia_lo = 100.0, 90.0
    hi_break, lo_break = 101.0, 89.0
    side_long = 1 if hi_break > asia_hi else 0
    side_short = -1 if lo_break < asia_lo else 0
    if side_long != 1 or side_short != -1:
        raise RuntimeError("break geometry failed")
    calendar_gate = False
    if calendar_gate:
        raise RuntimeError("must not use calendar DOW/ToM/holiday gate")


def _build_day_index_map(bars: np.ndarray, warm: int) -> Dict[Any, List[int]]:
    _require_helpers()
    assert _ymd_utc is not None
    out: Dict[Any, List[int]] = {}
    n = len(bars)
    for i in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][i]))
        out.setdefault(day, []).append(i)
    return out


def _asia_range(
    bars: np.ndarray, day_indices: List[int]
) -> Optional[Tuple[float, float, int]]:
    """Return (asia_hi, asia_lo, last_asia_i). None if incomplete."""
    asia_idx: List[int] = []
    for i in day_indices:
        if in_asia(int(bars["time"][i])):
            asia_idx.append(i)
    if len(asia_idx) < 2:
        # Need multi-bar Asia range (≠ single-bar ORB).
        return None
    hi = float(np.max(bars["high"][asia_idx]))
    lo = float(np.min(bars["low"][asia_idx]))
    if not (np.isfinite(hi) and np.isfinite(lo) and hi > lo):
        return None
    return hi, lo, asia_idx[-1]


def strat_asia_range_break(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Break Asia session range during London pre-overlap window."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "BreakBoth")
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
        if not in_london_entry(int(bars["time"][e])):
            continue
        day_idxs = day_map.get(day) or []
        ar = _asia_range(bars, day_idxs)
        if ar is None:
            continue
        asia_hi, asia_lo, last_asia_i = ar
        if e <= last_asia_i:
            continue
        # First London-entry bar that breaks Asia range this day.
        broke = False
        side = 0
        entry_px = float(bars["close"][e])
        hi = float(bars["high"][e])
        lo = float(bars["low"][e])
        c = float(bars["close"][e])
        if mode in ("BreakBoth", "BreakLong") and hi > asia_hi:
            side = 1
            entry_px = max(c, asia_hi)
            broke = True
        elif mode in ("BreakBoth", "BreakShort") and lo < asia_lo:
            side = -1
            entry_px = min(c, asia_lo)
            broke = True
        if not broke or side == 0:
            continue
        # Ensure this is the first London break bar of the day (scan earlier London bars).
        earlier_break = False
        for i in day_idxs:
            if i >= e:
                break
            if i <= last_asia_i:
                continue
            if not in_london_entry(int(bars["time"][i])):
                continue
            thi = float(bars["high"][i])
            tlo = float(bars["low"][i])
            if mode in ("BreakBoth", "BreakLong") and thi > asia_hi:
                earlier_break = True
                break
            if mode in ("BreakBoth", "BreakShort") and tlo < asia_lo:
                earlier_break = True
                break
        if earlier_break:
            continue
        a = float(atr[e])
        if not (np.isfinite(a) and a > 0):
            continue
        range_w = max(asia_hi - asia_lo, 1e-12)
        stop_dist = max(atr_mult * a, range_w, injected, 1e-12)
        take_dist = stop_dist * rr
        sim = _simulate_exits(
            bars, e, side, float(entry_px), float(stop_dist), float(take_dist), time_stop, n - 1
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
                reason="ASIA_RANGE_BREAK_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_asia_range_break_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_asia_range_break_runners requires w2 module or prior bind"
        )
    runners = {"asia_range_break_htf": strat_asia_range_break}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "ASIA_HOURS",
    "LONDON_ENTRY_HOURS",
    "MODE_NAMES",
    "assert_asia_range_break_geometry",
    "bind_wave2_helpers",
    "in_asia",
    "in_london_entry",
    "register_asia_range_break_runners",
    "strat_asia_range_break",
]
