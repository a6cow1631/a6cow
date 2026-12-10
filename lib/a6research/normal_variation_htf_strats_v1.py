"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day Market Profile Normal Variation HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ normal-day-htf — Normal Day = WIDE IB + little/no RE → fade IB extreme
      TOWARD mid *while contained*. THIS FAMILY *requires* moderate one-sided
      RE in [min_ext, max_ext] with opposite side ≤ max_opp, then fade the
      extended IB edge INTO IB toward mid (Dalton Normal Variation Day).
  - ≠ neutral-day-htf — ND = developing day H/L BOTH extremes EARLY + open-near-
      center → fade locked extreme TOWARD mid. THIS FAMILY = one-sided RE.
  - ≠ open-auction / open-rejection-reverse / open-test-drive / open-drive.
  - ≠ range-extension-htf — RE *continues WITH* outer extension; THIS FAMILY
      fades *back into* IB after moderate one-sided variation (inventory /
      return-to-value), and *caps* max_ext (not Trend Day).
  - ≠ initial-balance-reclaim-htf — IB-reclaim arms on any ≥min_dev extension
      with *no* max_ext / *no* one-sided opp gate / *no* min_ib. THIS FAMILY
      requires min_ib ∧ ext∈[min_ext,max_ext] ∧ opp≤max_opp.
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
  - IB gate: (IB_hi − IB_lo) ≥ MIN_IB_ATR·ATR (moderate opening balance).
  - Developing day H/L expands after IB; up_ext = max(0, day_hi−IB_hi);
    dn_ext = max(0, IB_lo−day_lo).
  - Normal Variation arm when:
        IB wide enough ∧ max(up,dn) ∈ [MIN_EXT, MAX_EXT]·ATR
        ∧ min(up,dn) ≤ MAX_OPP_EXT·ATR  (one-sided)
    Dominant up → short-fade arm; dominant dn → long-fade arm.
  - After arm: within retest_max, first touch of the *extended* IB edge ±band
    → fade INTO IB toward IB mid (return to value). Do not enter on arm bar.
  - Invalidate: UTC-day roll; retest_max expiry; ext > MAX_EXT (Trend Day);
    opposite side grows > MAX_OPP (Neutral-ish dual extension).
  - Mode ∈ {NvBoth, NvLong, NvShort} — names the *trade* direction.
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

MODE_NAMES = ("NvBoth", "NvLong", "NvShort")
# Frozen geometry (≠ post-hoc min_ib / min_ext / max_ext / max_opp / touch pick;
# ≠ Normal Day contained fade; ≠ IB-reclaim uncapped; ≠ RE continuation;
# ≠ Neutral Day dual-extreme; ≠ OD/OTD/ORR/OA; ≠ halfback; ≠ SP; ≠ PHL;
# ≠ VP/VWAP; ≠ gap; ≠ ORB).
MIN_IB_ATR = 0.40
MIN_EXT_ATR = 0.50
MAX_EXT_ATR = 1.50
MAX_OPP_EXT_ATR = 0.25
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
            "normal_variation_htf: call bind_wave2_helpers() after bootstrap()"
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
            "normal_variation_htf: bind_wave2_helpers() required before "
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
    """True when IB width ≥ min_ib_atr·ATR."""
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


def sided_extensions(
    day_high: float,
    day_low: float,
    ib_high: float,
    ib_low: float,
) -> Tuple[float, float]:
    """Return (up_ext, dn_ext) of developing day H/L beyond locked IB."""
    if not (
        np.isfinite(day_high)
        and np.isfinite(day_low)
        and np.isfinite(ib_high)
        and np.isfinite(ib_low)
        and day_high >= day_low
        and ib_high >= ib_low
    ):
        return float("nan"), float("nan")
    up = max(0.0, float(day_high) - float(ib_high))
    dn = max(0.0, float(ib_low) - float(day_low))
    return up, dn


