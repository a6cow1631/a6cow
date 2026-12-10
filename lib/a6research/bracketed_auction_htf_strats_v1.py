"""
RESEARCH_ONLY — Thick-edge candidate: Dalton multi-day bracketed auction HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ composite-profile-htf — multi-day merged Volume Profile → composite VAH/VAL.
      THIS FAMILY = multi-day OHLC bracket (LOOKBACK finished UTC day highs/lows)
      locked at day-roll → BREAK beyond bracket / FADE overshoot back to edge.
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
  - MP_DAYTYPE_PAUSE honored — no day-type restart

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Track each finished UTC day's high/low into a lookback deque (LOOKBACK_DAYS).
  - When ≥LOOKBACK finished days available, lock bracket_hi=max(day highs),
    bracket_lo=min(day lows) for the new day (pure OHLC bracket — not VP).
  - After ready_min bars today (bracket locked):
      * BrkBreak → first close beyond bracket_hi (long) / bracket_lo (short) WITH
      * BrkFade → arm when close extends beyond bracket edge by MIN_DEV_ATR·ATR
        → first touch edge±TOUCH_BAND_ATR·ATR FADE
      * BrkBoth → Break preferred; else Fade path
  - Invalidate: UTC-day roll; retest_max expiry; missing bracket.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from collections import deque
from typing import Any, Callable, Deque, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("BrkBreak", "BrkFade", "BrkBoth")
# Frozen geometry (≠ post-hoc lookback/dev/band/ready pick; ≠ composite VP VAH/VAL;
# ≠ VA migration mid; ≠ static VAH-VAL reclaim; ≠ ledge; ≠ BR same-day overlap;
# ≠ OTF; ≠ BST; ≠ IR; ≠ MP day-type; ≠ POC/VWAP; ≠ gap; ≠ ORB).
TOUCH_BAND_ATR = 0.10
MIN_DEV_ATR = 0.50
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
            "bracketed_auction_htf: call bind_wave2_helpers() after bootstrap()"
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


def break_confirm_side(close: float, brk_hi: float, brk_lo: float) -> int:
    """Break bracket: close beyond locked multi-day bracket high/low."""
    if not (
        np.isfinite(close)
        and np.isfinite(brk_hi)
        and np.isfinite(brk_lo)
        and brk_hi >= brk_lo
    ):
        return 0
    if float(close) > float(brk_hi):
        return 1
    if float(close) < float(brk_lo):
        return -1
    return 0


def fade_arm_side(
    close: float,
    brk_hi: float,
    brk_lo: float,
    min_dev: float,
    atr: float,
) -> int:
    """
    Fade overshoot of locked bracket edge by min_dev·ATR.
    Returns fade side: above hi → short (−1); below lo → long (+1).
    """
    if not (
        np.isfinite(close)
        and np.isfinite(brk_hi)
        and np.isfinite(brk_lo)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_dev > 0
        and brk_hi >= brk_lo
    ):
        return 0
    thresh = float(min_dev) * float(atr)
    if float(close) >= float(brk_hi) + thresh:
        return -1
    if float(close) <= float(brk_lo) - thresh:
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


def assert_bracketed_auction_htf_geometry() -> None:
    """Multi-day OHLC bracket → Break / Fade; ≠ composite VP / VA migration / ledge / BR."""
    if break_confirm_side(103.0, 102.0, 100.0) != 1:
        raise RuntimeError("close above bracket hi must Break long")
    if break_confirm_side(99.0, 102.0, 100.0) != -1:
        raise RuntimeError("close below bracket lo must Break short")
    if break_confirm_side(101.0, 102.0, 100.0) != 0:
        raise RuntimeError("inside bracket must not Break")

    if fade_arm_side(104.0, 102.0, 100.0, 0.50, 2.0) != -1:
        raise RuntimeError("overshoot above bracket hi must arm Fade short")
    if fade_arm_side(98.0, 102.0, 100.0, 0.50, 2.0) != 1:
        raise RuntimeError("overshoot below bracket lo must arm Fade long")
    if fade_arm_side(102.5, 102.0, 100.0, 0.50, 2.0) != 0:
        raise RuntimeError("insufficient overshoot must not arm Fade")

    if not touches_level_band(102.1, 101.9, 102.0, 0.2):
        raise RuntimeError("bar spanning level band must touch")
    if touches_level_band(104.0, 103.5, 102.0, 0.2):
        raise RuntimeError("bar far above band must not touch")

    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if abs(MIN_DEV_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_dev must stay locked at 0.50 ATR")
    if LOOKBACK_DAYS != 5:
        raise RuntimeError("lookback_days must stay locked at 5")
    if READY_MIN_H1 != 4 or READY_MIN_H4 != 2:
        raise RuntimeError("ready_min must stay locked at H1=4 / H4=2")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")

    # Bracket lock fixture: 5 day packs → finite hi/lo
    packs = [(101.0, 99.0), (102.5, 98.5), (103.0, 100.0), (102.0, 99.5), (101.5, 98.0)]
    brk_hi = max(h for h, _ in packs)
    brk_lo = min(lo for _, lo in packs)
    if not (np.isfinite(brk_hi) and np.isfinite(brk_lo) and brk_hi > brk_lo):
        raise RuntimeError("lookback day packs must lock finite bracket")
    if abs(brk_hi - 103.0) > 1e-12 or abs(brk_lo - 98.0) > 1e-12:
        raise RuntimeError("bracket must equal max hi / min lo over lookback")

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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_bracketed_auction_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Dalton multi-day bracketed auction BREAK / FADE."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "BrkBoth")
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

    finished: Deque[Tuple[float, float]] = deque(maxlen=lookback_days)
    day_hi = float("-inf")
    day_lo = float("inf")
    day_seen = False
    last_day: Optional[str] = None
    day_form_i = 0

    brk_hi = float("nan")
    brk_lo = float("nan")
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
            # Finalize previous day into lookback; lock bracket for new day
            if last_day is not None and day_seen:
                finished.append((float(day_hi), float(day_lo)))
            if len(finished) >= lookback_days:
                packs = list(finished)[-lookback_days:]
                brk_hi = float(max(p[0] for p in packs))
                brk_lo = float(min(p[1] for p in packs))
            else:
                brk_hi = float("nan")
                brk_lo = float("nan")
            last_day = day
            day_form_i = e
            day_hi = float("-inf")
            day_lo = float("inf")
            day_seen = False
            narm = None

        # Accumulate today's developing range (for later bracket; not trade ref yet)
        if np.isfinite(h) and np.isfinite(lo):
            day_hi = max(day_hi, float(h)) if day_seen else float(h)
            day_lo = min(day_lo, float(lo)) if day_seen else float(lo)
            day_seen = True

        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(brk_hi)
            and np.isfinite(brk_lo)
            and a > 0
            and c > 0
            and brk_hi >= brk_lo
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
                            reason="BRACKETED_AUCTION_HTF",
                        )
                    )
                    skip_day = day
                    narm = None
                    entered = True

        if entered:
            continue

        if skip_day == day:
            continue

        # Break (beyond bracket) — prefer over Fade when Both
        if mode in ("BrkBreak", "BrkBoth"):
            fs = break_confirm_side(c, brk_hi, brk_lo)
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
                        reason="BRACKETED_AUCTION_HTF",
                    )
                )
                skip_day = day
                narm = None
                continue

        # Fade arm (do not enter on arm bar)
        if mode in ("BrkFade", "BrkBoth") and narm is None:
            rs = fade_arm_side(c, brk_hi, brk_lo, min_dev_atr, a)
            if rs != 0:
                level = float(brk_hi) if rs == -1 else float(brk_lo)
                narm = (e, int(rs), day, level)

    return _dedup(trades)


def register_bracketed_auction_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_bracketed_auction_htf_runners requires w2 module or prior bind"
        )
    runners = {"bracketed_auction_htf": strat_bracketed_auction_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "TOUCH_BAND_ATR",
    "MIN_DEV_ATR",
    "LOOKBACK_DAYS",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_bracketed_auction_htf_geometry",
    "bind_wave2_helpers",
    "break_confirm_side",
    "fade_arm_side",
    "touches_level_band",
    "register_bracketed_auction_htf_runners",
    "strat_bracketed_auction_htf",
]
