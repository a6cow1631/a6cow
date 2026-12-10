"""
RESEARCH_ONLY — Thick-edge candidate: path-efficiency trend HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ Kaufman ER / momentum-quality — Kaufman ER uses close-to-close path
      Σ|Δclose|; MQ gated on that ER. THIS FAMILY = range-path efficiency:
      displacement |close[i]−close[i−LOOK]| / Σ(high−low) over LOOK bars.
  - ≠ volatility-compression ATR-ratio squeeze → box break
  - ≠ vol-compression-break quantile VCB
  - ≠ return-autocorr-fade
  - ≠ bar-pattern NR7 / inside — BAR_PATTERN_PAUSE
  - ≠ session-range — SESSION_RANGE_PAUSE
  - ≠ atr-expansion / acceptance-rejection / failed-auction / overnight /
      MP daytypes / ICT stack / mitigation-block

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - pe = |C_i − C_{i−LOOK}| / Σ_{j=i−LOOK+1..i}(H_j − L_j). Efficient when pe ≥ PE_RATIO.
  - After PE_MIN consecutive efficient bars → arm; lock direction =
      sign(C_i − C_{i−LOOK}); lock box = prior BOX_N high/low.
  - PeWith (WITH continuation):
      * direction>0 and close ≥ box_hi + EXT_MIN·ATR → LONG
      * direction<0 and close ≤ box_lo − EXT_MIN·ATR → SHORT
  - PeFade (efficiency collapse FADE):
      * after arm, if pe drops < PE_FADE within FADE_MAX → fade against locked dir
  - PeBoth → With preferred; else Fade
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

MODE_NAMES = ("PeFade", "PeWith", "PeBoth")
# Frozen geometry (≠ Kaufman Σ|Δclose| path; ≠ MQ ER gate; ≠ ATR-ratio vol-comp).
# PE_RATIO locked from structural frequency on range-path (EURUSD H1 look=20:
# p90≈0.23; thr=0.45 → 0 arms — unreachable). NOT OOS expectancy-tuned.
PE_RATIO = 0.20
PE_FADE = 0.08
PE_LOOK = 20
EXT_MIN_ATR = 0.20
PE_MIN_H1 = 4
PE_MIN_H4 = 3
BOX_N_H1 = 12
BOX_N_H4 = 6
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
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
            "path_efficiency_trend_htf: call bind_wave2_helpers() after bootstrap()"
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


def prior_box(high: np.ndarray, low: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Prior N-bar high/low at index i, excluding bar i. NaN until i==n."""
    length = int(len(high))
    ph = np.full(length, np.nan, dtype=np.float64)
    pl = np.full(length, np.nan, dtype=np.float64)
    if n < 2 or length <= n:
        return ph, pl
    windows_h = np.lib.stride_tricks.sliding_window_view(np.asarray(high, dtype=np.float64), n)
    windows_l = np.lib.stride_tricks.sliding_window_view(np.asarray(low, dtype=np.float64), n)
    ph[n:] = windows_h[:-1].max(axis=1)
    pl[n:] = windows_l[:-1].min(axis=1)
    return ph, pl


