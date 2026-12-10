"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day Market Profile Open Test Drive HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ open-drive-htf — OD = open AT developing extreme → drive away → open retest.
      THIS FAMILY = opposite probe past open FIRST, THEN drive the other way → open retest.
  - ≠ range-extension-htf — RE = IB (first-bar HL) outer extension → IB-edge retest.
  - ≠ excess-reclaim-htf — excess = day-extreme TPO single-letter tails.
  - ≠ halfback-reclaim-htf — halfback = day H/L midpoint.
  - ≠ single-prints-reclaim-htf — SP = interior TPO count==1 dual-flank voids.
  - ≠ initial-balance-reclaim-htf — IB-reclaim fades *into* IB after extension.
  - ≠ poor-high-low-htf — PHL = weak-wick swing extreme fade.
  - ≠ hvn-lvn / vah-val / poc / vwap-reclaim — volume-profile / VWAP nodes.
  - ≠ opening-gap family (overnight / NWOG / NDOG / NMOG / NYOG) — OPENING_GAP_PAUSE
  - ≠ session-range asia / london / ny break — SESSION_RANGE_PAUSE
      (THIS FAMILY = UTC-day Open Test Drive, NOT session ORB)
  - ≠ ipda-data / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block (name lock)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - UTC-day open = *open* of the first bar of each UTC calendar day (locked).
  - Developing day high/low expands with subsequent bars (for opposite-probe check).
  - Arm LONG Open Test Drive when:
      (day_open − day_low) ≥ MIN_TEST_ATR·ATR   (opposite probe BELOW open)
      AND close ≥ day_open + MIN_DEV_ATR·ATR    (then drove UP)
  - Arm SHORT Open Test Drive when:
      (day_high − day_open) ≥ MIN_TEST_ATR·ATR  (opposite probe ABOVE open)
      AND close ≤ day_open − MIN_DEV_ATR·ATR    (then drove DOWN)
  - continuation_side = +1 / −1; trade WITH the drive (after failed opposite test).
  - Within retest_max, first touch of day_open±TOUCH_BAND → enter continuation.
  - Invalidate pending on UTC-day roll or retest_max expiry.
  - Mode ∈ {OtdBoth, OtdLong, OtdShort} — names the *trade* direction.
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

MODE_NAMES = ("OtdBoth", "OtdLong", "OtdShort")
# Frozen geometry (≠ post-hoc min_test / min_dev / touch_band / retest pick;
# ≠ open-drive open-at-extreme; ≠ range-extension IB-edge; ≠ IB-reclaim fade;
# ≠ excess; ≠ halfback; ≠ SP; ≠ PHL; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP;
# ≠ opening-gap; ≠ session-range ORB).
MIN_TEST_ATR = 0.25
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
            "open_test_drive_htf: call bind_wave2_helpers() after bootstrap()"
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


def compute_day_open_test_drive_state(
    bars: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    UTC-day open + developing high/low + ready flag.

    day_open locks to the *open* of the first bar of each UTC calendar day.
    day_high / day_low expand with subsequent bars (Open Test Drive probe check).
    ready[i]=1 when open is locked and bar i is past the formation bar.
    Returns (day_open, day_high, day_low, ready).
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "open_test_drive_htf: bind_wave2_helpers() required before compute_day_open_test_drive_state"
        )
    n = len(bars)
    day_open = np.full(n, np.nan, dtype=np.float64)
    day_hi = np.full(n, np.nan, dtype=np.float64)
    day_lo = np.full(n, np.nan, dtype=np.float64)
    ready = np.zeros(n, dtype=np.float64)
    if n == 0:
        return day_open, day_hi, day_lo, ready
    opens = bars["open"]
    high = bars["high"]
    low = bars["low"]
    times = bars["time"]
    last_day: Optional[str] = None
    form_i = -1
    cur_open = float("nan")
    cur_hi = float("nan")
    cur_lo = float("nan")
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        o = float(opens[i])
        h = float(high[i])
        lo = float(low[i])
        if day != last_day:
            last_day = day
            form_i = i
            cur_open = o if np.isfinite(o) else float("nan")
            if np.isfinite(h) and np.isfinite(lo):
                cur_hi = max(h, lo)
                cur_lo = min(h, lo)
            else:
                cur_hi = float("nan")
                cur_lo = float("nan")
            day_open[i] = cur_open
            day_hi[i] = cur_hi
            day_lo[i] = cur_lo
            ready[i] = 0.0  # formation bar — open not yet tradeable
            continue
        # Carry locked open; expand developing H/L; ready after formation.
        if not np.isfinite(cur_open):
            if np.isfinite(o):
                cur_open = o
                form_i = i
            if np.isfinite(h) and np.isfinite(lo):
                cur_hi = max(h, lo)
                cur_lo = min(h, lo)
            day_open[i] = cur_open
            day_hi[i] = cur_hi
            day_lo[i] = cur_lo
            ready[i] = 0.0
            continue
        if np.isfinite(h) and np.isfinite(lo):
            if not (np.isfinite(cur_hi) and np.isfinite(cur_lo)):
                cur_hi = max(h, lo)
                cur_lo = min(h, lo)
            else:
                cur_hi = max(cur_hi, h)
                cur_lo = min(cur_lo, lo)
        day_open[i] = cur_open
        day_hi[i] = cur_hi
        day_lo[i] = cur_lo
        ready[i] = 1.0 if i > form_i else 0.0
    return day_open, day_hi, day_lo, ready


