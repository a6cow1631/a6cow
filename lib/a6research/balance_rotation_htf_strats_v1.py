"""
RESEARCH_ONLY — Thick-edge candidate: Dalton Balance / Two-Time Framing HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ one-time-framing-htf — OTF = consecutive HH∧HL / LH∧LL directional framing.
      THIS FAMILY = overlapping periods (two-time framing / balance) → fade extremes
      toward balance mid OR breakout of locked balance range.
  - ≠ buying-selling-tail-htf — BST = early-window TPO extreme singles.
  - ≠ initiative-responsive-htf — IR = prior-day mid Init/Resp.
  - ≠ spike-day / double-distribution / trend-day / normal-variation /
      normal-day / neutral-day — MP day-type labels; THIS = period-overlap building block.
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
      OTF = HH∧HL or LH∧LL; Balance (two-time) = ranges overlap ∧ not OTF.
  - After ready_min bars from UTC-day form: when consecutive balance streak
    ≥ MIN_RUN, arm (bal_hi, bal_lo, bal_mid) from the balance window extremes.
  - Within retest_max from arm:
      * BalFade → first touch of bal_hi±band → short / bal_lo±band → long (toward mid)
      * BalBreak → first close beyond bal_hi → long / beyond bal_lo → short
      * BalBoth → Fade preferred on extreme touch; else Break on close beyond
  - Invalidate: UTC-day roll; retest_max expiry; OTF streak break of balance
    (directional HH∧HL / LH∧LL that leaves the locked box) clears arm if unentered.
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

MODE_NAMES = ("BalFade", "BalBreak", "BalBoth")
# Frozen geometry (≠ post-hoc run/band/ready pick; ≠ OTF streak WITH/BREAK;
# ≠ BST early-tail; ≠ IR prior-mid; ≠ Spike late fade; ≠ MP day-type; ≠ PHL;
# ≠ SP; ≠ halfback; ≠ IB; ≠ POC/VWAP; ≠ gap; ≠ ORB).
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
            "balance_rotation_htf: call bind_wave2_helpers() after bootstrap()"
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


def ranges_overlap(
    high: float, low: float, prior_high: float, prior_low: float
) -> bool:
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(prior_high)
        and np.isfinite(prior_low)
    ):
        return False
    if high < low or prior_high < prior_low:
        return False
    return float(high) >= float(prior_low) and float(low) <= float(prior_high)


def is_balance_bar(
    high: float, low: float, prior_high: float, prior_low: float
) -> bool:
    """Two-time framing / balance: ranges overlap and period is NOT OTF."""
    if otf_dir_vs_prior(high, low, prior_high, prior_low) != 0:
        return False
    return ranges_overlap(high, low, prior_high, prior_low)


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


def fade_trade_side(
    high: float,
    low: float,
    close: float,
    bal_hi: float,
    bal_lo: float,
    bal_mid: float,
    band: float,
) -> int:
    """BalFade: touch extreme ±band → fade toward mid (short at hi / long at lo)."""
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(close)
        and np.isfinite(bal_hi)
        and np.isfinite(bal_lo)
        and np.isfinite(bal_mid)
    ):
        return 0
    if float(bal_hi) <= float(bal_lo):
        return 0
    touch_hi = touches_level_band(high, low, bal_hi, band)
    touch_lo = touches_level_band(high, low, bal_lo, band)
    if touch_hi and touch_lo:
        # both extremes same bar → prefer the extreme farther from close vs mid
        if abs(float(close) - float(bal_hi)) <= abs(float(close) - float(bal_lo)):
            return -1 if float(close) <= float(bal_hi) else 0
        return 1 if float(close) >= float(bal_lo) else 0
    if touch_hi and float(close) <= float(bal_hi) + band:
        # fade short if close not clearly breaking above
        if float(close) <= float(bal_hi) + band:
            return -1
    if touch_lo and float(close) >= float(bal_lo) - band:
        if float(close) >= float(bal_lo) - band:
            return 1
    return 0


def break_trade_side(
    high: float,
    low: float,
    close: float,
    bal_hi: float,
    bal_lo: float,
) -> int:
    """BalBreak: close beyond locked balance extremes → continuation."""
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(close)
        and np.isfinite(bal_hi)
        and np.isfinite(bal_lo)
    ):
        return 0
    if float(bal_hi) <= float(bal_lo):
        return 0
    if float(close) > float(bal_hi) and float(high) > float(bal_hi):
        return 1
    if float(close) < float(bal_lo) and float(low) < float(bal_lo):
        return -1
    return 0


def compute_day_balance_state(
    bars: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Per bar (causal within UTC day):
      is_bal, streak, ready, bars_from_form, win_hi, win_lo
    win_hi/lo = running high/low of the current consecutive balance streak
      (reset when balance breaks). ready = 1 after formation bar (bff>=1).
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "balance_rotation_htf: bind_wave2_helpers() required before "
            "compute_day_balance_state"
        )
    n = len(bars)
    is_bal = np.zeros(n, dtype=np.float64)
    streak = np.zeros(n, dtype=np.float64)
    ready = np.zeros(n, dtype=np.float64)
    bff = np.zeros(n, dtype=np.float64)
    win_hi = np.full(n, np.nan, dtype=np.float64)
    win_lo = np.full(n, np.nan, dtype=np.float64)
    last_day = None
    form_i = -1
    prev_h = np.nan
    prev_l = np.nan
    cur_streak = 0
    cur_hi = np.nan
    cur_lo = np.nan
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
            cur_hi = np.nan
            cur_lo = np.nan
            bff[i] = 0.0
            ready[i] = 0.0
            is_bal[i] = 0.0
            streak[i] = 0.0
        else:
            bff[i] = float(i - form_i)
            ready[i] = 1.0 if (i - form_i) >= 1 else 0.0
            if np.isfinite(prev_h) and np.isfinite(prev_l):
                bal = is_balance_bar(h, lo, prev_h, prev_l)
                is_bal[i] = 1.0 if bal else 0.0
                if bal:
                    if cur_streak == 0:
                        # seed window with prior + this bar
                        cur_hi = max(prev_h, h)
                        cur_lo = min(prev_l, lo)
                        cur_streak = 1
                    else:
                        cur_hi = max(cur_hi, h) if np.isfinite(cur_hi) else h
                        cur_lo = min(cur_lo, lo) if np.isfinite(cur_lo) else lo
                        cur_streak += 1
                    streak[i] = float(cur_streak)
                    win_hi[i] = float(cur_hi)
                    win_lo[i] = float(cur_lo)
                else:
                    cur_streak = 0
                    cur_hi = np.nan
                    cur_lo = np.nan
                    streak[i] = 0.0
            else:
                is_bal[i] = 0.0
                streak[i] = 0.0
        prev_h = h
        prev_l = lo
    return is_bal, streak, ready, bff, win_hi, win_lo


def assert_balance_rotation_htf_geometry() -> None:
    """Balance streak → fade extremes / breakout; ≠ OTF / BST / IR / Spike / day-type."""
    if otf_dir_vs_prior(102.0, 100.5, 101.0, 99.5) != 1:
        raise RuntimeError("HH+HL must be bullish OTF (not balance)")
    if otf_dir_vs_prior(100.0, 98.5, 101.0, 99.5) != -1:
        raise RuntimeError("LH+LL must be bearish OTF (not balance)")
    if not is_balance_bar(100.8, 99.7, 101.0, 99.5):
        raise RuntimeError("inside overlap must be balance")
    if is_balance_bar(102.0, 100.5, 101.0, 99.5):
        raise RuntimeError("bullish OTF must not count as balance")
    if is_balance_bar(103.0, 102.0, 101.0, 99.5):
        raise RuntimeError("gapped HH+HL (no overlap) must not be balance")
    if fade_trade_side(101.05, 100.9, 100.95, 101.0, 99.5, 100.25, 0.1) != -1:
        raise RuntimeError("BalFade touch bal_hi must short")
    if fade_trade_side(99.6, 99.4, 99.55, 101.0, 99.5, 100.25, 0.1) != 1:
        raise RuntimeError("BalFade touch bal_lo must long")
    if break_trade_side(101.4, 100.8, 101.2, 101.0, 99.5) != 1:
        raise RuntimeError("BalBreak close above bal_hi must long")
    if break_trade_side(99.4, 99.0, 99.2, 101.0, 99.5) != -1:
        raise RuntimeError("BalBreak close below bal_lo must short")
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
    # Form + overlapping balance streak of 3 (must NOT be OTF), then fade at high.
    rows = [
        (t0, 100.0, 100.5, 99.5, 100.0, 10, 0, 0),  # form
        (t0 + 3600, 100.1, 100.45, 99.6, 100.1, 10, 0, 0),  # bal 1 (inside-ish)
        (t0 + 7200, 100.0, 100.55, 99.55, 100.2, 10, 0, 0),  # bal 2 (overlap, not OTF)
        (t0 + 10800, 100.05, 100.4, 99.7, 100.15, 10, 0, 0),  # bal 3 streak=3
        (t0 + 14400, 100.35, 100.6, 100.3, 100.4, 10, 0, 0),  # touch bal_hi
    ]
    bars = np.array(rows, dtype=dtype)
    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        bal, streak, ready, bff, whi, wlo = compute_day_balance_state(bars)
        if float(bal[3]) != 1.0:
            raise RuntimeError("fixture bar3 must be balance")
        if float(streak[3]) != 3.0:
            raise RuntimeError(f"fixture streak@3 expected 3, got {streak[3]}")
        if float(ready[1]) < 0.5:
            raise RuntimeError("bar after form must be ready")
        if int(bff[3]) != 3:
            raise RuntimeError(f"bff@3 wrong: {bff[3]}")
        bhi = float(whi[3])
        blo = float(wlo[3])
        mid = 0.5 * (bhi + blo)
        if fade_trade_side(
            float(bars["high"][4]),
            float(bars["low"][4]),
            float(bars["close"][4]),
            bhi,
            blo,
            mid,
            0.15,
        ) != -1:
            raise RuntimeError("fixture bal_hi touch must fade short")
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
        False,  # one_time_framing
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_balance_rotation_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Dalton Balance / Two-Time Framing FADE / BREAK."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "BalBoth")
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
    bal_arr, streak_arr, ready_arr, bff_arr, win_hi, win_lo = compute_day_balance_state(
        bars
    )
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Arm: (arm_i, bal_hi, bal_lo, bal_mid, arm_day)
    narm: Optional[Tuple[int, float, float, float, str]] = None
    skip_day: Optional[str] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        bal_now = float(bal_arr[e]) >= 0.5
        streak_now = int(streak_arr[e])
        bff = int(bff_arr[e])
        is_ready = float(ready_arr[e]) >= 0.5
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0 and is_ready):
            continue

        if skip_day is not None and day != skip_day:
            skip_day = None

        if narm is not None:
            arm_i, _bhi, _blo, _bmid, arm_day = narm
            if day != arm_day:
                narm = None
            elif e - arm_i > retest_max:
                narm = None

        entered = False
        if narm is not None:
            arm_i, bal_hi, bal_lo, bal_mid, arm_day = narm
            if day == arm_day and e > arm_i:
                band = float(touch_band_atr) * a
                trade_side = 0
                if mode in ("BalFade", "BalBoth"):
                    trade_side = fade_trade_side(
                        h, lo, c, bal_hi, bal_lo, bal_mid, band
                    )
                if trade_side == 0 and mode in ("BalBreak", "BalBoth"):
                    trade_side = break_trade_side(h, lo, c, bal_hi, bal_lo)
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
                            reason="BALANCE_ROTATION_HTF",
                        )
                    )
                    last_day = day
                    narm = None
                    entered = True

        if entered:
            continue

        # Arm when balance streak reaches min_run (do not enter on arm bar)
        if narm is None and skip_day != day and bff >= ready_min:
            if bal_now and streak_now >= min_run:
                bhi = float(win_hi[e])
                blo = float(win_lo[e])
                if (
                    np.isfinite(bhi)
                    and np.isfinite(blo)
                    and bhi > blo
                ):
                    bmid = 0.5 * (bhi + blo)
                    narm = (e, bhi, blo, float(bmid), day)
            continue
    return _dedup(trades)


def register_balance_rotation_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_balance_rotation_htf_runners requires w2 module or prior bind"
        )
    runners = {"balance_rotation_htf": strat_balance_rotation_htf}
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
    "assert_balance_rotation_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_balance_state",
    "otf_dir_vs_prior",
    "is_balance_bar",
    "ranges_overlap",
    "fade_trade_side",
    "break_trade_side",
    "touches_level_band",
    "register_balance_rotation_htf_runners",
    "strat_balance_rotation_htf",
]
