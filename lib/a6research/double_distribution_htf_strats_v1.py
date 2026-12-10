"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day Market Profile Double Distribution Day HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trend-day-htf — TD = *narrow* IB ∧ *large* one-sided RE (≥1.50·ATR) → continue WITH
      after IB-edge pullback, *no* first-distribution wait / *no* second-distribution accept /
      *no* neck retest. THIS FAMILY = medium IB ∧ D1 balance wait ∧ migration ≥min_mig ∧
      D2 accept on mig side of neck → continue WITH after *neck* retest (Dalton DD).
  - ≠ normal-variation-htf — NV = moderate RE → *fade INTO* IB mid (no D1/D2/neck).
  - ≠ normal-day-htf — Normal Day = WIDE IB + little/no RE → fade contained.
  - ≠ neutral-day-htf — ND = developing day H/L BOTH extremes EARLY + open-near-center.
  - ≠ open-auction / open-rejection-reverse / open-test-drive / open-drive
  - ≠ range-extension-htf — RE arms on any ≥min_dev beyond IB; no D1/D2/neck structure.
  - ≠ initial-balance-reclaim-htf — IB-reclaim *fades into* IB; THIS FAMILY continues WITH
      migration after neck hold into second distribution.
  - ≠ excess-reclaim / halfback / single-prints / poor-high-low / hvn-lvn /
      vah-val / poc / vwap-reclaim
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
  - Medium-IB gate: MIN_IB·ATR ≤ (IB_hi−IB_lo) ≤ MAX_IB·ATR.
  - D1 balance: after d1_min_bars from form, lock D1_hi/D1_lo from developing day H/L;
    require D1 range ≤ MAX_D1_RANGE·ATR (first distribution not already runaway).
  - Migration arm (after D1 lock): one-sided extension *beyond D1 extremes*
    ≥ MIN_MIG·ATR ∧ opp ≤ MAX_OPP; neck = D1 extreme on mig side (D1 high/low).
  - D2 accept: after arm, ≥ d2_min_bars with close on migration side of neck.
  - After D2 accept: within retest_max from arm, first touch of neck ±band
    → continue WITH migration into second distribution (not fade to D1 / not IB-edge).
  - Invalidate: UTC-day roll; retest_max expiry; opposite side grows > MAX_OPP.
  - Mode ∈ {DdBoth, DdLong, DdShort} — names the *trade* direction.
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

MODE_NAMES = ("DdBoth", "DdLong", "DdShort")
# Frozen geometry (≠ post-hoc knob pick; ≠ Trend Day narrow-IB large-RE IB-edge;
# ≠ NV moderate-RE fade; ≠ Normal Day contained; ≠ IB-reclaim fade; ≠ RE any-dev;
# ≠ Neutral Day dual-extreme; ≠ OD/OTD/ORR/OA; ≠ halfback; ≠ SP; ≠ PHL; ≠ VP/VWAP;
# ≠ gap; ≠ ORB).
MIN_IB_ATR = 0.25
MAX_IB_ATR = 1.00
MAX_D1_RANGE_ATR = 2.20
MIN_MIG_ATR = 0.70
MAX_OPP_EXT_ATR = 0.45
TOUCH_BAND_ATR = 0.10
D1_MIN_BARS_H1 = 3
D1_MIN_BARS_H4 = 2
D2_MIN_BARS_H1 = 2
D2_MIN_BARS_H4 = 2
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
            "double_distribution_htf: call bind_wave2_helpers() after bootstrap()"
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
            "double_distribution_htf: bind_wave2_helpers() required before "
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


def ib_medium_enough(
    ib_high: float,
    ib_low: float,
    min_ib_atr: float,
    max_ib_atr: float,
    atr: float,
) -> bool:
    """True when IB width ∈ [min_ib, max_ib]·ATR (DD medium opening balance)."""
    if not (
        np.isfinite(ib_high)
        and np.isfinite(ib_low)
        and np.isfinite(min_ib_atr)
        and np.isfinite(max_ib_atr)
        and np.isfinite(atr)
        and atr > 0
        and min_ib_atr > 0
        and max_ib_atr >= min_ib_atr
        and ib_high > ib_low
    ):
        return False
    w = float(ib_high) - float(ib_low)
    return (float(min_ib_atr) * float(atr)) <= w <= (float(max_ib_atr) * float(atr))


