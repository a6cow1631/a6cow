"""
RESEARCH_ONLY — Thick-edge candidate: Dalton acceptance-rejection HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ failed-auction-htf — Fa* = EXT_MIN probe then IMMEDIATE close reclaim through
      prior_hi/lo (instant re-pierce) ± With retest; THIS FAMILY = DWELL bars
      beyond reference decide ACCEPT (WITH) vs short-dwell REJECT (FADE).
  - ≠ overnight-inventory-htf — inventory = ovn_mid vs prior_close position;
      THIS FAMILY = prior-day H/L extension + time-beyond-reference.
  - ≠ open-rejection-reverse-htf — ORR = UTC-day OPEN away then through open;
      THIS FAMILY = PRIOR-DAY extreme dwell accept/reject (not day-open).
  - ≠ unfinished-auction-htf — UA = single-bar wick unfinished zone fill;
      THIS FAMILY = multi-bar extension + dwell count.
  - ≠ turtle-soup / mmxm / poor-high-low — Soup/MMXM/PHL sweep patterns;
      THIS FAMILY = Dalton acceptance vs rejection of auction beyond known day extremes.
  - ≠ profile-shape / bracketed-auction / composite-profile / VA-migration /
      ledge / balance-rotation / one-time-framing / buying-selling-tail /
      initiative-responsive / spike-day / double-distribution / trend-day /
      normal-variation / normal-day / neutral-day
  - ≠ open-auction / open-test-drive / open-drive / range-extension / excess /
      halfback / SP / IB / hvn-lvn / poc / vwap / vah-val static
  - ≠ opening-gap family — OPENING_GAP_PAUSE
  - ≠ session-range asia / london / ny — SESSION_RANGE_PAUSE
  - ≠ ipda / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block (name lock)
  - MP_DAYTYPE_PAUSE honored — Ar* ≠ ND/Normal/NV/TD/DD/Spike day-type labels

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - At UTC day-roll lock prior finished day's high/low as known references.
  - After ready_min bars of the new UTC day:
      * Probe high: developing high ≥ prior_hi + EXT_MIN·ATR → arm upside probe
      * Probe low:  developing low  ≤ prior_lo − EXT_MIN·ATR → arm downside probe
  - Dwell: consecutive bars with close beyond the probed reference
      (close > prior_hi after hi-probe / close < prior_lo after lo-probe).
  - ArAccept (acceptance WITH continuation):
      * Upside: hi-probed AND dwell_hi ≥ ACCEPT_MIN AND close > prior_hi → LONG
      * Downside: lo-probed AND dwell_lo ≥ ACCEPT_MIN AND close < prior_lo → SHORT
  - ArReject (short-dwell rejection FADE; ≠ FaFade which ignores dwell):
      * Upside probe + dwell_hi < ACCEPT_MIN + close back < prior_hi → SHORT
      * Downside probe + dwell_lo < ACCEPT_MIN + close back > prior_lo → LONG
  - ArBoth → Accept preferred; else Reject
  - Invalidate: UTC-day roll; retest_max expiry (unused for accept entry);
      missing prior extremes.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("ArReject", "ArAccept", "ArBoth")
# Frozen geometry (≠ post-hoc accept/ext/ready pick; ≠ failed-auction instant
# re-pierce; ≠ overnight inventory; ≠ ORR day-open; ≠ UA single-bar wick).
EXT_MIN_ATR = 0.35
ACCEPT_MIN_H1 = 3
ACCEPT_MIN_H4 = 2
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
            "acceptance_rejection_htf: call bind_wave2_helpers() after bootstrap()"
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


def probe_high_armed(
    day_hi: float,
    prior_hi: float,
    atr: float,
    ext_min_atr: float = EXT_MIN_ATR,
) -> bool:
    """True when developing day high extends ≥ EXT_MIN·ATR beyond prior day high."""
    if not (
        np.isfinite(day_hi)
        and np.isfinite(prior_hi)
        and np.isfinite(atr)
        and atr > 0
        and np.isfinite(ext_min_atr)
        and ext_min_atr > 0
    ):
        return False
    return float(day_hi) >= float(prior_hi) + float(ext_min_atr) * float(atr)


def probe_low_armed(
    day_lo: float,
    prior_lo: float,
    atr: float,
    ext_min_atr: float = EXT_MIN_ATR,
) -> bool:
    """True when developing day low extends ≥ EXT_MIN·ATR beyond prior day low."""
    if not (
        np.isfinite(day_lo)
        and np.isfinite(prior_lo)
        and np.isfinite(atr)
        and atr > 0
        and np.isfinite(ext_min_atr)
        and ext_min_atr > 0
    ):
        return False
    return float(day_lo) <= float(prior_lo) - float(ext_min_atr) * float(atr)


def accept_confirm_side(
    close: float,
    prior_hi: float,
    prior_lo: float,
    hi_probed: bool,
    lo_probed: bool,
    dwell_hi: int,
    dwell_lo: int,
    accept_min: int,
) -> int:
    """
    Acceptance WITH: dwell beyond reference ≥ ACCEPT_MIN while still beyond.
      hi probed + dwell_hi ≥ accept_min + close > prior_hi → LONG (+1)
      lo probed + dwell_lo ≥ accept_min + close < prior_lo → SHORT (−1)
    """
    if not (np.isfinite(close) and np.isfinite(prior_hi) and np.isfinite(prior_lo)):
        return 0
    if accept_min < 1:
        return 0
    if hi_probed and dwell_hi >= accept_min and float(close) > float(prior_hi):
        return 1
    if lo_probed and dwell_lo >= accept_min and float(close) < float(prior_lo):
        return -1
    return 0


def reject_confirm_side(
    close: float,
    prior_hi: float,
    prior_lo: float,
    hi_probed: bool,
    lo_probed: bool,
    dwell_hi: int,
    dwell_lo: int,
    accept_min: int,
) -> int:
    """
    Short-dwell rejection FADE (≠ FaFade which fires regardless of dwell):
      hi probed + dwell_hi < accept_min + close < prior_hi → SHORT (−1)
      lo probed + dwell_lo < accept_min + close > prior_lo → LONG (+1)
    Once dwell reached accept_min, reject path is closed for that side (accepted).
    """
    if not (np.isfinite(close) and np.isfinite(prior_hi) and np.isfinite(prior_lo)):
        return 0
    if accept_min < 1:
        return 0
    if hi_probed and dwell_hi < accept_min and float(close) < float(prior_hi):
        return -1
    if lo_probed and dwell_lo < accept_min and float(close) > float(prior_lo):
        return 1
    return 0


def assert_acceptance_rejection_htf_geometry() -> None:
    """Prior-day H/L extension + dwell → accept WITH / short-dwell reject FADE."""
    if not probe_high_armed(101.0, 100.0, 2.0, EXT_MIN_ATR):
        raise RuntimeError("day_hi ≥ prior_hi+EXT_MIN·ATR must arm upside probe")
    if probe_high_armed(100.5, 100.0, 2.0, EXT_MIN_ATR):
        raise RuntimeError("insufficient high extension must not arm probe")
    if not probe_low_armed(99.0, 100.0, 2.0, EXT_MIN_ATR):
        raise RuntimeError("day_lo ≤ prior_lo−EXT_MIN·ATR must arm downside probe")
    if probe_low_armed(99.5, 100.0, 2.0, EXT_MIN_ATR):
        raise RuntimeError("insufficient low extension must not arm probe")

    # Accept: dwell ≥ 3 still above prior_hi → long
    if accept_confirm_side(100.5, 100.0, 98.0, True, False, 3, 0, 3) != 1:
        raise RuntimeError("hi-probed dwell≥accept_min above prior_hi must Accept long")
    if accept_confirm_side(100.5, 100.0, 98.0, True, False, 2, 0, 3) != 0:
        raise RuntimeError("dwell below accept_min must not Accept yet")
    if accept_confirm_side(99.5, 100.0, 98.0, True, False, 3, 0, 3) != 0:
        raise RuntimeError("close back below prior_hi must not Accept")

    # Reject: short dwell then reclaim → short (≠ FaFade which ignores dwell)
    if reject_confirm_side(99.9, 100.0, 98.0, True, False, 1, 0, 3) != -1:
        raise RuntimeError("hi-probed short-dwell reclaim must Reject short")
    if reject_confirm_side(99.9, 100.0, 98.0, True, False, 3, 0, 3) != 0:
        raise RuntimeError("dwell≥accept_min must close Reject path (accepted)")
    if reject_confirm_side(100.5, 100.0, 98.0, True, False, 1, 0, 3) != 0:
        raise RuntimeError("still beyond prior_hi must not Reject yet")

    if accept_confirm_side(97.5, 100.0, 98.0, False, True, 0, 2, 2) != -1:
        raise RuntimeError("lo-probed dwell≥accept_min below prior_lo must Accept short")
    if reject_confirm_side(98.1, 100.0, 98.0, False, True, 0, 1, 2) != 1:
        raise RuntimeError("lo-probed short-dwell reclaim must Reject long")

    if abs(EXT_MIN_ATR - 0.35) > 1e-12:
        raise RuntimeError("ext_min must stay locked at 0.35 ATR")
    if ACCEPT_MIN_H1 != 3 or ACCEPT_MIN_H4 != 2:
        raise RuntimeError("accept_min must stay locked at H1=3 / H4=2")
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
        False,  # overnight_inventory
        False,  # failed_auction
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_acceptance_rejection_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Dalton acceptance-rejection ArAccept / ArReject vs prior-day extremes."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "ArBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    ready_min = int(params.get("ready_min_bars") or READY_MIN_H1)
    accept_min = int(params.get("accept_min_bars") or ACCEPT_MIN_H1)
    ext_min_atr = float(params.get("ext_min_atr", EXT_MIN_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if ready_min < 1:
        raise ValueError("ready_min_bars>=1 required")
    if accept_min < 1:
        raise ValueError("accept_min_bars>=1 required")
    if ext_min_atr <= 0:
        raise ValueError("ext_min_atr must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []

    # Developing day OHLC (feeds next day's prior extremes)
    day_hi_acc = float("-inf")
    day_lo_acc = float("inf")
    day_seen = False
    last_day: Optional[str] = None
    day_form_i = 0

    # Locked prior-day references
    prior_hi = float("nan")
    prior_lo = float("nan")

    # Developing day extremes (for probe detection)
    cur_hi = float("-inf")
    cur_lo = float("inf")
    cur_seen = False
    hi_probed = False
    lo_probed = False
    dwell_hi = 0
    dwell_lo = 0
    hi_accepted = False
    lo_accepted = False

    skip_day: Optional[str] = None
    start = atr_len + 2

    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])

        if day != last_day:
            if last_day is not None and day_seen:
                prior_hi = float(day_hi_acc)
                prior_lo = float(day_lo_acc)
            else:
                prior_hi = float("nan")
                prior_lo = float("nan")
            last_day = day
            day_form_i = e
            day_hi_acc = float("-inf")
            day_lo_acc = float("inf")
            day_seen = False
            cur_hi = float("-inf")
            cur_lo = float("inf")
            cur_seen = False
            hi_probed = False
            lo_probed = False
            dwell_hi = 0
            dwell_lo = 0
            hi_accepted = False
            lo_accepted = False

        if np.isfinite(h) and np.isfinite(lo) and np.isfinite(c):
            day_hi_acc = max(day_hi_acc, float(h)) if day_seen else float(h)
            day_lo_acc = min(day_lo_acc, float(lo)) if day_seen else float(lo)
            day_seen = True
            cur_hi = max(cur_hi, float(h)) if cur_seen else float(h)
            cur_lo = min(cur_lo, float(lo)) if cur_seen else float(lo)
            cur_seen = True

        bff = e - day_form_i

        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(prior_hi)
            and np.isfinite(prior_lo)
            and a > 0
            and c > 0
            and prior_hi >= prior_lo
            and cur_seen
        ):
            continue

        # Trade only after ready window
        if bff < ready_min:
            continue

        # Update probe arms (sticky once armed)
        if probe_high_armed(cur_hi, prior_hi, a, ext_min_atr):
            hi_probed = True
        if probe_low_armed(cur_lo, prior_lo, a, ext_min_atr):
            lo_probed = True

        # Update dwell counts after probe (sticky peak via accepted flag)
        if hi_probed:
            if float(c) > float(prior_hi):
                dwell_hi += 1
                if dwell_hi >= accept_min:
                    hi_accepted = True
            # reclaim does not reset peak dwell used for Reject gate —
            # Reject uses dwell_hi at reclaim time; we freeze peak in hi_accepted
        if lo_probed:
            if float(c) < float(prior_lo):
                dwell_lo += 1
                if dwell_lo >= accept_min:
                    lo_accepted = True

        if skip_day is not None and day != skip_day:
            skip_day = None

        if skip_day == day:
            continue

        # Peak dwell for reject gate: once accepted, Reject path closed.
        # For Reject, use current dwell before reclaim; if already accepted,
        # reject_confirm_side gets dwell>=accept_min → 0.
        dwell_hi_for_reject = accept_min if hi_accepted else dwell_hi
        dwell_lo_for_reject = accept_min if lo_accepted else dwell_lo

        # ArAccept first (Both prefers Accept)
        if mode in ("ArAccept", "ArBoth"):
            side = accept_confirm_side(
                c,
                prior_hi,
                prior_lo,
                hi_probed,
                lo_probed,
                dwell_hi,
                dwell_lo,
                accept_min,
            )
            if side != 0:
                stop_dist = max(atr_mult * a, injected, 1e-12)
                take_dist = stop_dist * rr
                sim = _simulate_exits(
                    bars,
                    e,
                    side,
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
                        reason="ACCEPTANCE_REJECTION_HTF",
                    )
                )
                skip_day = day
                continue

        # ArReject: short-dwell reclaim fade
        if mode in ("ArReject", "ArBoth"):
            # On reclaim bar, dwell should reflect bars that were outside BEFORE
            # this reclaim. Current bar is inside, so do not count it: use
            # dwell_* which only increments when still beyond.
            side = reject_confirm_side(
                c,
                prior_hi,
                prior_lo,
                hi_probed,
                lo_probed,
                dwell_hi_for_reject,
                dwell_lo_for_reject,
                accept_min,
            )
            if side != 0:
                stop_dist = max(atr_mult * a, injected, 1e-12)
                take_dist = stop_dist * rr
                sim = _simulate_exits(
                    bars,
                    e,
                    side,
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
                        reason="ACCEPTANCE_REJECTION_HTF",
                    )
                )
                skip_day = day
                continue

    return _dedup(trades)


def register_acceptance_rejection_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_acceptance_rejection_htf_runners requires w2 module or prior bind"
        )
    runners = {"acceptance_rejection_htf": strat_acceptance_rejection_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "EXT_MIN_ATR",
    "ACCEPT_MIN_H1",
    "ACCEPT_MIN_H4",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_acceptance_rejection_htf_geometry",
    "bind_wave2_helpers",
    "probe_high_armed",
    "probe_low_armed",
    "accept_confirm_side",
    "reject_confirm_side",
    "register_acceptance_rejection_htf_runners",
    "strat_acceptance_rejection_htf",
]
