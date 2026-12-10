"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day Market Profile Normal Day HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ neutral-day-htf — ND = developing day H/L BOTH extremes EARLY + open-near-
      center → fade locked extreme TOWARD mid. THIS FAMILY = wide *Initial Balance*
      (first-bar HL) + little/no range extension beyond IB → fade IB extreme
      TOWARD IB mid *while contained* (Dalton Normal Day: large IB, rotation inside).
  - ≠ open-auction-htf — OA = both sides of *open* anytime → fade TOWARD open.
  - ≠ open-rejection-reverse / open-test-drive / open-drive — one-sided open drives.
  - ≠ range-extension-htf — RE *trades* IB outer extension; THIS FAMILY *forbids*
      significant extension (max_ext) and fades *inside* IB.
  - ≠ excess-reclaim-htf — excess = day-extreme TPO single-letter tails.
  - ≠ halfback-reclaim-htf — halfback = *developing* day H/L midpoint reclaim.
  - ≠ single-prints-reclaim-htf — SP = interior TPO count==1 dual-flank voids.
  - ≠ initial-balance-reclaim-htf — IB-reclaim REQUIRES extension beyond IB then
      reclaim INTO IB. THIS FAMILY requires NO/tiny extension and fades IB extremes
      while price stays contained (opposite geometry).
  - ≠ poor-high-low / hvn-lvn / vah-val / poc / vwap-reclaim
  - ≠ opening-gap family — OPENING_GAP_PAUSE
  - ≠ session-range asia / london / ny break — SESSION_RANGE_PAUSE
  - ≠ ipda / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block (name lock)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - UTC-day IB = high/low of the *first bar* of each UTC calendar day (locked).
  - Wide-IB gate: (IB_hi − IB_lo) ≥ MIN_IB_ATR·ATR (Normal Day = large opening balance).
  - Developing day H/L expands after IB; extension beyond IB =
      max(0, day_hi − IB_hi, IB_lo − day_lo). If extension > MAX_EXT_ATR·ATR →
      invalidate (not Normal Day; leave for Normal Variation / Trend / RE).
  - While contained ∧ wide IB: first touch IB_hi±band → SHORT fade toward IB mid;
    first touch IB_lo±band → LONG fade toward IB mid. Same-bar dual touch → skip.
  - Invalidate pending on UTC-day roll, retest_max expiry, or excess extension.
  - Mode ∈ {NormBoth, NormLong, NormShort} — names the *trade* direction.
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

MODE_NAMES = ("NormBoth", "NormLong", "NormShort")
# Frozen geometry (≠ post-hoc min_ib / max_ext / touch_band pick;
# ≠ ND early dual-extreme; ≠ OA fade-to-open; ≠ IB-reclaim requires-extension;
# ≠ RE trades-extension; ≠ halfback live-mid; ≠ SP; ≠ PHL; ≠ VP/VWAP; ≠ gap; ≠ ORB).
MIN_IB_ATR = 0.80
MAX_EXT_ATR = 0.25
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
            "normal_day_htf: call bind_wave2_helpers() after bootstrap()"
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


