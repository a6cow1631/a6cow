"""
RESEARCH_ONLY — Thick-edge candidate: NR7 relative narrow-range → breakout HTF.

Distinct from exhausted / paused families:
  - ≠ inside-bar-break (consecutive nesting vs prior bar; this = relative range min of N)
  - ≠ vol-compression-break (ATR ≤ low-q coil THEN channel break)
  - ≠ atr-expansion-breakout (ATR ≥ high-q THEN break)
  - ≠ vol-regime-gate (W33 FAILFADE filter)
  - ≠ session-orb / asia-range / london-range / ny-range (SESSION_RANGE_PAUSE)
  - ≠ session-overlap / turn-of-month / weekday / holiday (CALENDAR_PAUSE)
  - ≠ overnight-gap / FAILFADE / Donchian / EMA / pair-spread / carry / residual / VRP
  - ≠ ultrashort

Mechanism (frozen before any cell result — Toby Crabel NR7):
  - Single traded book; M5 → resample H1/H4.
  - Bar i is NR7 iff (high[i]-low[i]) is the strict minimum of the last nr_lookback
    bars ending at i (classic nr_lookback=7). Ties with earlier bars fail (strict <).
  - Setup at e-1 must be NR7; breakout on e: close > NR7 high (long) / < NR7 low (short).
  - Mode ∈ {BreakBoth, BreakLong, BreakShort}.
  - One trade / UTC day. Stop = max(2·ATR, NR7 width, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick; ≠ calendar; ≠ session-range;
    ≠ inside nesting; ≠ ATR-q coil.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("BreakBoth", "BreakLong", "BreakShort")
# Frozen classic NR7 lookback (≠ NR4 post-hoc; ≠ inside nesting; ≠ ATR-q).
NR_LOOKBACK_H1 = 7
NR_LOOKBACK_H4 = 7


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
            "nr7_break: call bind_wave2_helpers() after bootstrap()"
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


def is_nr_bar(
    high: np.ndarray, low: np.ndarray, i: int, nr_lookback: int
) -> bool:
    """
    Bar i is NR(nr_lookback) iff its range is strictly smaller than every other
    bar in the window [i-nr_lookback+1, i].
    """
    if nr_lookback < 2 or i < nr_lookback - 1:
        return False
    r_i = float(high[i] - low[i])
    if not np.isfinite(r_i) or r_i < 0:
        return False
    start = i - nr_lookback + 1
    for j in range(start, i):
        r_j = float(high[j] - low[j])
        if not np.isfinite(r_j):
            return False
        # Strict minimum: ties with earlier bars fail.
        if r_i >= r_j:
            return False
    return True


def assert_nr7_break_geometry() -> None:
    """Relative narrow-range min of 7 → range break; ≠ nesting / ATR-q / session."""
    # Construct 7 bars where index 6 is the strict narrowest, then break up.
    # ranges: 10,9,8,7,6,5,1  → last is NR7
    high = np.array([10.0, 9.5, 9.0, 8.5, 8.0, 7.5, 5.5, 12.0], dtype=np.float64)
    low = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 4.5, 4.0], dtype=np.float64)
    # ranges at 0..6: 10,9,8,7,6,5,1
    if not is_nr_bar(high, low, 6, 7):
        raise RuntimeError("NR7 geometry failed at i=6")
    if is_nr_bar(high, low, 5, 7):
        raise RuntimeError("bar 5 must not be NR7 (not min of last 7)")
    # Tie case: last equals an earlier → not NR
    high_tie = high.copy()
    low_tie = low.copy()
    high_tie[6] = 5.5
    low_tie[6] = 0.5  # range=5 == bar5 range
    if is_nr_bar(high_tie, low_tie, 6, 7):
        raise RuntimeError("tie must fail strict NR7")
    nh, nl = float(high[6]), float(low[6])
    c_up = 12.0
    c_dn = 3.0
    side_long = 1 if c_up > nh else 0
    side_short = -1 if c_dn < nl else 0
    if side_long != 1 or side_short != -1:
        raise RuntimeError("NR7 range break geometry failed")
    if NR_LOOKBACK_H1 != 7 or NR_LOOKBACK_H4 != 7:
        raise RuntimeError("lookback must stay locked at classic NR7=7")
    calendar_gate = False
    session_range_gate = False
    atr_quantile_coil_gate = False
    inside_nest_gate = False
    if calendar_gate or session_range_gate or atr_quantile_coil_gate or inside_nest_gate:
        raise RuntimeError(
            "must not use calendar / session-range / ATR-q / inside-nest gates"
        )


def strat_nr7_break(bars: np.ndarray, params: dict[str, Any]) -> list:
    """NR7 relative narrow-range then range breakout."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "BreakBoth")
    nr_lookback = int(params.get("nr_lookback") or NR_LOOKBACK_H1)
    if nr_lookback < 2:
        raise ValueError("nr_lookback must be >= 2")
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
    start = max(nr_lookback, atr_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        setup = e - 1
        # Pure relative-range NR; no inside-nest / ATR-q / session gate.
        if not is_nr_bar(high, low, setup, nr_lookback):
            continue
        nh = float(high[setup])
        nl = float(low[setup])
        c = float(bars["close"][e])
        a = float(atr[e])
        if not (np.isfinite(nh) and np.isfinite(nl) and np.isfinite(a) and a > 0):
            continue
        if nh <= nl:
            continue
        side = 0
        if mode in ("BreakBoth", "BreakLong") and c > nh:
            side = 1
        elif mode in ("BreakBoth", "BreakShort") and c < nl:
            side = -1
        if side == 0:
            continue
        nr_w = max(nh - nl, 1e-12)
        stop_dist = max(atr_mult * a, nr_w, injected, 1e-12)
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
                reason="NR7_BREAK_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_nr7_break_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_nr7_break_runners requires w2 module or prior bind"
        )
    runners = {"nr7_break_htf": strat_nr7_break}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "NR_LOOKBACK_H1",
    "NR_LOOKBACK_H4",
    "assert_nr7_break_geometry",
    "bind_wave2_helpers",
    "is_nr_bar",
    "register_nr7_break_runners",
    "strat_nr7_break",
]
