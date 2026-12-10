"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day Market Profile Neutral Day HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ open-auction-htf — OA = both sides ≥MIN anytime → lock balance → fade TOWARD
      *open*. THIS FAMILY = both extremes made EARLY (≤LOCK_MAX bars from form)
      AND open near range mid (CENTER_FRAC) → fade locked extreme TOWARD *mid*
      (Neutral Day rotation; Dalton early-extremes + mid close character).
  - ≠ open-rejection-reverse-htf — ORR = one-sided AWAY then reject-through.
  - ≠ open-test-drive-htf — OTD = small opposite probe THEN drive WITH drive.
  - ≠ open-drive-htf — OD = open AT developing extreme → drive away.
  - ≠ range-extension-htf — RE = IB (first-bar HL) outer extension.
  - ≠ excess-reclaim-htf — excess = day-extreme TPO single-letter tails.
  - ≠ halfback-reclaim-htf — halfback = *developing* day H/L midpoint reclaim
      (THIS FAMILY freezes early extremes then fades TOWARD that mid; ≠ reclaim
      of a live halfback level as the sole trigger).
  - ≠ single-prints-reclaim-htf — SP = interior TPO count==1 dual-flank voids.
  - ≠ initial-balance-reclaim-htf — IB-reclaim fades *into* IB after extension.
  - ≠ poor-high-low-htf — PHL = weak-wick swing extreme fade.
  - ≠ hvn-lvn / vah-val / poc / vwap-reclaim — volume-profile / VWAP nodes.
  - ≠ opening-gap family (overnight / NWOG / NDOG / NMOG / NYOG) — OPENING_GAP_PAUSE
  - ≠ session-range asia / london / ny break — SESSION_RANGE_PAUSE
      (THIS FAMILY = UTC-day Neutral Day early-extremes fade, NOT session ORB)
  - ≠ ipda-data / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block (name lock)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - UTC-day open = *open* of the first bar of each UTC calendar day (locked).
  - Developing day high/low expands with subsequent bars.
  - Early Neutral lock when ALL of:
      (1) BOTH (day_high−open)≥MIN_SIDE·ATR AND (open−day_low)≥MIN_SIDE·ATR;
      (2) bars_from_form ≤ LOCK_MAX (extremes made early);
      (3) open lies within middle (1−2·CENTER_FRAC) of locked range
          (Neutral open-near-center; ≠ OD open-at-extreme).
    Freeze rng_hi / rng_lo / mid at that bar.
  - Within retest_max after lock (later bars only): first touch of rng_hi±band → SHORT
    fade toward mid; first touch of rng_lo±band → LONG fade toward mid.
  - Invalidate pending / lock on UTC-day roll or retest_max expiry.
  - Mode ∈ {NdBoth, NdLong, NdShort} — names the *trade* direction.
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

MODE_NAMES = ("NdBoth", "NdLong", "NdShort")
# Frozen geometry (≠ post-hoc min_side / touch_band / lock_max / center pick;
# ≠ OA anytime-lock fade-to-open; ≠ ORR; ≠ OTD; ≠ OD; ≠ RE; ≠ IB-reclaim;
# ≠ excess; ≠ halfback live-mid reclaim; ≠ SP; ≠ PHL; ≠ HVN/LVN; ≠ VAH/VAL;
# ≠ POC; ≠ VWAP; ≠ opening-gap; ≠ session-range ORB).
MIN_SIDE_ATR = 0.35
TOUCH_BAND_ATR = 0.10
CENTER_FRAC = 0.25
LOCK_MAX_H1 = 8
LOCK_MAX_H4 = 3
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
            "neutral_day_htf: call bind_wave2_helpers() after bootstrap()"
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