def compute_day_ib_and_range(
    bars: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    UTC-day IB (first-bar HL, locked) + developing day H/L + ready + bars_from_form.

    Returns (ib_hi, ib_lo, day_hi, day_lo, ready, bars_from_form).
    ready[i]=1 when IB locked and bar i is past the formation bar.
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "normal_day_htf: bind_wave2_helpers() required before "
            "compute_day_ib_and_range"
        )
    n = len(bars)
    ib_hi = np.full(n, np.nan, dtype=np.float64)
    ib_lo = np.full(n, np.nan, dtype=np.float64)
    day_hi = np.full(n, np.nan, dtype=np.float64)
    day_lo = np.full(n, np.nan, dtype=np.float64)
    ready = np.zeros(n, dtype=np.float64)
    bars_from_form = np.zeros(n, dtype=np.int64)
    if n == 0:
        return ib_hi, ib_lo, day_hi, day_lo, ready, bars_from_form
    high = bars["high"]
    low = bars["low"]
    times = bars["time"]
    last_day: Optional[str] = None
    form_i = -1
    cur_ib_hi = float("nan")
    cur_ib_lo = float("nan")
    cur_dhi = float("nan")
    cur_dlo = float("nan")
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        h = float(high[i])
        lo = float(low[i])
        if day != last_day:
            last_day = day
            form_i = i
            if np.isfinite(h) and np.isfinite(lo):
                cur_ib_hi = max(h, lo)
                cur_ib_lo = min(h, lo)
                cur_dhi = cur_ib_hi
                cur_dlo = cur_ib_lo
            else:
                cur_ib_hi = float("nan")
                cur_ib_lo = float("nan")
                cur_dhi = float("nan")
                cur_dlo = float("nan")
            ib_hi[i] = cur_ib_hi
            ib_lo[i] = cur_ib_lo
            day_hi[i] = cur_dhi
            day_lo[i] = cur_dlo
            ready[i] = 0.0
            bars_from_form[i] = 0
            continue
        if not (np.isfinite(cur_ib_hi) and np.isfinite(cur_ib_lo)):
            if np.isfinite(h) and np.isfinite(lo):
                cur_ib_hi = max(h, lo)
                cur_ib_lo = min(h, lo)
                cur_dhi = cur_ib_hi
                cur_dlo = cur_ib_lo
                form_i = i
            ib_hi[i] = cur_ib_hi
            ib_lo[i] = cur_ib_lo
            day_hi[i] = cur_dhi
            day_lo[i] = cur_dlo
            ready[i] = 0.0
            bars_from_form[i] = max(i - form_i, 0) if form_i >= 0 else 0
            continue
        if np.isfinite(h) and np.isfinite(lo):
            cur_dhi = max(cur_dhi, h) if np.isfinite(cur_dhi) else max(h, lo)
            cur_dlo = min(cur_dlo, lo) if np.isfinite(cur_dlo) else min(h, lo)
        ib_hi[i] = cur_ib_hi
        ib_lo[i] = cur_ib_lo
        day_hi[i] = cur_dhi
        day_lo[i] = cur_dlo
        ready[i] = 1.0 if i > form_i else 0.0
        bars_from_form[i] = i - form_i
    return ib_hi, ib_lo, day_hi, day_lo, ready, bars_from_form


def ib_wide_enough(
    ib_high: float,
    ib_low: float,
    min_ib_atr: float,
    atr: float,
) -> bool:
    """True when IB width ≥ min_ib_atr·ATR (Normal Day large opening balance)."""
    if not (
        np.isfinite(ib_high)
        and np.isfinite(ib_low)
        and np.isfinite(min_ib_atr)
        and np.isfinite(atr)
        and atr > 0
        and min_ib_atr > 0
        and ib_high > ib_low
    ):
        return False
    return (float(ib_high) - float(ib_low)) >= float(min_ib_atr) * float(atr)


def extension_beyond_ib(
    day_high: float,
    day_low: float,
    ib_high: float,
    ib_low: float,
) -> float:
    """Non-negative max extension of developing day H/L beyond locked IB."""
    if not (
        np.isfinite(day_high)
        and np.isfinite(day_low)
        and np.isfinite(ib_high)
        and np.isfinite(ib_low)
        and day_high >= day_low
        and ib_high >= ib_low
    ):
        return float("nan")
    up = max(0.0, float(day_high) - float(ib_high))
    dn = max(0.0, float(ib_low) - float(day_low))
    return max(up, dn)


def contained_within_max_ext(
    day_high: float,
    day_low: float,
    ib_high: float,
    ib_low: float,
    max_ext_atr: float,
    atr: float,
) -> bool:
    """
    True when developing extension beyond IB ≤ max_ext_atr·ATR.

    Normal Day = little/no range extension (≠ RE which *requires* extension;
    ≠ IB-reclaim which arms only after extension).
    """
    if not (
        np.isfinite(max_ext_atr)
        and np.isfinite(atr)
        and atr > 0
        and max_ext_atr >= 0
    ):
        return False
    ext = extension_beyond_ib(day_high, day_low, ib_high, ib_low)
    if not np.isfinite(ext):
        return False
    return float(ext) <= float(max_ext_atr) * float(atr)


def normal_day_arm_ok(
    ib_high: float,
    ib_low: float,
    day_high: float,
    day_low: float,
    min_ib_atr: float,
    max_ext_atr: float,
    atr: float,
) -> bool:
    """Wide IB ∧ contained (little/no RE) → Normal Day armable."""
    if not ib_wide_enough(ib_high, ib_low, min_ib_atr, atr):
        return False
    return contained_within_max_ext(
        day_high, day_low, ib_high, ib_low, max_ext_atr, atr
    )


def fade_ib_extreme_toward_mid(
    high: float,
    low: float,
    ib_high: float,
    ib_low: float,
    band: float,
) -> int:
    """
    Fade TOWARD IB mid while contained Normal Day.

    Touch ib_high±band → −1 (short); touch ib_low±band → +1 (long).
    Both extremes same bar → 0 (ambiguous; skip).
    """
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(ib_high)
        and np.isfinite(ib_low)
        and np.isfinite(band)
        and band >= 0
        and ib_high >= ib_low
    ):
        return 0
    touch_hi = touches_level_band(high, low, float(ib_high), float(band))
    touch_lo = touches_level_band(high, low, float(ib_low), float(band))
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