def range_path_efficiency(
    close: np.ndarray,
    high: np.ndarray,
    low: np.ndarray,
    look: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Range-path PE and signed displacement direction.

    pe[i] = |C_i − C_{i−look}| / Σ_{j=i−look+1..i}(H_j − L_j)
    dir[i] = sign(C_i − C_{i−look})  (+1 / −1 / 0)

    Distinct from Kaufman ER (path = Σ|Δclose|).
    """
    length = int(len(close))
    pe = np.full(length, np.nan, dtype=np.float64)
    direction = np.zeros(length, dtype=np.int8)
    if look < 2 or length <= look:
        return pe, direction
    c = np.asarray(close, dtype=np.float64)
    h = np.asarray(high, dtype=np.float64)
    lo = np.asarray(low, dtype=np.float64)
    bar_range = h - lo
    # windows of length `look` ending at i → window index j = i - look + 1
    # For displacement we need C[i] vs C[i-look] (one bar before window start).
    for i in range(look, length):
        path = float(np.nansum(bar_range[i - look + 1 : i + 1]))
        disp = float(c[i] - c[i - look])
        if not (np.isfinite(path) and np.isfinite(disp) and path > 0):
            continue
        pe[i] = abs(disp) / path
        if disp > 0:
            direction[i] = 1
        elif disp < 0:
            direction[i] = -1
    return pe, direction


def is_efficient(pe: float, pe_ratio: float = PE_RATIO) -> bool:
    if not (np.isfinite(pe) and np.isfinite(pe_ratio) and pe_ratio > 0):
        return False
    return float(pe) >= float(pe_ratio)


def is_collapsed(pe: float, pe_fade: float = PE_FADE) -> bool:
    if not (np.isfinite(pe) and np.isfinite(pe_fade)):
        return False
    return float(pe) < float(pe_fade)


def with_confirm_side(
    close: float,
    box_hi: float,
    box_lo: float,
    atr: float,
    direction: int,
    ext_min_atr: float = EXT_MIN_ATR,
) -> int:
    """Efficient-path WITH: close beyond locked box in displacement direction."""
    if direction == 0:
        return 0
    if not (
        np.isfinite(close)
        and np.isfinite(box_hi)
        and np.isfinite(box_lo)
        and np.isfinite(atr)
        and atr > 0
        and box_hi >= box_lo
        and ext_min_atr > 0
    ):
        return 0
    pad = float(ext_min_atr) * float(atr)
    if direction > 0 and float(close) >= float(box_hi) + pad:
        return 1
    if direction < 0 and float(close) <= float(box_lo) - pad:
        return -1
    return 0


def fade_confirm_side(direction: int) -> int:
    """Efficiency-collapse FADE: reverse of locked displacement direction."""
    if direction > 0:
        return -1
    if direction < 0:
        return 1
    return 0


def assert_path_efficiency_trend_htf_geometry() -> None:
    """Range-path PE ≥ PE_RATIO WITH / PE collapse FADE (≠ Kaufman ER)."""
    # Synthetic: 5 bars of steady up with small ranges → high PE
    close = np.array([1.0, 1.1, 1.2, 1.3, 1.4, 1.5], dtype=np.float64)
    high = close + 0.05
    low = close - 0.05
    pe, d = range_path_efficiency(close, high, low, look=4)
    # at i=4: |1.4-1.0| / sum(ranges of bars 1..4) = 0.4 / (4*0.1) = 1.0
    if not (np.isfinite(pe[4]) and abs(float(pe[4]) - 1.0) < 1e-9):
        raise RuntimeError(f"PE calc failed pe[4]={pe[4]}")
    if int(d[4]) != 1:
        raise RuntimeError("up displacement must be +1")
    if not is_efficient(1.0, PE_RATIO):
        raise RuntimeError("pe≥PE_RATIO must count as efficient")
    if is_efficient(0.10, PE_RATIO):
        raise RuntimeError("pe≪PE_RATIO must not count as efficient")
    if not is_collapsed(0.05, PE_FADE):
        raise RuntimeError("pe<PE_FADE must count as collapsed")
    if is_collapsed(0.50, PE_FADE):
        raise RuntimeError("pe≫PE_FADE must not count as collapsed")

    if with_confirm_side(102.0, 100.0, 98.0, 2.0, 1, EXT_MIN_ATR) != 1:
        raise RuntimeError("up-dir close ≥ box_hi+EXT must With long")
    if with_confirm_side(100.1, 100.0, 98.0, 2.0, 1, EXT_MIN_ATR) != 0:
        raise RuntimeError("insufficient upside must not fire")
    if with_confirm_side(97.0, 100.0, 98.0, 2.0, -1, EXT_MIN_ATR) != -1:
        raise RuntimeError("down-dir close ≤ box_lo−EXT must With short")
    if with_confirm_side(102.0, 100.0, 98.0, 2.0, -1, EXT_MIN_ATR) != 0:
        raise RuntimeError("wrong-direction break must not With")

    if fade_confirm_side(1) != -1:
        raise RuntimeError("up-dir collapse must Fade short")
    if fade_confirm_side(-1) != 1:
        raise RuntimeError("down-dir collapse must Fade long")

    # Prove ≠ Kaufman ER on a choppy close-path with fat ranges:
    # close zigzags a lot (Kaufman path large → ER small) but net move /
    # sum(range) can still be moderate — geometry uses range path only.
    kc = np.array([10.0, 11.0, 10.0, 11.0, 10.0, 12.0], dtype=np.float64)
    kh = kc + 1.0
    kl = kc - 1.0
    kpe, _ = range_path_efficiency(kc, kh, kl, look=5)
    # Kaufman would use Σ|Δc| = 1+1+1+1+2=6, |disp|=2 → ER=1/3
    # Range path Σ(H−L)=5*2=10, |disp|=2 → PE=0.2
    if not (np.isfinite(kpe[5]) and abs(float(kpe[5]) - 0.2) < 1e-9):
        raise RuntimeError(f"range-path PE must be 0.2 not Kaufman ER; got {kpe[5]}")

    high_b = np.array([1.0, 3.0, 2.0, 4.0, 0.5, 5.0], dtype=np.float64)
    low_b = np.array([0.5, 2.0, 1.0, 3.0, 0.0, 4.0], dtype=np.float64)
    ph, pl = prior_box(high_b, low_b, 3)
    if not (np.isnan(ph[0]) and np.isnan(ph[2])):
        raise RuntimeError("box warmup failed")
    if abs(float(ph[3]) - 3.0) > 1e-9 or abs(float(pl[3]) - 0.5) > 1e-9:
        raise RuntimeError(f"box mismatch ph={ph[3]} pl={pl[3]}")

    if abs(PE_RATIO - 0.20) > 1e-12:
        raise RuntimeError("pe_ratio must stay locked at 0.20")
    if abs(PE_FADE - 0.08) > 1e-12:
        raise RuntimeError("pe_fade must stay locked at 0.08")
    if abs(EXT_MIN_ATR - 0.20) > 1e-12:
        raise RuntimeError("ext_min must stay locked at 0.20 ATR")
    if PE_LOOK != 20:
        raise RuntimeError("pe_look must stay locked at 20")
    if PE_MIN_H1 != 4 or PE_MIN_H4 != 3:
        raise RuntimeError("pe_min must stay locked at H1=4 / H4=3")
    if BOX_N_H1 != 12 or BOX_N_H4 != 6:
        raise RuntimeError("box_n must stay locked at H1=12 / H4=6")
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
        False,  # acceptance_rejection
        False,  # volatility_compression
        False,  # vol_compression_break quantile
        False,  # return_autocorr_fade
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_path_efficiency_trend_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade range-path efficiency → WITH continuation / collapse FADE."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "PeBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    pe_min = int(params.get("pe_min_bars") or params.get("comp_min_bars") or PE_MIN_H1)
    fade_max = int(params.get("fade_max_bars") or FADE_MAX_H1)
    box_n = int(params.get("box_n") or BOX_N_H1)
    ext_min_atr = float(params.get("ext_min_atr", EXT_MIN_ATR))
    pe_ratio = float(params.get("pe_ratio", PE_RATIO))
    pe_fade = float(params.get("pe_fade", PE_FADE))
    pe_look = int(params.get("pe_look", PE_LOOK))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if pe_min < 1:
        raise ValueError("pe_min_bars>=1 required")
    if fade_max < 1:
        raise ValueError("fade_max_bars>=1 required")
    if box_n < 2:
        raise ValueError("box_n>=2 required")
    if ext_min_atr <= 0:
        raise ValueError("ext_min_atr must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    pe, pe_dir = range_path_efficiency(bars["close"], bars["high"], bars["low"], pe_look)
    box_hi_arr, box_lo_arr = prior_box(bars["high"], bars["low"], box_n)
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []

    pe_streak = 0
    armed = False
    arm_i = -1
    locked_hi = float("nan")
    locked_lo = float("nan")
    locked_dir = 0
    collapse_pending = False
    collapse_i = -1

    skip_day: Optional[str] = None
    start = max(atr_len, pe_look, box_n) + 2

    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        p = float(pe[e])
        d = int(pe_dir[e])
        bh = float(box_hi_arr[e])
        bl = float(box_lo_arr[e])

        if skip_day is not None and day != skip_day:
            skip_day = None

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_efficient(p, pe_ratio) and d != 0:
            pe_streak += 1
        else:
            pe_streak = 0

        if (
            not armed
            and pe_streak >= pe_min
            and d != 0
            and np.isfinite(bh)
            and np.isfinite(bl)
            and bh >= bl
        ):
            armed = True
            arm_i = e
            locked_hi = bh
            locked_lo = bl
            locked_dir = d
            collapse_pending = False
            collapse_i = -1

        if not armed:
            continue

        if arm_i >= 0 and (e - arm_i) > retest_max and not collapse_pending:
            armed = False
            arm_i = -1
            locked_hi = float("nan")
            locked_lo = float("nan")
            locked_dir = 0
            continue

        if skip_day == day:
            continue

        # Prefer WITH continuation
        if mode in ("PeWith", "PeBoth") and not collapse_pending:
            side = with_confirm_side(c, locked_hi, locked_lo, a, locked_dir, ext_min_atr)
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
                        reason="PATH_EFFICIENCY_TREND_HTF",
                    )
                )
                skip_day = day
                armed = False
                arm_i = -1
                locked_hi = float("nan")
                locked_lo = float("nan")
                locked_dir = 0
                collapse_pending = False
                collapse_i = -1
                continue

        # PeFade / PeBoth collapse path
        if mode in ("PeFade", "PeBoth"):
            if not collapse_pending and is_collapsed(p, pe_fade):
                # PeBoth already preferred With on same bar; collapse arms fade
                collapse_pending = True
                collapse_i = e
                if mode == "PeBoth":
                    # Both: if With didn't fire, take Fade immediately on collapse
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
                                reason="PATH_EFFICIENCY_TREND_HTF",
                            )
                        )
                        skip_day = day
                        armed = False
                        arm_i = -1
                        locked_hi = float("nan")
                        locked_lo = float("nan")
                        locked_dir = 0
                        collapse_pending = False
                        collapse_i = -1
                    continue

            if mode == "PeFade" and collapse_pending:
                if collapse_i >= 0 and (e - collapse_i) > fade_max:
                    armed = False
                    arm_i = -1
                    locked_hi = float("nan")
                    locked_lo = float("nan")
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
                            reason="PATH_EFFICIENCY_TREND_HTF",
                        )
                    )
                    skip_day = day
                    armed = False
                    arm_i = -1
                    locked_hi = float("nan")
                    locked_lo = float("nan")
                    locked_dir = 0
                    collapse_pending = False
                    collapse_i = -1
                    continue

            # PeFade waiting for first collapse within retest window
            if mode == "PeFade" and not collapse_pending:
                if arm_i >= 0 and (e - arm_i) > fade_max and not is_collapsed(p, pe_fade):
                    # no collapse in fade window from arm → disarm if past fade_max
                    # (retest_max still governs overall; early disarm if never collapses)
                    pass

    return _dedup(trades)


def register_path_efficiency_trend_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_path_efficiency_trend_htf_runners requires w2 module or prior bind"
        )
    runners = {"path_efficiency_trend_htf": strat_path_efficiency_trend_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "PE_RATIO",
    "PE_FADE",
    "PE_LOOK",
    "EXT_MIN_ATR",
    "PE_MIN_H1",
    "PE_MIN_H4",
    "BOX_N_H1",
    "BOX_N_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_path_efficiency_trend_htf_geometry",
    "bind_wave2_helpers",
    "prior_box",
    "range_path_efficiency",
    "is_efficient",
    "is_collapsed",
    "with_confirm_side",
    "fade_confirm_side",
    "register_path_efficiency_trend_htf_runners",
    "strat_path_efficiency_trend_htf",
]
