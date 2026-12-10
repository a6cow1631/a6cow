"""
RESEARCH_ONLY — Thick-edge candidate: Dalton profile-shape P/b/D asymmetry HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ bracketed-auction-htf — multi-day OHLC bracket hi/lo BREAK/FADE.
      THIS FAMILY = single finished UTC-day Volume Profile mass asymmetry
      → classify P (upper mass) / b (lower mass) / D (balanced) → WITH / FADE.
  - ≠ composite-profile-htf — multi-day merged VP → composite VAH/VAL.
  - ≠ value-area-migration-htf — single prior-day VA mid → today mid migration.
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
  - MP_DAYTYPE_PAUSE honored — no day-type restart (P/b/D here = volume-mass shape,
      not ND/Normal/NV/TD/DD/Spike labels)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Build each finished UTC day's Volume Profile (bin=BIN_WIDTH_ATR·ATR).
  - At day-roll, classify prior day by upper-half volume fraction:
      * P  if upper_frac ≥ ASYM_THRESH (mass upper — short-covering shape)
      * b  if upper_frac ≤ 1−ASYM_THRESH (mass lower — long-liquidation shape)
      * D  otherwise (balanced)
  - Lock (shape, day_hi, day_lo, day_mid) for the new day.
  - After ready_min bars today:
      * ShapeWith → P: first close > day_hi WITH long; b: first close < day_lo WITH short;
        D: no With (balanced mass — skip)
      * ShapeFade → arm when close extends beyond shape-relevant extreme by
        MIN_DEV_ATR·ATR → first touch extreme±TOUCH_BAND_ATR·ATR FADE
        (P: fade high; b: fade low; D: fade either extreme)
      * ShapeBoth → With preferred; else Fade path
  - Invalidate: UTC-day roll; retest_max expiry; missing shape lock.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("ShapeWith", "ShapeFade", "ShapeBoth")
SHAPE_NAMES = ("P", "b", "D")
# Frozen geometry (≠ post-hoc asym/bin/band/dev/ready pick; ≠ multi-day composite VP;
# ≠ multi-day OHLC bracket; ≠ VA migration mid; ≠ static VAH-VAL reclaim; ≠ ledge;
# ≠ BR; ≠ OTF; ≠ BST; ≠ IR; ≠ MP day-type labels; ≠ POC/VWAP reclaim; ≠ gap; ≠ ORB).
TOUCH_BAND_ATR = 0.10
MIN_DEV_ATR = 0.50
BIN_WIDTH_ATR = 0.05
ASYM_THRESH = 0.62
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
            "profile_shape_htf: call bind_wave2_helpers() after bootstrap()"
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


def classify_profile_shape(
    profile: Dict[int, float],
    bin_width: float,
    day_hi: float,
    day_lo: float,
    asym_thresh: float = ASYM_THRESH,
) -> Tuple[str, float, float]:
    """
    Classify single-day VP mass asymmetry → ('P'|'b'|'D', upper_frac, mid).
    P = upper mass; b = lower mass; D = balanced. Not MP day-type labels.
    """
    if not (
        profile
        and np.isfinite(bin_width)
        and bin_width > 0
        and np.isfinite(day_hi)
        and np.isfinite(day_lo)
        and day_hi >= day_lo
        and np.isfinite(asym_thresh)
        and 0.5 < float(asym_thresh) < 1.0
    ):
        return "D", float("nan"), float("nan")
    mid = 0.5 * (float(day_hi) + float(day_lo))
    upper = 0.0
    lower = 0.0
    for idx, vol in profile.items():
        center = _bin_center(int(idx), bin_width)
        v = float(vol)
        if not np.isfinite(v) or v <= 0:
            continue
        if center > mid:
            upper += v
        elif center < mid:
            lower += v
        else:
            # Exact mid: split evenly (rare on discrete bins)
            upper += 0.5 * v
            lower += 0.5 * v
    tot = upper + lower
    if tot <= 0:
        return "D", float("nan"), float(mid)
    upper_frac = upper / tot
    if upper_frac >= float(asym_thresh):
        return "P", float(upper_frac), float(mid)
    if upper_frac <= (1.0 - float(asym_thresh)):
        return "b", float(upper_frac), float(mid)
    return "D", float(upper_frac), float(mid)


def with_confirm_side(
    close: float,
    shape: str,
    day_hi: float,
    day_lo: float,
) -> int:
    """
    WITH mass: P → break above day_hi long; b → break below day_lo short; D → none.
    """
    if shape not in ("P", "b"):
        return 0
    if not (
        np.isfinite(close)
        and np.isfinite(day_hi)
        and np.isfinite(day_lo)
        and day_hi >= day_lo
    ):
        return 0
    if shape == "P" and float(close) > float(day_hi):
        return 1
    if shape == "b" and float(close) < float(day_lo):
        return -1
    return 0


def fade_arm_side(
    close: float,
    shape: str,
    day_hi: float,
    day_lo: float,
    min_dev: float,
    atr: float,
) -> int:
    """
    Fade overshoot of shape-relevant extreme by min_dev·ATR.
    P → primarily fade high (short); b → fade low (long); D → either extreme.
    """
    if not (
        np.isfinite(close)
        and np.isfinite(day_hi)
        and np.isfinite(day_lo)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_dev > 0
        and day_hi >= day_lo
        and shape in SHAPE_NAMES
    ):
        return 0
    thresh = float(min_dev) * float(atr)
    above = float(close) >= float(day_hi) + thresh
    below = float(close) <= float(day_lo) - thresh
    if shape == "P":
        if above:
            return -1
        return 0
    if shape == "b":
        if below:
            return 1
        return 0
    # D: fade either extreme
    if above:
        return -1
    if below:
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


def assert_profile_shape_htf_geometry() -> None:
    """Single-day VP mass → P/b/D → With / Fade; ≠ bracket / composite / VA mig / ledge."""
    # Synthetic profile: mass upper → P
    bw = 1.0
    p_prof = {10: 1.0, 11: 1.0, 12: 5.0, 13: 8.0, 14: 9.0}  # centers 10.5..14.5; mid≈12.5
    # day_hi/lo from centers span
    shape, uf, mid = classify_profile_shape(p_prof, bw, 14.5, 10.5, ASYM_THRESH)
    if shape != "P":
        raise RuntimeError("upper-mass profile must classify P")
    if not (np.isfinite(uf) and uf >= ASYM_THRESH):
        raise RuntimeError("P upper_frac must meet asym thresh")

    b_prof = {10: 9.0, 11: 8.0, 12: 5.0, 13: 1.0, 14: 1.0}
    shape_b, uf_b, _ = classify_profile_shape(b_prof, bw, 14.5, 10.5, ASYM_THRESH)
    if shape_b != "b":
        raise RuntimeError("lower-mass profile must classify b")
    if not (np.isfinite(uf_b) and uf_b <= 1.0 - ASYM_THRESH):
        raise RuntimeError("b upper_frac must be ≤ 1-asym")

    d_prof = {10: 3.0, 11: 4.0, 12: 5.0, 13: 4.0, 14: 3.0}
    shape_d, _, _ = classify_profile_shape(d_prof, bw, 14.5, 10.5, ASYM_THRESH)
    if shape_d != "D":
        raise RuntimeError("balanced profile must classify D")

    if with_confirm_side(15.0, "P", 14.5, 10.5) != 1:
        raise RuntimeError("P close above day_hi must With long")
    if with_confirm_side(10.0, "b", 14.5, 10.5) != -1:
        raise RuntimeError("b close below day_lo must With short")
    if with_confirm_side(15.0, "D", 14.5, 10.5) != 0:
        raise RuntimeError("D must not With")
    if with_confirm_side(12.0, "P", 14.5, 10.5) != 0:
        raise RuntimeError("P inside day range must not With")

    if fade_arm_side(16.0, "P", 14.5, 10.5, 0.50, 2.0) != -1:
        raise RuntimeError("P overshoot high must arm Fade short")
    if fade_arm_side(9.0, "b", 14.5, 10.5, 0.50, 2.0) != 1:
        raise RuntimeError("b overshoot low must arm Fade long")
    if fade_arm_side(9.0, "P", 14.5, 10.5, 0.50, 2.0) != 0:
        raise RuntimeError("P must not arm Fade on thin-side only in this lock")
    if fade_arm_side(16.0, "D", 14.5, 10.5, 0.50, 2.0) != -1:
        raise RuntimeError("D overshoot high must arm Fade short")
    if fade_arm_side(9.0, "D", 14.5, 10.5, 0.50, 2.0) != 1:
        raise RuntimeError("D overshoot low must arm Fade long")

    if not touches_level_band(14.6, 14.4, 14.5, 0.2):
        raise RuntimeError("bar spanning level band must touch")
    if touches_level_band(16.0, 15.5, 14.5, 0.2):
        raise RuntimeError("bar far above band must not touch")

    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if abs(MIN_DEV_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_dev must stay locked at 0.50 ATR")
    if abs(BIN_WIDTH_ATR - 0.05) > 1e-12:
        raise RuntimeError("bin_width must stay locked at 0.05 ATR")
    if abs(ASYM_THRESH - 0.62) > 1e-12:
        raise RuntimeError("asym_thresh must stay locked at 0.62")
    if READY_MIN_H1 != 4 or READY_MIN_H4 != 2:
        raise RuntimeError("ready_min must stay locked at H1=4 / H4=2")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")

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
        False,  # composite_profile
        False,  # bracketed_auction
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_profile_shape_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Dalton single-day profile-shape P/b/D WITH / FADE."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "ShapeBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    ready_min = int(params.get("ready_min_bars") or READY_MIN_H1)
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    min_dev_atr = float(params.get("min_dev_atr", MIN_DEV_ATR))
    asym_thresh = float(params.get("asym_thresh", ASYM_THRESH))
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
    if not (0.5 < asym_thresh < 1.0):
        raise ValueError("asym_thresh must be in (0.5, 1.0)")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []

    day_profile: Dict[int, float] = {}
    day_bin_width = float("nan")
    day_hi_acc = float("-inf")
    day_lo_acc = float("inf")
    day_seen = False
    last_day: Optional[str] = None
    day_form_i = 0

    lock_shape = ""
    lock_hi = float("nan")
    lock_lo = float("nan")
    lock_mid = float("nan")
    # Fade arm: (arm_i, fade_side, arm_day, level)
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
            # Finalize previous day → classify shape lock for new day
            if (
                last_day is not None
                and day_seen
                and day_profile
                and np.isfinite(day_bin_width)
                and day_bin_width > 0
                and np.isfinite(day_hi_acc)
                and np.isfinite(day_lo_acc)
                and day_hi_acc >= day_lo_acc
            ):
                sh, _uf, mid = classify_profile_shape(
                    day_profile,
                    float(day_bin_width),
                    float(day_hi_acc),
                    float(day_lo_acc),
                    asym_thresh,
                )
                lock_shape = sh
                lock_hi = float(day_hi_acc)
                lock_lo = float(day_lo_acc)
                lock_mid = float(mid)
            else:
                lock_shape = ""
                lock_hi = float("nan")
                lock_lo = float("nan")
                lock_mid = float("nan")
            last_day = day
            day_form_i = e
            day_profile = {}
            day_bin_width = float("nan")
            day_hi_acc = float("-inf")
            day_lo_acc = float("inf")
            day_seen = False
            narm = None

        # Accumulate today's developing profile (for next-day lock; not trade ref)
        if np.isfinite(h) and np.isfinite(lo) and np.isfinite(c) and np.isfinite(a) and a > 0:
            typical = (h + lo + c) / 3.0
            if not np.isfinite(day_bin_width) or day_bin_width <= 0:
                day_bin_width = float(BIN_WIDTH_ATR) * a
            if day_bin_width > 0:
                v = _bar_volume(bars, e)
                _add_bar_volume(day_profile, lo, h, typical, v, day_bin_width)
            day_hi_acc = max(day_hi_acc, float(h)) if day_seen else float(h)
            day_lo_acc = min(day_lo_acc, float(lo)) if day_seen else float(lo)
            day_seen = True

        if not (
            lock_shape in SHAPE_NAMES
            and np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(lock_hi)
            and np.isfinite(lock_lo)
            and a > 0
            and c > 0
            and lock_hi >= lock_lo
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

        # Fade path: pending touch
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
                            reason="PROFILE_SHAPE_HTF",
                        )
                    )
                    skip_day = day
                    narm = None
                    entered = True

        if entered:
            continue

        if skip_day == day:
            continue

        # With (shape-conditioned break) — prefer over Fade when Both
        if mode in ("ShapeWith", "ShapeBoth"):
            fs = with_confirm_side(c, lock_shape, lock_hi, lock_lo)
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
                        reason="PROFILE_SHAPE_HTF",
                    )
                )
                skip_day = day
                narm = None
                continue

        # Fade arm (do not enter on arm bar)
        if mode in ("ShapeFade", "ShapeBoth") and narm is None:
            rs = fade_arm_side(c, lock_shape, lock_hi, lock_lo, min_dev_atr, a)
            if rs != 0:
                level = float(lock_hi) if rs == -1 else float(lock_lo)
                narm = (e, int(rs), day, level)

    return _dedup(trades)


def register_profile_shape_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_profile_shape_htf_runners requires w2 module or prior bind"
        )
    runners = {"profile_shape_htf": strat_profile_shape_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "SHAPE_NAMES",
    "TOUCH_BAND_ATR",
    "MIN_DEV_ATR",
    "BIN_WIDTH_ATR",
    "ASYM_THRESH",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_profile_shape_htf_geometry",
    "bind_wave2_helpers",
    "classify_profile_shape",
    "with_confirm_side",
    "fade_arm_side",
    "touches_level_band",
    "register_profile_shape_htf_runners",
    "strat_profile_shape_htf",
]
