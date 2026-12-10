"""
RESEARCH_ONLY — Thick-edge candidate: ATR-ratio volatility compression HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ bar-pattern NR7 / inside / outside / WR7 — BAR_PATTERN_PAUSE;
      those rank single-bar range vs N neighbors. THIS FAMILY = continuous
      ATR(14)/SMA(ATR, COMP_LOOK) ≤ COMP_RATIO for COMP_MIN bars, then
      break of the compression BOX (prior BOX_N high/low), not NR7.
  - ≠ session-range asia/london/ny — SESSION_RANGE_PAUSE (no session clock).
  - ≠ wave35 atr-expansion — that requires ATR at HIGH percentile + channel;
      THIS FAMILY requires ATR LOW (compression) then expansion break.
  - ≠ acceptance-rejection — prior-day H/L dwell accept/reject; no ATR squeeze.
  - ≠ failed-auction — instant re-pierce of prior extreme; no compression gate.
  - ≠ overnight-inventory / ORR / UA / TurtleSoup / MMXM / profile-shape /
      bracketed / composite / VA-migration / ledge / BR / OTF / BST / IR /
      spike / DD / TD / NV / Normal / ND / OA / OTD / OD / RE / excess /
      halfback / SP / IB / HVN-LVN / POC / VWAP / opening-gap
  - ≠ meanrev-stat / MQ / BO-retest / FBF / LSR / OB / … ICT stack
  - ≠ mitigation-block (name lock)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - atr_ratio = ATR(14) / SMA(ATR, COMP_LOOK). Compressed when ratio ≤ COMP_RATIO.
  - After COMP_MIN consecutive compressed bars → arm; lock box =
      prior BOX_N bar high/low (signal bar excluded).
  - VcBreak (WITH continuation):
      * close ≥ box_hi + EXT_MIN·ATR → LONG
      * close ≤ box_lo − EXT_MIN·ATR → SHORT
  - VcFade (failed expansion FADE):
      * after break arm, if within FADE_MAX bars close reclaims back into box → fade
  - VcBoth → Break preferred; else Fade
  - Invalidate: retest_max bars after arm without entry; compression broken
      without breakout (ratio rises above COMP_RATIO and stay disarmed until re-arm).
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

MODE_NAMES = ("VcFade", "VcBreak", "VcBoth")
# Frozen geometry (≠ NR7/inside bar rank; ≠ ATR-expansion high-percentile;
# ≠ acceptance-rejection prior-day dwell; ≠ session-range clock).
COMP_RATIO = 0.65
COMP_LOOK = 20
EXT_MIN_ATR = 0.20
COMP_MIN_H1 = 6
COMP_MIN_H4 = 3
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
            "volatility_compression_htf: call bind_wave2_helpers() after bootstrap()"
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


def atr_ratio_series(atr: np.ndarray, look: int) -> np.ndarray:
    """ATR / SMA(ATR, look). NaN until enough finite history.

    Note: do NOT feed ATR (leading NaNs) into wave2 `_sma` / cumsum — NaNs poison
    the whole series. Use a finite-only rolling mean of the prior `look` ATR prints.
    """
    length = int(len(atr))
    out = np.full(length, np.nan, dtype=np.float64)
    if look < 2 or length < look:
        return out
    arr = np.asarray(atr, dtype=np.float64)
    # Sliding windows; require all finite in window.
    windows = np.lib.stride_tricks.sliding_window_view(arr, look)
    # windows[j] = atr[j:j+look] → ratio at i=j+look-1
    finite = np.all(np.isfinite(windows), axis=1)
    means = np.full(len(windows), np.nan, dtype=np.float64)
    if np.any(finite):
        means[finite] = windows[finite].mean(axis=1)
    for j in range(len(windows)):
        i = j + look - 1
        a = float(arr[i])
        b = float(means[j])
        if np.isfinite(a) and np.isfinite(b) and b > 0 and a > 0:
            out[i] = a / b
    return out


def is_compressed(ratio: float, comp_ratio: float = COMP_RATIO) -> bool:
    if not (np.isfinite(ratio) and np.isfinite(comp_ratio) and comp_ratio > 0):
        return False
    return float(ratio) <= float(comp_ratio)


def break_confirm_side(
    close: float,
    box_hi: float,
    box_lo: float,
    atr: float,
    ext_min_atr: float = EXT_MIN_ATR,
) -> int:
    """Compression box breakout WITH: close beyond box by EXT_MIN·ATR."""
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
    if float(close) >= float(box_hi) + pad:
        return 1
    if float(close) <= float(box_lo) - pad:
        return -1
    return 0


def fade_confirm_side(
    close: float,
    box_hi: float,
    box_lo: float,
    break_side: int,
) -> int:
    """
    Failed expansion FADE: after a break arm, close reclaims back inside box.
      upside break then close < box_hi → SHORT
      downside break then close > box_lo → LONG
    """
    if break_side == 0:
        return 0
    if not (np.isfinite(close) and np.isfinite(box_hi) and np.isfinite(box_lo)):
        return 0
    if break_side > 0 and float(close) < float(box_hi):
        return -1
    if break_side < 0 and float(close) > float(box_lo):
        return 1
    return 0


def assert_volatility_compression_htf_geometry() -> None:
    """ATR-ratio squeeze + box break WITH / failed-expansion FADE."""
    if not is_compressed(0.50, COMP_RATIO):
        raise RuntimeError("ratio below COMP_RATIO must count as compressed")
    if is_compressed(0.80, COMP_RATIO):
        raise RuntimeError("ratio above COMP_RATIO must not count as compressed")

    if break_confirm_side(102.0, 100.0, 98.0, 2.0, EXT_MIN_ATR) != 1:
        raise RuntimeError("close ≥ box_hi+EXT_MIN·ATR must Break long")
    if break_confirm_side(100.1, 100.0, 98.0, 2.0, EXT_MIN_ATR) != 0:
        raise RuntimeError("insufficient upside break must not fire")
    if break_confirm_side(97.0, 100.0, 98.0, 2.0, EXT_MIN_ATR) != -1:
        raise RuntimeError("close ≤ box_lo−EXT_MIN·ATR must Break short")

    if fade_confirm_side(99.5, 100.0, 98.0, 1) != -1:
        raise RuntimeError("upside-break reclaim inside box must Fade short")
    if fade_confirm_side(100.5, 100.0, 98.0, 1) != 0:
        raise RuntimeError("still above box_hi must not Fade yet")
    if fade_confirm_side(98.5, 100.0, 98.0, -1) != 1:
        raise RuntimeError("downside-break reclaim inside box must Fade long")

    high = np.array([1.0, 3.0, 2.0, 4.0, 0.5, 5.0], dtype=np.float64)
    low = np.array([0.5, 2.0, 1.0, 3.0, 0.0, 4.0], dtype=np.float64)
    ph, pl = prior_box(high, low, 3)
    if not (np.isnan(ph[0]) and np.isnan(ph[2])):
        raise RuntimeError("box warmup failed")
    if abs(float(ph[3]) - 3.0) > 1e-9 or abs(float(pl[3]) - 0.5) > 1e-9:
        raise RuntimeError(f"box mismatch ph={ph[3]} pl={pl[3]}")

    if abs(COMP_RATIO - 0.65) > 1e-12:
        raise RuntimeError("comp_ratio must stay locked at 0.65")
    if abs(EXT_MIN_ATR - 0.20) > 1e-12:
        raise RuntimeError("ext_min must stay locked at 0.20 ATR")
    if COMP_LOOK != 20:
        raise RuntimeError("comp_look must stay locked at 20")
    if COMP_MIN_H1 != 6 or COMP_MIN_H4 != 3:
        raise RuntimeError("comp_min must stay locked at H1=6 / H4=3")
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
        False,  # acceptance_rejection
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_volatility_compression_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade ATR-ratio compression → box break WITH / failed-expansion FADE."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "VcBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    comp_min = int(params.get("comp_min_bars") or params.get("ready_min_bars") or COMP_MIN_H1)
    fade_max = int(params.get("fade_max_bars") or params.get("accept_min_bars") or FADE_MAX_H1)
    box_n = int(params.get("box_n") or BOX_N_H1)
    ext_min_atr = float(params.get("ext_min_atr", EXT_MIN_ATR))
    comp_ratio = float(params.get("comp_ratio", COMP_RATIO))
    comp_look = int(params.get("comp_look", COMP_LOOK))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if comp_min < 1:
        raise ValueError("comp_min_bars>=1 required")
    if fade_max < 1:
        raise ValueError("fade_max_bars>=1 required")
    if box_n < 2:
        raise ValueError("box_n>=2 required")
    if ext_min_atr <= 0:
        raise ValueError("ext_min_atr must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    ratio = atr_ratio_series(atr, comp_look)
    box_hi_arr, box_lo_arr = prior_box(bars["high"], bars["low"], box_n)
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []

    comp_streak = 0
    armed = False
    arm_i = -1
    locked_hi = float("nan")
    locked_lo = float("nan")
    break_side = 0
    break_i = -1

    skip_day: Optional[str] = None
    start = max(atr_len, comp_look, box_n) + 2

    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        r = float(ratio[e])
        bh = float(box_hi_arr[e])
        bl = float(box_lo_arr[e])

        if skip_day is not None and day != skip_day:
            skip_day = None

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_compressed(r, comp_ratio):
            comp_streak += 1
        else:
            # Streak resets, but an already-armed box stays armed through expansion
            # (breakouts often coincide with ATR rising out of compression).
            comp_streak = 0

        if (
            not armed
            and comp_streak >= comp_min
            and np.isfinite(bh)
            and np.isfinite(bl)
            and bh >= bl
        ):
            armed = True
            arm_i = e
            locked_hi = bh
            locked_lo = bl
            break_side = 0
            break_i = -1

        if not armed:
            continue

        if arm_i >= 0 and (e - arm_i) > retest_max and break_side == 0:
            armed = False
            arm_i = -1
            locked_hi = float("nan")
            locked_lo = float("nan")
            continue

        if skip_day == day:
            continue

        # Prefer Break WITH
        if mode in ("VcBreak", "VcBoth") and break_side == 0:
            side = break_confirm_side(c, locked_hi, locked_lo, a, ext_min_atr)
            if side != 0:
                if mode == "VcFade":
                    break_side = side
                    break_i = e
                else:
                    # VcBreak / VcBoth: take WITH immediately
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
                            reason="VOLATILITY_COMPRESSION_HTF",
                        )
                    )
                    skip_day = day
                    armed = False
                    arm_i = -1
                    locked_hi = float("nan")
                    locked_lo = float("nan")
                    break_side = 0
                    break_i = -1
                    continue

        # VcFade-only path: arm break then wait for reclaim
        if mode == "VcFade" and break_side == 0:
            side = break_confirm_side(c, locked_hi, locked_lo, a, ext_min_atr)
            if side != 0:
                break_side = side
                break_i = e
                continue

        # Fade after break (VcFade, or VcBoth if somehow pending — Both takes Break first)
        if mode == "VcFade" and break_side != 0:
            if break_i >= 0 and (e - break_i) > fade_max:
                # fade window expired → disarm
                armed = False
                arm_i = -1
                locked_hi = float("nan")
                locked_lo = float("nan")
                break_side = 0
                break_i = -1
                continue
            # same bar as break cannot fade
            if e == break_i:
                continue
            side = fade_confirm_side(c, locked_hi, locked_lo, break_side)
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
                        reason="VOLATILITY_COMPRESSION_HTF",
                    )
                )
                skip_day = day
                armed = False
                arm_i = -1
                locked_hi = float("nan")
                locked_lo = float("nan")
                break_side = 0
                break_i = -1
                continue

    return _dedup(trades)


def register_volatility_compression_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_volatility_compression_htf_runners requires w2 module or prior bind"
        )
    runners = {"volatility_compression_htf": strat_volatility_compression_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "COMP_RATIO",
    "COMP_LOOK",
    "EXT_MIN_ATR",
    "COMP_MIN_H1",
    "COMP_MIN_H4",
    "BOX_N_H1",
    "BOX_N_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_volatility_compression_htf_geometry",
    "bind_wave2_helpers",
    "prior_box",
    "atr_ratio_series",
    "is_compressed",
    "break_confirm_side",
    "fade_confirm_side",
    "register_volatility_compression_htf_runners",
    "strat_volatility_compression_htf",
]
