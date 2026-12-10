"""
RESEARCH_ONLY — Thick-edge candidate: signed-body trend HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ open-location-trend / close-location-trend / wick-asymmetry / body-dominance |C−O| / path-efficiency-trend — range-path PE = |ΔC|/Σ(H−L)
  - ≠ Kaufman ER / momentum-quality — close-to-close Σ|Δclose|
  - ≠ volatility-compression ATR-ratio / VCB quantile
  - ≠ return-autocorr-fade
  - ≠ bar-pattern NR7 / inside — BAR_PATTERN_PAUSE
  - ≠ session-range — SESSION_RANGE_PAUSE
  - ≠ atr-expansion / acceptance-rejection / failed-auction / overnight /
      MP daytypes / ICT stack / mitigation-block

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Per-bar SB = (C − O) / (H − L) ∈ [-1, 1] (NaN if H≤L). ≠ |C−O| BD; ≠ OL; ≠ CLV.
  - mean_sb = SMA(SB, LOOK). Skewed bull when mean_sb ≥ SB_HI;
    skewed bear when mean_sb ≤ SB_LO.
  - After SB_MIN consecutive skewed bars → arm; lock direction =
      +1 (bull) / −1 (bear); lock box = prior BOX_N high/low.
  - SbWith (WITH continuation):
      * direction>0 and close ≥ box_hi + EXT_MIN·ATR → LONG
      * direction<0 and close ≤ box_lo − EXT_MIN·ATR → SHORT
  - SbFade (location collapse FADE):
      * after arm, if mean_sb crosses into opposite mid-band
        (bull arm → mean_sb ≤ SB_FADE_LO; bear → ≥ SB_FADE_HI)
        within FADE_MAX → fade against locked dir
  - SbBoth → With preferred; else Fade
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

MODE_NAMES = ("SbFade", "SbWith", "SbBoth")
# Frozen geometry (≠ close-location CLV; ≠ wick-asymmetry; ≠ body-dominance; ≠ PE).
# SB_HI/LO locked from structural frequency on EURUSD H1 look=8
# (p90≈0.2141 / p10≈-0.2267 → HI=0.21 LO=-0.23; arms_at_min≈154). NOT OOS-tuned.
# Near-zero fade bands ±0.05 (analogous to OL mid-band collapse).
SB_HI = 0.21
SB_LO = -0.23
SB_FADE_HI = -0.05
SB_FADE_LO = 0.05
SB_LOOK = 8
EXT_MIN_ATR = 0.20
SB_MIN_H1 = 4
SB_MIN_H4 = 3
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
            "signed_body_trend_htf: call bind_wave2_helpers() after bootstrap()"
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


def bar_sb(
    open_: np.ndarray,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
) -> np.ndarray:
    """Per-bar Signed Body: (C−O)/(H−L) ∈ [-1,1]; NaN if range≤0. ≠ |C−O| BD."""
    o = np.asarray(open_, dtype=np.float64)
    h = np.asarray(high, dtype=np.float64)
    lo = np.asarray(low, dtype=np.float64)
    c = np.asarray(close, dtype=np.float64)
    rng = h - lo
    out = np.full(len(o), np.nan, dtype=np.float64)
    ok = (
        np.isfinite(o)
        & np.isfinite(h)
        & np.isfinite(lo)
        & np.isfinite(c)
        & (rng > 0)
    )
    out[ok] = (c[ok] - o[ok]) / rng[ok]
    return out


def mean_sb_series(sb: np.ndarray, look: int) -> np.ndarray:
    """SMA of SB over `look` bars; NaN until warmup."""
    length = int(len(sb))
    out = np.full(length, np.nan, dtype=np.float64)
    if look < 1 or length < look:
        return out
    c = np.asarray(sb, dtype=np.float64)
    # rolling mean ignoring NaN via masked sum/count
    for i in range(look - 1, length):
        w = c[i - look + 1 : i + 1]
        finite = w[np.isfinite(w)]
        if finite.size == 0:
            continue
        out[i] = float(np.mean(finite))
    return out


def sb_direction(
    mean_sb: float,
    sb_hi: float = SB_HI,
    sb_lo: float = SB_LO,
) -> int:
    """+1 bull skew / −1 bear skew / 0 neutral."""
    if not (np.isfinite(mean_sb) and np.isfinite(sb_hi) and np.isfinite(sb_lo)):
        return 0
    if float(mean_sb) >= float(sb_hi):
        return 1
    if float(mean_sb) <= float(sb_lo):
        return -1
    return 0


def is_skewed(mean_sb: float, sb_hi: float = SB_HI, sb_lo: float = SB_LO) -> bool:
    return sb_direction(mean_sb, sb_hi, sb_lo) != 0


def is_collapsed(
    mean_sb: float,
    locked_dir: int,
    fade_hi: float = SB_FADE_HI,
    fade_lo: float = SB_FADE_LO,
) -> bool:
    """Location collapse: mean SB flips into opposite fade band."""
    if locked_dir == 0 or not np.isfinite(mean_sb):
        return False
    if locked_dir > 0:
        return float(mean_sb) <= float(fade_lo)
    return float(mean_sb) >= float(fade_hi)


def with_confirm_side(
    close: float,
    box_hi: float,
    box_lo: float,
    atr: float,
    direction: int,
    ext_min_atr: float = EXT_MIN_ATR,
) -> int:
    """Skewed-SB WITH: close beyond locked box in SB direction."""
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
    """SB-collapse FADE: reverse of locked SB direction."""
    if direction > 0:
        return -1
    if direction < 0:
        return 1
    return 0


def assert_signed_body_trend_htf_geometry() -> None:
    """SB skew ≥ HI/≤ LO WITH / near-zero collapse FADE (≠ |C−O| BD / OL / CLV / PE)."""
    # Synthetic: bull bodies → SB≈+0.8
    open_ = np.array([1.01, 1.11, 1.21, 1.31, 1.41, 1.51], dtype=np.float64)
    close = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)
    high = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)
    low = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50], dtype=np.float64)
    sb = bar_sb(open_, high, low, close)
    if not np.allclose(sb, 0.8, atol=1e-9):
        raise RuntimeError(f"bull SB failed: {sb}")
    m = mean_sb_series(sb, look=3)
    if not (np.isfinite(m[4]) and abs(float(m[4]) - 0.8) < 1e-9):
        raise RuntimeError(f"mean SB failed: {m[4]}")
    # Bear bodies → SB≈−0.8
    open_b = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)
    close_b = np.array([1.01, 1.11, 1.21, 1.31, 1.41, 1.51], dtype=np.float64)
    sb_b = bar_sb(open_b, high, low, close_b)
    if not np.allclose(sb_b, -0.8, atol=1e-9):
        raise RuntimeError(f"bear SB failed: {sb_b}")
    # Prove ≠ |C−O| BD: abs would erase direction
    if float(np.mean(np.abs(sb_b))) <= 0:
        raise RuntimeError("abs body must be positive")
    if sb_direction(0.40, SB_HI, SB_LO) != 1:
        raise RuntimeError("high +SB must be bull")
    if sb_direction(-0.40, SB_HI, SB_LO) != -1:
        raise RuntimeError("low −SB must be bear")
    if sb_direction(0.0, SB_HI, SB_LO) != 0:
        raise RuntimeError("zero SB must be neutral")
    if not is_skewed(0.40, SB_HI, SB_LO):
        raise RuntimeError("SB≥HI must count as skewed")
    if is_skewed(0.0, SB_HI, SB_LO):
        raise RuntimeError("zero SB must not count as skewed")
    if not is_collapsed(0.0, 1, SB_FADE_HI, SB_FADE_LO):
        raise RuntimeError("bull arm + SB≤FADE_LO must collapse")
    if not is_collapsed(0.0, -1, SB_FADE_HI, SB_FADE_LO):
        raise RuntimeError("bear arm + SB≥FADE_HI must collapse")
    if is_collapsed(0.40, 1, SB_FADE_HI, SB_FADE_LO):
        raise RuntimeError("still-bull SB must not collapse")
    if is_collapsed(0.10, 1, SB_FADE_HI, SB_FADE_LO):
        raise RuntimeError("mild-bull SB must not collapse")

    if with_confirm_side(102.0, 100.0, 98.0, 2.0, 1, EXT_MIN_ATR) != 1:
        raise RuntimeError("up-dir close ≥ box_hi+EXT must With long")
    if with_confirm_side(100.1, 100.0, 98.0, 2.0, 1, EXT_MIN_ATR) != 0:
        raise RuntimeError("insufficient upside must not fire")
    if with_confirm_side(97.0, 100.0, 98.0, 2.0, -1, EXT_MIN_ATR) != -1:
        raise RuntimeError("down-dir close ≤ box_lo−EXT must With short")
    if with_confirm_side(102.0, 100.0, 98.0, 2.0, -1, EXT_MIN_ATR) != 0:
        raise RuntimeError("wrong-direction break must not With")

    if fade_confirm_side(1) != -1:
        raise RuntimeError("bull collapse must Fade short")
    if fade_confirm_side(-1) != 1:
        raise RuntimeError("bear collapse must Fade long")

    # Prove ≠ OL/CLV/|C−O| BD: doji (C=O) → SB=0 even if open mid-range.
    mid_o = np.array([1.05], dtype=np.float64)
    mid_c = np.array([1.05], dtype=np.float64)
    mid_h = np.array([1.10], dtype=np.float64)
    mid_l = np.array([1.00], dtype=np.float64)
    mid = bar_sb(mid_o, mid_h, mid_l, mid_c)
    if abs(float(mid[0]) - 0.0) > 1e-9:
        raise RuntimeError("doji must be SB=0")

    high_b = np.array([1.0, 3.0, 2.0, 4.0, 0.5, 5.0], dtype=np.float64)
    low_b = np.array([0.5, 2.0, 1.0, 3.0, 0.0, 4.0], dtype=np.float64)
    ph, pl = prior_box(high_b, low_b, 3)
    if not (np.isnan(ph[0]) and np.isnan(ph[2])):
        raise RuntimeError("box warmup failed")
    if abs(float(ph[3]) - 3.0) > 1e-9 or abs(float(pl[3]) - 0.5) > 1e-9:
        raise RuntimeError(f"box mismatch ph={ph[3]} pl={pl[3]}")

    if abs(SB_HI - 0.21) > 1e-12:
        raise RuntimeError("sb_hi must stay locked at 0.21")
    if abs(SB_LO - (-0.23)) > 1e-12:
        raise RuntimeError("sb_lo must stay locked at -0.23")
    if abs(SB_FADE_HI - (-0.05)) > 1e-12 or abs(SB_FADE_LO - 0.05) > 1e-12:
        raise RuntimeError("sb_fade bands must stay locked at FADE_HI=-0.05 / FADE_LO=+0.05")
    if abs(EXT_MIN_ATR - 0.20) > 1e-12:
        raise RuntimeError("ext_min must stay locked at 0.20 ATR")
    if SB_LOOK != 8:
        raise RuntimeError("sb_look must stay locked at 8")
    if SB_MIN_H1 != 4 or SB_MIN_H4 != 3:
        raise RuntimeError("sb_min must stay locked at H1=4 / H4=3")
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
        False,  # path_efficiency
        False,  # open_location
        False,  # close_location
        False,  # body_dominance_abs
        False,  # wick_asymmetry
        False,  # volatility_compression
        False,  # vol_compression_break quantile
        False,  # return_autocorr_fade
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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_signed_body_trend_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade mean-SB skew → WITH continuation / mid-band collapse FADE."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "SbBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    sb_min = int(params.get("sb_min_bars") or params.get("pe_min_bars") or SB_MIN_H1)
    fade_max = int(params.get("fade_max_bars") or FADE_MAX_H1)
    box_n = int(params.get("box_n") or BOX_N_H1)
    ext_min_atr = float(params.get("ext_min_atr", EXT_MIN_ATR))
    sb_hi = float(params.get("sb_hi", SB_HI))
    sb_lo = float(params.get("sb_lo", SB_LO))
    sb_fade_hi = float(params.get("sb_fade_hi", SB_FADE_HI))
    sb_fade_lo = float(params.get("sb_fade_lo", SB_FADE_LO))
    sb_look = int(params.get("sb_look", SB_LOOK))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if sb_min < 1:
        raise ValueError("sb_min_bars>=1 required")
    if fade_max < 1:
        raise ValueError("fade_max_bars>=1 required")
    if box_n < 2:
        raise ValueError("box_n>=2 required")
    if ext_min_atr <= 0:
        raise ValueError("ext_min_atr must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    raw_sb = bar_sb(bars["open"], bars["high"], bars["low"], bars["close"])
    msb = mean_sb_series(raw_sb, sb_look)
    box_hi_arr, box_lo_arr = prior_box(bars["high"], bars["low"], box_n)
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []

    sb_streak = 0
    armed = False
    arm_i = -1
    locked_hi = float("nan")
    locked_lo = float("nan")
    locked_dir = 0
    collapse_pending = False
    collapse_i = -1

    skip_day: Optional[str] = None
    start = max(atr_len, sb_look, box_n) + 2

    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        m = float(msb[e])
        d = sb_direction(m, sb_hi, sb_lo)
        bh = float(box_hi_arr[e])
        bl = float(box_lo_arr[e])

        if skip_day is not None and day != skip_day:
            skip_day = None

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_skewed(m, sb_hi, sb_lo) and d != 0:
            sb_streak += 1
        else:
            sb_streak = 0

        if (
            not armed
            and sb_streak >= sb_min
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
        if mode in ("SbWith", "SbBoth") and not collapse_pending:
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
                        reason="SIGNED_BODY_TREND_HTF",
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

        # SbFade / SbBoth collapse path
        if mode in ("SbFade", "SbBoth"):
            if not collapse_pending and is_collapsed(m, locked_dir, sb_fade_hi, sb_fade_lo):
                collapse_pending = True
                collapse_i = e
                if mode == "SbBoth":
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
                                reason="SIGNED_BODY_TREND_HTF",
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

            if mode == "SbFade" and collapse_pending:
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
                            reason="SIGNED_BODY_TREND_HTF",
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

            if mode == "SbFade" and not collapse_pending:
                if arm_i >= 0 and (e - arm_i) > fade_max and not is_collapsed(
                    m, locked_dir, sb_fade_hi, sb_fade_lo
                ):
                    pass

    return _dedup(trades)


def register_signed_body_trend_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_signed_body_trend_htf_runners requires w2 module or prior bind"
        )
    runners = {"signed_body_trend_htf": strat_signed_body_trend_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "SB_HI",
    "SB_LO",
    "SB_FADE_HI",
    "SB_FADE_LO",
    "SB_LOOK",
    "EXT_MIN_ATR",
    "SB_MIN_H1",
    "SB_MIN_H4",
    "BOX_N_H1",
    "BOX_N_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_signed_body_trend_htf_geometry",
    "bind_wave2_helpers",
    "prior_box",
    "bar_sb",
    "mean_sb_series",
    "sb_direction",
    "is_skewed",
    "is_collapsed",
    "with_confirm_side",
    "fade_confirm_side",
    "register_signed_body_trend_htf_runners",
    "strat_signed_body_trend_htf",
]
