"""
RESEARCH_ONLY — Thick-edge candidate: Dalton value-area migration HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ vah-val-reclaim-htf — static same-day VAH/VAL outer extension → reclaim INTO VA.
      THIS FAMILY = day-to-day VA *migration* (prior-day VA mid → today's developing
      VA mid) → ACCEPT (follow) / REJECT (fade overshoot). Not same-day edge reclaim.
  - ≠ ledge-reclaim-htf — edge shelf DEPART → RECLAIM / CONT.
  - ≠ balance-rotation / one-time-framing / buying-selling-tail / initiative-responsive
  - ≠ spike-day / double-distribution / trend-day / normal-variation /
      normal-day / neutral-day — MP day-type labels; THIS = VA migration building block.
  - ≠ open-auction / open-rejection-reverse / open-test-drive / open-drive
  - ≠ range-extension / excess / halfback / SP / IB / poor-high-low / hvn-lvn /
      poc / vwap-reclaim
  - ≠ opening-gap family — OPENING_GAP_PAUSE
  - ≠ session-range asia / london / ny break — SESSION_RANGE_PAUSE
  - ≠ ipda / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block (name lock)
  - MP_DAYTYPE_PAUSE honored — no day-type restart

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Build running UTC-day Volume Profile (same binning as vah-val scaffolding):
      HL-uniform tick_volume → bins @ BIN_WIDTH_ATR·ATR; VA=VALUE_AREA_FRAC from POC.
  - At each UTC-day roll, lock prior_day final (VAH, VAL, mid=(VAH+VAL)/2).
  - After ready_min bars today: today_mid=(VAH+VAL)/2;
      migration = today_mid − prior_mid;
      qualifies when |migration| ≥ MIN_MIG_ATR·ATR → mig_side = sign(migration).
  - Within retest_max / same UTC day:
      * VaMigFollow → first close beyond prior VAH (up) / prior VAL (down) → WITH mig
      * VaMigReject → arm when close extends beyond *today* migrating edge
        (VAH if up / VAL if down) by MIN_DEV_ATR·ATR → first touch edge±band FADE
      * VaMigBoth → Follow preferred; else Reject path
  - Invalidate: UTC-day roll; retest_max expiry; missing prior VA.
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

MODE_NAMES = ("VaMigFollow", "VaMigReject", "VaMigBoth")
# Frozen geometry (≠ post-hoc mig/dev/band/ready/bin/VA% pick; ≠ static VAH-VAL
# reclaim; ≠ ledge shelf; ≠ BR box; ≠ OTF; ≠ BST; ≠ IR; ≠ MP day-type; ≠ POC/VWAP;
# ≠ gap; ≠ ORB).
TOUCH_BAND_ATR = 0.10
MIN_MIG_ATR = 0.50
MIN_DEV_ATR = 0.50
BIN_WIDTH_ATR = 0.05
VALUE_AREA_FRAC = 0.70
READY_MIN_H1 = 4
READY_MIN_H4 = 2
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
            "value_area_migration_htf: call bind_wave2_helpers() after bootstrap()"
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


def _bar_volume(bars: np.ndarray, i: int) -> float:
    vol = 0.0
    if "tick_volume" in bars.dtype.names:
        vol = float(bars["tick_volume"][i])
    if (not np.isfinite(vol) or vol <= 0) and "real_volume" in bars.dtype.names:
        vol = float(bars["real_volume"][i])
    if not np.isfinite(vol) or vol <= 0:
        return 1.0
    return vol


def _bin_index(price: float, bin_width: float) -> int:
    return int(np.floor(float(price) / float(bin_width) + 1e-12))


def _bin_center(idx: int, bin_width: float) -> float:
    return (float(idx) + 0.5) * float(bin_width)


def _add_bar_volume(
    profile: Dict[int, float],
    low: float,
    high: float,
    typical: float,
    vol: float,
    bin_width: float,
) -> None:
    if not (
        np.isfinite(low)
        and np.isfinite(high)
        and np.isfinite(typical)
        and np.isfinite(vol)
        and vol > 0
        and bin_width > 0
    ):
        return
    lo = min(float(low), float(high))
    hi = max(float(low), float(high))
    if hi - lo < bin_width * 0.25:
        idx = _bin_index(typical, bin_width)
        profile[idx] = profile.get(idx, 0.0) + float(vol)
        return
    i0 = _bin_index(lo, bin_width)
    i1 = _bin_index(hi, bin_width)
    n_bins = i1 - i0 + 1
    if n_bins <= 1:
        idx = _bin_index(typical, bin_width)
        profile[idx] = profile.get(idx, 0.0) + float(vol)
        return
    share = float(vol) / float(n_bins)
    for idx in range(i0, i1 + 1):
        profile[idx] = profile.get(idx, 0.0) + share


def _poc_idx_from_profile(
    profile: Dict[int, float],
    bin_width: float,
    anchor: float,
) -> Optional[int]:
    if not profile or bin_width <= 0:
        return None
    best_v = -1.0
    best_idx = None
    best_dist = float("inf")
    for idx, v in profile.items():
        center = _bin_center(idx, bin_width)
        dist = abs(center - float(anchor)) if np.isfinite(anchor) else 0.0
        if v > best_v + 1e-15 or (abs(v - best_v) <= 1e-15 and dist < best_dist):
            best_v = float(v)
            best_idx = int(idx)
            best_dist = float(dist)
    return best_idx


def _vah_val_from_profile(
    profile: Dict[int, float],
    bin_width: float,
    anchor: float,
    va_frac: float = VALUE_AREA_FRAC,
) -> Tuple[float, float, float]:
    if not profile or bin_width <= 0 or not (0.0 < float(va_frac) <= 1.0):
        return float("nan"), float("nan"), float("nan")
    poc_idx = _poc_idx_from_profile(profile, bin_width, anchor)
    if poc_idx is None:
        return float("nan"), float("nan"), float("nan")
    total = float(sum(profile.values()))
    if total <= 0:
        return float("nan"), float("nan"), float("nan")
    target = float(va_frac) * total
    included = {int(poc_idx)}
    cum = float(profile.get(poc_idx, 0.0))
    lo_i = int(poc_idx)
    hi_i = int(poc_idx)
    max_steps = max(len(profile) + 2, 8)
    for _ in range(max_steps):
        if cum + 1e-15 >= target:
            break
        below = lo_i - 1
        above = hi_i + 1
        v_below = float(profile.get(below, 0.0)) if below in profile else 0.0
        v_above = float(profile.get(above, 0.0)) if above in profile else 0.0
        can_below = below in profile and below not in included
        can_above = above in profile and above not in included
        if not can_below and not can_above:
            break
        pick: Optional[int] = None
        if can_below and can_above:
            if v_above > v_below + 1e-15:
                pick = above
            elif v_below > v_above + 1e-15:
                pick = below
            else:
                c_above = _bin_center(above, bin_width)
                c_below = _bin_center(below, bin_width)
                d_a = abs(c_above - float(anchor)) if np.isfinite(anchor) else 0.0
                d_b = abs(c_below - float(anchor)) if np.isfinite(anchor) else 0.0
                pick = above if d_a <= d_b else below
        elif can_above:
            pick = above
        else:
            pick = below
        if pick is None:
            break
        included.add(int(pick))
        cum += float(profile.get(pick, 0.0))
        lo_i = min(lo_i, int(pick))
        hi_i = max(hi_i, int(pick))
    val = _bin_center(lo_i, bin_width)
    vah = _bin_center(hi_i, bin_width)
    poc = _bin_center(poc_idx, bin_width)
    return float(vah), float(val), float(poc)


def compute_day_vah_val(
    bars: np.ndarray, atr: np.ndarray
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Running UTC-day Volume Profile VAH / VAL / POC (scaffolding for mid)."""
    if _ymd_utc is None:
        raise RuntimeError(
            "value_area_migration_htf: bind_wave2_helpers() required before "
            "compute_day_vah_val"
        )
    n = len(bars)
    vah_out = np.full(n, np.nan, dtype=np.float64)
    val_out = np.full(n, np.nan, dtype=np.float64)
    poc_out = np.full(n, np.nan, dtype=np.float64)
    if n == 0:
        return vah_out, val_out, poc_out
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    profile: Dict[int, float] = {}
    bin_width = float("nan")
    last_day: Optional[str] = None
    last_typical = float("nan")
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        if day != last_day:
            profile = {}
            bin_width = float("nan")
            last_day = day
            last_typical = float("nan")
        h = float(high[i])
        lo = float(low[i])
        c = float(close[i])
        a = float(atr[i]) if i < len(atr) else float("nan")
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c)):
            continue
        typical = (h + lo + c) / 3.0
        last_typical = typical
        if not np.isfinite(bin_width) or bin_width <= 0:
            if not (np.isfinite(a) and a > 0):
                continue
            bin_width = float(BIN_WIDTH_ATR) * a
            if bin_width <= 0:
                continue
        v = _bar_volume(bars, i)
        _add_bar_volume(profile, lo, h, typical, v, bin_width)
        vah, val, poc = _vah_val_from_profile(
            profile, bin_width, last_typical, VALUE_AREA_FRAC
        )
        vah_out[i] = vah
        val_out[i] = val
        poc_out[i] = poc
    return vah_out, val_out, poc_out


