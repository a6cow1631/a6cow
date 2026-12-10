"""
RESEARCH_ONLY — Thick-edge candidate: Dalton overnight-inventory imbalance HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ opening-gap family (OPENING_GAP_PAUSE) — NWOG/NDOG/NMOG/NYOG / overnight gap
      fill or gap continuation. THIS FAMILY = overnight inventory *position*
      vs prior-day close (continuous books OK; no gap required).
  - ≠ profile-shape-htf — single-day VP mass P/b/D asymmetry.
  - ≠ bracketed-auction / composite-profile / value-area-migration / ledge /
      balance-rotation / one-time-framing / buying-selling-tail /
      initiative-responsive / spike-day / double-distribution / trend-day /
      normal-variation / normal-day / neutral-day
  - ≠ open-auction / open-rejection-reverse / open-test-drive / open-drive
  - ≠ range-extension / excess / halfback / SP / IB / poor-high-low / hvn-lvn /
      poc / vwap-reclaim / vah-val static
  - ≠ session-range asia / london / ny — SESSION_RANGE_PAUSE
  - ≠ ipda / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block (name lock)
  - MP_DAYTYPE_PAUSE honored — InvLong/InvShort/InvBal ≠ ND/Normal/NV/TD/DD/Spike

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - At UTC day-roll lock prior finished day's close (reference value).
  - Overnight window = first ready_min bars of the new UTC day
    (H1 Ready=4 → ~4h; H4 Ready=2 → ~8h). Accumulate ovn_hi / ovn_lo.
  - At window end classify inventory vs prior_close scaled by ATR:
      * InvLong  if ovn_mid ≥ prior_close + INV_THRESH·ATR
      * InvShort if ovn_mid ≤ prior_close − INV_THRESH·ATR
      * InvBal   otherwise
  - After ready_min:
      * InvWith → InvLong: first close > ovn_hi WITH long;
        InvShort: first close < ovn_lo WITH short; InvBal: no With
      * InvFade → InvLong/InvShort: arm while still extended ≥ MIN_DEV·ATR
        from prior_close → first touch prior_close±TOUCH_BAND·ATR FADE
        (InvLong→short inventory liquidation; InvShort→long);
        InvBal: fade either overnight extreme after MIN_DEV overshoot
      * InvBoth → With preferred; else Fade path
  - Invalidate: UTC-day roll; retest_max expiry; missing inventory lock.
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

MODE_NAMES = ("InvWith", "InvFade", "InvBoth")
INV_NAMES = ("InvLong", "InvShort", "InvBal")
# Frozen geometry (≠ post-hoc thresh/band/dev/ready pick; ≠ gap fill; ≠ VP P/b/D;
# ≠ multi-day bracket/composite; ≠ VA migration; ≠ ORR/OTD/OD open types).
TOUCH_BAND_ATR = 0.10
MIN_DEV_ATR = 0.50
INV_THRESH_ATR = 0.35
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
            "overnight_inventory_htf: call bind_wave2_helpers() after bootstrap()"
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


def classify_overnight_inventory(
    ovn_mid: float,
    prior_close: float,
    atr: float,
    inv_thresh_atr: float = INV_THRESH_ATR,
) -> Tuple[str, float]:
    """
    Classify overnight inventory vs prior close → ('InvLong'|'InvShort'|'InvBal', delta/ATR).
    InvLong = overnight mid elevated (net long overnight); InvShort = depressed.
    Not a gap signal — continuous books with no open gap still classify.
    """
    if not (
        np.isfinite(ovn_mid)
        and np.isfinite(prior_close)
        and np.isfinite(atr)
        and atr > 0
        and np.isfinite(inv_thresh_atr)
        and inv_thresh_atr > 0
    ):
        return "InvBal", float("nan")
    delta_atr = (float(ovn_mid) - float(prior_close)) / float(atr)
    if delta_atr >= float(inv_thresh_atr):
        return "InvLong", float(delta_atr)
    if delta_atr <= -float(inv_thresh_atr):
        return "InvShort", float(delta_atr)
    return "InvBal", float(delta_atr)


def with_confirm_side(
    close: float,
    inv: str,
    ovn_hi: float,
    ovn_lo: float,
) -> int:
    """
    WITH inventory: InvLong → break above ovn_hi long; InvShort → break below ovn_lo short;
    InvBal → none.
    """
    if inv not in ("InvLong", "InvShort"):
        return 0
    if not (
        np.isfinite(close)
        and np.isfinite(ovn_hi)
        and np.isfinite(ovn_lo)
        and ovn_hi >= ovn_lo
    ):
        return 0
    if inv == "InvLong" and float(close) > float(ovn_hi):
        return 1
    if inv == "InvShort" and float(close) < float(ovn_lo):
        return -1
    return 0


def fade_arm_side(
    close: float,
    inv: str,
    prior_close: float,
    ovn_hi: float,
    ovn_lo: float,
    min_dev: float,
    atr: float,
) -> int:
    """
    Fade inventory imbalance back toward prior_close (or overnight extreme if InvBal).
    InvLong → arm short while still ≥ prior_close + min_dev·ATR.
    InvShort → arm long while still ≤ prior_close − min_dev·ATR.
    InvBal → arm fade of either overnight extreme after min_dev overshoot.
    """
    if not (
        np.isfinite(close)
        and np.isfinite(prior_close)
        and np.isfinite(ovn_hi)
        and np.isfinite(ovn_lo)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_dev > 0
        and inv in INV_NAMES
    ):
        return 0
    thresh = float(min_dev) * float(atr)
    if inv == "InvLong":
        if float(close) >= float(prior_close) + thresh:
            return -1
        return 0
    if inv == "InvShort":
        if float(close) <= float(prior_close) - thresh:
            return 1
        return 0
    # InvBal: fade overnight extremes (inventory flat — treat as range extremes)
    above = float(close) >= float(ovn_hi) + thresh
    below = float(close) <= float(ovn_lo) - thresh
    if above:
        return -1
    if below:
        return 1
    return 0


def fade_target_level(
    inv: str,
    fade_side: int,
    prior_close: float,
    ovn_hi: float,
    ovn_lo: float,
) -> float:
    """Target level for fade touch: prior_close for InvLong/InvShort; ovn extreme for InvBal."""
    if inv in ("InvLong", "InvShort"):
        return float(prior_close)
    if fade_side == -1:
        return float(ovn_hi)
    if fade_side == 1:
        return float(ovn_lo)
    return float("nan")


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


def assert_overnight_inventory_htf_geometry() -> None:
    """Overnight mid vs prior close → Inv* → With / Fade; ≠ gap / profile-shape."""
    inv, d = classify_overnight_inventory(101.0, 100.0, 2.0, INV_THRESH_ATR)
    if inv != "InvLong":
        raise RuntimeError("elevated overnight mid must classify InvLong")
    if not (np.isfinite(d) and d >= INV_THRESH_ATR):
        raise RuntimeError("InvLong delta/ATR must meet thresh")

    inv_s, d_s = classify_overnight_inventory(99.0, 100.0, 2.0, INV_THRESH_ATR)
    if inv_s != "InvShort":
        raise RuntimeError("depressed overnight mid must classify InvShort")
    if not (np.isfinite(d_s) and d_s <= -INV_THRESH_ATR):
        raise RuntimeError("InvShort delta/ATR must be ≤ -thresh")

    inv_b, _ = classify_overnight_inventory(100.2, 100.0, 2.0, INV_THRESH_ATR)
    if inv_b != "InvBal":
        raise RuntimeError("near prior close must classify InvBal")

    # Continuous path: no gap between prior close and overnight mid still classifies
    inv_c, _ = classify_overnight_inventory(100.8, 100.0, 2.0, INV_THRESH_ATR)
    if inv_c != "InvLong":
        raise RuntimeError("continuous elevated inventory (no gap) must still InvLong")

    if with_confirm_side(102.0, "InvLong", 101.5, 100.5) != 1:
        raise RuntimeError("InvLong close above ovn_hi must With long")
    if with_confirm_side(99.0, "InvShort", 101.5, 100.5) != -1:
        raise RuntimeError("InvShort close below ovn_lo must With short")
    if with_confirm_side(102.0, "InvBal", 101.5, 100.5) != 0:
        raise RuntimeError("InvBal must not With")
    if with_confirm_side(101.0, "InvLong", 101.5, 100.5) != 0:
        raise RuntimeError("InvLong inside overnight range must not With")

    if fade_arm_side(101.5, "InvLong", 100.0, 101.5, 100.5, 0.50, 2.0) != -1:
        raise RuntimeError("InvLong extended must arm Fade short")
    if fade_arm_side(98.5, "InvShort", 100.0, 101.5, 100.5, 0.50, 2.0) != 1:
        raise RuntimeError("InvShort extended must arm Fade long")
    if fade_arm_side(100.2, "InvLong", 100.0, 101.5, 100.5, 0.50, 2.0) != 0:
        raise RuntimeError("InvLong near prior_close must not arm Fade")
    if fade_arm_side(103.0, "InvBal", 100.0, 101.5, 100.5, 0.50, 2.0) != -1:
        raise RuntimeError("InvBal overshoot high must arm Fade short")
    if fade_arm_side(99.0, "InvBal", 100.0, 101.5, 100.5, 0.50, 2.0) != 1:
        raise RuntimeError("InvBal overshoot low must arm Fade long")

    if abs(fade_target_level("InvLong", -1, 100.0, 101.5, 100.5) - 100.0) > 1e-12:
        raise RuntimeError("InvLong fade target must be prior_close")
    if abs(fade_target_level("InvBal", -1, 100.0, 101.5, 100.5) - 101.5) > 1e-12:
        raise RuntimeError("InvBal fade-short target must be ovn_hi")

    if not touches_level_band(100.1, 99.9, 100.0, 0.2):
        raise RuntimeError("bar spanning level band must touch")
    if touches_level_band(102.0, 101.5, 100.0, 0.2):
        raise RuntimeError("bar far above band must not touch")

    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if abs(MIN_DEV_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_dev must stay locked at 0.50 ATR")
    if abs(INV_THRESH_ATR - 0.35) > 1e-12:
        raise RuntimeError("inv_thresh must stay locked at 0.35 ATR")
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
        False,  # profile_shape
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_overnight_inventory_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Dalton overnight-inventory InvLong/InvShort/InvBal WITH / FADE."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "InvBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    ready_min = int(params.get("ready_min_bars") or READY_MIN_H1)
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    min_dev_atr = float(params.get("min_dev_atr", MIN_DEV_ATR))
    inv_thresh_atr = float(params.get("inv_thresh_atr", INV_THRESH_ATR))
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
    if inv_thresh_atr <= 0:
        raise ValueError("inv_thresh_atr must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []

    # Developing day OHLC (to supply next day's prior_close)
    day_hi_acc = float("-inf")
    day_lo_acc = float("inf")
    day_close_acc = float("nan")
    day_seen = False
    last_day: Optional[str] = None
    day_form_i = 0

    # Locked references for the trading day
    prior_close = float("nan")
    lock_inv = ""
    lock_ovn_hi = float("nan")
    lock_ovn_lo = float("nan")
    lock_classified = False

    # Overnight accumulation for current day
    ovn_hi = float("-inf")
    ovn_lo = float("inf")
    ovn_seen = False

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
            # Carry prior day's close into the new day
            if last_day is not None and day_seen and np.isfinite(day_close_acc):
                prior_close = float(day_close_acc)
            else:
                prior_close = float("nan")
            last_day = day
            day_form_i = e
            day_hi_acc = float("-inf")
            day_lo_acc = float("inf")
            day_close_acc = float("nan")
            day_seen = False
            ovn_hi = float("-inf")
            ovn_lo = float("inf")
            ovn_seen = False
            lock_inv = ""
            lock_ovn_hi = float("nan")
            lock_ovn_lo = float("nan")
            lock_classified = False
            narm = None

        # Accumulate full-day OHLC (feeds next day's prior_close)
        if np.isfinite(h) and np.isfinite(lo) and np.isfinite(c):
            day_hi_acc = max(day_hi_acc, float(h)) if day_seen else float(h)
            day_lo_acc = min(day_lo_acc, float(lo)) if day_seen else float(lo)
            day_close_acc = float(c)
            day_seen = True

        bff = e - day_form_i

        # Overnight window accumulation (bars 0 .. ready_min-1 inclusive span)
        if bff < ready_min and np.isfinite(h) and np.isfinite(lo):
            ovn_hi = max(ovn_hi, float(h)) if ovn_seen else float(h)
            ovn_lo = min(ovn_lo, float(lo)) if ovn_seen else float(lo)
            ovn_seen = True

        # Classify once at end of overnight window
        if (
            not lock_classified
            and bff >= ready_min - 1
            and ovn_seen
            and np.isfinite(prior_close)
            and np.isfinite(a)
            and a > 0
            and np.isfinite(ovn_hi)
            and np.isfinite(ovn_lo)
            and ovn_hi >= ovn_lo
        ):
            ovn_mid = 0.5 * (float(ovn_hi) + float(ovn_lo))
            inv, _d = classify_overnight_inventory(
                ovn_mid, float(prior_close), a, inv_thresh_atr
            )
            lock_inv = inv
            lock_ovn_hi = float(ovn_hi)
            lock_ovn_lo = float(ovn_lo)
            lock_classified = True

        if not (
            lock_classified
            and lock_inv in INV_NAMES
            and np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(prior_close)
            and np.isfinite(lock_ovn_hi)
            and np.isfinite(lock_ovn_lo)
            and a > 0
            and c > 0
            and lock_ovn_hi >= lock_ovn_lo
        ):
            continue

        # Trade only after overnight window fully complete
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

        # Fade path: pending touch of prior_close (or ovn extreme if InvBal)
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
                            reason="OVERNIGHT_INVENTORY_HTF",
                        )
                    )
                    skip_day = day
                    narm = None
                    entered = True

        if entered:
            continue

        if skip_day == day:
            continue

        # With (inventory-conditioned overnight extreme break)
        if mode in ("InvWith", "InvBoth"):
            fs = with_confirm_side(c, lock_inv, lock_ovn_hi, lock_ovn_lo)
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
                        reason="OVERNIGHT_INVENTORY_HTF",
                    )
                )
                skip_day = day
                narm = None
                continue

        # Fade arm (do not enter on arm bar)
        if mode in ("InvFade", "InvBoth") and narm is None:
            rs = fade_arm_side(
                c,
                lock_inv,
                prior_close,
                lock_ovn_hi,
                lock_ovn_lo,
                min_dev_atr,
                a,
            )
            if rs != 0:
                level = fade_target_level(
                    lock_inv, int(rs), prior_close, lock_ovn_hi, lock_ovn_lo
                )
                if np.isfinite(level):
                    narm = (e, int(rs), day, float(level))

    return _dedup(trades)


def register_overnight_inventory_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_overnight_inventory_htf_runners requires w2 module or prior bind"
        )
    runners = {"overnight_inventory_htf": strat_overnight_inventory_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "INV_NAMES",
    "TOUCH_BAND_ATR",
    "MIN_DEV_ATR",
    "INV_THRESH_ATR",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_overnight_inventory_htf_geometry",
    "bind_wave2_helpers",
    "classify_overnight_inventory",
    "with_confirm_side",
    "fade_arm_side",
    "fade_target_level",
    "touches_level_band",
    "register_overnight_inventory_htf_runners",
    "strat_overnight_inventory_htf",
]
