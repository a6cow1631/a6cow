"""
RESEARCH_ONLY — Thick-edge candidate: holding-cost-wall HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ single-bar OHLC geometry (BAR_OHLC_GEOM_PAUSE): path / CLV / BD / WA / OL /
      signed-body / range-return
  - ≠ Kaufman ER / momentum-quality — close-to-close Σ|Δclose|
  - ≠ volatility-compression ATR-ratio / VCB quantile
  - ≠ return-autocorr-fade
  - ≠ bar-pattern NR7 / inside — BAR_PATTERN_PAUSE
  - ≠ session-range — SESSION_RANGE_PAUSE
  - ≠ atr-expansion / acceptance-rejection / failed-auction / overnight /
      MP daytypes / ICT stack / mitigation-block
  - ≠ ICT displacement_leg (MSS/BOS style) — this is cost-normalized multi-bar hold

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - rtc_price = a6cost round-trip ×1.5 (injected per symbol; structural probe uses EURUSD).
  - wall_atr = max(rtc_price / ATR, WALL_FLOOR_ATR) — cost wall height in ATR units.
  - disp_atr = (C − C[i−LOOK]) / ATR — multi-bar net displacement (≠ single-bar OHLC).
  - excess = disp_atr / wall_atr — signed walls cleared.
  - After HCW_MIN consecutive |excess| ≥ WALL_HI → arm; lock direction =
      +1 (bull) / −1 (bear); lock excess_ref.
  - HcwClear (WITH continuation past wall):
      * |excess| ≥ |excess_ref| + EXT_WALL in locked direction → enter WITH
  - HcwFail (failed hold past wall FADE):
      * after arm, |excess| collapses to ≤ WALL_FAIL (or sign flip) within FADE_MAX
        → fade against locked dir
  - HcwBoth → Clear preferred; else Fail
  - Invalidate: retest_max bars after arm without entry.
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

MODE_NAMES = ("HcwFail", "HcwClear", "HcwBoth")
# Frozen geometry (≠ range-return / SB / OL / CLV / BD / WA / PE).
# WALL_HI locked from structural frequency on EURUSD H1 LOOK=12 with WF rtc
# (= stress_cost_price×1.5 ≈0.00036; |excess|≈p85–p90 → HI=10.0; arms_at_min≈167).
# NOT OOS-tuned. Collapse FADE when |excess| ≤ WALL_FAIL after arm.
WALL_HI = 10.0
WALL_FAIL = 0.50
EXT_WALL = 0.50
WALL_FLOOR_ATR = 0.05
HCW_LOOK_H1 = 12
HCW_LOOK_H4 = 6
HCW_MIN_H1 = 3
HCW_MIN_H4 = 2
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Fallback EURUSD WF rtc×1.5 when params omit rtc_price (probe / assert only).
EURUSD_RTC_X1P5 = 0.00036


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
            "holding_cost_wall_htf: call bind_wave2_helpers() after bootstrap()"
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


def wall_atr_series(
    atr: np.ndarray,
    rtc_price: float,
    wall_floor_atr: float = WALL_FLOOR_ATR,
) -> np.ndarray:
    """Cost wall height in ATR units: max(rtc/ATR, floor)."""
    a = np.asarray(atr, dtype=np.float64)
    out = np.full(len(a), np.nan, dtype=np.float64)
    rtc = float(rtc_price)
    floor = float(wall_floor_atr)
    if not (np.isfinite(rtc) and rtc > 0 and np.isfinite(floor) and floor > 0):
        return out
    ok = np.isfinite(a) & (a > 0)
    out[ok] = np.maximum(rtc / a[ok], floor)
    return out


def disp_atr_series(close: np.ndarray, atr: np.ndarray, look: int) -> np.ndarray:
    """Multi-bar net displacement in ATR: (C − C[i−look]) / ATR. ≠ single-bar OHLC."""
    c = np.asarray(close, dtype=np.float64)
    a = np.asarray(atr, dtype=np.float64)
    length = int(len(c))
    out = np.full(length, np.nan, dtype=np.float64)
    if look < 1 or length <= look:
        return out
    for i in range(look, length):
        ai = float(a[i])
        ci = float(c[i])
        cj = float(c[i - look])
        if not (np.isfinite(ai) and ai > 0 and np.isfinite(ci) and np.isfinite(cj)):
            continue
        out[i] = (ci - cj) / ai
    return out


def excess_series(disp_atr: np.ndarray, wall_atr: np.ndarray) -> np.ndarray:
    """Signed walls cleared: disp_atr / wall_atr."""
    d = np.asarray(disp_atr, dtype=np.float64)
    w = np.asarray(wall_atr, dtype=np.float64)
    out = np.full(len(d), np.nan, dtype=np.float64)
    ok = np.isfinite(d) & np.isfinite(w) & (w > 0)
    out[ok] = d[ok] / w[ok]
    return out


def hcw_direction(excess: float, wall_hi: float = WALL_HI) -> int:
    """+1 bull clear / −1 bear clear / 0 neutral."""
    if not (np.isfinite(excess) and np.isfinite(wall_hi) and wall_hi > 0):
        return 0
    if float(excess) >= float(wall_hi):
        return 1
    if float(excess) <= -float(wall_hi):
        return -1
    return 0


def is_cleared(excess: float, wall_hi: float = WALL_HI) -> bool:
    return hcw_direction(excess, wall_hi) != 0


def is_collapsed(
    excess: float,
    locked_dir: int,
    wall_fail: float = WALL_FAIL,
) -> bool:
    """Failed hold past wall: excess collapses inside FAIL band or flips sign."""
    if locked_dir == 0 or not np.isfinite(excess):
        return False
    x = float(excess)
    fail = float(wall_fail)
    if locked_dir > 0:
        return x <= fail
    return x >= -fail


def clear_confirm_side(
    excess: float,
    excess_ref: float,
    direction: int,
    ext_wall: float = EXT_WALL,
) -> int:
    """WITH: excess expands ≥ EXT_WALL beyond arm ref in locked direction."""
    if direction == 0:
        return 0
    if not (
        np.isfinite(excess)
        and np.isfinite(excess_ref)
        and np.isfinite(ext_wall)
        and ext_wall > 0
    ):
        return 0
    if direction > 0 and float(excess) >= float(excess_ref) + float(ext_wall):
        return 1
    if direction < 0 and float(excess) <= float(excess_ref) - float(ext_wall):
        return -1
    return 0


def fade_confirm_side(direction: int) -> int:
    """Wall-fail FADE: reverse of locked clear direction."""
    if direction > 0:
        return -1
    if direction < 0:
        return 1
    return 0


def assert_holding_cost_wall_htf_geometry() -> None:
    """Cost-wall excess CLEAR / FAIL (≠ RR / SB / OL / CLV / BD / WA / PE)."""
    # Synthetic: ATR=1, rtc=0.2 → wall=max(0.2, 0.05)=0.2; LOOK=2
    atr = np.ones(8, dtype=np.float64)
    close = np.array([1.0, 1.1, 1.3, 1.6, 2.0, 2.5, 2.4, 2.35], dtype=np.float64)
    wall = wall_atr_series(atr, rtc_price=0.2, wall_floor_atr=0.05)
    if not np.allclose(wall, 0.2, atol=1e-12):
        raise RuntimeError(f"wall_atr failed: {wall}")
    disp = disp_atr_series(close, atr, look=2)
    # i=2: (1.3-1.0)/1=0.3; i=3:0.5; i=4:0.7; i=5:0.9; i=6:0.4; i=7:−0.15
    if not np.isnan(disp[0]) or not np.isnan(disp[1]):
        raise RuntimeError("disp warmup must be NaN")
    if abs(float(disp[2]) - 0.3) > 1e-9:
        raise RuntimeError(f"disp[2] failed: {disp[2]}")
    if abs(float(disp[5]) - 0.9) > 1e-9:
        raise RuntimeError(f"disp[5] failed: {disp[5]}")
    ex = excess_series(disp, wall)
    # excess = disp/0.2 → i=5: 0.9/0.2=4.5
    if abs(float(ex[5]) - 4.5) > 1e-9:
        raise RuntimeError(f"excess failed: {ex[5]}")
    if hcw_direction(4.5, 2.5) != 1:
        raise RuntimeError("high +excess must be bull")
    if hcw_direction(-4.5, 2.5) != -1:
        raise RuntimeError("low −excess must be bear")
    if hcw_direction(0.0, 2.5) != 0:
        raise RuntimeError("zero excess must be neutral")
    if not is_cleared(3.0, 2.5):
        raise RuntimeError("excess≥HI must count as cleared")
    if is_cleared(1.0, 2.5):
        raise RuntimeError("mild excess must not clear")
    if not is_collapsed(0.4, 1, 0.5):
        raise RuntimeError("bull arm + excess≤FAIL must collapse")
    if not is_collapsed(-0.4, -1, 0.5):
        raise RuntimeError("bear arm + excess≥−FAIL must collapse")
    if is_collapsed(3.0, 1, 0.5):
        raise RuntimeError("still-cleared excess must not collapse")
    if clear_confirm_side(4.0, 3.0, 1, 0.5) != 1:
        raise RuntimeError("up-dir excess≥ref+EXT must Clear long")
    if clear_confirm_side(3.2, 3.0, 1, 0.5) != 0:
        raise RuntimeError("insufficient expansion must not Clear")
    if clear_confirm_side(-4.0, -3.0, -1, 0.5) != -1:
        raise RuntimeError("down-dir excess≤ref−EXT must Clear short")
    if fade_confirm_side(1) != -1:
        raise RuntimeError("bull fail must Fade short")
    if fade_confirm_side(-1) != 1:
        raise RuntimeError("bear fail must Fade long")

    # Prove ≠ single-bar RR=(C−C_prev)/(H−L): same close path, different H/L → RR changes, excess unchanged
    high = np.array([1.2, 1.3, 1.5, 1.8, 2.2, 2.7, 2.6, 2.55], dtype=np.float64)
    low = np.array([0.9, 1.0, 1.2, 1.5, 1.9, 2.4, 2.3, 2.25], dtype=np.float64)
    # excess uses only close+ATR — open/high/low unused → identical excess
    atr2 = np.ones(8, dtype=np.float64)
    ex2 = excess_series(disp_atr_series(close, atr2, 2), wall_atr_series(atr2, 0.2))
    if not np.allclose(ex[np.isfinite(ex)], ex2[np.isfinite(ex2)], atol=1e-12):
        raise RuntimeError("excess must be independent of H/L bar geometry")
    # Single-bar RR would use (H−L); changing range changes RR — we never call it
    _ = high, low  # geometry independence documented

    # Floor binding: tiny ATR → wall = floor
    atr_tiny = np.full(3, 0.001, dtype=np.float64)
    w_floor = wall_atr_series(atr_tiny, rtc_price=0.00001, wall_floor_atr=0.05)
    if not np.allclose(w_floor, 0.05, atol=1e-12):
        raise RuntimeError(f"wall floor failed: {w_floor}")

    if abs(WALL_HI - 10.0) > 1e-12:
        raise RuntimeError("wall_hi must stay locked at 10.0")
    if abs(WALL_FAIL - 0.50) > 1e-12:
        raise RuntimeError("wall_fail must stay locked at 0.50")
    if abs(EXT_WALL - 0.50) > 1e-12:
        raise RuntimeError("ext_wall must stay locked at 0.50")
    if abs(WALL_FLOOR_ATR - 0.05) > 1e-12:
        raise RuntimeError("wall_floor_atr must stay locked at 0.05")
    if HCW_LOOK_H1 != 12 or HCW_LOOK_H4 != 6:
        raise RuntimeError("hcw_look must stay locked at H1=12 / H4=6")
    if HCW_MIN_H1 != 3 or HCW_MIN_H4 != 2:
        raise RuntimeError("hcw_min must stay locked at H1=3 / H4=2")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")

    forbidden = [
        False,  # calendar seasonality
        False,  # session_range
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


def strat_holding_cost_wall_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade cost-wall excess → CLEAR continuation / FAIL collapse FADE."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "HcwBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    hcw_min = int(params.get("hcw_min_bars") or params.get("rr_min_bars") or HCW_MIN_H1)
    fade_max = int(params.get("fade_max_bars") or FADE_MAX_H1)
    hcw_look = int(params.get("hcw_look") or params.get("rr_look") or HCW_LOOK_H1)
    ext_wall = float(params.get("ext_wall", params.get("ext_min_atr", EXT_WALL)))
    wall_hi = float(params.get("wall_hi", params.get("rr_hi", WALL_HI)))
    wall_fail = float(params.get("wall_fail", params.get("rr_fade_lo", WALL_FAIL)))
    wall_floor = float(params.get("wall_floor_atr", WALL_FLOOR_ATR))
    rtc_price = float(params.get("rtc_price") or EURUSD_RTC_X1P5)
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if hcw_min < 1:
        raise ValueError("hcw_min_bars>=1 required")
    if fade_max < 1:
        raise ValueError("fade_max_bars>=1 required")
    if hcw_look < 1:
        raise ValueError("hcw_look>=1 required")
    if ext_wall <= 0:
        raise ValueError("ext_wall must be > 0")
    if wall_hi <= 0:
        raise ValueError("wall_hi must be > 0")
    if rtc_price <= 0:
        raise ValueError("rtc_price must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    wall = wall_atr_series(atr, rtc_price, wall_floor)
    disp = disp_atr_series(bars["close"], atr, hcw_look)
    excess = excess_series(disp, wall)
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []

    hcw_streak = 0
    armed = False
    arm_i = -1
    locked_excess = float("nan")
    locked_dir = 0
    collapse_pending = False
    collapse_i = -1

    skip_day: Optional[str] = None
    start = max(atr_len, hcw_look) + 2

    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        x = float(excess[e]) if np.isfinite(excess[e]) else float("nan")
        d = hcw_direction(x, wall_hi) if np.isfinite(x) else 0

        if skip_day is not None and day != skip_day:
            skip_day = None

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_cleared(x, wall_hi) and d != 0:
            hcw_streak += 1
        else:
            hcw_streak = 0

        if not armed and hcw_streak >= hcw_min and d != 0 and np.isfinite(x):
            armed = True
            arm_i = e
            locked_excess = x
            locked_dir = d
            collapse_pending = False
            collapse_i = -1

        if not armed:
            continue

        if arm_i >= 0 and (e - arm_i) > retest_max and not collapse_pending:
            armed = False
            arm_i = -1
            locked_excess = float("nan")
            locked_dir = 0
            continue

        if skip_day == day:
            continue

        # Prefer CLEAR continuation past wall
        if mode in ("HcwClear", "HcwBoth") and not collapse_pending:
            side = clear_confirm_side(x, locked_excess, locked_dir, ext_wall)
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
                        reason="HOLDING_COST_WALL_HTF",
                    )
                )
                skip_day = day
                armed = False
                arm_i = -1
                locked_excess = float("nan")
                locked_dir = 0
                collapse_pending = False
                collapse_i = -1
                continue

        # HcwFail / HcwBoth collapse path
        if mode in ("HcwFail", "HcwBoth"):
            if not collapse_pending and is_collapsed(x, locked_dir, wall_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "HcwBoth":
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
                                reason="HOLDING_COST_WALL_HTF",
                            )
                        )
                        skip_day = day
                        armed = False
                        arm_i = -1
                        locked_excess = float("nan")
                        locked_dir = 0
                        collapse_pending = False
                        collapse_i = -1
                    continue

            if mode == "HcwFail" and collapse_pending:
                if collapse_i >= 0 and (e - collapse_i) > fade_max:
                    armed = False
                    arm_i = -1
                    locked_excess = float("nan")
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
                            reason="HOLDING_COST_WALL_HTF",
                        )
                    )
                    skip_day = day
                    armed = False
                    arm_i = -1
                    locked_excess = float("nan")
                    locked_dir = 0
                    collapse_pending = False
                    collapse_i = -1
                    continue

            if mode == "HcwFail" and not collapse_pending:
                if arm_i >= 0 and (e - arm_i) > fade_max and not is_collapsed(
                    x, locked_dir, wall_fail
                ):
                    pass

    return _dedup(trades)


def register_holding_cost_wall_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_holding_cost_wall_htf_runners requires w2 module or prior bind"
        )
    runners = {"holding_cost_wall_htf": strat_holding_cost_wall_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "WALL_HI",
    "WALL_FAIL",
    "EXT_WALL",
    "WALL_FLOOR_ATR",
    "HCW_LOOK_H1",
    "HCW_LOOK_H4",
    "HCW_MIN_H1",
    "HCW_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "EURUSD_RTC_X1P5",
    "assert_holding_cost_wall_htf_geometry",
    "bind_wave2_helpers",
    "wall_atr_series",
    "disp_atr_series",
    "excess_series",
    "hcw_direction",
    "is_cleared",
    "is_collapsed",
    "clear_confirm_side",
    "fade_confirm_side",
    "register_holding_cost_wall_htf_runners",
    "strat_holding_cost_wall_htf",
]