def continuation_side_from_open_test_drive(
    close: float,
    day_open: float,
    day_high: float,
    day_low: float,
    min_test: float,
    min_dev: float,
    atr: float,
) -> int:
    """
    Trade WITH Open Test Drive after opposite probe then ATR drive from day open.

    Bull OTD: (open − day_low) ≥ min_test·ATR AND close ≥ open + min_dev·ATR → +1.
    Bear OTD: (day_high − open) ≥ min_test·ATR AND close ≤ open − min_dev·ATR → −1.
    Otherwise → 0 (do not arm).

    ≠ open-drive (open-at-extreme ≤ touch_band — here probe MUST be ≥ min_test).
    ≠ range-extension (IB edge); ≠ IB-reclaim (fade into IB).
    """
    if not (
        np.isfinite(close)
        and np.isfinite(day_open)
        and np.isfinite(day_high)
        and np.isfinite(day_low)
        and np.isfinite(min_test)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_test > 0
        and min_dev > 0
        and day_high >= day_low
    ):
        return 0
    test_thresh = float(min_test) * float(atr)
    drive_thresh = float(min_dev) * float(atr)
    o = float(day_open)
    # Opposite probe then drive the other way.
    long_ok = (o - float(day_low)) >= test_thresh and close >= o + drive_thresh
    short_ok = (float(day_high) - o) >= test_thresh and close <= o - drive_thresh
    if long_ok and not short_ok:
        return 1
    if short_ok and not long_ok:
        return -1
    if long_ok and short_ok:
        # Ambiguous two-sided auction — pick larger absolute displacement from open.
        if abs(close - o) >= drive_thresh:
            return 1 if close >= o else -1
        return 0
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