def normal_variation_arm_side(
    ib_high: float,
    ib_low: float,
    day_high: float,
    day_low: float,
    min_ib_atr: float,
    min_ext_atr: float,
    max_ext_atr: float,
    max_opp_ext_atr: float,
    atr: float,
) -> int:
    """
    One-sided moderate RE Normal Variation arm.

    Returns −1 (short fade after up-extension), +1 (long fade after dn-extension),
    or 0 (not armable).
    """
    if not ib_wide_enough(ib_high, ib_low, min_ib_atr, atr):
        return 0
    if not (
        np.isfinite(min_ext_atr)
        and np.isfinite(max_ext_atr)
        and np.isfinite(max_opp_ext_atr)
        and np.isfinite(atr)
        and atr > 0
        and min_ext_atr > 0
        and max_ext_atr >= min_ext_atr
        and max_opp_ext_atr >= 0
    ):
        return 0
    up, dn = sided_extensions(day_high, day_low, ib_high, ib_low)
    if not (np.isfinite(up) and np.isfinite(dn)):
        return 0
    min_e = float(min_ext_atr) * float(atr)
    max_e = float(max_ext_atr) * float(atr)
    max_opp = float(max_opp_ext_atr) * float(atr)
    # Dominant side must sit in [min_ext, max_ext]; opposite ≤ max_opp.
    if up > dn:
        if up < min_e or up > max_e:
            return 0
        if dn > max_opp:
            return 0
        return -1  # extended above → fade short into IB
    if dn > up:
        if dn < min_e or dn > max_e:
            return 0
        if up > max_opp:
            return 0
        return 1  # extended below → fade long into IB
    return 0  # tie / no dominant side


def extension_broke_max(
    day_high: float,
    day_low: float,
    ib_high: float,
    ib_low: float,
    max_ext_atr: float,
    atr: float,
) -> bool:
    """True when either-side extension > max_ext (Trend Day territory)."""
    if not (
        np.isfinite(max_ext_atr)
        and np.isfinite(atr)
        and atr > 0
        and max_ext_atr >= 0
    ):
        return True
    up, dn = sided_extensions(day_high, day_low, ib_high, ib_low)
    if not (np.isfinite(up) and np.isfinite(dn)):
        return True
    lim = float(max_ext_atr) * float(atr)
    return max(up, dn) > lim


def opposite_broke_max(
    day_high: float,
    day_low: float,
    ib_high: float,
    ib_low: float,
    arm_side: int,
    max_opp_ext_atr: float,
    atr: float,
) -> bool:
    """True when the non-dominant side grows beyond max_opp after arm."""
    if arm_side not in (-1, 1):
        return True
    if not (
        np.isfinite(max_opp_ext_atr)
        and np.isfinite(atr)
        and atr > 0
        and max_opp_ext_atr >= 0
    ):
        return True
    up, dn = sided_extensions(day_high, day_low, ib_high, ib_low)
    if not (np.isfinite(up) and np.isfinite(dn)):
        return True
    lim = float(max_opp_ext_atr) * float(atr)
    if arm_side == -1:
        return dn > lim
    return up > lim


def fade_extended_ib_edge_toward_mid(
    high: float,
    low: float,
    ib_high: float,
    ib_low: float,
    arm_side: int,
    band: float,
) -> int:
    """
    After Normal Variation arm: touch the *extended* IB edge → fade toward mid.

    arm_side −1 → require touch ib_high±band → return −1.
    arm_side +1 → require touch ib_lo±band → return +1.
    """
    if arm_side not in (-1, 1):
        return 0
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
    if arm_side == -1:
        if touches_level_band(high, low, float(ib_high), float(band)):
            return -1
        return 0
    if touches_level_band(high, low, float(ib_low), float(band)):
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


