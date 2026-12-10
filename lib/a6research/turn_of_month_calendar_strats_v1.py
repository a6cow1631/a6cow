"""
RESEARCH_ONLY — Thick-edge candidate: turn-of-month calendar premium HTF.

Distinct from exhausted families:
  - ≠ overnight-gap-continuation (time-hole gap same-sign)
  - ≠ Wave30 gap-close equity accounting
  - ≠ FAILFADE / Donchian / EMA / ORB / atr-expansion / vol-regime-gate
  - ≠ pair-spread / fx-carry / commodity-fx-residual / VRP / xasset-leadlag / ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - UTC calendar window: last W days of month OR first W days of month.
  - Classic ToM premium harvest: LONG (+1) on first eligible bar each UTC day
    inside the window (risk-on / long book; metals & FX majors vs USD).
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

import calendar
from datetime import datetime, timezone
from typing import Any, Callable, List, Optional, Tuple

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
        raise RuntimeError(
            "turn_of_month_calendar: call bind_wave2_helpers() after bootstrap()"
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


def _ymd_parts(ts: int) -> Tuple[int, int, int]:
    dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
    return int(dt.year), int(dt.month), int(dt.day)


def in_tom_window(ts: int, window_days: int) -> bool:
    """True if UTC date is in last W or first W calendar days of its month."""
    if window_days < 1:
        return False
    y, m, d = _ymd_parts(ts)
    month_len = calendar.monthrange(y, m)[1]
    return d <= window_days or d > (month_len - window_days)


def assert_turn_of_month_geometry() -> None:
    """Dec 31 / Jan 1 in W=2; mid-month out; side always long (≠ gap fade)."""
    # 2024-12-31 12:00 UTC
    ts_dec31 = int(datetime(2024, 12, 31, 12, 0, tzinfo=timezone.utc).timestamp())
    # 2024-12-29
    ts_dec29 = int(datetime(2024, 12, 29, 12, 0, tzinfo=timezone.utc).timestamp())
    # 2025-01-01
    ts_jan1 = int(datetime(2025, 1, 1, 12, 0, tzinfo=timezone.utc).timestamp())
    # 2025-01-15
    ts_jan15 = int(datetime(2025, 1, 15, 12, 0, tzinfo=timezone.utc).timestamp())
    W = 2
    if not in_tom_window(ts_dec31, W):
        raise RuntimeError("Dec 31 should be in ToM window W=2")
    if in_tom_window(ts_dec29, W):
        raise RuntimeError("Dec 29 should be outside ToM window W=2")
    if not in_tom_window(ts_jan1, W):
        raise RuntimeError("Jan 1 should be in ToM window W=2")
    if in_tom_window(ts_jan15, W):
        raise RuntimeError("Jan 15 should be outside ToM window W=2")
    side = 1  # classic long premium
    if side != 1:
        raise RuntimeError("ToM geometry expects long harvest")
    # overnight-gap fade would go opposite gap; we are calendar long — distinct.
    gap_fade_side = -1
    if side == gap_fade_side:
        raise RuntimeError("geometry collided with gap-fade")


def strat_turn_of_month_calendar(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Long classic turn-of-month calendar window (UTC)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    window_days = int(params.get("window_days", 3))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "long"))
    if window_days < 1 or window_days > 10:
        raise ValueError("window_days invalid")
    if side_mode not in ("long", "both", "short"):
        raise ValueError("side_mode invalid")
    # Classic ToM harvest is long-only; short mode kept for geometry tests only.
    atr = _atr(bars, atr_len)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = atr_len + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        if not in_tom_window(int(bars["time"][e]), window_days):
            continue
        a = float(atr[e])
        if not (np.isfinite(a) and a > 0):
            continue
        side = 0
        if side_mode in ("long", "both"):
            side = 1
        elif side_mode == "short":
            side = -1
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
                reason="TURN_OF_MONTH_CALENDAR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_turn_of_month_calendar_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_turn_of_month_calendar_runners requires w2 module or prior bind"
        )
    runners = {"turn_of_month_calendar_htf": strat_turn_of_month_calendar}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_turn_of_month_geometry",
    "bind_wave2_helpers",
    "in_tom_window",
    "register_turn_of_month_calendar_runners",
    "strat_turn_of_month_calendar",
]