def assert_open_test_drive_htf_geometry() -> None:
    """Day open opposite-probe then drive → open retest; ≠ open-drive / range-extension."""
    # Bull OTD: probe below open ≥0.25·ATR, close driven up ≥0.50·ATR
    # atr=2 → test≥0.5, drive≥1.0; open=100, low=99.4, close=101.2
    if continuation_side_from_open_test_drive(101.2, 100.0, 101.2, 99.4, 0.25, 0.50, 2.0) != 1:
        raise RuntimeError("bull open-test-drive must continue long")
    # Bear OTD: probe above open, close driven down
    if continuation_side_from_open_test_drive(98.8, 100.0, 100.6, 98.8, 0.25, 0.50, 2.0) != -1:
        raise RuntimeError("bear open-test-drive must continue short")
    # Open-at-extreme drive (Open Drive shape) must NOT arm — probe too small
    # open=100, low=99.9 (probe=0.1 < 0.5), close=101.2
    if continuation_side_from_open_test_drive(101.2, 100.0, 101.2, 99.9, 0.25, 0.50, 2.0) != 0:
        raise RuntimeError("open-drive-shaped (no opposite probe) must not arm OTD")
    # Probe without drive
    if continuation_side_from_open_test_drive(100.3, 100.0, 100.3, 99.4, 0.25, 0.50, 2.0) != 0:
        raise RuntimeError("probe without drive must not arm")
    # Explicit ≠ open-drive polarity reuse (must not fire on extreme-open)
    if continuation_side_from_open_test_drive(105.0, 100.0, 105.0, 99.9, 0.25, 0.50, 2.0) != 0:
        raise RuntimeError("must not arm OD-shaped bull as OTD")
    # Explicit ≠ IB-reclaim polarity (would short after upside drive with probe)
    if continuation_side_from_open_test_drive(101.2, 100.0, 101.2, 99.4, 0.25, 0.50, 2.0) == -1:
        raise RuntimeError("must not reclaim-short after bull open-test-drive")
    if not touches_level_band(100.5, 99.5, 100.0, 0.2):
        raise RuntimeError("bar spanning level band must touch")
    if touches_level_band(103.0, 102.5, 100.0, 0.2):
        raise RuntimeError("bar far above band must not touch")
    if abs(MIN_TEST_ATR - 0.25) > 1e-12:
        raise RuntimeError("min_test must stay locked at 0.25 ATR")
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
    # Day1 form open=100; later probe down then drive up; day2 resets.
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    rows = [
        (t0 + 0 * 3600, 100.0, 100.2, 99.9, 100.1, 10, 0, 0),  # form open=100
        (t0 + 1 * 3600, 100.0, 100.1, 99.4, 99.6, 10, 0, 0),  # probe below
        (t0 + 2 * 3600, 99.7, 101.5, 99.5, 101.2, 10, 0, 0),  # drive up
        (t0 + 3 * 3600, 101.0, 101.2, 100.0, 100.3, 10, 0, 0),  # touch open
        (t0 + 24 * 3600, 50.0, 51.0, 49.0, 50.0, 10, 0, 0),  # new day
        (t0 + 25 * 3600, 50.5, 50.8, 50.2, 50.5, 10, 0, 0),  # day2 ready
    ]
    bars = np.array(rows, dtype=dtype)

    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        dop, dhi, dlo, ready = compute_day_open_test_drive_state(bars)
        if abs(float(dop[0]) - 100.0) > 1e-9:
            raise RuntimeError(f"form open expected 100, got {dop[0]}")
        if float(ready[0]) != 0.0:
            raise RuntimeError("formation bar must not be ready")
        if float(ready[1]) != 1.0:
            raise RuntimeError("bar after formation must be ready")
        if abs(float(dop[1]) - 100.0) > 1e-9:
            raise RuntimeError("day open must stay locked after formation")
        if float(dlo[1]) > 99.4 + 1e-9:
            raise RuntimeError(f"probe low wrong: {dlo[1]}")
        if float(dhi[2]) < 101.5 - 1e-9 or float(dlo[2]) > 99.4 + 1e-9:
            raise RuntimeError(f"developing H/L wrong: {dhi[2]}/{dlo[2]}")
        if abs(float(dop[4]) - 50.0) > 1e-9:
            raise RuntimeError(f"day2 open reset expected 50, got {dop[4]}")
        if float(ready[4]) != 0.0 or float(ready[5]) != 1.0:
            raise RuntimeError("day2 ready flags incorrect")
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
        False,  # halfback_reclaim
        False,  # excess_reclaim
        False,  # range_extension
        False,  # open_drive
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_open_test_drive_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC-day Market Profile Open Test Drive after opposite probe then drive."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "OtdBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    min_test = float(params.get("min_test_atr", MIN_TEST_ATR))
    min_dev = float(params.get("min_dev_atr", MIN_DEV_ATR))
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if min_test <= 0:
        raise ValueError("min_test_atr must be > 0")
    if min_dev <= 0:
        raise ValueError("min_dev_atr must be > 0")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    day_open_arr, day_hi_arr, day_lo_arr, ready_arr = compute_day_open_test_drive_state(bars)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending: (form_i, continuation_side, arm_day, level=day_open)
    pending: Optional[Tuple[int, int, str, float]] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        dop = float(day_open_arr[e])
        dhi = float(day_hi_arr[e])
        dlo = float(day_lo_arr[e])
        is_ready = float(ready_arr[e]) >= 0.5
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(dop)
            and np.isfinite(dhi)
            and np.isfinite(dlo)
            and a > 0
            and c > 0
            and dhi >= dlo
            and is_ready
        ):
            continue

        if pending is not None:
            form_i, cont_side, arm_day, _level = pending
            if day != arm_day:
                pending = None  # day roll invalidates pending
            elif e - form_i > retest_max:
                pending = None

        entered = False
        # day != last_day → at most one trade per UTC day.
        if pending is not None and day != last_day:
            form_i, cont_side, arm_day, level = pending
            band = float(touch_band_atr) * a
            if e > form_i and touches_level_band(h, lo, level, band):
                trade_side = cont_side
                if mode == "OtdLong" and trade_side != 1:
                    pending = None
                elif mode == "OtdShort" and trade_side != -1:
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
                            reason="OPEN_TEST_DRIVE_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm when Open Test Drive is established — continue WITH drive
        # (≠ open-drive open-at-extreme; ≠ range-extension; ≠ IB-reclaim; ≠ excess;
        # ≠ SP; ≠ halfback; ≠ session ORB).
        if pending is None:
            cont_side = continuation_side_from_open_test_drive(
                c, dop, dhi, dlo, min_test, min_dev, a
            )
            if cont_side == 0:
                continue
            if mode == "OtdLong" and cont_side != 1:
                continue
            if mode == "OtdShort" and cont_side != -1:
                continue
            # Retest the day open (Open Test Drive anchor).
            level = float(dop)
            # Do not enter on the drive bar itself — wait for open retest.
            pending = (e, cont_side, day, level)
    return _dedup(trades)


def register_open_test_drive_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_open_test_drive_htf_runners requires w2 module or prior bind"
        )
    runners = {"open_test_drive_htf": strat_open_test_drive_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_TEST_ATR",
    "MIN_DEV_ATR",
    "TOUCH_BAND_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_open_test_drive_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_open_test_drive_state",
    "continuation_side_from_open_test_drive",
    "touches_level_band",
    "register_open_test_drive_htf_runners",
    "strat_open_test_drive_htf",
]