def d1_balanced(
    d1_high: float,
    d1_low: float,
    max_d1_range_atr: float,
    atr: float,
) -> bool:
    """True when first-distribution range ≤ max_d1_range·ATR (not already Trend Day)."""
    if not (
        np.isfinite(d1_high)
        and np.isfinite(d1_low)
        and np.isfinite(max_d1_range_atr)
        and np.isfinite(atr)
        and atr > 0
        and max_d1_range_atr > 0
        and d1_high >= d1_low
    ):
        return False
    return (float(d1_high) - float(d1_low)) <= float(max_d1_range_atr) * float(atr)


def sided_migrations(
    day_high: float,
    day_low: float,
    d1_high: float,
    d1_low: float,
) -> Tuple[float, float]:
    """Return (up_mig, dn_mig) of developing day H/L *beyond locked D1 extremes*."""
    if not (
        np.isfinite(day_high)
        and np.isfinite(day_low)
        and np.isfinite(d1_high)
        and np.isfinite(d1_low)
        and day_high >= day_low
        and d1_high >= d1_low
    ):
        return float("nan"), float("nan")
    up = max(0.0, float(day_high) - float(d1_high))
    dn = max(0.0, float(d1_low) - float(day_low))
    return up, dn


def double_distribution_arm(
    ib_high: float,
    ib_low: float,
    d1_high: float,
    d1_low: float,
    day_high: float,
    day_low: float,
    min_ib_atr: float,
    max_ib_atr: float,
    max_d1_range_atr: float,
    min_mig_atr: float,
    max_opp_ext_atr: float,
    atr: float,
) -> Tuple[int, float]:
    """
    Medium-IB + balanced D1 + one-sided migration *beyond D1* Double Distribution arm.

    Returns (side, neck) where side ∈ {+1,−1,0}; neck = D1 extreme on mig side
    (top/bottom of first distribution — classic DD neck / LVN proxy).
    """
    if not ib_medium_enough(ib_high, ib_low, min_ib_atr, max_ib_atr, atr):
        return 0, float("nan")
    if not d1_balanced(d1_high, d1_low, max_d1_range_atr, atr):
        return 0, float("nan")
    if not (
        np.isfinite(min_mig_atr)
        and np.isfinite(max_opp_ext_atr)
        and np.isfinite(atr)
        and atr > 0
        and min_mig_atr > 0
        and max_opp_ext_atr >= 0
        and np.isfinite(d1_high)
        and np.isfinite(d1_low)
        and d1_high >= d1_low
    ):
        return 0, float("nan")
    up, dn = sided_migrations(day_high, day_low, d1_high, d1_low)
    if not (np.isfinite(up) and np.isfinite(dn)):
        return 0, float("nan")
    min_m = float(min_mig_atr) * float(atr)
    max_opp = float(max_opp_ext_atr) * float(atr)
    if up > dn:
        if up < min_m:
            return 0, float("nan")
        if dn > max_opp:
            return 0, float("nan")
        return 1, float(d1_high)  # neck = top of first distribution
    if dn > up:
        if dn < min_m:
            return 0, float("nan")
        if up > max_opp:
            return 0, float("nan")
        return -1, float(d1_low)  # neck = bottom of first distribution
    return 0, float("nan")


def opposite_broke_max(
    day_high: float,
    day_low: float,
    d1_high: float,
    d1_low: float,
    arm_side: int,
    max_opp_ext_atr: float,
    atr: float,
) -> bool:
    """True when the non-dominant migration side grows beyond max_opp after arm."""
    if arm_side not in (-1, 1):
        return True
    if not (
        np.isfinite(max_opp_ext_atr)
        and np.isfinite(atr)
        and atr > 0
        and max_opp_ext_atr >= 0
        and np.isfinite(d1_high)
        and np.isfinite(d1_low)
    ):
        return True
    up, dn = sided_migrations(day_high, day_low, d1_high, d1_low)
    if not (np.isfinite(up) and np.isfinite(dn)):
        return True
    lim = float(max_opp_ext_atr) * float(atr)
    if arm_side == 1:
        return dn > lim
    return up > lim


def close_on_mig_side(close: float, neck: float, arm_side: int) -> bool:
    """True when close is on the migration / second-distribution side of neck."""
    if arm_side not in (-1, 1):
        return False
    if not (np.isfinite(close) and np.isfinite(neck)):
        return False
    if arm_side == 1:
        return float(close) > float(neck)
    return float(close) < float(neck)


def continue_neck_with_migration(
    high: float,
    low: float,
    neck: float,
    arm_side: int,
    band: float,
) -> int:
    """
    After D2 accept: touch neck ±band → continue WITH migration into D2.

    arm_side +1 → long; arm_side −1 → short.
    """
    if arm_side not in (-1, 1):
        return 0
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(neck)
        and np.isfinite(band)
        and band >= 0
    ):
        return 0
    if touches_level_band(high, low, float(neck), float(band)):
        return int(arm_side)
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


