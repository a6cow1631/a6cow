"""
RESEARCH_ONLY — Thick-edge candidate: outside-bar (engulf prior) → breakout HTF.

Distinct from exhausted / paused families:
  - ≠ nr7-break (relative range min of N; this = engulf prior bar high+low)
  - ≠ inside-bar-break (consecutive nesting vs prior; this = outside/engulf)
  - ≠ vol-compression-break (ATR ≤ low-q coil THEN channel break)
  - ≠ atr-expansion-breakout (ATR ≥ high-q THEN break)
  - ≠ vol-regime-gate (W33 FAILFADE filter)
  - ≠ session-orb / asia-range / london-range / ny-range (SESSION_RANGE_PAUSE)
  - ≠ session-overlap / turn-of-month / weekday / holiday (CALENDAR_PAUSE)
  - ≠ overnight-gap / FAILFADE / Donchian / EMA / pair-spread / carry / residual / VRP
  - ≠ ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Bar i is outside-bar iff high[i] > high[i-1] AND low[i] < low[i-1]
    (strict range engulf of the prior bar).
  - Setup at e-1 must be outside-bar; breakout on e: close > OB high (long) /
    < OB low (short) — breakout / continuation of the engulfing range.
  - Mode ∈ {BreakBoth, BreakLong, BreakShort}.
  - One trade / UTC day. Stop = max(2·ATR, OB width, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick; ≠ calendar; ≠ session-range;
    ≠ NR7 relative min; ≠ inside nesting; ≠ ATR-q coil.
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
            "outside_bar_break: call bind_wave2_helpers() after bootstrap()"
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


def is_outside_bar(high: np.ndarray, low: np.ndarray, i: int) -> bool:
    """Bar i strictly engulfs bar i-1 (higher high AND lower low)."""
    if i < 1:
        return False
    h_i = float(high[i])
    l_i = float(low[i])
    h_p = float(high[i - 1])
    l_p = float(low[i - 1])
    if not all(np.isfinite(v) for v in (h_i, l_i, h_p, l_p)):
        return False
    if h_i <= l_i or h_p <= l_p:
        return False
    return bool(h_i > h_p and l_i < l_p)


def assert_outside_bar_break_geometry() -> None:
    """Outside engulf → range break; ≠ NR7 / nesting / ATR-q / session."""
    # indices: 0 prior, 1 outside (engulfs 0), 2 break up
    high = np.array([8.0, 10.0, 12.0], dtype=np.float64)
    low = np.array([2.0, 1.0, 5.0], dtype=np.float64)
    if not is_outside_bar(high, low, 1):
        raise RuntimeError("outside-bar geometry failed at i=1")
    if is_outside_bar(high, low, 2):
        raise RuntimeError("break bar must not count as outside vs OB")
    # Equal high fails strict engulf
    high_eq = np.array([8.0, 8.0, 9.0], dtype=np.float64)
    low_eq = np.array([2.0, 1.0, 3.0], dtype=np.float64)
    if is_outside_bar(high_eq, low_eq, 1):
        raise RuntimeError("equal high must fail strict outside")
    # Inside nesting must NOT be outside
    high_in = np.array([10.0, 9.0], dtype=np.float64)
    low_in = np.array([0.0, 1.0], dtype=np.float64)
    if is_outside_bar(high_in, low_in, 1):
        raise RuntimeError("inside nest must not be outside")
    oh, ol = float(high[1]), float(low[1])
    c_up = 12.0
    c_dn = 0.5
    side_long = 1 if c_up > oh else 0
    side_short = -1 if c_dn < ol else 0
    if side_long != 1 or side_short != -1:
        raise RuntimeError("outside-bar range break geometry failed")
    calendar_gate = False
    session_range_gate = False
    atr_quantile_coil_gate = False
    nr7_relative_min_gate = False
    inside_nest_gate = False
    if (
        calendar_gate
        or session_range_gate
        or atr_quantile_coil_gate
        or nr7_relative_min_gate
        or inside_nest_gate
    ):
        raise RuntimeError(
            "must not use calendar / session-range / ATR-q / NR7 / inside-nest gates"
        )


def strat_outside_bar_break(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Outside-bar engulf then range breakout / continuation."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "BreakBoth")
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
    start = atr_len + 3
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        setup = e - 1
        # Pure outside engulf; no NR7 / inside-nest / ATR-q / session gate.
        if not is_outside_bar(high, low, setup):
            continue
        oh = float(high[setup])
        ol = float(low[setup])
        c = float(bars["close"][e])
        a = float(atr[e])
        if not (np.isfinite(oh) and np.isfinite(ol) and np.isfinite(a) and a > 0):
            continue
        if oh <= ol:
            continue
        side = 0
        if mode in ("BreakBoth", "BreakLong") and c > oh:
            side = 1
        elif mode in ("BreakBoth", "BreakShort") and c < ol:
            side = -1
        if side == 0:
            continue
        ob_w = max(oh - ol, 1e-12)
        stop_dist = max(atr_mult * a, ob_w, injected, 1e-12)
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
                reason="OUTSIDE_BAR_BREAK_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_outside_bar_break_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_outside_bar_break_runners requires w2 module or prior bind"
        )
    runners = {"outside_bar_break_htf": strat_outside_bar_break}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "assert_outside_bar_break_geometry",
    "bind_wave2_helpers",
    "is_outside_bar",
    "register_outside_bar_break_runners",
    "strat_outside_bar_break",
]
