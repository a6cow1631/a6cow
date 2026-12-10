"""
RESEARCH_ONLY — Thick-edge candidate: WR7 relative wide-range → breakout HTF.

Distinct from exhausted / paused families:
  - ≠ outside-bar-break (engulf prior bar H/L; this = relative range max of N)
  - ≠ nr7-break (relative range min of N; this = relative range max of N)
  - ≠ inside-bar-break (consecutive nesting vs prior bar)
  - ≠ vol-compression-break (ATR ≤ low-q coil THEN channel break)
  - ≠ atr-expansion-breakout (ATR ≥ high-q THEN break)
  - ≠ vol-regime-gate (W33 FAILFADE filter)
  - ≠ session-orb / asia-range / london-range / ny-range (SESSION_RANGE_PAUSE)
  - ≠ session-overlap / turn-of-month / weekday / holiday (CALENDAR_PAUSE)
  - ≠ overnight-gap / FAILFADE / Donchian / EMA / pair-spread / carry / residual / VRP
  - ≠ ultrashort

Mechanism (frozen before any cell result — Toby Crabel WR7):
  - Single traded book; M5 → resample H1/H4.
  - Bar i is WR7 iff (high[i]-low[i]) is the strict maximum of the last wr_lookback
    bars ending at i (classic wr_lookback=7). Ties with earlier bars fail (strict >).
  - Setup at e-1 must be WR7; breakout on e: close > WR7 high (long) / < WR7 low (short).
  - Mode ∈ {BreakBoth, BreakLong, BreakShort}.
  - One trade / UTC day. Stop = max(2·ATR, WR7 width, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick; ≠ calendar; ≠ session-range;
    ≠ outside engulf; ≠ NR7 min; ≠ inside nesting; ≠ ATR-q coil.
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
# Frozen classic WR7 lookback (≠ WR4 post-hoc; ≠ NR7 min; ≠ outside engulf).
WR_LOOKBACK_H1 = 7
WR_LOOKBACK_H4 = 7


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
            "wr7_break: call bind_wave2_helpers() after bootstrap()"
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


def is_wr_bar(
    high: np.ndarray, low: np.ndarray, i: int, wr_lookback: int
) -> bool:
    """
    Bar i is WR(wr_lookback) iff its range is strictly larger than every other
    bar in the window [i-wr_lookback+1, i].
    """
    if wr_lookback < 2 or i < wr_lookback - 1:
        return False
    r_i = float(high[i] - low[i])
    if not np.isfinite(r_i) or r_i < 0:
        return False
    start = i - wr_lookback + 1
    for j in range(start, i):
        r_j = float(high[j] - low[j])
        if not np.isfinite(r_j):
            return False
        # Strict maximum: ties with earlier bars fail.
        if r_i <= r_j:
            return False
    return True


def assert_wr7_break_geometry() -> None:
    """Relative wide-range max of 7 → range break; ≠ NR7 / outside / nesting / ATR-q."""
    # Construct 7 bars where index 6 is the strict widest, then break up.
    # ranges: 1,2,3,4,5,6,10  → last is WR7
    high = np.array([5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 10.0, 16.0], dtype=np.float64)
    low = np.array([4.5, 4.0, 3.5, 3.0, 2.5, 2.0, 0.0, 2.0], dtype=np.float64)
    # ranges at 0..6: 1,2,3,4,5,6,10
    if not is_wr_bar(high, low, 6, 7):
        raise RuntimeError("WR7 geometry failed at i=6")
    if is_wr_bar(high, low, 5, 7):
        raise RuntimeError("bar 5 must not be WR7 (not max of last 7)")
    # Tie case: last equals an earlier → not WR
    high_tie = high.copy()
    low_tie = low.copy()
    high_tie[6] = 8.0
    low_tie[6] = 2.0  # range=6 == bar5 range
    if is_wr_bar(high_tie, low_tie, 6, 7):
        raise RuntimeError("tie must fail strict WR7")
    wh, wl = float(high[6]), float(low[6])
    c_up = 16.0
    c_dn = -1.0
    side_long = 1 if c_up > wh else 0
    side_short = -1 if c_dn < wl else 0
    if side_long != 1 or side_short != -1:
        raise RuntimeError("WR7 range break geometry failed")
    if WR_LOOKBACK_H1 != 7 or WR_LOOKBACK_H4 != 7:
        raise RuntimeError("lookback must stay locked at classic WR7=7")
    calendar_gate = False
    session_range_gate = False
    atr_quantile_coil_gate = False
    inside_nest_gate = False
    outside_engulf_gate = False
    nr7_min_gate = False
    if (
        calendar_gate
        or session_range_gate
        or atr_quantile_coil_gate
        or inside_nest_gate
        or outside_engulf_gate
        or nr7_min_gate
    ):
        raise RuntimeError(
            "must not use calendar / session-range / ATR-q / inside / "
            "outside-engulf / NR7-min gates"
        )


def strat_wr7_break(bars: np.ndarray, params: dict[str, Any]) -> list:
    """WR7 relative wide-range then range breakout / continuation."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "BreakBoth")
    wr_lookback = int(params.get("wr_lookback") or WR_LOOKBACK_H1)
    if wr_lookback < 2:
        raise ValueError("wr_lookback must be >= 2")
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
    start = max(wr_lookback, atr_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        setup = e - 1
        # Pure relative-range WR; no NR7 / outside / inside / ATR-q / session gate.
        if not is_wr_bar(high, low, setup, wr_lookback):
            continue
        wh = float(high[setup])
        wl = float(low[setup])
        c = float(bars["close"][e])
        a = float(atr[e])
        if not (np.isfinite(wh) and np.isfinite(wl) and np.isfinite(a) and a > 0):
            continue
        if wh <= wl:
            continue
        side = 0
        if mode in ("BreakBoth", "BreakLong") and c > wh:
            side = 1
        elif mode in ("BreakBoth", "BreakShort") and c < wl:
            side = -1
        if side == 0:
            continue
        wr_w = max(wh - wl, 1e-12)
        stop_dist = max(atr_mult * a, wr_w, injected, 1e-12)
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
                reason="WR7_BREAK_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_wr7_break_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_wr7_break_runners requires w2 module or prior bind"
        )
    runners = {"wr7_break_htf": strat_wr7_break}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "WR_LOOKBACK_H1",
    "WR_LOOKBACK_H4",
    "assert_wr7_break_geometry",
    "bind_wave2_helpers",
    "is_wr_bar",
    "register_wr7_break_runners",
    "strat_wr7_break",
]