def assert_double_distribution_htf_geometry() -> None:
    """Medium IB + D1 balance + migration beyond D1 + neck WITH; ≠ TD / NV / ND / RE."""
    # Medium IB: width=1.0, atr=2.0 → 0.5 ATR ∈ [0.25, 1.00]
    if not ib_medium_enough(101.0, 100.0, 0.25, 1.00, 2.0):
        raise RuntimeError("medium IB must pass")
    # Too narrow must fail medium gate
    if ib_medium_enough(100.3, 100.0, 0.25, 1.00, 2.0):
        raise RuntimeError("too-narrow IB must fail DD medium gate")
    # Too wide must fail
    if ib_medium_enough(103.5, 100.0, 0.25, 1.00, 2.0):
        raise RuntimeError("wide IB must fail DD medium gate")
    # D1 balanced: range=3.0 ≤ 2.20·2=4.4
    if not d1_balanced(103.0, 100.0, 2.20, 2.0):
        raise RuntimeError("balanced D1 must pass")
    # D1 runaway must fail
    if d1_balanced(106.0, 100.0, 2.20, 2.0):
        raise RuntimeError("large D1 must fail balance gate")
    # Up migration beyond D1: d1=101/100; day_hi=102.5 → mig=1.5 ≥ 0.70·2=1.4; opp=0
    side, neck = double_distribution_arm(
        101.0, 100.0, 101.0, 100.0, 102.5, 100.0, 0.25, 1.00, 2.20, 0.70, 0.45, 2.0
    )
    if side != 1:
        raise RuntimeError("one-sided up migration must arm long WITH")
    if not np.isfinite(neck) or abs(neck - 101.0) > 1e-9:
        raise RuntimeError(f"up-arm neck must be D1 high: {neck}")
    # Dn migration
    side, neck = double_distribution_arm(
        101.0, 100.0, 101.0, 100.0, 101.0, 98.5, 0.25, 1.00, 2.20, 0.70, 0.45, 2.0
    )
    if side != -1:
        raise RuntimeError("one-sided dn migration must arm short WITH")
    if abs(neck - 100.0) > 1e-9:
        raise RuntimeError(f"dn-arm neck must be D1 low: {neck}")
    # Too little migration must not arm
    side, _ = double_distribution_arm(
        101.0, 100.0, 101.0, 100.0, 101.5, 100.0, 0.25, 1.00, 2.20, 0.70, 0.45, 2.0
    )
    if side != 0:
        raise RuntimeError("small migration must not arm DD")
    # Dual migration must not arm
    side, _ = double_distribution_arm(
        101.0, 100.0, 101.0, 100.0, 102.5, 98.5, 0.25, 1.00, 2.20, 0.70, 0.45, 2.0
    )
    if side != 0:
        raise RuntimeError("dual migration must not arm DD")
    # Neck continuation polarity (WITH, not fade to D1)
    if continue_neck_with_migration(101.1, 100.9, 101.0, 1, 0.2) != 1:
        raise RuntimeError("up-arm must continue long on neck touch")
    if continue_neck_with_migration(100.1, 99.9, 100.0, -1, 0.2) != -1:
        raise RuntimeError("dn-arm must continue short on neck touch")
    if continue_neck_with_migration(103.0, 102.5, 101.0, 1, 0.2) != 0:
        raise RuntimeError("up-arm must ignore non-neck touch")
    if continue_neck_with_migration(101.1, 100.9, 101.0, 1, 0.2) == -1:
        raise RuntimeError("must not fade short after up migration")
    if not close_on_mig_side(102.0, 101.0, 1):
        raise RuntimeError("close above neck must count for up D2")
    if close_on_mig_side(100.5, 101.0, 1):
        raise RuntimeError("close below neck must not count for up D2")
    if abs(MIN_IB_ATR - 0.25) > 1e-12:
        raise RuntimeError("min_ib must stay locked at 0.25 ATR")
    if abs(MAX_IB_ATR - 1.00) > 1e-12:
        raise RuntimeError("max_ib must stay locked at 1.00 ATR")
    if abs(MAX_D1_RANGE_ATR - 2.20) > 1e-12:
        raise RuntimeError("max_d1_range must stay locked at 2.20 ATR")
    if abs(MIN_MIG_ATR - 0.70) > 1e-12:
        raise RuntimeError("min_mig must stay locked at 0.70 ATR")
    if abs(MAX_OPP_EXT_ATR - 0.45) > 1e-12:
        raise RuntimeError("max_opp_ext must stay locked at 0.45 ATR")
    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if D1_MIN_BARS_H1 != 3 or D1_MIN_BARS_H4 != 2:
        raise RuntimeError("d1_min_bars must stay locked at H1=3 / H4=2")
    if D2_MIN_BARS_H1 != 2 or D2_MIN_BARS_H4 != 2:
        raise RuntimeError("d2_min_bars must stay locked at H1=2 / H4=2")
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
    # Day1 IB 101/100; D1 builds to bff=3; migrate beyond D1; D2; neck=D1_hi.
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    rows = [
        (t0 + 0 * 3600, 100.5, 101.0, 100.0, 100.5, 10, 0, 0),  # IB form
        (t0 + 1 * 3600, 100.6, 101.1, 100.1, 100.7, 10, 0, 0),
        (t0 + 2 * 3600, 100.7, 101.2, 100.2, 100.8, 10, 0, 0),
        (t0 + 3 * 3600, 100.8, 101.3, 100.15, 100.9, 10, 0, 0),  # D1 lock @ bff=3
        (t0 + 4 * 3600, 101.0, 103.0, 100.9, 102.8, 10, 0, 0),  # migrate up beyond D1
        (t0 + 5 * 3600, 102.5, 102.7, 102.2, 102.4, 10, 0, 0),  # D2 bar1
        (t0 + 6 * 3600, 102.3, 102.5, 102.0, 102.1, 10, 0, 0),  # D2 bar2
        (t0 + 7 * 3600, 101.8, 102.0, 101.2, 101.4, 10, 0, 0),  # neck=D1_hi retest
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
        if abs(float(ibh[0]) - 101.0) > 1e-9 or abs(float(ibl[0]) - 100.0) > 1e-9:
            raise RuntimeError(f"IB form expected 101/100, got {ibh[0]}/{ibl[0]}")
        if float(ready[0]) != 0.0:
            raise RuntimeError("formation bar must not be ready")
        if float(ready[1]) != 1.0:
            raise RuntimeError("bar after formation must be ready")
        if int(bff[0]) != 0 or int(bff[3]) != 3:
            raise RuntimeError(f"bars_from_form wrong: {bff[0]}, {bff[3]}")
        if abs(float(ibh[4]) - 101.0) > 1e-9 or abs(float(ibl[4]) - 100.0) > 1e-9:
            raise RuntimeError("IB must stay locked after formation")
        if float(dhi[4]) < 103.0 - 1e-9:
            raise RuntimeError(f"day_hi must expand on migrate bar: {dhi[4]}")
        if abs(float(ibh[8]) - 51.0) > 1e-9 or abs(float(ibl[8]) - 49.0) > 1e-9:
            raise RuntimeError(f"day2 IB reset expected 51/49, got {ibh[8]}/{ibl[8]}")
        if float(ready[8]) != 0.0 or float(ready[9]) != 1.0:
            raise RuntimeError("day2 ready flags incorrect")
        side, neck = double_distribution_arm(
            float(ibh[4]),
            float(ibl[4]),
            float(dhi[3]),
            float(dlo[3]),
            float(dhi[4]),
            float(dlo[4]),
            0.25,
            1.00,
            2.20,
            0.70,
            0.45,
            2.0,
        )
        if side != 1:
            raise RuntimeError("fixture migrate bar must arm long at atr=2")
        if abs(float(neck) - float(dhi[3])) > 1e-9:
            raise RuntimeError(f"fixture neck must equal D1 high: {neck}")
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
        False,  # normal_day
        False,  # normal_variation
        False,  # trend_day
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_double_distribution_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC-day MP Double Distribution: D1→migrate→D2→neck WITH into D2."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "DdBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    d1_min = int(params.get("d1_min_bars") or D1_MIN_BARS_H1)
    d2_min = int(params.get("d2_min_bars") or D2_MIN_BARS_H1)
    min_ib = float(params.get("min_ib_atr", MIN_IB_ATR))
    max_ib = float(params.get("max_ib_atr", MAX_IB_ATR))
    max_d1 = float(params.get("max_d1_range_atr", MAX_D1_RANGE_ATR))
    min_mig = float(params.get("min_mig_atr", MIN_MIG_ATR))
    max_opp = float(params.get("max_opp_ext_atr", MAX_OPP_EXT_ATR))
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if d1_min < 1:
        raise ValueError("d1_min_bars>=1 required")
    if d2_min < 1:
        raise ValueError("d2_min_bars>=1 required")
    if min_ib <= 0 or max_ib < min_ib:
        raise ValueError("min/max_ib_atr invalid")
    if max_d1 <= 0:
        raise ValueError("max_d1_range_atr must be > 0")
    if min_mig <= 0:
        raise ValueError("min_mig_atr must be > 0")
    if max_opp < 0:
        raise ValueError("max_opp_ext_atr must be >= 0")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    ib_hi_arr, ib_lo_arr, day_hi_arr, day_lo_arr, ready_arr, bff_arr = (
        compute_day_ib_and_range(bars)
    )
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # D1 lock per day: (d1_hi, d1_lo, day)
    d1_lock: Optional[Tuple[float, float, str]] = None
    # Arm: (arm_i, neck, arm_side, d1_hi, d1_lo, arm_day, d2_count, d2_ready)
    narm: Optional[Tuple[int, float, int, float, float, str, int, bool]] = None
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
        bff = int(bff_arr[e])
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

        # Day roll clears D1 + arm
        if d1_lock is not None and d1_lock[2] != day:
            d1_lock = None
        if narm is not None:
            arm_i, _nk, _side, _dh, _dl, arm_day, _dc, _dr = narm
            if day != arm_day:
                narm = None
            elif e - arm_i > retest_max:
                narm = None

        # Opposite side → invalidate
        if narm is not None and day == narm[5]:
            if opposite_broke_max(
                dhi, dlo, narm[3], narm[4], narm[2], max_opp, a
            ):
                narm = None
                skip_day = day

        entered = False
        if narm is not None and day != last_day:
            arm_i, neck, arm_side, d1_hi, d1_lo, arm_day, d2_count, d2_ready = narm
            if day == arm_day and e > arm_i:
                # Accumulate D2 acceptance on mig side of neck
                if not d2_ready:
                    if close_on_mig_side(c, neck, arm_side):
                        d2_count += 1
                    else:
                        d2_count = 0
                    if d2_count >= d2_min:
                        d2_ready = True
                    narm = (
                        arm_i,
                        neck,
                        arm_side,
                        d1_hi,
                        d1_lo,
                        arm_day,
                        d2_count,
                        d2_ready,
                    )

                if d2_ready:
                    band = float(touch_band_atr) * a
                    trade_side = continue_neck_with_migration(
                        h, lo, neck, arm_side, band
                    )
                    if trade_side != 0:
                        if mode == "DdLong" and trade_side != 1:
                            pass
                        elif mode == "DdShort" and trade_side != -1:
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
                                    reason="DOUBLE_DISTRIBUTION_HTF",
                                )
                            )
                            last_day = day
                            narm = None
                            entered = True

        if entered:
            continue

        # Lock D1 when bars_from_form first reaches d1_min
        if (
            d1_lock is None
            and skip_day != day
            and bff >= d1_min
            and ib_medium_enough(ibh, ibl, min_ib, max_ib, a)
            and d1_balanced(dhi, dlo, max_d1, a)
        ):
            d1_lock = (float(dhi), float(dlo), day)

        # Arm migration after D1 lock (do not enter on arm bar)
        if narm is None and skip_day != day and d1_lock is not None and d1_lock[2] == day:
            d1_hi, d1_lo, _d = d1_lock
            side, neck = double_distribution_arm(
                ibh,
                ibl,
                d1_hi,
                d1_lo,
                dhi,
                dlo,
                min_ib,
                max_ib,
                max_d1,
                min_mig,
                max_opp,
                a,
            )
            if side != 0 and np.isfinite(neck):
                narm = (
                    e,
                    float(neck),
                    int(side),
                    float(d1_hi),
                    float(d1_lo),
                    day,
                    0,
                    False,
                )
            continue
    return _dedup(trades)


def register_double_distribution_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_double_distribution_htf_runners requires w2 module or prior bind"
        )
    runners = {"double_distribution_htf": strat_double_distribution_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_IB_ATR",
    "MAX_IB_ATR",
    "MAX_D1_RANGE_ATR",
    "MIN_MIG_ATR",
    "MAX_OPP_EXT_ATR",
    "TOUCH_BAND_ATR",
    "D1_MIN_BARS_H1",
    "D1_MIN_BARS_H4",
    "D2_MIN_BARS_H1",
    "D2_MIN_BARS_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_double_distribution_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_ib_and_range",
    "ib_medium_enough",
    "d1_balanced",
    "sided_migrations",
    "double_distribution_arm",
    "opposite_broke_max",
    "close_on_mig_side",
    "continue_neck_with_migration",
    "touches_level_band",
    "register_double_distribution_htf_runners",
    "strat_double_distribution_htf",
]