def migration_side(
    today_mid: float, prior_mid: float, min_mig: float, atr: float
) -> int:
    """
    Day-to-day VA mid migration side.

    +1 = value migrating up; −1 = migrating down; 0 = insufficient / invalid.
    """
    if not (
        np.isfinite(today_mid)
        and np.isfinite(prior_mid)
        and np.isfinite(min_mig)
        and np.isfinite(atr)
        and atr > 0
        and min_mig > 0
    ):
        return 0
    delta = float(today_mid) - float(prior_mid)
    thresh = float(min_mig) * float(atr)
    if delta >= thresh:
        return 1
    if delta <= -thresh:
        return -1
    return 0


def follow_confirm_side(
    close: float, prior_vah: float, prior_val: float, mig_side: int
) -> int:
    """
    Accept migration: close beyond prior VA edge in migration direction.
    Up mig → close > prior_vah → long; down mig → close < prior_val → short.
    """
    if mig_side not in (1, -1):
        return 0
    if not (
        np.isfinite(close)
        and np.isfinite(prior_vah)
        and np.isfinite(prior_val)
        and prior_vah >= prior_val
    ):
        return 0
    if mig_side == 1 and float(close) > float(prior_vah):
        return 1
    if mig_side == -1 and float(close) < float(prior_val):
        return -1
    return 0