def compute_day_neutral_state(
    bars: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    UTC-day open + developing high/low + ready + bars_from_form.

    day_open locks to the *open* of the first bar of each UTC calendar day.
    day_high / day_low expand with subsequent bars.
    ready[i]=1 when open is locked and bar i is past the formation bar.
    bars_from_form[i] = i − form_i (0 on formation bar).
    Returns (day_open, day_high, day_low, ready, bars_from_form).
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "neutral_day_htf: bind_wave2_helpers() required before "
            "compute_day_neutral_state"
        )
    n = len(bars)
    day_open = np.full(n, np.nan, dtype=np.float64)
    day_hi = np.full(n, np.nan, dtype=np.float64)
    day_lo = np.full(n, np.nan, dtype=np.float64)
    ready = np.zeros(n, dtype=np.float64)
    bars_from_form = np.zeros(n, dtype=np.int64)
    if n == 0:
        return day_open, day_hi, day_lo, ready, bars_from_form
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
            ready[i] = 0.0
            bars_from_form[i] = 0
            continue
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
            bars_from_form[i] = max(i - form_i, 0) if form_i >= 0 else 0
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
        bars_from_form[i] = i - form_i
    return day_open, day_hi, day_lo, ready, bars_from_form


def both_sides_auctioned(
    day_open: float,
    day_high: float,
    day_low: float,
    min_side: float,
    atr: float,
) -> bool:
    """True when BOTH sides of open have auctioned ≥ min_side·ATR."""
    if not (
        np.isfinite(day_open)
        and np.isfinite(day_high)
        and np.isfinite(day_low)
        and np.isfinite(min_side)
        and np.isfinite(atr)
        and atr > 0
        and min_side > 0
        and day_high >= day_low
    ):
        return False
    thresh = float(min_side) * float(atr)
    o = float(day_open)
    up = float(day_high) - o
    dn = o - float(day_low)
    return up >= thresh and dn >= thresh


def open_near_range_center(
    day_open: float,
    day_high: float,
    day_low: float,
    center_frac: float,
) -> bool:
    """
    True when open lies in the middle (1−2·center_frac) of [day_low, day_high].

    Neutral Day character: open near mid of early range (≠ OD open-at-extreme).
    center_frac=0.25 → open in middle 50% of locked range.
    """
    if not (
        np.isfinite(day_open)
        and np.isfinite(day_high)
        and np.isfinite(day_low)
        and np.isfinite(center_frac)
        and day_high > day_low
        and 0.0 <= center_frac < 0.5
    ):
        return False
    rng = float(day_high) - float(day_low)
    lo_ok = float(day_low) + float(center_frac) * rng
    hi_ok = float(day_high) - float(center_frac) * rng
    o = float(day_open)
    return lo_ok <= o <= hi_ok


def early_neutral_lock_ok(
    day_open: float,
    day_high: float,
    day_low: float,
    min_side: float,
    atr: float,
    bars_from_form: int,
    lock_max: int,
    center_frac: float,
) -> bool:
    """
    Neutral Day early-extremes lock gate.

    ≠ OA: OA locks anytime both sides ≥min_side (no early window / no center).
    """
    if int(bars_from_form) < 0 or int(lock_max) < 1:
        return False
    if int(bars_from_form) > int(lock_max):
        return False
    if not both_sides_auctioned(day_open, day_high, day_low, min_side, atr):
        return False
    return open_near_range_center(day_open, day_high, day_low, center_frac)


def fade_side_toward_mid(
    high: float,
    low: float,
    rng_hi: float,
    rng_lo: float,
    band: float,
) -> int:
    """
    Fade TOWARD mid after early Neutral lock.

    Touch rng_hi±band → −1 (short); touch rng_lo±band → +1 (long).
    If both extremes touched on the same bar → 0 (ambiguous; skip).
    """
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(rng_hi)
        and np.isfinite(rng_lo)
        and np.isfinite(band)
        and band >= 0
        and rng_hi >= rng_lo
    ):
        return 0
    touch_hi = touches_level_band(high, low, float(rng_hi), float(band))
    touch_lo = touches_level_band(high, low, float(rng_lo), float(band))
    if touch_hi and touch_lo:
        return 0
    if touch_hi:
        return -1
    if touch_lo:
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


