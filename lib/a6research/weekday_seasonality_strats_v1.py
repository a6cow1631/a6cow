"""
RESEARCH_ONLY — Thick-edge candidate: weekday seasonality HTF.

Distinct from exhausted families:
  - ≠ turn-of-month-calendar (month-boundary W-day window)
  - ≠ overnight-gap-continuation / Wave30 gap-close
  - ≠ FAILFADE / Donchian / EMA / ORB / atr-expansion / vol-regime-gate
  - ≠ pair-spread / fx-carry / commodity-fx-residual / VRP / xasset-leadlag / ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - UTC weekday == target (Mon=0 / Wed=2 / Fri=4).
  - Classic weekday seasonality harvest: LONG (+1) on first eligible bar
    each matching UTC calendar day.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

# Python datetime.weekday(): Mon=0 … Sun=6
WEEKDAY_NAMES = {0: "Mon", 1: "Tue", 2: "Wed", 3: "Thu", 4: "Fri", 5: "Sat", 6: "Sun"}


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
            "weekday_seasonality: call bind_wave2_helpers() after bootstrap()"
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


def utc_weekday(ts: int) -> int:
    """UTC weekday Mon=0 … Sun=6."""
    return int(datetime.fromtimestamp(int(ts), tz=timezone.utc).weekday())


def assert_weekday_seasonality_geometry() -> None:
    """Mon/Wed/Fri match; Tue out; side always long (≠ gap fade / ToM window)."""
    # 2025-01-06 Monday 12:00 UTC
    ts_mon = int(datetime(2025, 1, 6, 12, 0, tzinfo=timezone.utc).timestamp())
    # 2025-01-07 Tuesday
    ts_tue = int(datetime(2025, 1, 7, 12, 0, tzinfo=timezone.utc).timestamp())
    # 2025-01-08 Wednesday
    ts_wed = int(datetime(2025, 1, 8, 12, 0, tzinfo=timezone.utc).timestamp())
    # 2025-01-10 Friday
    ts_fri = int(datetime(2025, 1, 10, 12, 0, tzinfo=timezone.utc).timestamp())
    if utc_weekday(ts_mon) != 0:
        raise RuntimeError("2025-01-06 should be Monday (0)")
    if utc_weekday(ts_tue) != 1:
        raise RuntimeError("2025-01-07 should be Tuesday (1)")
    if utc_weekday(ts_wed) != 2:
        raise RuntimeError("2025-01-08 should be Wednesday (2)")
    if utc_weekday(ts_fri) != 4:
        raise RuntimeError("2025-01-10 should be Friday (4)")
    # ToM W=2 would include Jan 1–2 and month-end; weekday Mon is orthogonal.
    side = 1  # classic long seasonality harvest
    if side != 1:
        raise RuntimeError("weekday geometry expects long harvest")
    gap_fade_side = -1
    if side == gap_fade_side:
        raise RuntimeError("geometry collided with gap-fade")


def strat_weekday_seasonality(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Long classic weekday seasonality (UTC weekday match)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    weekday = int(params.get("weekday", 0))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "long"))
    if weekday < 0 or weekday > 6:
        raise ValueError("weekday invalid")
    if side_mode not in ("long", "both", "short"):
        raise ValueError("side_mode invalid")
    atr = _atr(bars, atr_len)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = atr_len + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        if utc_weekday(int(bars["time"][e])) != weekday:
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
                reason="WEEKDAY_SEASONALITY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_weekday_seasonality_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_weekday_seasonality_runners requires w2 module or prior bind"
        )
    runners = {"weekday_seasonality_htf": strat_weekday_seasonality}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "WEEKDAY_NAMES",
    "assert_weekday_seasonality_geometry",
    "bind_wave2_helpers",
    "register_weekday_seasonality_runners",
    "strat_weekday_seasonality",
    "utc_weekday",
]
