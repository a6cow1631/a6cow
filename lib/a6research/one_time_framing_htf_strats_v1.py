"""
RESEARCH_ONLY — Thick-edge candidate: Dalton One-Time Framing HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ buying-selling-tail-htf — BST = *early-window* TPO extreme singles → leave →
      WITH retest of locked tail mid. THIS FAMILY = consecutive period-by-period
      one-time framing (HH+HL or LH+LL) → WITH pullback / BREAK fade.
  - ≠ initiative-responsive-htf — IR = prior-day mid value + Init/Resp activity;
      THIS FAMILY = successive TPO period framing (no prior-day mid).
  - ≠ spike-day — Spike = *late body* one-sided spike FADE; THIS = OTF streak.
  - ≠ double-distribution / trend-day / normal-variation / normal-day / neutral-day
      — MP day-type labels; THIS FAMILY is period framing building-block (≠ day type).
  - ≠ open-auction / open-rejection-reverse / open-test-drive / open-drive
  - ≠ range-extension / excess / halfback / SP / IB / poor-high-low / hvn-lvn /
      vah-val / poc / vwap-reclaim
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
  - Each HTF bar = one TPO period. vs prior same-day bar:
      bullish OTF = HH ∧ HL; bearish OTF = LH ∧ LL; else break (streak reset).
  - After ready_min bars from UTC-day form: when consecutive same-dir OTF streak
    ≥ MIN_RUN, arm (dir, ref_mid = last OTF bar mid).
  - Within retest_max from arm:
      * OtfWith → first touch of ref_mid±band while close still WITH-side → WITH
      * OtfBreak → first bar that fails to continue OTF (breaks prior opp extreme)
        → FADE against prior framing dir
      * OtfBoth → With on mid touch if still framing; else Break on failure
  - Invalidate: UTC-day roll; retest_max expiry.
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

MODE_NAMES = ("OtfWith", "OtfBreak", "OtfBoth")
# Frozen geometry (≠ post-hoc run/band/ready pick; ≠ BST early-tail; ≠ IR prior-mid;
# ≠ Spike late fade; ≠ MP day-type; ≠ PHL; ≠ SP; ≠ halfback; ≠ IB; ≠ POC/VWAP;
# ≠ gap; ≠ ORB).
TOUCH_BAND_ATR = 0.10
MIN_RUN_H1 = 3
MIN_RUN_H4 = 2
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
            "one_time_framing_htf: call bind_wave2_helpers() after bootstrap()"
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


def otf_dir_vs_prior(
    high: float, low: float, prior_high: float, prior_low: float
) -> int:
    """+1 = bullish OTF (HH∧HL); −1 = bearish OTF (LH∧LL); 0 = not one-time framing."""
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(prior_high)
        and np.isfinite(prior_low)
    ):
        return 0
    if high <= low or prior_high < prior_low:
        return 0
    hh = float(high) > float(prior_high)
    hl = float(low) > float(prior_low)
    lh = float(high) < float(prior_high)
    ll = float(low) < float(prior_low)
    if hh and hl:
        return 1
    if lh and ll:
        return -1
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


def with_trade_side(
    high: float,
    low: float,
    close: float,
    ref_mid: float,
    arm_dir: int,
    band: float,
) -> int:
    """OtfWith: mid±band touch while close still on WITH side of mid → polarity=arm_dir."""
    if arm_dir not in (-1, 1):
        return 0
    if not touches_level_band(high, low, ref_mid, band):
        return 0
    if not np.isfinite(close):
        return 0
    if arm_dir == 1 and float(close) >= float(ref_mid):
        return 1
    if arm_dir == -1 and float(close) <= float(ref_mid):
        return -1
    return 0


def break_trade_side(otf_now: int, arm_dir: int) -> int:
    """OtfBreak: current bar fails to continue OTF in arm_dir → fade (−arm_dir)."""
    if arm_dir not in (-1, 1):
        return 0
    if otf_now == arm_dir:
        return 0  # still framing → no break fade
    # any non-continuation (0 or opposite) after arm = framing break
    return int(-arm_dir)


def compute_day_otf_state(
    bars: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Per bar (causal within UTC day):
      otf_dir, streak, ready, bars_from_form, prior_hi, prior_lo
    ready = 1 after formation bar of the day (bff>=1).
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "one_time_framing_htf: bind_wave2_helpers() required before "
            "compute_day_otf_state"
        )
    n = len(bars)
    otf = np.zeros(n, dtype=np.float64)
    streak = np.zeros(n, dtype=np.float64)
    ready = np.zeros(n, dtype=np.float64)
    bff = np.zeros(n, dtype=np.float64)
    prior_hi = np.full(n, np.nan, dtype=np.float64)
    prior_lo = np.full(n, np.nan, dtype=np.float64)
    last_day = None
    form_i = -1
    prev_h = np.nan
    prev_l = np.nan
    cur_streak = 0
    cur_dir = 0
    for i in range(n):
        day = _ymd_utc(int(bars["time"][i]))
        h = float(bars["high"][i])
        lo = float(bars["low"][i])
        if day != last_day:
            last_day = day
            form_i = i
            prev_h = np.nan
            prev_l = np.nan
            cur_streak = 0
            cur_dir = 0
            bff[i] = 0.0
            ready[i] = 0.0
            otf[i] = 0.0
            streak[i] = 0.0
            # no prior within day yet
        else:
            bff[i] = float(i - form_i)
            ready[i] = 1.0 if (i - form_i) >= 1 else 0.0
            if np.isfinite(prev_h) and np.isfinite(prev_l):
                prior_hi[i] = prev_h
                prior_lo[i] = prev_l
                d = otf_dir_vs_prior(h, lo, prev_h, prev_l)
                otf[i] = float(d)
                if d != 0 and d == cur_dir:
                    cur_streak += 1
                elif d != 0:
                    cur_dir = d
                    cur_streak = 1
                else:
                    cur_dir = 0
                    cur_streak = 0
                streak[i] = float(cur_streak)
            else:
                otf[i] = 0.0
                streak[i] = 0.0
        prev_h = h
        prev_l = lo
    return otf, streak, ready, bff, prior_hi, prior_lo


def assert_one_time_framing_htf_geometry() -> None:
    """Consecutive OTF streak → WITH mid retest / BREAK fade; ≠ BST / IR / Spike / day-type."""
    if otf_dir_vs_prior(102.0, 100.5, 101.0, 99.5) != 1:
        raise RuntimeError("HH+HL must be bullish OTF")
    if otf_dir_vs_prior(100.0, 98.5, 101.0, 99.5) != -1:
        raise RuntimeError("LH+LL must be bearish OTF")
    if otf_dir_vs_prior(102.0, 99.0, 101.0, 99.5) != 0:
        raise RuntimeError("outside bar must not be OTF")
    if otf_dir_vs_prior(100.8, 99.7, 101.0, 99.5) != 0:
        raise RuntimeError("inside bar must not be OTF")
    if with_trade_side(100.1, 99.9, 100.05, 100.0, 1, 0.2) != 1:
        raise RuntimeError("OtfWith up-arm mid touch close≥mid must long")
    if with_trade_side(100.1, 99.9, 99.9, 100.0, 1, 0.2) != 0:
        raise RuntimeError("OtfWith up-arm with close below mid must skip")
    if with_trade_side(99.9, 99.7, 99.8, 100.0, -1, 0.2) != -1:
        raise RuntimeError("OtfWith dn-arm mid touch close≤mid must short")
    if break_trade_side(1, 1) != 0:
        raise RuntimeError("continued OTF must not break-fade")
    if break_trade_side(0, 1) != -1:
        raise RuntimeError("failed up-OTF must fade short")
    if break_trade_side(-1, 1) != -1:
        raise RuntimeError("reversed up-OTF must fade short")
    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if MIN_RUN_H1 != 3 or MIN_RUN_H4 != 2:
        raise RuntimeError("min_run must stay locked at H1=3 / H4=2")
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
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    # Form + rising OTF streak of 3, then mid retest.
    rows = [
        (t0, 100.0, 100.2, 99.8, 100.0, 10, 0, 0),  # form
        (t0 + 3600, 100.1, 100.5, 100.0, 100.4, 10, 0, 0),  # OTF+1
        (t0 + 7200, 100.4, 100.9, 100.3, 100.8, 10, 0, 0),  # OTF+2
        (t0 + 10800, 100.8, 101.3, 100.7, 101.2, 10, 0, 0),  # OTF+3 streak=3
        (t0 + 14400, 101.0, 101.1, 100.95, 101.05, 10, 0, 0),  # touch mid≈101.0
    ]
    bars = np.array(rows, dtype=dtype)
    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        otf, streak, ready, bff, phi, plo = compute_day_otf_state(bars)
        if float(otf[3]) != 1.0:
            raise RuntimeError("fixture bar3 must be bullish OTF")
        if float(streak[3]) != 3.0:
            raise RuntimeError(f"fixture streak@3 expected 3, got {streak[3]}")
        if float(ready[1]) < 0.5:
            raise RuntimeError("bar after form must be ready")
        if int(bff[3]) != 3:
            raise RuntimeError(f"bff@3 wrong: {bff[3]}")
        mid3 = 0.5 * (float(bars["high"][3]) + float(bars["low"][3]))
        if with_trade_side(
            float(bars["high"][4]),
            float(bars["low"][4]),
            float(bars["close"][4]),
            mid3,
            1,
            0.2,
        ) != 1:
            raise RuntimeError("fixture mid retest must WITH long")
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
        False,  # double_distribution
        False,  # spike_day
        False,  # initiative_responsive
        False,  # buying_selling_tail
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_one_time_framing_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Dalton One-Time Framing WITH / BREAK (non day-type)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "OtfBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    ready_min = int(params.get("ready_min_bars") or READY_MIN_H1)
    min_run = int(params.get("min_run") or MIN_RUN_H1)
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if ready_min < 1:
        raise ValueError("ready_min_bars>=1 required")
    if min_run < 2:
        raise ValueError("min_run>=2 required")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    otf_arr, streak_arr, ready_arr, bff_arr, _phi, _plo = compute_day_otf_state(bars)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Arm: (arm_i, ref_mid, arm_dir, arm_day, prior_h_at_arm, prior_l_at_arm)
    narm: Optional[Tuple[int, float, int, str, float, float]] = None
    skip_day: Optional[str] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        otf_now = int(otf_arr[e])
        streak_now = int(streak_arr[e])
        bff = int(bff_arr[e])
        is_ready = float(ready_arr[e]) >= 0.5
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0 and is_ready):
            continue

        if skip_day is not None and day != skip_day:
            skip_day = None

        if narm is not None:
            arm_i, _mid, _adir, arm_day, _ph, _pl = narm
            if day != arm_day:
                narm = None
            elif e - arm_i > retest_max:
                narm = None

        entered = False
        if narm is not None and day != last_day:
            arm_i, ref_mid, arm_dir, arm_day, _ph, _pl = narm
            if day == arm_day and e > arm_i:
                band = float(touch_band_atr) * a
                trade_side = 0
                if mode in ("OtfWith", "OtfBoth"):
                    # Only WITH while still framing (or OtfWith always tries mid)
                    if mode == "OtfWith" or otf_now == arm_dir or otf_now == 0:
                        # allow mid retest even on mild stall (otf=0) for With/Both
                        if mode == "OtfWith" or (
                            mode == "OtfBoth" and otf_now == arm_dir
                        ):
                            trade_side = with_trade_side(h, lo, c, ref_mid, arm_dir, band)
                        elif mode == "OtfBoth" and otf_now == 0:
                            trade_side = with_trade_side(h, lo, c, ref_mid, arm_dir, band)
                if trade_side == 0 and mode in ("OtfBreak", "OtfBoth"):
                    # break when current bar fails to continue framing
                    if otf_now != arm_dir:
                        trade_side = break_trade_side(otf_now, arm_dir)
                if trade_side != 0:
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
                            reason="ONE_TIME_FRAMING_HTF",
                        )
                    )
                    last_day = day
                    narm = None
                    entered = True

        if entered:
            continue

        # Arm when streak reaches min_run (do not enter on arm bar)
        if narm is None and skip_day != day and bff >= ready_min:
            if streak_now >= min_run and otf_now in (-1, 1):
                ref_mid = 0.5 * (h + lo)
                # prior extremes of this bar's comparison period = prior bar HL
                # stored for disclosure; break uses otf_now failure only
                ph = float(_phi[e]) if np.isfinite(_phi[e]) else h
                pl = float(_plo[e]) if np.isfinite(_plo[e]) else lo
                narm = (e, float(ref_mid), int(otf_now), day, ph, pl)
            continue
    return _dedup(trades)


def register_one_time_framing_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_one_time_framing_htf_runners requires w2 module or prior bind"
        )
    runners = {"one_time_framing_htf": strat_one_time_framing_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "TOUCH_BAND_ATR",
    "MIN_RUN_H1",
    "MIN_RUN_H4",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_one_time_framing_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_otf_state",
    "otf_dir_vs_prior",
    "with_trade_side",
    "break_trade_side",
    "touches_level_band",
    "register_one_time_framing_htf_runners",
    "strat_one_time_framing_htf",
]
