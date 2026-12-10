"""
RESEARCH_ONLY — Thick-edge candidate: Dalton ledge / shelf reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ balance-rotation-htf — BR = overlapping period *ranges* → locked box FADE mid /
      BREAK extremes. THIS FAMILY = horizontal *edge shelf* (highs OR lows cluster
      tightly while the opposite side stays wide) → DEPART → RECLAIM shelf / CONT
      through shelf. Not a two-time-framing balance box.
  - ≠ one-time-framing-htf — OTF = consecutive HH∧HL / LH∧LL directional framing.
  - ≠ buying-selling-tail-htf — BST = early-window TPO extreme singles.
  - ≠ initiative-responsive-htf — IR = prior-day mid Init/Resp.
  - ≠ spike-day / double-distribution / trend-day / normal-variation /
      normal-day / neutral-day — MP day-type labels; THIS = ledge building block.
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
  - Each HTF bar = one TPO period. Within UTC day after ready_min:
      Upper ledge = last min_run highs cluster within shelf_band·ATR AND
        (max_high − min_low) > 2·shelf_band·ATR (edge shelf, not flat balance box).
      Lower ledge = same for lows.
  - Prefer the tighter edge when both qualify; lock ledge_level (mean of clustered
    highs / lows) and ledge_side (+1 upper / −1 lower).
  - DEPART arm when |close − ledge| ≥ min_dev·ATR on the interior side
    (upper → close below; lower → close above).
  - Within retest_max from arm:
      * LedgeRec → first touch of ledge±band → trade WITH reclaim toward ledge
      * LedgeCont → first close beyond ledge±band in the reclaim-through direction
      * LedgeBoth → Rec preferred on touch; else Cont on close through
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

MODE_NAMES = ("LedgeRec", "LedgeCont", "LedgeBoth")
# Frozen geometry (≠ post-hoc run/band/ready/shelf pick; ≠ BR overlap box;
# ≠ OTF streak; ≠ BST early-tail; ≠ IR prior-mid; ≠ Spike late fade; ≠ MP day-type;
# ≠ PHL; ≠ SP; ≠ halfback; ≠ IB; ≠ POC/VWAP; ≠ gap; ≠ ORB).
TOUCH_BAND_ATR = 0.10
SHELF_BAND_ATR = 0.15
MIN_DEV_ATR = 0.50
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
            "ledge_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def ledge_from_window(
    highs: List[float],
    lows: List[float],
    shelf_band: float,
) -> Tuple[int, float, float]:
    """
    Detect upper/lower ledge from a window of ≥2 bars.

    Returns (side, level, tightness) where side=+1 upper / −1 lower / 0 none.
    tightness = clustered-edge span (smaller = tighter shelf). Prefer tighter.
    Edge shelf requires full window range > 2·shelf_band (≠ flat balance pancake).
    """
    if len(highs) < 2 or len(lows) < 2 or len(highs) != len(lows):
        return 0, float("nan"), float("inf")
    if not (np.isfinite(shelf_band) and shelf_band > 0):
        return 0, float("nan"), float("inf")
    if not all(np.isfinite(x) for x in highs) or not all(np.isfinite(x) for x in lows):
        return 0, float("nan"), float("inf")
    hi_max = max(highs)
    hi_min = min(highs)
    lo_max = max(lows)
    lo_min = min(lows)
    full_span = hi_max - lo_min
    if full_span <= 2.0 * float(shelf_band):
        # Too flat → balance-like pancake; not a Dalton edge ledge.
        return 0, float("nan"), float("inf")
    upper_span = hi_max - hi_min
    lower_span = lo_max - lo_min
    upper_ok = upper_span <= float(shelf_band)
    lower_ok = lower_span <= float(shelf_band)
    if upper_ok and lower_ok:
        if upper_span <= lower_span:
            return 1, float(sum(highs) / len(highs)), float(upper_span)
        return -1, float(sum(lows) / len(lows)), float(lower_span)
    if upper_ok:
        return 1, float(sum(highs) / len(highs)), float(upper_span)
    if lower_ok:
        return -1, float(sum(lows) / len(lows)), float(lower_span)
    return 0, float("nan"), float("inf")


def depart_side(
    close: float, ledge_level: float, ledge_side: int, min_dev: float, atr: float
) -> int:
    """
    Interior departure from locked ledge.

    Upper ledge (+1): close ≤ ledge − min_dev·ATR → departed below → reclaim long (+1).
    Lower ledge (−1): close ≥ ledge + min_dev·ATR → departed above → reclaim short (−1).
    Returns intended reclaim trade side, or 0 if not departed.
    """
    if ledge_side not in (1, -1):
        return 0
    if not (
        np.isfinite(close)
        and np.isfinite(ledge_level)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_dev > 0
    ):
        return 0
    thresh = float(min_dev) * float(atr)
    if ledge_side == 1:
        if float(close) <= float(ledge_level) - thresh:
            return 1  # reclaim long back to upper shelf
        return 0
    if float(close) >= float(ledge_level) + thresh:
        return -1  # reclaim short back to lower shelf
    return 0


def reclaim_trade_side(
    high: float,
    low: float,
    close: float,
    ledge_level: float,
    reclaim_side: int,
    band: float,
) -> int:
    """LedgeRec: touch ledge±band after departure → trade WITH reclaim toward ledge."""
    if reclaim_side not in (1, -1):
        return 0
    if not touches_level_band(high, low, ledge_level, band):
        return 0
    # Prefer still being on the departure side of the ledge (or on it).
    if reclaim_side == 1 and float(close) <= float(ledge_level) + band:
        return 1
    if reclaim_side == -1 and float(close) >= float(ledge_level) - band:
        return -1
    return 0


def cont_trade_side(
    high: float,
    low: float,
    close: float,
    ledge_level: float,
    reclaim_side: int,
    band: float,
) -> int:
    """
    LedgeCont: close through ledge±band in the reclaim-through direction
    (acceptance beyond the shelf after departure).
    """
    if reclaim_side not in (1, -1):
        return 0
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(close)
        and np.isfinite(ledge_level)
        and np.isfinite(band)
        and band >= 0
    ):
        return 0
    if reclaim_side == 1:
        # Through upper shelf upward
        if float(close) > float(ledge_level) + band and float(high) > float(ledge_level):
            return 1
        return 0
    if float(close) < float(ledge_level) - band and float(low) < float(ledge_level):
        return -1
    return 0


def compute_day_ledge_state(
    bars: np.ndarray,
    atr: np.ndarray,
    min_run: int,
    shelf_band_atr: float,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Per bar (causal within UTC day):
      ledge_side (+1/−1/0), ledge_level, shelf_span, ready, bff, streak

    streak = length of current qualifying ledge window ending at i (0 if none).
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "ledge_reclaim_htf: bind_wave2_helpers() required before "
            "compute_day_ledge_state"
        )
    if min_run < 2:
        raise ValueError("min_run>=2 required")
    n = len(bars)
    side_arr = np.zeros(n, dtype=np.float64)
    level_arr = np.full(n, np.nan, dtype=np.float64)
    span_arr = np.full(n, np.nan, dtype=np.float64)
    ready = np.zeros(n, dtype=np.float64)
    bff = np.zeros(n, dtype=np.float64)
    streak = np.zeros(n, dtype=np.float64)
    last_day = None
    form_i = -1
    day_highs: List[float] = []
    day_lows: List[float] = []
    for i in range(n):
        day = _ymd_utc(int(bars["time"][i]))
        h = float(bars["high"][i])
        lo = float(bars["low"][i])
        a = float(atr[i]) if i < len(atr) else float("nan")
        if day != last_day:
            last_day = day
            form_i = i
            day_highs = []
            day_lows = []
            bff[i] = 0.0
            ready[i] = 0.0
        else:
            bff[i] = float(i - form_i)
            ready[i] = 1.0 if (i - form_i) >= 1 else 0.0

        if np.isfinite(h) and np.isfinite(lo):
            day_highs.append(h)
            day_lows.append(lo)
        else:
            continue

        if not (np.isfinite(a) and a > 0):
            continue
        if len(day_highs) < min_run:
            continue
        shelf_band = float(shelf_band_atr) * a
        # Causal window: last min_run bars of this UTC day.
        wh = day_highs[-min_run:]
        wl = day_lows[-min_run:]
        side, level, tightness = ledge_from_window(wh, wl, shelf_band)
        if side == 0:
            continue
        side_arr[i] = float(side)
        level_arr[i] = float(level)
        span_arr[i] = float(tightness)
        streak[i] = float(min_run)
    return side_arr, level_arr, span_arr, ready, bff, streak


def assert_ledge_reclaim_htf_geometry() -> None:
    """Ledge shelf → depart → reclaim / cont; ≠ BR box / OTF / BST / IR / day-type."""
    # Upper shelf: highs tight, full range wide
    side, level, _t = ledge_from_window(
        [101.0, 101.05, 100.98],
        [99.0, 99.2, 99.1],
        0.15,
    )
    if side != 1:
        raise RuntimeError("tight highs + wide range must be upper ledge")
    if not (100.9 < level < 101.2):
        raise RuntimeError(f"upper ledge level unexpected: {level}")

    # Lower shelf
    side, level, _t = ledge_from_window(
        [101.5, 101.8, 101.6],
        [100.0, 100.05, 99.98],
        0.15,
    )
    if side != -1:
        raise RuntimeError("tight lows + wide range must be lower ledge")

    # Flat pancake (balance-like) must NOT count as ledge
    side, _level, _t = ledge_from_window(
        [100.1, 100.12, 100.08],
        [100.0, 100.02, 99.98],
        0.15,
    )
    if side != 0:
        raise RuntimeError("flat balance pancake must not be ledge")

    if depart_side(100.0, 101.0, 1, 0.50, 2.0) != 1:
        raise RuntimeError("depart below upper ledge must arm long reclaim")
    if depart_side(102.0, 101.0, -1, 0.50, 2.0) != -1:
        raise RuntimeError("depart above lower ledge must arm short reclaim")
    if depart_side(100.8, 101.0, 1, 0.50, 2.0) != 0:
        raise RuntimeError("insufficient departure must not arm")

    if reclaim_trade_side(101.05, 100.9, 100.95, 101.0, 1, 0.1) != 1:
        raise RuntimeError("touch upper ledge after depart must reclaim long")
    if reclaim_trade_side(100.1, 99.9, 100.05, 100.0, -1, 0.1) != -1:
        raise RuntimeError("touch lower ledge after depart must reclaim short")

    if cont_trade_side(101.3, 100.9, 101.2, 101.0, 1, 0.1) != 1:
        raise RuntimeError("close through upper ledge must Cont long")
    if cont_trade_side(99.9, 99.7, 99.8, 100.0, -1, 0.1) != -1:
        raise RuntimeError("close through lower ledge must Cont short")

    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if abs(SHELF_BAND_ATR - 0.15) > 1e-12:
        raise RuntimeError("shelf_band must stay locked at 0.15 ATR")
    if abs(MIN_DEV_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_dev must stay locked at 0.50 ATR")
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
    # Form + 3-bar upper ledge (highs ~101, lows ~99), then depart below, then reclaim.
    rows = [
        (t0, 100.0, 100.5, 99.5, 100.0, 10, 0, 0),  # form
        (t0 + 3600, 100.5, 101.02, 99.2, 100.4, 10, 0, 0),
        (t0 + 7200, 100.4, 101.05, 99.1, 100.3, 10, 0, 0),
        (t0 + 10800, 100.3, 100.98, 99.0, 100.2, 10, 0, 0),  # ledge ready streak=3
        (t0 + 14400, 100.0, 100.2, 99.0, 99.5, 10, 0, 0),  # depart below
        (t0 + 18000, 99.8, 101.05, 99.7, 100.9, 10, 0, 0),  # reclaim touch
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
        side_a, level_a, _span, ready, bff, streak = compute_day_ledge_state(
            bars, atr, min_run=3, shelf_band_atr=0.15
        )
        if float(side_a[3]) != 1.0:
            raise RuntimeError("fixture bar3 must be upper ledge")
        if float(streak[3]) != 3.0:
            raise RuntimeError(f"fixture streak@3 expected 3, got {streak[3]}")
        if float(ready[1]) < 0.5:
            raise RuntimeError("bar after form must be ready")
        if int(bff[3]) != 3:
            raise RuntimeError(f"bff@3 wrong: {bff[3]}")
        lvl = float(level_a[3])
        if depart_side(float(bars["close"][4]), lvl, 1, 0.50, 2.0) != 1:
            raise RuntimeError("fixture depart bar must arm long")
        if reclaim_trade_side(
            float(bars["high"][5]),
            float(bars["low"][5]),
            float(bars["close"][5]),
            lvl,
            1,
            0.15,
        ) != 1:
            raise RuntimeError("fixture reclaim touch must long")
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
        False,  # balance_rotation
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_ledge_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Dalton ledge / shelf RECLAIM / CONT."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "LedgeBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    ready_min = int(params.get("ready_min_bars") or READY_MIN_H1)
    min_run = int(params.get("min_run") or MIN_RUN_H1)
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    shelf_band_atr = float(params.get("shelf_band_atr", SHELF_BAND_ATR))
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
    if min_run < 2:
        raise ValueError("min_run>=2 required")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if shelf_band_atr <= 0:
        raise ValueError("shelf_band_atr must be > 0")
    if min_dev_atr <= 0:
        raise ValueError("min_dev_atr must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    side_arr, level_arr, _span, ready_arr, bff_arr, streak_arr = compute_day_ledge_state(
        bars, atr, min_run=min_run, shelf_band_atr=shelf_band_atr
    )
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    # Arm: (arm_i, ledge_level, reclaim_side, arm_day)
    narm: Optional[Tuple[int, float, int, str]] = None
    skip_day: Optional[str] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        ledge_side = int(side_arr[e])
        ledge_level = float(level_arr[e])
        streak_now = int(streak_arr[e])
        bff = int(bff_arr[e])
        is_ready = float(ready_arr[e]) >= 0.5
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0 and is_ready):
            continue

        if skip_day is not None and day != skip_day:
            skip_day = None

        if narm is not None:
            arm_i, _lvl, _rs, arm_day = narm
            if day != arm_day:
                narm = None
            elif e - arm_i > retest_max:
                narm = None

        entered = False
        if narm is not None:
            arm_i, lvl, reclaim_side, arm_day = narm
            if day == arm_day and e > arm_i:
                band = float(touch_band_atr) * a
                trade_side = 0
                if mode in ("LedgeRec", "LedgeBoth"):
                    trade_side = reclaim_trade_side(h, lo, c, lvl, reclaim_side, band)
                if trade_side == 0 and mode in ("LedgeCont", "LedgeBoth"):
                    trade_side = cont_trade_side(h, lo, c, lvl, reclaim_side, band)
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
                            reason="LEDGE_RECLAIM_HTF",
                        )
                    )
                    skip_day = day
                    narm = None
                    entered = True

        if entered:
            continue

        # Arm on departure from a qualifying ledge (do not enter on arm bar)
        if narm is None and skip_day != day and bff >= ready_min:
            if (
                ledge_side in (1, -1)
                and streak_now >= min_run
                and np.isfinite(ledge_level)
            ):
                rs = depart_side(c, ledge_level, ledge_side, min_dev_atr, a)
                if rs != 0:
                    narm = (e, float(ledge_level), int(rs), day)
            continue
    return _dedup(trades)


def register_ledge_reclaim_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_ledge_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"ledge_reclaim_htf": strat_ledge_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "TOUCH_BAND_ATR",
    "SHELF_BAND_ATR",
    "MIN_DEV_ATR",
    "MIN_RUN_H1",
    "MIN_RUN_H4",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_ledge_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_ledge_state",
    "ledge_from_window",
    "depart_side",
    "reclaim_trade_side",
    "cont_trade_side",
    "touches_level_band",
    "register_ledge_reclaim_htf_runners",
    "strat_ledge_reclaim_htf",
]
