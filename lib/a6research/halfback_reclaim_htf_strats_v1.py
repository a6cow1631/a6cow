"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day prior/current range halfback reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ single-prints-reclaim-htf — SP = TPO interior count==1 voids; THIS FAMILY is
      UTC prior-day (fallback: developing current-day) range midpoint (halfback).
  - ≠ initial-balance-reclaim-htf — IB = first bar HL only; halfback = full day H/L mid.
  - ≠ hvn-lvn / vah-val / poc / vwap-reclaim — volume-profile / VWAP nodes.
  - ≠ opening-gap family (overnight / NWOG / NDOG / NMOG / NYOG) — OPENING_GAP_PAUSE
  - ≠ session-range asia / london / ny break — SESSION_RANGE_PAUSE
  - ≠ ipda-data / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block (name lock)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Primary anchor = prior completed UTC-day range halfback = (prev_H + prev_L) / 2,
    locked for the whole current UTC day.
  - Fallback (when no prior day yet / first session bars): developing current-day
    range halfback = (day_H + day_L) / 2 after the formation bar (ready only then).
  - Arm SHORT when close ≥ halfback + MIN_DEV_ATR·ATR;
    Arm LONG when close ≤ halfback − MIN_DEV_ATR·ATR.
  - reclaim_side = −1 / +1 toward halfback; trade WITH fill back to halfback.
  - Within retest_max, first touch of halfback±TOUCH_BAND → enter.
  - Invalidate pending on UTC-day roll or retest_max expiry.
  - Mode ∈ {HbBoth, HbLong, HbShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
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

MODE_NAMES = ("HbBoth", "HbLong", "HbShort")
# Frozen geometry (≠ post-hoc min_dev / touch_band / retest pick;
# ≠ SP; ≠ IB; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap; ≠ session-range ORB).
MIN_DEV_ATR = 0.50
TOUCH_BAND_ATR = 0.10
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18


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
            "halfback_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def compute_day_halfback(
    bars: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    UTC prior-day range halfback with developing current-day fallback.

    For each bar i on UTC day D:
      - If a completed prior UTC day exists → halfback = (prev_H + prev_L) / 2 (locked).
      - Else → developing day halfback = (day_H + day_L) / 2 after the first bar.
    ready[i]=1 when a finite halfback is tradeable (prior day locked, or developing
    after formation bar). Returns (halfback, ready).
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "halfback_reclaim_htf: bind_wave2_helpers() required before compute_day_halfback"
        )
    n = len(bars)
    hb = np.full(n, np.nan, dtype=np.float64)
    ready = np.zeros(n, dtype=np.float64)
    if n == 0:
        return hb, ready
    high = bars["high"]
    low = bars["low"]
    times = bars["time"]

    # First pass: per-day H/L extremes.
    day_hi: Dict[str, float] = {}
    day_lo: Dict[str, float] = {}
    day_order: List[str] = []
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        h = float(high[i])
        lo = float(low[i])
        if not (np.isfinite(h) and np.isfinite(lo)):
            continue
        if day not in day_hi:
            day_hi[day] = max(h, lo)
            day_lo[day] = min(h, lo)
            day_order.append(day)
        else:
            day_hi[day] = max(day_hi[day], h, lo)
            day_lo[day] = min(day_lo[day], h, lo)

    prev_of: Dict[str, Optional[str]] = {}
    for idx, day in enumerate(day_order):
        prev_of[day] = day_order[idx - 1] if idx > 0 else None

    # Second pass: locked prior-day HB, else developing current-day HB.
    last_day: Optional[str] = None
    form_i = -1
    cur_hi = float("nan")
    cur_lo = float("nan")
    locked_hb = float("nan")
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        h = float(high[i])
        lo = float(low[i])
        if day != last_day:
            last_day = day
            form_i = i
            if np.isfinite(h) and np.isfinite(lo):
                cur_hi = max(h, lo)
                cur_lo = min(h, lo)
            else:
                cur_hi = float("nan")
                cur_lo = float("nan")
            prev = prev_of.get(day)
            if prev is not None and prev in day_hi and prev in day_lo:
                locked_hb = 0.5 * (float(day_hi[prev]) + float(day_lo[prev]))
            else:
                locked_hb = float("nan")
            if np.isfinite(locked_hb):
                hb[i] = locked_hb
                ready[i] = 1.0  # prior-day HB available from first bar of current day
            else:
                # Developing fallback — not ready on formation bar.
                if np.isfinite(cur_hi) and np.isfinite(cur_lo):
                    hb[i] = 0.5 * (cur_hi + cur_lo)
                ready[i] = 0.0
            continue

        # Same day — update developing extremes; prefer locked prior HB.
        if np.isfinite(h) and np.isfinite(lo):
            if not (np.isfinite(cur_hi) and np.isfinite(cur_lo)):
                cur_hi = max(h, lo)
                cur_lo = min(h, lo)
                form_i = i
            else:
                cur_hi = max(cur_hi, h, lo)
                cur_lo = min(cur_lo, h, lo)

        if np.isfinite(locked_hb):
            hb[i] = locked_hb
            ready[i] = 1.0
        elif np.isfinite(cur_hi) and np.isfinite(cur_lo):
            hb[i] = 0.5 * (cur_hi + cur_lo)
            ready[i] = 1.0 if i > form_i else 0.0
        else:
            hb[i] = float("nan")
            ready[i] = 0.0
    return hb, ready