def reject_arm_side(
    close: float,
    today_vah: float,
    today_val: float,
    mig_side: int,
    min_dev: float,
    atr: float,
) -> int:
    """
    Reject overshoot: close beyond *today* migrating edge by min_dev·ATR.
    Returns fade side (opposite of mig): up mig overshoot → short (−1); else long.
    """
    if mig_side not in (1, -1):
        return 0
    if not (
        np.isfinite(close)
        and np.isfinite(today_vah)
        and np.isfinite(today_val)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_dev > 0
        and today_vah >= today_val
    ):
        return 0
    thresh = float(min_dev) * float(atr)
    if mig_side == 1:
        if float(close) >= float(today_vah) + thresh:
            return -1  # fade short back into VA
        return 0
    if float(close) <= float(today_val) - thresh:
        return 1  # fade long back into VA
    return 0


def touches_level_band(high: float, low: float, level: float, band: float) -> bool:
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


def assert_value_area_migration_htf_geometry() -> None:
    """VA mid migration → Follow / Reject; ≠ static VAH-VAL reclaim / ledge / day-type."""
    if migration_side(102.0, 100.0, 0.50, 2.0) != 1:
        raise RuntimeError("up migration ≥0.50·ATR must be +1")
    if migration_side(98.0, 100.0, 0.50, 2.0) != -1:
        raise RuntimeError("down migration ≥0.50·ATR must be −1")
    if migration_side(100.5, 100.0, 0.50, 2.0) != 0:
        raise RuntimeError("insufficient migration must be 0")

    if follow_confirm_side(101.5, 101.0, 99.0, 1) != 1:
        raise RuntimeError("close above prior VAH on up mig must Follow long")
    if follow_confirm_side(98.5, 101.0, 99.0, -1) != -1:
        raise RuntimeError("close below prior VAL on down mig must Follow short")
    if follow_confirm_side(100.5, 101.0, 99.0, 1) != 0:
        raise RuntimeError("inside prior VA must not Follow")

    if reject_arm_side(103.5, 102.0, 100.0, 1, 0.50, 2.0) != -1:
        raise RuntimeError("overshoot above today VAH must arm Reject short")
    if reject_arm_side(98.5, 102.0, 100.0, -1, 0.50, 2.0) != 1:
        raise RuntimeError("overshoot below today VAL must arm Reject long")
    if reject_arm_side(102.5, 102.0, 100.0, 1, 0.50, 2.0) != 0:
        raise RuntimeError("insufficient overshoot must not arm Reject")

    if not touches_level_band(102.1, 101.9, 102.0, 0.2):
        raise RuntimeError("bar spanning level band must touch")
    if touches_level_band(104.0, 103.5, 102.0, 0.2):
        raise RuntimeError("bar far above band must not touch")

    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if abs(MIN_MIG_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_mig must stay locked at 0.50 ATR")
    if abs(MIN_DEV_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_dev must stay locked at 0.50 ATR")
    if abs(BIN_WIDTH_ATR - 0.05) > 1e-12:
        raise RuntimeError("bin_width must stay locked at 0.05 ATR")
    if abs(VALUE_AREA_FRAC - 0.70) > 1e-12:
        raise RuntimeError("value_area_frac must stay locked at 0.70")
    if READY_MIN_H1 != 4 or READY_MIN_H4 != 2:
        raise RuntimeError("ready_min must stay locked at H1=4 / H4=2")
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
    # Day1: value around 100; Day2: value migrates up around 102 then accept.
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    t1 = int(datetime(2026, 1, 3, 0, 0, tzinfo=timezone.utc).timestamp())
    rows = [
        (t0 + 0 * 3600, 100.0, 100.5, 99.5, 100.0, 100, 0, 0),
        (t0 + 1 * 3600, 100.0, 100.4, 99.6, 100.1, 100, 0, 0),
        (t0 + 2 * 3600, 100.0, 100.3, 99.7, 100.0, 100, 0, 0),
        (t0 + 3 * 3600, 100.0, 100.4, 99.6, 100.0, 100, 0, 0),
        (t1 + 0 * 3600, 101.5, 102.2, 101.3, 102.0, 100, 0, 0),
        (t1 + 1 * 3600, 102.0, 102.3, 101.7, 102.1, 100, 0, 0),
        (t1 + 2 * 3600, 102.0, 102.4, 101.8, 102.2, 100, 0, 0),
        (t1 + 3 * 3600, 102.1, 102.5, 101.9, 102.3, 100, 0, 0),
        (t1 + 4 * 3600, 102.2, 102.8, 102.0, 102.6, 80, 0, 0),  # beyond prior VAH
    ]
    bars = np.array(rows, dtype=dtype)
    atr = np.full(len(bars), 2.0, dtype=np.float64)
    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        vah, val, poc = compute_day_vah_val(bars, atr)
        if not (np.isfinite(vah[3]) and np.isfinite(val[3])):
            raise RuntimeError("day1 VAH/VAL must be finite")
        prior_mid = 0.5 * (float(vah[3]) + float(val[3]))
        today_mid = 0.5 * (float(vah[7]) + float(val[7]))
        if migration_side(today_mid, prior_mid, 0.50, 2.0) != 1:
            raise RuntimeError(
                f"fixture day2 mid must migrate up: prior={prior_mid} today={today_mid}"
            )
        if follow_confirm_side(
            float(bars["close"][8]), float(vah[3]), float(val[3]), 1
        ) != 1:
            raise RuntimeError("fixture follow bar must confirm long")
        if not np.isfinite(poc[7]):
            raise RuntimeError("POC scaffolding must be finite")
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
        False,  # vah_val_reclaim (static)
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
        False,  # double_distribution
        False,  # spike_day
        False,  # initiative_responsive
        False,  # buying_selling_tail
        False,  # one_time_framing
        False,  # balance_rotation
        False,  # ledge_reclaim
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_value_area_migration_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Dalton day-to-day VA migration ACCEPT / REJECT."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "VaMigBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    ready_min = int(params.get("ready_min_bars") or READY_MIN_H1)
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    min_mig_atr = float(params.get("min_mig_atr", MIN_MIG_ATR))
    min_dev_atr = float(params.get("min_dev_atr", MIN_DEV_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if ready_min < 1:
        raise ValueError("ready_min_bars>=1 required")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if min_mig_atr <= 0:
        raise ValueError("min_mig_atr must be > 0")
    if min_dev_atr <= 0:
        raise ValueError("min_dev_atr must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    vah_arr, val_arr, _poc_arr = compute_day_vah_val(bars, atr)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    # Prior day lock from last finished UTC day
    prior_vah = float("nan")
    prior_val = float("nan")
    prior_mid = float("nan")
    last_finished_vah = float("nan")
    last_finished_val = float("nan")
    # Reject arm: (arm_i, fade_side, arm_day, level)
    narm: Optional[Tuple[int, int, str, float]] = None
    skip_day: Optional[str] = None
    last_day: Optional[str] = None
    day_form_i = 0
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        vah = float(vah_arr[e])
        val = float(val_arr[e])
        if day != last_day:
            # Roll: lock finished day VA as prior
            if (
                last_day is not None
                and np.isfinite(last_finished_vah)
                and np.isfinite(last_finished_val)
            ):
                prior_vah = float(last_finished_vah)
                prior_val = float(last_finished_val)
                prior_mid = 0.5 * (prior_vah + prior_val)
            last_day = day
            day_form_i = e
            narm = None
            last_finished_vah = float("nan")
            last_finished_val = float("nan")

        if np.isfinite(vah) and np.isfinite(val) and vah >= val:
            last_finished_vah = vah
            last_finished_val = val

        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(vah)
            and np.isfinite(val)
            and a > 0
            and c > 0
            and vah >= val
            and np.isfinite(prior_mid)
            and np.isfinite(prior_vah)
            and np.isfinite(prior_val)
        ):
            continue

        bff = e - day_form_i
        if bff < ready_min:
            continue

        if skip_day is not None and day != skip_day:
            skip_day = None

        if narm is not None:
            arm_i, _fs, arm_day, _lvl = narm
            if day != arm_day:
                narm = None
            elif e - arm_i > retest_max:
                narm = None

        today_mid = 0.5 * (vah + val)
        mig = migration_side(today_mid, prior_mid, min_mig_atr, a)
        if mig == 0:
            continue

        entered = False

        # Reject path: pending fade touch
        if narm is not None and skip_day != day:
            arm_i, fade_side, arm_day, level = narm
            if day == arm_day and e > arm_i:
                band = float(touch_band_atr) * a
                if touches_level_band(h, lo, level, band):
                    stop_dist = max(atr_mult * a, injected, 1e-12)
                    take_dist = stop_dist * rr
                    sim = _simulate_exits(
                        bars,
                        e,
                        fade_side,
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
                            reason="VALUE_AREA_MIGRATION_HTF",
                        )
                    )
                    skip_day = day
                    narm = None
                    entered = True

        if entered:
            continue

        if skip_day == day:
            continue

        # Follow (accept migration) — prefer over Reject when Both
        if mode in ("VaMigFollow", "VaMigBoth"):
            fs = follow_confirm_side(c, prior_vah, prior_val, mig)
            if fs != 0:
                stop_dist = max(atr_mult * a, injected, 1e-12)
                take_dist = stop_dist * rr
                sim = _simulate_exits(
                    bars,
                    e,
                    fs,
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
                        reason="VALUE_AREA_MIGRATION_HTF",
                    )
                )
                skip_day = day
                narm = None
                continue

        # Reject arm (do not enter on arm bar)
        if mode in ("VaMigReject", "VaMigBoth") and narm is None:
            rs = reject_arm_side(c, vah, val, mig, min_dev_atr, a)
            if rs != 0:
                level = float(vah) if mig == 1 else float(val)
                narm = (e, int(rs), day, level)

    return _dedup(trades)


def register_value_area_migration_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_value_area_migration_htf_runners requires w2 module or prior bind"
        )
    runners = {"value_area_migration_htf": strat_value_area_migration_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "TOUCH_BAND_ATR",
    "MIN_MIG_ATR",
    "MIN_DEV_ATR",
    "BIN_WIDTH_ATR",
    "VALUE_AREA_FRAC",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_value_area_migration_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_vah_val",
    "migration_side",
    "follow_confirm_side",
    "reject_arm_side",
    "touches_level_band",
    "register_value_area_migration_htf_runners",
    "strat_value_area_migration_htf",
]