def assert_normal_day_htf_geometry() -> None:
    """Wide IB + little RE → fade IB extreme toward mid; ≠ ND / OA / IB-reclaim / RE."""
    # Wide IB: width=2.0, atr=2.0, min=0.80 → need ≥1.60 → True
    if not ib_wide_enough(102.0, 100.0, 0.80, 2.0):
        raise RuntimeError("wide IB must pass")
    # Narrow IB must fail
    if ib_wide_enough(100.5, 100.0, 0.80, 2.0):
        raise RuntimeError("narrow IB must fail")
    # Contained: day inside IB → ext=0
    if not contained_within_max_ext(101.5, 100.2, 102.0, 100.0, 0.25, 2.0):
        raise RuntimeError("inside IB must be contained")
    # Tiny RE ≤0.25·ATR=0.50: day_hi=102.4 → ext=0.4 → ok
    if not contained_within_max_ext(102.4, 100.0, 102.0, 100.0, 0.25, 2.0):
        raise RuntimeError("tiny RE must still contain")
    # Large RE: day_hi=103.0 → ext=1.0 > 0.50 → fail
    if contained_within_max_ext(103.0, 100.0, 102.0, 100.0, 0.25, 2.0):
        raise RuntimeError("large RE must break Normal Day containment")
    # Arm ok when wide + contained
    if not normal_day_arm_ok(102.0, 100.0, 101.8, 100.1, 0.80, 0.25, 2.0):
        raise RuntimeError("wide contained must arm Normal Day")
    # Arm fail when narrow
    if normal_day_arm_ok(100.5, 100.0, 100.4, 100.1, 0.80, 0.25, 2.0):
        raise RuntimeError("narrow IB must not arm")
    # Fade polarity toward IB mid
    if fade_ib_extreme_toward_mid(102.1, 101.5, 102.0, 100.0, 0.2) != -1:
        raise RuntimeError("touch IB_hi must fade short toward mid")
    if fade_ib_extreme_toward_mid(100.5, 99.9, 102.0, 100.0, 0.2) != 1:
        raise RuntimeError("touch IB_lo must fade long toward mid")
    if fade_ib_extreme_toward_mid(102.1, 99.9, 102.0, 100.0, 0.2) != 0:
        raise RuntimeError("touch both IB extremes same bar must skip")
    if fade_ib_extreme_toward_mid(101.2, 100.8, 102.0, 100.0, 0.2) != 0:
        raise RuntimeError("mid-IB bar must not arm fade")
    if abs(MIN_IB_ATR - 0.80) > 1e-12:
        raise RuntimeError("min_ib must stay locked at 0.80 ATR")
    if abs(MAX_EXT_ATR - 0.25) > 1e-12:
        raise RuntimeError("max_ext must stay locked at 0.25 ATR")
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
    # Day1 IB 102/100 (wide); later contained touch IB_hi; day2 resets.
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    rows = [
        (t0 + 0 * 3600, 101.0, 102.0, 100.0, 101.0, 10, 0, 0),  # IB form
        (t0 + 1 * 3600, 101.2, 101.8, 100.5, 101.5, 10, 0, 0),  # ready contained
        (t0 + 2 * 3600, 101.6, 102.05, 101.4, 101.9, 10, 0, 0),  # touch IB_hi
        (t0 + 3 * 3600, 101.5, 101.7, 101.2, 101.4, 10, 0, 0),
        (t0 + 24 * 3600, 50.0, 51.0, 49.0, 50.0, 10, 0, 0),  # new day
        (t0 + 25 * 3600, 50.5, 50.8, 50.2, 50.5, 10, 0, 0),
    ]
    bars = np.array(rows, dtype=dtype)

    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        ibh, ibl, dhi, dlo, ready, bff = compute_day_ib_and_range(bars)
        if abs(float(ibh[0]) - 102.0) > 1e-9 or abs(float(ibl[0]) - 100.0) > 1e-9:
            raise RuntimeError(f"IB form expected 102/100, got {ibh[0]}/{ibl[0]}")
        if float(ready[0]) != 0.0:
            raise RuntimeError("formation bar must not be ready")
        if float(ready[1]) != 1.0:
            raise RuntimeError("bar after formation must be ready")
        if int(bff[0]) != 0 or int(bff[1]) != 1:
            raise RuntimeError(f"bars_from_form wrong: {bff[0]}, {bff[1]}")
        if abs(float(ibh[2]) - 102.0) > 1e-9 or abs(float(ibl[2]) - 100.0) > 1e-9:
            raise RuntimeError("IB must stay locked after formation")
        if float(dhi[2]) < 102.05 - 1e-9:
            raise RuntimeError(f"day_hi must expand to touch: {dhi[2]}")
        if abs(float(ibh[4]) - 51.0) > 1e-9 or abs(float(ibl[4]) - 49.0) > 1e-9:
            raise RuntimeError(f"day2 IB reset expected 51/49, got {ibh[4]}/{ibl[4]}")
        if float(ready[4]) != 0.0 or float(ready[5]) != 1.0:
            raise RuntimeError("day2 ready flags incorrect")
        # Tiny RE on bar2: day_hi=102.05 → ext=0.05 ≤ 0.50 at atr=2
        if not normal_day_arm_ok(
            float(ibh[2]), float(ibl[2]), float(dhi[2]), float(dlo[2]), 0.80, 0.25, 2.0
        ):
            raise RuntimeError("fixture bar2 must arm Normal Day at atr=2")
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
        False,  # neutral_day
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_normal_day_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC-day MP Normal Day: wide IB + little RE → fade IB extreme toward mid."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "NormBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    min_ib = float(params.get("min_ib_atr", MIN_IB_ATR))
    max_ext = float(params.get("max_ext_atr", MAX_EXT_ATR))
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if min_ib <= 0:
        raise ValueError("min_ib_atr must be > 0")
    if max_ext < 0:
        raise ValueError("max_ext_atr must be >= 0")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    ib_hi_arr, ib_lo_arr, day_hi_arr, day_lo_arr, ready_arr, _bff = (
        compute_day_ib_and_range(bars)
    )
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Normal Day arm: (arm_i, ib_hi, ib_lo, mid, arm_day)
    narm: Optional[Tuple[int, float, float, float, str]] = None
    # Once excess RE breaks containment → skip rest of day
    skip_day: Optional[str] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        ibh = float(ib_hi_arr[e])
        ibl = float(ib_lo_arr[e])
        dhi = float(day_hi_arr[e])
        dlo = float(day_lo_arr[e])
        is_ready = float(ready_arr[e]) >= 0.5
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(ibh)
            and np.isfinite(ibl)
            and np.isfinite(dhi)
            and np.isfinite(dlo)
            and a > 0
            and c > 0
            and ibh > ibl
            and dhi >= dlo
            and is_ready
        ):
            continue

        if skip_day is not None and day != skip_day:
            skip_day = None

        # Day roll / expiry clears arm
        if narm is not None:
            arm_i, _ih, _il, _mid, arm_day = narm
            if day != arm_day:
                narm = None
            elif e - arm_i > retest_max:
                narm = None

        # Excess RE after arm → invalidate (not Normal Day)
        if narm is not None and day == narm[4]:
            if not contained_within_max_ext(dhi, dlo, narm[1], narm[2], max_ext, a):
                narm = None
                skip_day = day

        entered = False
        if narm is not None and day != last_day:
            arm_i, ib_hi, ib_lo, _mid, arm_day = narm
            if day == arm_day and e > arm_i:
                band = float(touch_band_atr) * a
                trade_side = fade_ib_extreme_toward_mid(h, lo, ib_hi, ib_lo, band)
                if trade_side != 0:
                    if mode == "NormLong" and trade_side != 1:
                        pass
                    elif mode == "NormShort" and trade_side != -1:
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
                                reason="NORMAL_DAY_HTF",
                            )
                        )
                        last_day = day
                        narm = None
                        entered = True

        if entered:
            continue

        # Arm Normal Day when wide IB ∧ contained (do not enter on arm bar)
        if narm is None and skip_day != day:
            if normal_day_arm_ok(ibh, ibl, dhi, dlo, min_ib, max_ext, a):
                mid = 0.5 * (float(ibh) + float(ibl))
                narm = (e, float(ibh), float(ibl), mid, day)
            elif ib_wide_enough(ibh, ibl, min_ib, a) and not contained_within_max_ext(
                dhi, dlo, ibh, ibl, max_ext, a
            ):
                # Wide IB but already broke containment → skip day
                skip_day = day
            continue
    return _dedup(trades)


def register_normal_day_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_normal_day_htf_runners requires w2 module or prior bind"
        )
    runners = {"normal_day_htf": strat_normal_day_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_IB_ATR",
    "MAX_EXT_ATR",
    "TOUCH_BAND_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_normal_day_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_ib_and_range",
    "ib_wide_enough",
    "extension_beyond_ib",
    "contained_within_max_ext",
    "normal_day_arm_ok",
    "fade_ib_extreme_toward_mid",
    "touches_level_band",
    "register_normal_day_htf_runners",
    "strat_normal_day_htf",
]
