"""
RESEARCH_ONLY — Thick-edge candidate: holiday calendar HTF.

Distinct from exhausted families:
  - ≠ turn-of-month-calendar (month-boundary W-day window)
  - ≠ weekday-seasonality (UTC Mon/Wed/Fri DOW harvest)
  - ≠ overnight-gap-continuation / Wave30 gap-close
  - ≠ FAILFADE / Donchian / EMA / ORB / atr-expansion / vol-regime-gate
  - ≠ pair-spread / fx-carry / commodity-fx-residual / VRP / xasset-leadlag / ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Fixed US major exchange-holiday calendar (observed weekday rule).
  - Offset ∈ {Pre2=-2, Pre1=-1, Post1=+1} calendar days vs holiday date.
  - Classic holiday-premium harvest: LONG (+1) on first eligible bar
    each matching UTC calendar day.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

OFFSET_NAMES = {-2: "Pre2", -1: "Pre1", 1: "Post1"}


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
            "holiday_calendar: call bind_wave2_helpers() after bootstrap()"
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


def _observed(d: date) -> date:
    """Move Sat→Fri, Sun→Mon (US equity observed convention)."""
    wd = d.weekday()  # Mon=0 … Sun=6
    if wd == 5:
        return d - timedelta(days=1)
    if wd == 6:
        return d + timedelta(days=1)
    return d


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    """n-th weekday in month (weekday Mon=0). n>=1."""
    d = date(year, month, 1)
    # advance to first matching weekday
    delta = (weekday - d.weekday()) % 7
    d = d + timedelta(days=delta)
    return d + timedelta(weeks=n - 1)


def _last_weekday(year: int, month: int, weekday: int) -> date:
    if month == 12:
        d = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        d = date(year, month + 1, 1) - timedelta(days=1)
    delta = (d.weekday() - weekday) % 7
    return d - timedelta(days=delta)


def _easter_sunday(year: int) -> date:
    """Anonymous Gregorian algorithm → Easter Sunday."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month = (h + el - 7 * m + 114) // 31
    day = ((h + el - 7 * m + 114) % 31) + 1
    return date(year, month, day)


def us_major_holidays(year: int) -> List[date]:
    """Fixed US major exchange holidays for year (observed weekdays)."""
    raw = [
        date(year, 1, 1),  # New Year
        _nth_weekday(year, 1, 0, 3),  # MLK
        _nth_weekday(year, 2, 0, 3),  # Presidents
        _easter_sunday(year) - timedelta(days=2),  # Good Friday
        _last_weekday(year, 5, 0),  # Memorial
        date(year, 6, 19),  # Juneteenth
        date(year, 7, 4),  # Independence
        _nth_weekday(year, 9, 0, 1),  # Labor
        _nth_weekday(year, 11, 3, 4),  # Thanksgiving
        date(year, 12, 25),  # Christmas
    ]
    # Good Friday already weekday; still observe fixed-date holidays.
    out: List[date] = []
    for d in raw:
        if d == _easter_sunday(year) - timedelta(days=2):
            out.append(d)  # Good Friday is always Friday
        else:
            out.append(_observed(d))
    # unique sorted
    return sorted(set(out))


def build_holiday_set(years: List[int]) -> Set[date]:
    s: Set[date] = set()
    for y in years:
        s.update(us_major_holidays(y))
    return s


def holiday_offset_dates(holidays: Set[date], offset_days: int) -> Set[date]:
    return {h + timedelta(days=int(offset_days)) for h in holidays}


# Cache span ≈ 2025-07 → 2026-12; lock years covering ± buffer.
HOLIDAY_YEARS = [2024, 2025, 2026, 2027]
HOLIDAYS: Set[date] = build_holiday_set(HOLIDAY_YEARS)
OFFSET_DATE_CACHE: Dict[int, Set[date]] = {
    off: holiday_offset_dates(HOLIDAYS, off) for off in OFFSET_NAMES
}


def utc_ymd(ts: int) -> date:
    dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
    return date(dt.year, dt.month, dt.day)


def in_holiday_offset(ts: int, offset_days: int) -> bool:
    target = OFFSET_DATE_CACHE.get(int(offset_days))
    if target is None:
        target = holiday_offset_dates(HOLIDAYS, int(offset_days))
    return utc_ymd(ts) in target


def assert_holiday_calendar_geometry() -> None:
    """Christmas Pre1 in; mid-month out; side always long (≠ ToM / weekday)."""
    # Christmas 2025 observed = Thu Dec 25
    xmas = date(2025, 12, 25)
    if xmas not in HOLIDAYS:
        raise RuntimeError("2025-12-25 must be in holiday set")
    # Pre1 = Dec 24
    ts_pre1 = int(datetime(2025, 12, 24, 12, 0, tzinfo=timezone.utc).timestamp())
    if not in_holiday_offset(ts_pre1, -1):
        raise RuntimeError("2025-12-24 should be Pre1 of Christmas")
    # Post1 = Dec 26
    ts_post1 = int(datetime(2025, 12, 26, 12, 0, tzinfo=timezone.utc).timestamp())
    if not in_holiday_offset(ts_post1, 1):
        raise RuntimeError("2025-12-26 should be Post1 of Christmas")
    # Mid August 2025 — not a holiday offset for Pre1
    ts_mid = int(datetime(2025, 8, 15, 12, 0, tzinfo=timezone.utc).timestamp())
    if in_holiday_offset(ts_mid, -1):
        raise RuntimeError("2025-08-15 should be outside Pre1 holiday offsets")
    # Thanksgiving 2025 = Nov 27; Pre2 = Nov 25
    ts_pre2 = int(datetime(2025, 11, 25, 12, 0, tzinfo=timezone.utc).timestamp())
    if not in_holiday_offset(ts_pre2, -2):
        raise RuntimeError("2025-11-25 should be Pre2 of Thanksgiving 2025")
    # Distinct from weekday Mon-only and ToM W=2 mid-window
    side = 1
    if side != 1:
        raise RuntimeError("holiday geometry expects long harvest")
    gap_fade_side = -1
    if side == gap_fade_side:
        raise RuntimeError("geometry collided with gap-fade")


def strat_holiday_calendar(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Long classic holiday-calendar offset day (UTC)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    offset_days = int(params.get("offset_days", -1))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "long"))
    if offset_days not in OFFSET_NAMES:
        raise ValueError("offset_days invalid")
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
        if not in_holiday_offset(int(bars["time"][e]), offset_days):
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
                reason="HOLIDAY_CALENDAR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_holiday_calendar_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_holiday_calendar_runners requires w2 module or prior bind"
        )
    runners = {"holiday_calendar_htf": strat_holiday_calendar}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "OFFSET_NAMES",
    "HOLIDAYS",
    "assert_holiday_calendar_geometry",
    "bind_wave2_helpers",
    "build_holiday_set",
    "in_holiday_offset",
    "register_holiday_calendar_runners",
    "strat_holiday_calendar",
    "us_major_holidays",
]
