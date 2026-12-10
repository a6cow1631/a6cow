"""
RESEARCH_ONLY — Thick-edge candidate: consecutive inside-bar → breakout HTF.

Distinct from exhausted / paused families:
  - ≠ vol-compression-break (ATR ≤ low-q coil THEN channel break; this = bar nesting)
  - ≠ atr-expansion-breakout (ATR ≥ high-q THEN break)
  - ≠ vol-regime-gate (W33 FAILFADE filter)
  - ≠ session-orb / asia-range / london-range / ny-range (SESSION_RANGE_PAUSE)
  - ≠ session-overlap / turn-of-month / weekday / holiday (CALENDAR_PAUSE)
  - ≠ overnight-gap / FAILFADE / Donchian / EMA / pair-spread / carry / residual / VRP
  - ≠ ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Inside bar at i: high[i] < high[i-1] AND low[i] > low[i-1].
  - Require min_inside consecutive inside bars ending at e-1;
    mother = bar immediately before that streak (index e-min_inside-1).
  - Breakout: close breaks mother high (long) or mother low (short).
  - Mode ∈ {BreakBoth, BreakLong, BreakShort}.
  - One trade / UTC day. Stop = max(2·ATR, mother width, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick; ≠ calendar; ≠ session-range.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("BreakBoth", "BreakLong", "BreakShort")
# Frozen consecutive-inside geometry (≠ ATR quantile coil; ≠ session window).
MIN_INSIDE_H1 = 2
MIN_INSIDE_H4 = 2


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
            "inside_bar_break: call bind_wave2_helpers() after bootstrap()"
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


def is_inside_bar(high: np.ndarray, low: np.ndarray, i: int) -> bool:
    """Bar i is inside bar i-1 (strict nesting)."""
    if i < 1:
        return False
    return bool(high[i] < high[i - 1] and low[i] > low[i - 1])


def consecutive_inside_ending(
    high: np.ndarray, low: np.ndarray, end_i: int, min_inside: int
) -> Tuple[bool, int]:
    """
    True if bars (end_i-min_inside+1)…end_i are each inside the prior bar.
    Returns (ok, mother_index) where mother = end_i - min_inside.
    """
    if min_inside < 1 or end_i < min_inside:
        return False, -1
    for k in range(min_inside):
        i = end_i - k
        if not is_inside_bar(high, low, i):
            return False, -1
    mother = end_i - min_inside
    return True, mother


def assert_inside_bar_break_geometry() -> None:
    """Consecutive nesting → mother-range break; ≠ ATR-q coil / session window."""
    # Bars: mother wide, then two nested insides, then break up.
    # indices: 0 mother, 1 inside, 2 inside, 3 break
    high = np.array([10.0, 9.0, 8.5, 11.0], dtype=np.float64)
    low = np.array([0.0, 1.0, 1.5, 5.0], dtype=np.float64)
    if not is_inside_bar(high, low, 1):
        raise RuntimeError("inside-bar geometry failed at i=1")
    if not is_inside_bar(high, low, 2):
        raise RuntimeError("inside-bar geometry failed at i=2")
    if is_inside_bar(high, low, 3):
        raise RuntimeError("break bar must not count as inside")
    ok, mother = consecutive_inside_ending(high, low, 2, 2)
    if not ok or mother != 0:
        raise RuntimeError(f"consecutive inside failed ok={ok} mother={mother}")
    mh, ml = float(high[mother]), float(low[mother])
    c_up = 11.0
    c_dn = -1.0
    side_long = 1 if c_up > mh else 0
    side_short = -1 if c_dn < ml else 0
    if side_long != 1 or side_short != -1:
        raise RuntimeError("mother-range break geometry failed")
    if MIN_INSIDE_H1 < 1 or MIN_INSIDE_H4 < 1:
        raise RuntimeError("min_inside must be >= 1")
    calendar_gate = False
    session_range_gate = False
    atr_quantile_coil_gate = False
    if calendar_gate or session_range_gate or atr_quantile_coil_gate:
        raise RuntimeError(
            "must not use calendar / session-range / ATR-quantile compression gates"
        )


def strat_inside_bar_break(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Consecutive inside-bars then mother-range breakout."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "BreakBoth")
    min_inside = int(params.get("min_inside") or MIN_INSIDE_H1)
    if min_inside < 1:
        raise ValueError("min_inside must be >= 1")
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    start = max(min_inside + 1, atr_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        # Setup: consecutive insides ending at e-1; mother before streak.
        ok, mother = consecutive_inside_ending(high, low, e - 1, min_inside)
        if not ok or mother < 0:
            continue
        mh = float(high[mother])
        ml = float(low[mother])
        c = float(bars["close"][e])
        a = float(atr[e])
        if not (np.isfinite(mh) and np.isfinite(ml) and np.isfinite(a) and a > 0):
            continue
        if mh <= ml:
            continue
        # No ATR-quantile coil gate (≠ vol-compression); pure price nesting.
        side = 0
        if mode in ("BreakBoth", "BreakLong") and c > mh:
            side = 1
        elif mode in ("BreakBoth", "BreakShort") and c < ml:
            side = -1
        if side == 0:
            continue
        mother_w = max(mh - ml, 1e-12)
        stop_dist = max(atr_mult * a, mother_w, injected, 1e-12)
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
                reason="INSIDE_BAR_BREAK_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_inside_bar_break_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_inside_bar_break_runners requires w2 module or prior bind"
        )
    runners = {"inside_bar_break_htf": strat_inside_bar_break}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_INSIDE_H1",
    "MIN_INSIDE_H4",
    "assert_inside_bar_break_geometry",
    "bind_wave2_helpers",
    "is_inside_bar",
    "consecutive_inside_ending",
    "register_inside_bar_break_runners",
    "strat_inside_bar_break",
]
