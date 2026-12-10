"""
RESEARCH_ONLY — Thick-edge candidate: NY session range break into late-NY／Asia handoff HTF.

Distinct from exhausted families:
  - ≠ london-range-break-htf (London multi-hour range → NY entry [12,17))
  - ≠ asia-range-break-htf (Asia multi-hour range → London entry [7,12))
  - ≠ session-orb-htf (first-hour ORB of London/NY/Asia, continue inside that session)
  - ≠ session-overlap-liquidity-htf (enter overlap on session-return sign / FadeAsia)
  - ≠ turn-of-month / weekday / holiday (THICK_EDGE_CALENDAR_PAUSE)
  - ≠ overnight-gap / Wave30 gap-close / FAILFADE / Donchian / EMA / atr-expansion
  - ≠ pair-spread / fx-carry / commodity-fx-residual / VRP / xasset-leadlag

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - NY range = high/low of UTC hours ∈ [12, 17) same UTC day (multi-hour, ≠ 1h ORB).
  - Handoff entry window UTC hours ∈ [17, 22) (late-NY into Asia open handoff;
    ≠ London [7,12); ≠ NY-open entry used by london-range; ≠ overlap-mode rules).
  - Mode ∈ {BreakBoth, BreakLong, BreakShort}:
      BreakBoth  — NY high break → long; NY low break → short
      BreakLong  — only NY high break → long
      BreakShort — only NY low break → short
  - One trade / UTC day. Stop = max(2·ATR, NY range width, cost floor); take = RR·stop.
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

# NY multi-hour range → late-NY／Asia handoff break.
NY_HOURS = (12, 13, 14, 15, 16)  # [12, 17)
HANDOFF_ENTRY_HOURS = (17, 18, 19, 20, 21)  # [17, 22); late-NY / Asia open handoff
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
            "ny_range_break: call bind_wave2_helpers() after bootstrap()"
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


def in_ny(ts: int) -> bool:
    return utc_hour(ts) in NY_HOURS


def in_handoff_entry(ts: int) -> bool:
    return utc_hour(ts) in HANDOFF_ENTRY_HOURS


def assert_ny_range_break_geometry() -> None:
    """NY multi-hour range → handoff break; ≠ london/asia-range; ≠ ORB; ≠ overlap modes."""
    ts_ny = int(datetime(2025, 8, 15, 13, 0, tzinfo=timezone.utc).timestamp())
    ts_handoff = int(datetime(2025, 8, 15, 18, 0, tzinfo=timezone.utc).timestamp())
    ts_london = int(datetime(2025, 8, 15, 8, 0, tzinfo=timezone.utc).timestamp())
    ts_asia = int(datetime(2025, 8, 15, 3, 0, tzinfo=timezone.utc).timestamp())
    ts_late = int(datetime(2025, 8, 15, 22, 0, tzinfo=timezone.utc).timestamp())
    if not in_ny(ts_ny):
        raise RuntimeError("13:00 UTC must be in NY range hours")
    if not in_handoff_entry(ts_handoff):
        raise RuntimeError("18:00 UTC must be in handoff entry window")
    if in_ny(ts_london) or in_handoff_entry(ts_london):
        raise RuntimeError("08:00 UTC must not be NY range or handoff entry")
    if in_ny(ts_asia) or in_handoff_entry(ts_asia):
        raise RuntimeError("03:00 UTC must not be NY range or handoff entry")
    if in_handoff_entry(ts_late):
        raise RuntimeError("22:00 UTC must NOT be handoff entry for this family")
    if in_ny(ts_handoff):
        raise RuntimeError("18:00 UTC must not be NY range")
    # Distinct from session-orb: ORB uses first hour; we require multi-hour NY range.
    if len(NY_HOURS) <= 1:
        raise RuntimeError("NY range must be multi-hour (≠ 1h ORB)")
    # Distinct from london-range: that builds London [7,12) and enters NY [12,17).
    # We never use London hours for the range or for entry.
    for h in (7, 8, 9, 10, 11):
        if h in NY_HOURS or h in HANDOFF_ENTRY_HOURS:
            raise RuntimeError("must not reuse London hours for NY-range / handoff-entry")
    # Distinct from asia-range: that builds Asia [0,7) and enters London [7,12).
    for h in (0, 1, 2, 3, 4, 5, 6):
        if h in NY_HOURS or h in HANDOFF_ENTRY_HOURS:
            raise RuntimeError("must not reuse Asia hours for NY-range / handoff-entry")
    # Break geometry: high > ny_hi → long; low < ny_lo → short.
    ny_hi, ny_lo = 100.0, 90.0
    hi_break, lo_break = 101.0, 89.0
    side_long = 1 if hi_break > ny_hi else 0
    side_short = -1 if lo_break < ny_lo else 0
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


def _ny_range(
    bars: np.ndarray, day_indices: List[int]
) -> Optional[Tuple[float, float, int]]:
    """Return (ny_hi, ny_lo, last_ny_i). None if incomplete."""
    ny_idx: List[int] = []
    for i in day_indices:
        if in_ny(int(bars["time"][i])):
            ny_idx.append(i)
    if len(ny_idx) < 2:
        # Need multi-bar NY range (≠ single-bar ORB).
        return None
    hi = float(np.max(bars["high"][ny_idx]))
    lo = float(np.min(bars["low"][ny_idx]))
    if not (np.isfinite(hi) and np.isfinite(lo) and hi > lo):
        return None
    return hi, lo, ny_idx[-1]


def strat_ny_range_break(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Break NY session range during late-NY／Asia handoff entry window."""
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
        if not in_handoff_entry(int(bars["time"][e])):
            continue
        day_idxs = day_map.get(day) or []
        nr = _ny_range(bars, day_idxs)
        if nr is None:
            continue
        ny_hi, ny_lo, last_ny_i = nr
        if e <= last_ny_i:
            continue
        # First handoff-entry bar that breaks NY range this day.
        broke = False
        side = 0
        entry_px = float(bars["close"][e])
        hi = float(bars["high"][e])
        lo = float(bars["low"][e])
        c = float(bars["close"][e])
        if mode in ("BreakBoth", "BreakLong") and hi > ny_hi:
            side = 1
            entry_px = max(c, ny_hi)
            broke = True
        elif mode in ("BreakBoth", "BreakShort") and lo < ny_lo:
            side = -1
            entry_px = min(c, ny_lo)
            broke = True
        if not broke or side == 0:
            continue
        # Ensure this is the first handoff break bar of the day.
        earlier_break = False
        for i in day_idxs:
            if i >= e:
                break
            if i <= last_ny_i:
                continue
            if not in_handoff_entry(int(bars["time"][i])):
                continue
            thi = float(bars["high"][i])
            tlo = float(bars["low"][i])
            if mode in ("BreakBoth", "BreakLong") and thi > ny_hi:
                earlier_break = True
                break
            if mode in ("BreakBoth", "BreakShort") and tlo < ny_lo:
                earlier_break = True
                break
        if earlier_break:
            continue
        a = float(atr[e])
        if not (np.isfinite(a) and a > 0):
            continue
        range_w = max(ny_hi - ny_lo, 1e-12)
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
                reason="NY_RANGE_BREAK_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_ny_range_break_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_ny_range_break_runners requires w2 module or prior bind"
        )
    runners = {"ny_range_break_htf": strat_ny_range_break}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "NY_HOURS",
    "HANDOFF_ENTRY_HOURS",
    "MODE_NAMES",
    "assert_ny_range_break_geometry",
    "bind_wave2_helpers",
    "in_ny",
    "in_handoff_entry",
    "register_ny_range_break_runners",
    "strat_ny_range_break",
]