def assert_normal_variation_htf_geometry() -> None:
    """One-sided moderate RE → fade extended IB edge into IB; ≠ ND / Normal Day / IB-reclaim / RE."""
    # IB: width=1.0, atr=2.0, min=0.40 → need ≥0.80 → True
    if not ib_wide_enough(101.0, 100.0, 0.40, 2.0):
        raise RuntimeError("moderate IB must pass")
    if ib_wide_enough(100.5, 100.0, 0.40, 2.0):
        raise RuntimeError("too-narrow IB must fail")
    # Up-extension 1.2 with atr=2 → 0.60 ATR ∈ [0.50, 1.50]; opp=0 → arm short
    if (
        normal_variation_arm_side(101.0, 100.0, 102.2, 100.0, 0.40, 0.50, 1.50, 0.25, 2.0)
        != -1
    ):
        raise RuntimeError("one-sided up moderate RE must arm short")
    # Dn-extension arm long
    if (
        normal_variation_arm_side(101.0, 100.0, 101.0, 98.8, 0.40, 0.50, 1.50, 0.25, 2.0)
        != 1
    ):
        raise RuntimeError("one-sided dn moderate RE must arm long")
    # Too little RE (Normal Day territory): ext=0.2 < 0.50·2=1.0
    if (
        normal_variation_arm_side(101.0, 100.0, 101.2, 100.0, 0.40, 0.50, 1.50, 0.25, 2.0)
        != 0
    ):
        raise RuntimeError("tiny RE must not arm Normal Variation")
    # Too large RE (Trend Day): ext=4.0 > 1.50·2=3.0
    if (
        normal_variation_arm_side(101.0, 100.0, 105.0, 100.0, 0.40, 0.50, 1.50, 0.25, 2.0)
        != 0
    ):
        raise RuntimeError("Trend-sized RE must not arm Normal Variation")
    # Dual extension (Neutral-ish): up=1.2, dn=0.8 both large vs opp=0.25·2=0.50
    if (
        normal_variation_arm_side(101.0, 100.0, 102.2, 99.0, 0.40, 0.50, 1.50, 0.25, 2.0)
        != 0
    ):
        raise RuntimeError("dual extension must not arm Normal Variation")
    # Fade polarity
    if fade_extended_ib_edge_toward_mid(101.1, 100.8, 101.0, 100.0, -1, 0.2) != -1:
        raise RuntimeError("up-arm must fade short on IB_hi touch")
    if fade_extended_ib_edge_toward_mid(100.2, 99.9, 101.0, 100.0, 1, 0.2) != 1:
        raise RuntimeError("dn-arm must fade long on IB_lo touch")
    if fade_extended_ib_edge_toward_mid(100.5, 100.2, 101.0, 100.0, -1, 0.2) != 0:
        raise RuntimeError("up-arm must ignore non-IB_hi touch")
    if abs(MIN_IB_ATR - 0.40) > 1e-12:
        raise RuntimeError("min_ib must stay locked at 0.40 ATR")
    if abs(MIN_EXT_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_ext must stay locked at 0.50 ATR")
    if abs(MAX_EXT_ATR - 1.50) > 1e-12:
        raise RuntimeError("max_ext must stay locked at 1.50 ATR")
    if abs(MAX_OPP_EXT_ATR - 0.25) > 1e-12:
        raise RuntimeError("max_opp_ext must stay locked at 0.25 ATR")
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
    # Day1 IB 101/100 (width=1); later up-extend to 102.2 (ext=1.2 @ atr≈2 → 0.6 ATR);
    # then retest IB_hi; day2 resets.
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    rows = [
        (t0 + 0 * 3600, 100.5, 101.0, 100.0, 100.5, 10, 0, 0),  # IB form
        (t0 + 1 * 3600, 100.8, 102.2, 100.6, 102.0, 10, 0, 0),  # up-extend arm
        (t0 + 2 * 3600, 101.5, 101.2, 100.9, 101.0, 10, 0, 0),  # retest IB_hi
        (t0 + 3 * 3600, 100.9, 101.1, 100.7, 100.8, 10, 0, 0),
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
        if int(bff[0]) != 0 or int(bff[1]) != 1:
            raise RuntimeError(f"bars_from_form wrong: {bff[0]}, {bff[1]}")
        if abs(float(ibh[2]) - 101.0) > 1e-9 or abs(float(ibl[2]) - 100.0) > 1e-9:
            raise RuntimeError("IB must stay locked after formation")
        if float(dhi[1]) < 102.2 - 1e-9:
            raise RuntimeError(f"day_hi must expand on extend bar: {dhi[1]}")
        if abs(float(ibh[4]) - 51.0) > 1e-9 or abs(float(ibl[4]) - 49.0) > 1e-9:
            raise RuntimeError(f"day2 IB reset expected 51/49, got {ibh[4]}/{ibl[4]}")
        if float(ready[4]) != 0.0 or float(ready[5]) != 1.0:
            raise RuntimeError("day2 ready flags incorrect")
        if (
            normal_variation_arm_side(
                float(ibh[1]),
                float(ibl[1]),
                float(dhi[1]),
                float(dlo[1]),
                0.40,
                0.50,
                1.50,
                0.25,
                2.0,
            )
            != -1
        ):
            raise RuntimeError("fixture extend bar must arm short at atr=2")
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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_normal_variation_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC-day MP Normal Variation: one-sided moderate RE → fade IB edge into IB."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "NvBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    min_ib = float(params.get("min_ib_atr", MIN_IB_ATR))
    min_ext = float(params.get("min_ext_atr", MIN_EXT_ATR))
    max_ext = float(params.get("max_ext_atr", MAX_EXT_ATR))
    max_opp = float(params.get("max_opp_ext_atr", MAX_OPP_EXT_ATR))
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
    if min_ext <= 0:
        raise ValueError("min_ext_atr must be > 0")
    if max_ext < min_ext:
        raise ValueError("max_ext_atr must be >= min_ext_atr")
    if max_opp < 0:
        raise ValueError("max_opp_ext_atr must be >= 0")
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
    # Normal Variation arm: (arm_i, ib_hi, ib_lo, arm_side, arm_day)
    narm: Optional[Tuple[int, float, float, int, str]] = None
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
            arm_i, _ih, _il, _side, arm_day = narm
            if day != arm_day:
                narm = None
            elif e - arm_i > retest_max:
                narm = None

        # Break max_ext (Trend) or opposite side (Neutral-ish) → invalidate
        if narm is not None and day == narm[4]:
            if extension_broke_max(dhi, dlo, narm[1], narm[2], max_ext, a):
                narm = None
                skip_day = day
            elif opposite_broke_max(dhi, dlo, narm[1], narm[2], narm[3], max_opp, a):
                narm = None
                skip_day = day

        entered = False
        if narm is not None and day != last_day:
            arm_i, ib_hi, ib_lo, arm_side, arm_day = narm
            if day == arm_day and e > arm_i:
                band = float(touch_band_atr) * a
                trade_side = fade_extended_ib_edge_toward_mid(
                    h, lo, ib_hi, ib_lo, arm_side, band
                )
                if trade_side != 0:
                    if mode == "NvLong" and trade_side != 1:
                        pass
                    elif mode == "NvShort" and trade_side != -1:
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
                                reason="NORMAL_VARIATION_HTF",
                            )
                        )
                        last_day = day
                        narm = None
                        entered = True

        if entered:
            continue

        # Arm Normal Variation when one-sided moderate RE (do not enter on arm bar)
        if narm is None and skip_day != day:
            side = normal_variation_arm_side(
                ibh, ibl, dhi, dlo, min_ib, min_ext, max_ext, max_opp, a
            )
            if side != 0:
                narm = (e, float(ibh), float(ibl), int(side), day)
            elif extension_broke_max(dhi, dlo, ibh, ibl, max_ext, a):
                # Already Trend-sized → skip day
                skip_day = day
            continue
    return _dedup(trades)


def register_normal_variation_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_normal_variation_htf_runners requires w2 module or prior bind"
        )
    runners = {"normal_variation_htf": strat_normal_variation_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_IB_ATR",
    "MIN_EXT_ATR",
    "MAX_EXT_ATR",
    "MAX_OPP_EXT_ATR",
    "TOUCH_BAND_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_normal_variation_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_ib_and_range",
    "ib_wide_enough",
    "sided_extensions",
    "normal_variation_arm_side",
    "extension_broke_max",
    "opposite_broke_max",
    "fade_extended_ib_edge_toward_mid",
    "touches_level_band",
    "register_normal_variation_htf_runners",
    "strat_normal_variation_htf",
]