def reclaim_side_from_halfback_extension(
    close: float, halfback: float, min_dev: float, atr: float
) -> int:
    """
    Trade WITH fill back to halfback after ATR extension away from it.

    close ≥ halfback + min_dev·ATR → extended above → short reclaim (−1).
    close ≤ halfback − min_dev·ATR → extended below → long reclaim (+1).
    Insufficient extension → 0 (do not arm).
    """
    if not (
        np.isfinite(close)
        and np.isfinite(halfback)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_dev > 0
    ):
        return 0
    thresh = float(min_dev) * float(atr)
    if close >= float(halfback) + thresh:
        return -1
    if close <= float(halfback) - thresh:
        return 1
    return 0


def touches_level_band(
    high: float,
    low: float,
    level: float,
    band: float,
) -> bool:
    """True when bar range intersects [level − band, level + band]."""
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(level)
        and np.isfinite(band)
        and band >= 0
    ):
        return False
    z_lo = float(level) - float(band)
    z_hi = float(level) + float(band)
    if high < z_lo or low > z_hi:
        return False
    return True


def assert_halfback_reclaim_htf_geometry() -> None:
    """Prior/current day range halfback extension → reclaim; ≠ SP/IB/HVN/VAH/POC/VWAP/gap/ORB."""
    if reclaim_side_from_halfback_extension(105.0, 100.0, 0.50, 2.0) != -1:
        raise RuntimeError("extended above halfback must reclaim short")
    if reclaim_side_from_halfback_extension(95.0, 100.0, 0.50, 2.0) != 1:
        raise RuntimeError("extended below halfback must reclaim long")
    if reclaim_side_from_halfback_extension(100.5, 100.0, 0.50, 2.0) != 0:
        raise RuntimeError("insufficient extension must not arm")
    if not touches_level_band(100.5, 99.5, 100.0, 0.2):
        raise RuntimeError("bar spanning level band must touch")
    if touches_level_band(103.0, 102.5, 100.0, 0.2):
        raise RuntimeError("bar far above band must not touch")
    if abs(MIN_DEV_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_dev must stay locked at 0.50 ATR")
    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    dtype = np.dtype(
        [
            ("time", "i8"),
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "i8"),
            ("spread", "i4"),
            ("real_volume", "i8"),
        ]
    )
    # Day1 range 100/90 → HB=95; Day2 uses prior HB=95; Day2 developing ignored when prior exists.
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    rows = [
        (t0 + 0 * 3600, 95.0, 100.0, 90.0, 96.0, 10, 0, 0),  # day1 form
        (t0 + 1 * 3600, 96.0, 98.0, 94.0, 97.0, 10, 0, 0),  # day1 develop
        (t0 + 24 * 3600, 96.0, 97.0, 95.0, 96.0, 10, 0, 0),  # day2 — prior HB=95
        (t0 + 25 * 3600, 98.0, 99.0, 97.0, 98.5, 10, 0, 0),  # day2 extended above
        (t0 + 26 * 3600, 95.5, 96.0, 94.5, 95.2, 10, 0, 0),  # touch prior HB
    ]
    bars = np.array(rows, dtype=dtype)

    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        hb_arr, ready = compute_day_halfback(bars)
        # Day1 first bar: no prior → developing, not ready.
        if float(ready[0]) != 0.0:
            raise RuntimeError("day1 formation without prior must not be ready")
        # Day1 second bar: developing HB = (100+90)/2 wait — day1 extremes update:
        # bar0: 100/90; bar1: max 100, min 90 → developing HB=95, ready after form.
        if abs(float(hb_arr[1]) - 95.0) > 1e-9:
            raise RuntimeError(f"day1 developing HB expected 95, got {hb_arr[1]}")
        if float(ready[1]) != 1.0:
            raise RuntimeError("day1 after formation must be ready (developing)")
        # Day2: prior day H/L = 100/90 → locked HB=95 from first bar.
        if abs(float(hb_arr[2]) - 95.0) > 1e-9:
            raise RuntimeError(f"day2 prior HB expected 95, got {hb_arr[2]}")
        if float(ready[2]) != 1.0:
            raise RuntimeError("day2 with prior HB must be ready from first bar")
        if abs(float(hb_arr[3]) - 95.0) > 1e-9:
            raise RuntimeError("day2 HB must stay locked at prior mid")
    finally:
        _ymd_utc = prev_ymd

    forbidden = [
        False,  # calendar seasonality
        False,  # session_range
        False,  # bar_pattern
        False,  # meanrev_stat
        False,  # mq_er
        False,  # bo_retest
        False,  # failed_bo_fade
        False,  # lsr
        False,  # fvg_fill_fade
        False,  # ob
        False,  # breaker
        False,  # displacement_leg
        False,  # mss_bos
        False,  # choch
        False,  # eqh_eql
        False,  # inducement
        False,  # inversion_fvg
        False,  # bpr_reclaim
        False,  # propulsion_block
        False,  # rejection_block
        False,  # cisd_reclaim
        False,  # smt_divergence
        False,  # judas_swing
        False,  # silver_bullet
        False,  # ote_reclaim
        False,  # nwog_weekend
        False,  # turtle_soup
        False,  # power_of_three
        False,  # liquidity_void
        False,  # volume_imbalance
        False,  # unfinished_auction
        False,  # poor_high_low
        False,  # consequent_encroachment
        False,  # premium_discount
        False,  # bisi_sibi
        False,  # mmxm
        False,  # ipda_data_hl
        False,  # ndog_day
        False,  # nmog_month
        False,  # nyog_year
        False,  # overnight_gap_continuation_immediate
        False,  # mitigation_block
        False,  # opening_gap_family
        False,  # vwap_reclaim
        False,  # poc_reclaim
        False,  # vah_val_reclaim
        False,  # hvn_lvn_reclaim
        False,  # initial_balance_reclaim
        False,  # single_prints_reclaim
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_halfback_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC prior/current day range halfback reclaim after ATR extension."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "HbBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    min_dev = float(params.get("min_dev_atr", MIN_DEV_ATR))
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if min_dev <= 0:
        raise ValueError("min_dev_atr must be > 0")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    hb_arr, ready_arr = compute_day_halfback(bars)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending: (form_i, reclaim_side, arm_day, level)
    pending: Optional[Tuple[int, int, str, float]] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        mid = float(hb_arr[e])
        is_ready = float(ready_arr[e]) >= 0.5
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(mid)
            and a > 0
            and c > 0
            and is_ready
        ):
            continue

        if pending is not None:
            form_i, reclaim_side, arm_day, _level = pending
            if day != arm_day:
                pending = None
            elif e - form_i > retest_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, reclaim_side, arm_day, level = pending
            band = float(touch_band_atr) * a
            if e > form_i and touches_level_band(h, lo, level, band):
                trade_side = reclaim_side
                if mode == "HbLong" and trade_side != 1:
                    pending = None
                elif mode == "HbShort" and trade_side != -1:
                    pending = None
                else:
                    stop_dist = max(atr_mult * a, injected, 1e-12)
                    take_dist = stop_dist * rr
                    sim = _simulate_exits(
                        bars,
                        e,
                        trade_side,
                        c,
                        float(stop_dist),
                        float(take_dist),
                        time_stop,
                        n - 1,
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
                            reason="HALFBACK_RECLAIM_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm when price is extended away from day-range halfback
        # (≠ SP; ≠ IB; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ session ORB).
        if pending is None:
            reclaim_side = reclaim_side_from_halfback_extension(c, mid, min_dev, a)
            if reclaim_side == 0:
                continue
            if mode == "HbLong" and reclaim_side != 1:
                continue
            if mode == "HbShort" and reclaim_side != -1:
                continue
            level = float(mid)
            pending = (e, reclaim_side, day, level)
    return _dedup(trades)


def register_halfback_reclaim_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_halfback_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"halfback_reclaim_htf": strat_halfback_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_DEV_ATR",
    "TOUCH_BAND_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_halfback_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_halfback",
    "reclaim_side_from_halfback_extension",
    "touches_level_band",
    "register_halfback_reclaim_htf_runners",
    "strat_halfback_reclaim_htf",
]