def assert_neutral_day_htf_geometry() -> None:
    """Early both-extremes + open-near-center → fade toward mid; ≠ OA / ORR / OD."""
    # Both sides ≥0.35·ATR (atr=2 → ≥0.70): open=100, hi=100.8, lo=99.2 → True
    if not both_sides_auctioned(100.0, 100.8, 99.2, 0.35, 2.0):
        raise RuntimeError("both-sides auction must pass")
    # Open near center of [99.2, 100.8]: mid=100, open=100 → True at 0.25
    if not open_near_range_center(100.0, 100.8, 99.2, 0.25):
        raise RuntimeError("centered open must pass Neutral filter")
    # Open near extreme of a wide range must fail center filter
    if open_near_range_center(100.0, 104.0, 99.0, 0.25):
        raise RuntimeError("open near low of wide range must fail center")
    # Early lock ok within lock_max
    if not early_neutral_lock_ok(100.0, 100.8, 99.2, 0.35, 2.0, 3, 8, 0.25):
        raise RuntimeError("early centered both-sides must lock Neutral")
    # Late both-sides (bars_from_form > lock_max) must NOT lock
    if early_neutral_lock_ok(100.0, 100.8, 99.2, 0.35, 2.0, 9, 8, 0.25):
        raise RuntimeError("late both-sides must not lock Neutral")
    # One-sided must not lock
    if early_neutral_lock_ok(100.0, 101.5, 99.9, 0.35, 2.0, 2, 8, 0.25):
        raise RuntimeError("one-sided must not lock Neutral")
    # Fade polarity toward mid
    if fade_side_toward_mid(101.1, 100.5, 101.0, 99.0, 0.2) != -1:
        raise RuntimeError("touch rng_hi must fade short toward mid")
    if fade_side_toward_mid(99.5, 98.9, 101.0, 99.0, 0.2) != 1:
        raise RuntimeError("touch rng_lo must fade long toward mid")
    if fade_side_toward_mid(101.1, 98.9, 101.0, 99.0, 0.2) != 0:
        raise RuntimeError("touch both extremes same bar must skip")
    if fade_side_toward_mid(100.5, 100.0, 101.0, 99.0, 0.2) != 0:
        raise RuntimeError("mid-range bar must not arm fade")
    if abs(MIN_SIDE_ATR - 0.35) > 1e-12:
        raise RuntimeError("min_side must stay locked at 0.35 ATR")
    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if abs(CENTER_FRAC - 0.25) > 1e-12:
        raise RuntimeError("center_frac must stay locked at 0.25")
    if LOCK_MAX_H1 != 8 or LOCK_MAX_H4 != 3:
        raise RuntimeError("lock_max must stay locked at H1=8 / H4=3")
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
    # Day1 form open=100; early both-sides; later fade upper; day2 resets.
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    rows = [
        (t0 + 0 * 3600, 100.0, 100.2, 99.9, 100.1, 10, 0, 0),  # form open=100
        (t0 + 1 * 3600, 100.1, 100.9, 99.1, 100.0, 10, 0, 0),  # both sides early
        (t0 + 2 * 3600, 100.2, 100.95, 100.0, 100.8, 10, 0, 0),  # retest rng_hi
        (t0 + 3 * 3600, 100.5, 100.6, 100.2, 100.4, 10, 0, 0),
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
        dop, dhi, dlo, ready, bff = compute_day_neutral_state(bars)
        if abs(float(dop[0]) - 100.0) > 1e-9:
            raise RuntimeError(f"form open expected 100, got {dop[0]}")
        if float(ready[0]) != 0.0:
            raise RuntimeError("formation bar must not be ready")
        if float(ready[1]) != 1.0:
            raise RuntimeError("bar after formation must be ready")
        if int(bff[0]) != 0 or int(bff[1]) != 1:
            raise RuntimeError(f"bars_from_form wrong: {bff[0]}, {bff[1]}")
        if abs(float(dop[1]) - 100.0) > 1e-9:
            raise RuntimeError("day open must stay locked after formation")
        if float(dhi[1]) < 100.9 - 1e-9 or float(dlo[1]) > 99.1 + 1e-9:
            raise RuntimeError(f"both-sides H/L wrong: {dhi[1]}/{dlo[1]}")
        if not early_neutral_lock_ok(
            float(dop[1]), float(dhi[1]), float(dlo[1]), 0.35, 2.0, int(bff[1]), 8, 0.25
        ):
            raise RuntimeError("fixture bar1 must early-Neutral lock at atr=2")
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
        False,  # open_test_drive
        False,  # open_rejection_reverse
        False,  # open_auction
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_neutral_day_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC-day MP Neutral Day after early both-extremes → fade toward mid."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "NdBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    lock_max = int(params.get("lock_max") or LOCK_MAX_H1)
    min_side = float(params.get("min_side_atr", MIN_SIDE_ATR))
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    center_frac = float(params.get("center_frac", CENTER_FRAC))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if lock_max < 1:
        raise ValueError("lock_max>=1 required")
    if min_side <= 0:
        raise ValueError("min_side_atr must be > 0")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if not (0.0 <= center_frac < 0.5):
        raise ValueError("center_frac must be in [0, 0.5)")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    day_open_arr, day_hi_arr, day_lo_arr, ready_arr, bff_arr = (
        compute_day_neutral_state(bars)
    )
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Neutral lock: (lock_i, rng_hi, rng_lo, mid, lock_day)
    nlock: Optional[Tuple[int, float, float, float, str]] = None
    # Once early window missed without lock → skip day
    skip_day: Optional[str] = None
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
        bff = int(bff_arr[e])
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

        if skip_day is not None and day != skip_day:
            skip_day = None

        # Day roll / expiry clears lock
        if nlock is not None:
            lock_i, _rh, _rl, _mid, lock_day = nlock
            if day != lock_day:
                nlock = None
            elif e - lock_i > retest_max:
                nlock = None

        entered = False
        if nlock is not None and day != last_day:
            lock_i, rng_hi, rng_lo, _mid, lock_day = nlock
            if day == lock_day and e > lock_i:
                band = float(touch_band_atr) * a
                trade_side = fade_side_toward_mid(h, lo, rng_hi, rng_lo, band)
                if trade_side != 0:
                    if mode == "NdLong" and trade_side != 1:
                        pass
                    elif mode == "NdShort" and trade_side != -1:
                        pass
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
                                reason="NEUTRAL_DAY_HTF",
                            )
                        )
                        last_day = day
                        nlock = None
                        entered = True

        if entered:
            continue

        # Lock early Neutral Day (do not enter on lock bar)
        if nlock is None and skip_day != day:
            if early_neutral_lock_ok(
                dop, dhi, dlo, min_side, a, bff, lock_max, center_frac
            ):
                mid = 0.5 * (float(dhi) + float(dlo))
                nlock = (e, float(dhi), float(dlo), mid, day)
            elif bff > lock_max:
                # Early window closed without Neutral lock → skip rest of day
                skip_day = day
            continue
    return _dedup(trades)


def register_neutral_day_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_neutral_day_htf_runners requires w2 module or prior bind"
        )
    runners = {"neutral_day_htf": strat_neutral_day_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_SIDE_ATR",
    "TOUCH_BAND_ATR",
    "CENTER_FRAC",
    "LOCK_MAX_H1",
    "LOCK_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_neutral_day_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_neutral_state",
    "both_sides_auctioned",
    "open_near_range_center",
    "early_neutral_lock_ok",
    "fade_side_toward_mid",
    "touches_level_band",
    "register_neutral_day_htf_runners",
    "strat_neutral_day_htf",
]
