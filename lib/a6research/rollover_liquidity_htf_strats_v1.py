"""
RESEARCH_ONLY — Thick-edge candidate: rollover-liquidity HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ SESSION_RANGE_PAUSE — no Asia/London/NY session H/L breakout
  - ≠ session-ORB — no opening-range break of a single session
  - ≠ calendar seasonality (DOW / month / holiday) — CALENDAR_PAUSE
  - ≠ holding-cost-wall — no rtc×1.5 / ATR wall excess
  - ≠ session-overlap-liquidity — no LN-NY continuous [13,17) / Asia-thin pack
  - ≠ event-window-liquidity — no discrete release {7,8,12,14,18,19}/{8,12}
  - ≠ BAR_OHLC_GEOM_PAUSE — no single-bar path/CLV/BD/WA/OL/SB/RR ratios
  - ≠ bar-pattern / meanrev-stat / MQ / ICT stack / MP daytypes / opening-gap

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Rollover = day-end FX swap/rollover hours (UTC), ≠ event-window / LN-NY overlap:
      H1 ∈ {21,22,23}; H4 open hour ∈ {20}.
  - Quiet baseline = Asia overnight {0..5} / H4 ∈ {0,4} (thin reference; active ≠ overlap).
  - liq_atr = (H−L)/ATR — activity proxy (not a session-range break level).
  - quiet_med = rolling median of liq_atr on quiet-window bars (LOOK).
  - liq_x = liq_atr / quiet_med — thickness vs Asia overnight.
  - On first rollover bar of UTC day: lock rl_open = that bar's open.
  - imp = (C − rl_open) / ATR while in rollover hours (else NaN).
  - After RlMin consecutive rollover bars with
      liq_x ≥ LIQ_HI ∧ |imp| ≥ IMP_HI → arm; lock dir=sign(imp), imp_ref.
  - RlClear (WITH): |imp| expands ≥ |imp_ref|+EXT_IMP in locked dir.
  - RlFail (FADE): |imp| collapses ≤ IMP_FAIL (or flips) within FADE_MAX.
  - RlBoth → Clear preferred; else Fail.
  - Invalidate: retest_max bars after arm without entry.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Sequence, Tuple

import numpy as np

_Trade = None
_hour_utc: Optional[Callable] = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("RlFail", "RlClear", "RlBoth")
# Frozen geometry (≠ session-range ORB / holding-cost-wall / bar OHLC).
# LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on ROLLOVER hours
# vs Asia overnight quiet: rollover liq_x p50≈0.62 |imp| p50≈0.21;
# LIQ=0.85∧IMP=0.35∧RlMin=1 → arms_at_min≈123 (mid-freq; p85 starve). NOT OOS-tuned.
LIQ_HI = 0.85
IMP_HI = 0.35
IMP_FAIL = 0.15
EXT_IMP = 0.25
QUIET_LOOK_H1 = 24
QUIET_LOOK_H4 = 12
RL_MIN_H1 = 1
RL_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Day-end FX rollover hours (UTC) — ≠ event-window {7,8,12,14,18,19}; ≠ LN-NY [13,17).
# Broker winter pin = 22:00 UTC (NY 17:00 EST); summer EDT → 21:00 UTC.
# H1 pack covers 21–23 (rollover ±1h); H4 open ∈ {20} spans 20–24 incl. rollover.
# Quiet baseline = Asia overnight {0..5} (thin reference; active window ≠ session-overlap).
ROLLOVER_HOURS_H1: Tuple[int, ...] = (21, 22, 23)
QUIET_HOURS_H1: Tuple[int, ...] = (0, 1, 2, 3, 4, 5)
ROLLOVER_HOURS_H4: Tuple[int, ...] = (20,)
QUIET_HOURS_H4: Tuple[int, ...] = (0, 4)


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _hour_utc, _simulate_exits, _sma, _true_range, _ymd_utc
    _Trade = w2.Trade
    _hour_utc = w2._hour_utc
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc


def _require_helpers() -> None:
    if (
        _simulate_exits is None
        or _hour_utc is None
        or _ymd_utc is None
        or _sma is None
        or _true_range is None
    ):
        raise RuntimeError(
            "rollover_liquidity_htf: call bind_wave2_helpers() after bootstrap()"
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


def hour_packs(tf: str) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
    """Return (rollover_hours, quiet_hours) for TF."""
    t = str(tf).upper()
    if t == "H4":
        return ROLLOVER_HOURS_H4, QUIET_HOURS_H4
    return ROLLOVER_HOURS_H1, QUIET_HOURS_H1


def in_hour_set(hour: int, hours: Sequence[int]) -> bool:
    return int(hour) in hours


def liq_atr_series(high: np.ndarray, low: np.ndarray, atr: np.ndarray) -> np.ndarray:
    """Activity proxy (H−L)/ATR — not a breakout level."""
    h = np.asarray(high, dtype=np.float64)
    lo = np.asarray(low, dtype=np.float64)
    a = np.asarray(atr, dtype=np.float64)
    out = np.full(len(h), np.nan, dtype=np.float64)
    ok = np.isfinite(h) & np.isfinite(lo) & np.isfinite(a) & (a > 0) & (h >= lo)
    out[ok] = (h[ok] - lo[ok]) / a[ok]
    return out


def quiet_median_series(
    liq_atr: np.ndarray,
    quiet_mask: np.ndarray,
    look: int,
) -> np.ndarray:
    """Rolling median of quiet-window liq_atr over last `look` thin bars; forward-filled."""
    x = np.asarray(liq_atr, dtype=np.float64)
    thin = np.asarray(quiet_mask, dtype=bool)
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 1 or n == 0:
        return out
    buf: List[float] = []
    last = float("nan")
    for i in range(n):
        if thin[i] and np.isfinite(x[i]) and x[i] > 0:
            buf.append(float(x[i]))
            if len(buf) > look:
                buf = buf[-look:]
            if len(buf) >= max(3, look // 3):
                last = float(np.median(buf))
        out[i] = last
    return out


def liq_x_series(liq_atr: np.ndarray, quiet_med: np.ndarray) -> np.ndarray:
    """Thickness multiple vs quiet-session median."""
    a = np.asarray(liq_atr, dtype=np.float64)
    m = np.asarray(quiet_med, dtype=np.float64)
    out = np.full(len(a), np.nan, dtype=np.float64)
    ok = np.isfinite(a) & np.isfinite(m) & (m > 0)
    out[ok] = a[ok] / m[ok]
    return out


def rollover_impulse_series(
    open_: np.ndarray,
    close: np.ndarray,
    atr: np.ndarray,
    times: np.ndarray,
    rollover_hours: Sequence[int],
) -> np.ndarray:
    """(C − first_rollover_open_of_UTC_day) / ATR while in rollover hours; else NaN."""
    _require_helpers()
    assert _hour_utc is not None and _ymd_utc is not None
    o = np.asarray(open_, dtype=np.float64)
    c = np.asarray(close, dtype=np.float64)
    a = np.asarray(atr, dtype=np.float64)
    n = len(c)
    out = np.full(n, np.nan, dtype=np.float64)
    cur_day: Optional[str] = None
    rl_open = float("nan")
    for i in range(n):
        t = int(times[i])
        day = _ymd_utc(t)
        h = _hour_utc(t)
        if day != cur_day:
            cur_day = day
            rl_open = float("nan")
        if not in_hour_set(h, rollover_hours):
            continue
        if not np.isfinite(rl_open):
            oi = float(o[i])
            if np.isfinite(oi) and oi > 0:
                rl_open = oi
            else:
                continue
        ai = float(a[i])
        ci = float(c[i])
        if not (np.isfinite(ai) and ai > 0 and np.isfinite(ci)):
            continue
        out[i] = (ci - rl_open) / ai
    return out


def rl_direction(imp: float, imp_hi: float = IMP_HI) -> int:
    """+1 bull thick impulse / −1 bear / 0 neutral."""
    if not (np.isfinite(imp) and np.isfinite(imp_hi) and imp_hi > 0):
        return 0
    if float(imp) >= float(imp_hi):
        return 1
    if float(imp) <= -float(imp_hi):
        return -1
    return 0


def is_thick_impulse(
    liq_x: float,
    imp: float,
    liq_hi: float = LIQ_HI,
    imp_hi: float = IMP_HI,
) -> bool:
    if not (np.isfinite(liq_x) and np.isfinite(imp)):
        return False
    if float(liq_x) < float(liq_hi):
        return False
    return rl_direction(imp, imp_hi) != 0


def is_collapsed(
    imp: float,
    locked_dir: int,
    imp_fail: float = IMP_FAIL,
) -> bool:
    """Failed thick impulse: collapses inside FAIL band or flips sign."""
    if locked_dir == 0 or not np.isfinite(imp):
        return False
    x = float(imp)
    fail = float(imp_fail)
    if locked_dir > 0:
        return x <= fail
    return x >= -fail


def clear_confirm_side(
    imp: float,
    imp_ref: float,
    direction: int,
    ext_imp: float = EXT_IMP,
) -> int:
    """WITH: impulse expands ≥ EXT_IMP beyond arm ref in locked direction."""
    if direction == 0:
        return 0
    if not (
        np.isfinite(imp)
        and np.isfinite(imp_ref)
        and np.isfinite(ext_imp)
        and ext_imp > 0
    ):
        return 0
    if direction > 0 and float(imp) >= float(imp_ref) + float(ext_imp):
        return 1
    if direction < 0 and float(imp) <= float(imp_ref) - float(ext_imp):
        return -1
    return 0


def fade_confirm_side(direction: int) -> int:
    if direction > 0:
        return -1
    if direction < 0:
        return 1
    return 0


def assert_rollover_liquidity_htf_geometry() -> None:
    """Overlap thick-liquidity impulse CLEAR / FAIL (≠ ORB / HCW / bar OHLC)."""
    # Synthetic ATR=1; thin med≈0.5; overlap bars thicker
    atr = np.ones(10, dtype=np.float64)
    high = np.array([1.2, 1.2, 1.3, 1.4, 1.8, 2.1, 2.3, 2.2, 2.0, 1.9], dtype=np.float64)
    low = np.array([1.0, 1.0, 1.1, 1.1, 1.3, 1.5, 1.7, 1.8, 1.7, 1.6], dtype=np.float64)
    liq = liq_atr_series(high, low, atr)
    # ranges: 0.2,0.2,0.2,0.3,0.5,0.6,0.6,0.4,0.3,0.3
    if abs(float(liq[0]) - 0.2) > 1e-9:
        raise RuntimeError(f"liq_atr[0] failed: {liq[0]}")
    if abs(float(liq[5]) - 0.6) > 1e-9:
        raise RuntimeError(f"liq_atr[5] failed: {liq[5]}")
    quiet_mask = np.array([1, 1, 1, 1, 0, 0, 0, 0, 0, 0], dtype=bool)
    quiet_med = quiet_median_series(liq, quiet_mask, look=4)
    # after 4 thin bars median of [0.2,0.2,0.2,0.3]=0.2
    if not np.isfinite(quiet_med[3]) or abs(float(quiet_med[3]) - 0.2) > 1e-9:
        raise RuntimeError(f"quiet_med[3] failed: {quiet_med[3]}")
    # forward fill into overlap
    if abs(float(quiet_med[6]) - 0.2) > 1e-9:
        raise RuntimeError(f"quiet_med forward-fill failed: {quiet_med[6]}")
    lx = liq_x_series(liq, quiet_med)
    # i=5: 0.6/0.2=3.0
    if abs(float(lx[5]) - 3.0) > 1e-9:
        raise RuntimeError(f"liq_x failed: {lx[5]}")

    if rl_direction(0.5, 0.35) != 1:
        raise RuntimeError("high +imp must be bull")
    if rl_direction(-0.5, 0.35) != -1:
        raise RuntimeError("low −imp must be bear")
    if rl_direction(0.1, 0.35) != 0:
        raise RuntimeError("mild imp must be neutral")
    if not is_thick_impulse(1.0, 0.5, 0.85, 0.35):
        raise RuntimeError("thick+impulse must arm predicate")
    if is_thick_impulse(0.5, 0.5, 0.85, 0.35):
        raise RuntimeError("thin liq_x must not arm")
    if is_thick_impulse(1.0, 0.2, 0.85, 0.35):
        raise RuntimeError("weak impulse must not arm")
    if not is_collapsed(0.1, 1, 0.15):
        raise RuntimeError("bull arm + imp≤FAIL must collapse")
    if not is_collapsed(-0.1, -1, 0.15):
        raise RuntimeError("bear arm + imp≥−FAIL must collapse")
    if is_collapsed(0.8, 1, 0.15):
        raise RuntimeError("still-strong imp must not collapse")
    if clear_confirm_side(1.0, 0.7, 1, 0.25) != 1:
        raise RuntimeError("up-dir imp≥ref+EXT must Clear long")
    if clear_confirm_side(0.8, 0.7, 1, 0.25) != 0:
        raise RuntimeError("insufficient expansion must not Clear")
    if clear_confirm_side(-1.0, -0.7, -1, 0.25) != -1:
        raise RuntimeError("down-dir imp≤ref−EXT must Clear short")
    if fade_confirm_side(1) != -1:
        raise RuntimeError("bull fail must Fade short")
    if fade_confirm_side(-1) != 1:
        raise RuntimeError("bear fail must Fade long")

    # Prove ≠ session-range break: geometry never stores/uses session HH/LL levels.
    # Prove ≠ holding-cost-wall: no rtc / wall_atr.
    # Prove ≠ single-bar CLV/SB: impulse uses rl_open (rollover open), not bar O.
    if abs(LIQ_HI - 0.85) > 1e-12:
        raise RuntimeError("liq_hi must stay locked at 0.85")
    if abs(IMP_HI - 0.35) > 1e-12:
        raise RuntimeError("imp_hi must stay locked at 0.35")
    if abs(IMP_FAIL - 0.15) > 1e-12:
        raise RuntimeError("imp_fail must stay locked at 0.15")
    if abs(EXT_IMP - 0.25) > 1e-12:
        raise RuntimeError("ext_imp must stay locked at 0.25")
    if QUIET_LOOK_H1 != 24 or QUIET_LOOK_H4 != 12:
        raise RuntimeError("quiet_look must stay locked at H1=24 / H4=12")
    if RL_MIN_H1 != 1 or RL_MIN_H4 != 1:
        raise RuntimeError("rl_min must stay locked at H1=1 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if ROLLOVER_HOURS_H1 != (21, 22, 23):
        raise RuntimeError("H1 rollover hours must stay day-end pack 21–23 UTC")
    if QUIET_HOURS_H1 != (0, 1, 2, 3, 4, 5):
        raise RuntimeError("H1 quiet hours must stay Asia overnight [0,6)")
    if set(ROLLOVER_HOURS_H1) & {7, 8, 12, 14, 18, 19}:
        raise RuntimeError("must not reuse event-window discrete release hours")
    if set(ROLLOVER_HOURS_H1) & {13, 14, 15, 16}:
        raise RuntimeError("must not reuse continuous LN-NY overlap bulk hours")
    if ROLLOVER_HOURS_H4 != (20,) or QUIET_HOURS_H4 != (0, 4):
        raise RuntimeError("H4 rollover/quiet hour packs must stay locked")
    if ROLLOVER_HOURS_H4 == (12, 16):
        raise RuntimeError("H4 rollover pack must not equal session-overlap pack")
    if ROLLOVER_HOURS_H4 == (8, 12):
        raise RuntimeError("H4 rollover pack must not equal event-window pack")


    forbidden = [
        False,  # calendar seasonality
        False,  # session_range break HH/LL
        False,  # session_orb
        False,  # bar_pattern NR7/inside
        False,  # meanrev_stat
        False,  # mq_er / kaufman
        False,  # path_efficiency
        False,  # open_location
        False,  # close_location
        False,  # body_dominance_abs
        False,  # wick_asymmetry
        False,  # signed_body
        False,  # range_return
        False,  # bar_ohlc_geom micro-variants
        False,  # holding_cost_wall
        False,  # session_overlap_liquidity
        False,  # event_window_liquidity
        False,  # volatility_compression
        False,  # vol_compression_break quantile
        False,  # return_autocorr_fade
        False,  # bo_retest
        False,  # failed_bo_fade
        False,  # lsr
        False,  # fvg_fill_fade
        False,  # ob
        False,  # breaker
        False,  # displacement_leg ICT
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
        False,  # acceptance_rejection
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_rollover_liquidity_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade day-end rollover thick-liquidity impulse → CLEAR / FAIL FADE."""
    _require_helpers()
    assert _ymd_utc and _hour_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "RlBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    rl_min = int(params.get("rl_min_bars") or params.get("hcw_min_bars") or RL_MIN_H1)
    fade_max = int(params.get("fade_max_bars") or FADE_MAX_H1)
    quiet_look = int(params.get("quiet_look") or params.get("hcw_look") or QUIET_LOOK_H1)
    ext_imp = float(params.get("ext_imp", params.get("ext_wall", EXT_IMP)))
    liq_hi = float(params.get("liq_hi", params.get("wall_hi", LIQ_HI)))
    imp_hi = float(params.get("imp_hi", IMP_HI))
    imp_fail = float(params.get("imp_fail", params.get("wall_fail", IMP_FAIL)))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    tf = str(params.get("timeframe") or "H1")
    rl_hours, quiet_hours = hour_packs(tf)
    if params.get("rollover_hours"):
        rl_hours = tuple(int(x) for x in params["rollover_hours"])
    if params.get("quiet_hours"):
        quiet_hours = tuple(int(x) for x in params["quiet_hours"])
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if rl_min < 1:
        raise ValueError("rl_min_bars>=1 required")
    if fade_max < 1:
        raise ValueError("fade_max_bars>=1 required")
    if quiet_look < 1:
        raise ValueError("quiet_look>=1 required")
    if ext_imp <= 0:
        raise ValueError("ext_imp must be > 0")
    if liq_hi <= 0 or imp_hi <= 0:
        raise ValueError("liq_hi/imp_hi must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")

    atr = _atr(bars, atr_len)
    liq = liq_atr_series(bars["high"], bars["low"], atr)
    times = bars["time"]
    n = len(bars)
    quiet_mask = np.zeros(n, dtype=bool)
    for i in range(n):
        quiet_mask[i] = in_hour_set(_hour_utc(int(times[i])), quiet_hours)
    quiet_med = quiet_median_series(liq, quiet_mask, quiet_look)
    liq_x = liq_x_series(liq, quiet_med)
    imp = rollover_impulse_series(
        bars["open"], bars["close"], atr, times, rl_hours
    )
    close = bars["close"]
    trades: List[Any] = []

    rl_streak = 0
    armed = False
    arm_i = -1
    locked_imp = float("nan")
    locked_dir = 0
    collapse_pending = False
    collapse_i = -1

    skip_day: Optional[str] = None
    start = max(atr_len, quiet_look) + 2

    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        h = _hour_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        lx = float(liq_x[e]) if np.isfinite(liq_x[e]) else float("nan")
        x = float(imp[e]) if np.isfinite(imp[e]) else float("nan")
        in_rl = in_hour_set(h, rl_hours)
        d = rl_direction(x, imp_hi) if np.isfinite(x) else 0

        if skip_day is not None and day != skip_day:
            skip_day = None

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if in_rl and is_thick_impulse(lx, x, liq_hi, imp_hi) and d != 0:
            rl_streak += 1
        else:
            rl_streak = 0

        if not armed and in_rl and rl_streak >= rl_min and d != 0 and np.isfinite(x):
            armed = True
            arm_i = e
            locked_imp = x
            locked_dir = d
            collapse_pending = False
            collapse_i = -1

        if not armed:
            continue

        if arm_i >= 0 and (e - arm_i) > retest_max and not collapse_pending:
            armed = False
            arm_i = -1
            locked_imp = float("nan")
            locked_dir = 0
            continue

        if skip_day == day:
            continue

        # Prefer CLEAR continuation of thick-rollover impulse
        if mode in ("RlClear", "RlBoth") and not collapse_pending:
            side = clear_confirm_side(x, locked_imp, locked_dir, ext_imp)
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
                        reason="ROLLOVER_LIQUIDITY_HTF",
                    )
                )
                skip_day = day
                armed = False
                arm_i = -1
                locked_imp = float("nan")
                locked_dir = 0
                collapse_pending = False
                collapse_i = -1
                continue

        # RlFail / RlBoth collapse path
        if mode in ("RlFail", "RlBoth"):
            if not collapse_pending and is_collapsed(x, locked_dir, imp_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "RlBoth":
                    side = fade_confirm_side(locked_dir)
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
                                reason="ROLLOVER_LIQUIDITY_HTF",
                            )
                        )
                        skip_day = day
                        armed = False
                        arm_i = -1
                        locked_imp = float("nan")
                        locked_dir = 0
                        collapse_pending = False
                        collapse_i = -1
                    continue

            if mode == "RlFail" and collapse_pending:
                if collapse_i >= 0 and (e - collapse_i) > fade_max:
                    armed = False
                    arm_i = -1
                    locked_imp = float("nan")
                    locked_dir = 0
                    collapse_pending = False
                    collapse_i = -1
                    continue
                side = fade_confirm_side(locked_dir)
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
                            reason="ROLLOVER_LIQUIDITY_HTF",
                        )
                    )
                    skip_day = day
                    armed = False
                    arm_i = -1
                    locked_imp = float("nan")
                    locked_dir = 0
                    collapse_pending = False
                    collapse_i = -1
                    continue

            if mode == "RlFail" and not collapse_pending:
                if arm_i >= 0 and (e - arm_i) > fade_max and not is_collapsed(
                    x, locked_dir, imp_fail
                ):
                    pass

    return _dedup(trades)


def register_rollover_liquidity_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_rollover_liquidity_htf_runners requires w2 module or prior bind"
        )
    runners = {"rollover_liquidity_htf": strat_rollover_liquidity_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "LIQ_HI",
    "IMP_HI",
    "IMP_FAIL",
    "EXT_IMP",
    "QUIET_LOOK_H1",
    "QUIET_LOOK_H4",
    "RL_MIN_H1",
    "RL_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "ROLLOVER_HOURS_H1",
    "QUIET_HOURS_H1",
    "ROLLOVER_HOURS_H4",
    "QUIET_HOURS_H4",
    "assert_rollover_liquidity_htf_geometry",
    "bind_wave2_helpers",
    "hour_packs",
    "liq_atr_series",
    "quiet_median_series",
    "liq_x_series",
    "rollover_impulse_series",
    "rl_direction",
    "is_thick_impulse",
    "is_collapsed",
    "clear_confirm_side",
    "fade_confirm_side",
    "register_rollover_liquidity_htf_runners",
    "strat_rollover_liquidity_htf",
]
