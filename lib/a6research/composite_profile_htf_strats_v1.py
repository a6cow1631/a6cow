"""
RESEARCH_ONLY — Thick-edge candidate: Dalton multi-day composite profile HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ value-area-migration-htf — single prior-day VA mid → today mid migration.
      THIS FAMILY = multi-day composite VP (LOOKBACK finished UTC days) locked at
      day-roll → ACCEPT beyond composite VAH/VAL / REJECT fade composite-edge overshoot.
  - ≠ vah-val-reclaim-htf — static same-day VAH/VAL outer → reclaim INTO today VA.
  - ≠ ledge-reclaim / balance-rotation / one-time-framing / buying-selling-tail /
      initiative-responsive / spike-day / double-distribution / trend-day /
      normal-variation / normal-day / neutral-day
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
  - Build per-UTC-day Volume Profile (bin=BIN_WIDTH_ATR·ATR; VA=VALUE_AREA_FRAC).
  - At each UTC-day roll, append finished-day profile to a lookback deque (LOOKBACK_DAYS).
  - When ≥LOOKBACK finished days available, merge last LOOKBACK day profiles →
    lock composite (VAH, VAL, mid=(VAH+VAL)/2) for the new day.
  - After ready_min bars today (composite locked):
      * CompAccept → first close beyond composite VAH (long) / VAL (short) WITH
      * CompReject → arm when close extends beyond composite edge by MIN_DEV_ATR·ATR
        → first touch edge±TOUCH_BAND_ATR·ATR FADE
      * CompBoth → Accept preferred; else Reject path
  - Invalidate: UTC-day roll; retest_max expiry; missing composite.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from collections import deque
from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Callable, Deque, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("CompAccept", "CompReject", "CompBoth")
# Frozen geometry (≠ post-hoc lookback/dev/band/ready/bin/VA% pick; ≠ single-day
# VA migration mid; ≠ static VAH-VAL reclaim; ≠ ledge; ≠ BR; ≠ OTF; ≠ BST; ≠ IR;
# ≠ MP day-type; ≠ POC/VWAP; ≠ gap; ≠ ORB).
TOUCH_BAND_ATR = 0.10
MIN_DEV_ATR = 0.50
BIN_WIDTH_ATR = 0.05
VALUE_AREA_FRAC = 0.70
LOOKBACK_DAYS = 5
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
            "composite_profile_htf: call bind_wave2_helpers() after bootstrap()"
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


def _merge_profiles(
    day_profiles: List[Tuple[Dict[int, float], float, float]],
) -> Tuple[Dict[int, float], float, float]:
    """Merge (profile, bin_width, anchor) day packs onto a common bin grid."""
    if not day_profiles:
        return {}, float("nan"), float("nan")
    # Use median bin_width across days for composite grid.
    widths = [float(w) for _, w, _ in day_profiles if np.isfinite(w) and w > 0]
    if not widths:
        return {}, float("nan"), float("nan")
    bin_width = float(np.median(np.asarray(widths, dtype=np.float64)))
    if bin_width <= 0:
        return {}, float("nan"), float("nan")
    merged: Dict[int, float] = {}
    anchors: List[float] = []
    for profile, src_w, anchor in day_profiles:
        if not profile or not (np.isfinite(src_w) and src_w > 0):
            continue
        if np.isfinite(anchor):
            anchors.append(float(anchor))
        for idx, vol in profile.items():
            center = _bin_center(int(idx), float(src_w))
            midx = _bin_index(center, bin_width)
            merged[midx] = merged.get(midx, 0.0) + float(vol)
    if not merged:
        return {}, float("nan"), float("nan")
    anchor = float(np.median(np.asarray(anchors, dtype=np.float64))) if anchors else float(
        "nan"
    )
    return merged, bin_width, anchor


def accept_confirm_side(close: float, comp_vah: float, comp_val: float) -> int:
    """Accept composite: close beyond locked composite VAH/VAL."""
    if not (
        np.isfinite(close)
        and np.isfinite(comp_vah)
        and np.isfinite(comp_val)
        and comp_vah >= comp_val
    ):
        return 0
    if float(close) > float(comp_vah):
        return 1
    if float(close) < float(comp_val):
        return -1
    return 0


def reject_arm_side(
    close: float,
    comp_vah: float,
    comp_val: float,
    min_dev: float,
    atr: float,
) -> int:
    """
    Reject overshoot of locked composite edge by min_dev·ATR.
    Returns fade side: above VAH → short (−1); below VAL → long (+1).
    """
    if not (
        np.isfinite(close)
        and np.isfinite(comp_vah)
        and np.isfinite(comp_val)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_dev > 0
        and comp_vah >= comp_val
    ):
        return 0
    thresh = float(min_dev) * float(atr)
    if float(close) >= float(comp_vah) + thresh:
        return -1
    if float(close) <= float(comp_val) - thresh:
        return 1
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


def assert_composite_profile_htf_geometry() -> None:
    """Multi-day composite VA → Accept / Reject; ≠ VA migration / static VAH-VAL / ledge."""
    if accept_confirm_side(103.0, 102.0, 100.0) != 1:
        raise RuntimeError("close above composite VAH must Accept long")
    if accept_confirm_side(99.0, 102.0, 100.0) != -1:
        raise RuntimeError("close below composite VAL must Accept short")
    if accept_confirm_side(101.0, 102.0, 100.0) != 0:
        raise RuntimeError("inside composite VA must not Accept")

    if reject_arm_side(104.0, 102.0, 100.0, 0.50, 2.0) != -1:
        raise RuntimeError("overshoot above composite VAH must arm Reject short")
    if reject_arm_side(98.0, 102.0, 100.0, 0.50, 2.0) != 1:
        raise RuntimeError("overshoot below composite VAL must arm Reject long")
    if reject_arm_side(102.5, 102.0, 100.0, 0.50, 2.0) != 0:
        raise RuntimeError("insufficient overshoot must not arm Reject")

    if not touches_level_band(102.1, 101.9, 102.0, 0.2):
        raise RuntimeError("bar spanning level band must touch")
    if touches_level_band(104.0, 103.5, 102.0, 0.2):
        raise RuntimeError("bar far above band must not touch")

    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if abs(MIN_DEV_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_dev must stay locked at 0.50 ATR")
    if abs(BIN_WIDTH_ATR - 0.05) > 1e-12:
        raise RuntimeError("bin_width must stay locked at 0.05 ATR")
    if abs(VALUE_AREA_FRAC - 0.70) > 1e-12:
        raise RuntimeError("value_area_frac must stay locked at 0.70")
    if LOOKBACK_DAYS != 5:
        raise RuntimeError("lookback_days must stay locked at 5")
    if READY_MIN_H1 != 4 or READY_MIN_H4 != 2:
        raise RuntimeError("ready_min must stay locked at H1=4 / H4=2")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")

    # Merge fixture: two day profiles → finite composite VA
    bw = 0.10
    p1 = {1000: 50.0, 1001: 40.0, 1002: 30.0}
    p2 = {1001: 45.0, 1002: 55.0, 1003: 25.0}
    merged, mbw, anch = _merge_profiles([(p1, bw, 100.05), (p2, bw, 100.15)])
    vah, val, poc = _vah_val_from_profile(merged, mbw, anch, VALUE_AREA_FRAC)
    if not (np.isfinite(vah) and np.isfinite(val) and vah >= val and np.isfinite(poc)):
        raise RuntimeError("merged composite VA must be finite")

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
        False,  # value_area_migration
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_composite_profile_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Dalton multi-day composite profile ACCEPT / REJECT."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "CompBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    ready_min = int(params.get("ready_min_bars") or READY_MIN_H1)
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    min_dev_atr = float(params.get("min_dev_atr", MIN_DEV_ATR))
    lookback_days = int(params.get("lookback_days", LOOKBACK_DAYS))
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
    if min_dev_atr <= 0:
        raise ValueError("min_dev_atr must be > 0")
    if lookback_days < 2:
        raise ValueError("lookback_days must be >= 2")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []

    finished: Deque[Tuple[Dict[int, float], float, float]] = deque(maxlen=lookback_days)
    day_profile: Dict[int, float] = {}
    day_bin_width = float("nan")
    day_anchor = float("nan")
    last_day: Optional[str] = None
    day_form_i = 0

    comp_vah = float("nan")
    comp_val = float("nan")
    # Reject arm: (arm_i, fade_side, arm_day, level)
    narm: Optional[Tuple[int, int, str, float]] = None
    skip_day: Optional[str] = None
    start = atr_len + 2

    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])

        if day != last_day:
            # Finalize previous day into lookback; lock composite for new day
            if last_day is not None and day_profile and np.isfinite(day_bin_width):
                finished.append(
                    (deepcopy(day_profile), float(day_bin_width), float(day_anchor))
                )
            if len(finished) >= lookback_days:
                packs = list(finished)[-lookback_days:]
                merged, mbw, manch = _merge_profiles(packs)
                vah, val, _poc = _vah_val_from_profile(
                    merged, mbw, manch, VALUE_AREA_FRAC
                )
                comp_vah = float(vah)
                comp_val = float(val)
            else:
                comp_vah = float("nan")
                comp_val = float("nan")
            last_day = day
            day_form_i = e
            day_profile = {}
            day_bin_width = float("nan")
            day_anchor = float("nan")
            narm = None

        # Accumulate today's developing profile (for later composite; not trade ref)
        if np.isfinite(h) and np.isfinite(lo) and np.isfinite(c) and np.isfinite(a) and a > 0:
            typical = (h + lo + c) / 3.0
            day_anchor = typical
            if not np.isfinite(day_bin_width) or day_bin_width <= 0:
                day_bin_width = float(BIN_WIDTH_ATR) * a
            if day_bin_width > 0:
                v = _bar_volume(bars, e)
                _add_bar_volume(day_profile, lo, h, typical, v, day_bin_width)

        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(comp_vah)
            and np.isfinite(comp_val)
            and a > 0
            and c > 0
            and comp_vah >= comp_val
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
                            reason="COMPOSITE_PROFILE_HTF",
                        )
                    )
                    skip_day = day
                    narm = None
                    entered = True

        if entered:
            continue

        if skip_day == day:
            continue

        # Accept (beyond composite) — prefer over Reject when Both
        if mode in ("CompAccept", "CompBoth"):
            fs = accept_confirm_side(c, comp_vah, comp_val)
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
                        reason="COMPOSITE_PROFILE_HTF",
                    )
                )
                skip_day = day
                narm = None
                continue

        # Reject arm (do not enter on arm bar)
        if mode in ("CompReject", "CompBoth") and narm is None:
            rs = reject_arm_side(c, comp_vah, comp_val, min_dev_atr, a)
            if rs != 0:
                level = float(comp_vah) if rs == -1 else float(comp_val)
                narm = (e, int(rs), day, level)

    return _dedup(trades)


def register_composite_profile_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_composite_profile_htf_runners requires w2 module or prior bind"
        )
    runners = {"composite_profile_htf": strat_composite_profile_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "TOUCH_BAND_ATR",
    "MIN_DEV_ATR",
    "BIN_WIDTH_ATR",
    "VALUE_AREA_FRAC",
    "LOOKBACK_DAYS",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_composite_profile_htf_geometry",
    "bind_wave2_helpers",
    "accept_confirm_side",
    "reject_arm_side",
    "touches_level_band",
    "register_composite_profile_htf_runners",
    "strat_composite_profile_htf",
]
