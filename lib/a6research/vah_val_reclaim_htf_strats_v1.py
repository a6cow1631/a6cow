"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day Volume Profile VAH/VAL deviation → reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ poc-reclaim-htf — POC is the single max-volume bin; THIS FAMILY is VAH/VAL
      (70% value-area edges around POC within UTC day).
  - ≠ vwap-reclaim-htf — VWAP is volume-weighted average price.
  - ≠ opening-gap family (overnight / NWOG / NDOG / NMOG / NYOG) — OPENING_GAP_PAUSE
  - ≠ nyog / nmog / ndog / nwog / overnight-gap-continuation — all exhausted / paused
  - ≠ ipda-data / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / session-range / calendar-seasonality / ORB / ultrashort
  - ≠ mitigation-block (name lock)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Build running UTC-day Volume Profile: distribute each bar's tick_volume
    uniformly across [low, high] into bins of width BIN_WIDTH_ATR·ATR_day_open
    (fallback: typical-price single bin if H≈L).
  - POC = max-volume bin (internal scaffolding only; entries use VAH/VAL).
  - Expand from POC alternately to higher-volume adjacent bins until cumulative
    volume ≥ VALUE_AREA_FRAC of day total → VAL = lowest included bin center,
    VAH = highest included bin center.
  - Arm SHORT when close ≥ VAH + MIN_DEV_ATR·ATR (extension above value area);
    Arm LONG when close ≤ VAL − MIN_DEV_ATR·ATR (extension below value area).
  - reclaim_side = −1 (toward VAH) / +1 (toward VAL); trade WITH fill into VA.
  - Within retest_max, first touch of VAH±TOUCH_BAND (short) or VAL±TOUCH_BAND
    (long) → enter.
  - Invalidate pending on UTC-day roll or retest_max expiry.
  - Mode ∈ {VahValBoth, VahValLong, VahValShort} — names the *trade* direction.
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

MODE_NAMES = ("VahValBoth", "VahValLong", "VahValShort")
# Frozen geometry (≠ post-hoc min_dev / touch_band / retest / bin / VA% pick;
# ≠ POC reclaim; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG; ≠ PD outer fade).
MIN_DEV_ATR = 0.50
TOUCH_BAND_ATR = 0.10
BIN_WIDTH_ATR = 0.05
VALUE_AREA_FRAC = 0.70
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
            "vah_val_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def _bar_volume(bars: np.ndarray, i: int) -> float:
    """Prefer tick_volume; fall back to real_volume; else 1.0 (equal-weight)."""
    vol = 0.0
    if "tick_volume" in bars.dtype.names:
        vol = float(bars["tick_volume"][i])
    if (not np.isfinite(vol) or vol <= 0) and "real_volume" in bars.dtype.names:
        vol = float(bars["real_volume"][i])
    if not np.isfinite(vol) or vol <= 0:
        return 1.0
    return vol


def _bin_index(price: float, bin_width: float) -> int:
    return int(np.floor(float(price) / float(bin_width) + 1e-12))


def _bin_center(idx: int, bin_width: float) -> float:
    return (float(idx) + 0.5) * float(bin_width)


def _add_bar_volume(
    profile: Dict[int, float],
    low: float,
    high: float,
    typical: float,
    vol: float,
    bin_width: float,
) -> None:
    """Distribute bar volume across HL range bins (uniform); fallback typical bin."""
    if not (
        np.isfinite(low)
        and np.isfinite(high)
        and np.isfinite(typical)
        and np.isfinite(vol)
        and vol > 0
        and bin_width > 0
    ):
        return
    lo = min(float(low), float(high))
    hi = max(float(low), float(high))
    if hi - lo < bin_width * 0.25:
        idx = _bin_index(typical, bin_width)
        profile[idx] = profile.get(idx, 0.0) + float(vol)
        return
    i0 = _bin_index(lo, bin_width)
    i1 = _bin_index(hi, bin_width)
    n_bins = i1 - i0 + 1
    if n_bins <= 1:
        idx = _bin_index(typical, bin_width)
        profile[idx] = profile.get(idx, 0.0) + float(vol)
        return
    share = float(vol) / float(n_bins)
    for idx in range(i0, i1 + 1):
        profile[idx] = profile.get(idx, 0.0) + share


def _poc_idx_from_profile(
    profile: Dict[int, float],
    bin_width: float,
    anchor: float,
) -> Optional[int]:
    """Max-volume bin index; ties broken by nearer to anchor (last typical)."""
    if not profile or bin_width <= 0:
        return None
    best_v = -1.0
    best_idx = None
    best_dist = float("inf")
    for idx, v in profile.items():
        center = _bin_center(idx, bin_width)
        dist = abs(center - float(anchor)) if np.isfinite(anchor) else 0.0
        if v > best_v + 1e-15 or (
            abs(v - best_v) <= 1e-15 and dist < best_dist
        ):
            best_v = float(v)
            best_idx = int(idx)
            best_dist = float(dist)
    return best_idx


def _vah_val_from_profile(
    profile: Dict[int, float],
    bin_width: float,
    anchor: float,
    va_frac: float = VALUE_AREA_FRAC,
) -> Tuple[float, float, float]:
    """
    Return (vah, val, poc_center) from profile via 70% value-area expand.

    Expand from POC: at each step pick the higher-volume adjacent side
    (above vs below the current contiguous VA block). Ties → prefer the
    side nearer to anchor. Stops when cumulative ≥ va_frac of total volume.
    """
    if not profile or bin_width <= 0 or not (0.0 < float(va_frac) <= 1.0):
        return float("nan"), float("nan"), float("nan")
    poc_idx = _poc_idx_from_profile(profile, bin_width, anchor)
    if poc_idx is None:
        return float("nan"), float("nan"), float("nan")
    total = float(sum(profile.values()))
    if total <= 0:
        return float("nan"), float("nan"), float("nan")
    target = float(va_frac) * total
    included = {int(poc_idx)}
    cum = float(profile.get(poc_idx, 0.0))
    lo_i = int(poc_idx)
    hi_i = int(poc_idx)
    # Safety: profile size caps expansion loops.
    max_steps = max(len(profile) + 2, 8)
    for _ in range(max_steps):
        if cum + 1e-15 >= target:
            break
        below = lo_i - 1
        above = hi_i + 1
        v_below = float(profile.get(below, 0.0)) if below in profile else 0.0
        v_above = float(profile.get(above, 0.0)) if above in profile else 0.0
        # Only expand into bins that exist in the profile.
        can_below = below in profile and below not in included
        can_above = above in profile and above not in included
        if not can_below and not can_above:
            break
        pick: Optional[int] = None
        if can_below and can_above:
            if v_above > v_below + 1e-15:
                pick = above
            elif v_below > v_above + 1e-15:
                pick = below
            else:
                # Tie → nearer to anchor
                c_above = _bin_center(above, bin_width)
                c_below = _bin_center(below, bin_width)
                d_a = abs(c_above - float(anchor)) if np.isfinite(anchor) else 0.0
                d_b = abs(c_below - float(anchor)) if np.isfinite(anchor) else 0.0
                pick = above if d_a <= d_b else below
        elif can_above:
            pick = above
        else:
            pick = below
        if pick is None:
            break
        included.add(int(pick))
        cum += float(profile.get(pick, 0.0))
        lo_i = min(lo_i, int(pick))
        hi_i = max(hi_i, int(pick))
    val = _bin_center(lo_i, bin_width)
    vah = _bin_center(hi_i, bin_width)
    poc = _bin_center(poc_idx, bin_width)
    return float(vah), float(val), float(poc)


def compute_day_vah_val(
    bars: np.ndarray, atr: np.ndarray
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Running UTC-day Volume Profile VAH / VAL / POC.

    Bin width locks to BIN_WIDTH_ATR · ATR at the first valid bar of each UTC day.
    Resets at each UTC calendar-day boundary. Returns (vah, val, poc) arrays.
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "vah_val_reclaim_htf: bind_wave2_helpers() required before compute_day_vah_val"
        )
    n = len(bars)
    vah_out = np.full(n, np.nan, dtype=np.float64)
    val_out = np.full(n, np.nan, dtype=np.float64)
    poc_out = np.full(n, np.nan, dtype=np.float64)
    if n == 0:
        return vah_out, val_out, poc_out
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    profile: Dict[int, float] = {}
    bin_width = float("nan")
    last_day: Optional[str] = None
    last_typical = float("nan")
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        if day != last_day:
            profile = {}
            bin_width = float("nan")
            last_day = day
            last_typical = float("nan")
        h = float(high[i])
        lo = float(low[i])
        c = float(close[i])
        a = float(atr[i]) if i < len(atr) else float("nan")
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c)):
            continue
        typical = (h + lo + c) / 3.0
        last_typical = typical
        if not np.isfinite(bin_width) or bin_width <= 0:
            if not (np.isfinite(a) and a > 0):
                continue
            bin_width = float(BIN_WIDTH_ATR) * a
            if bin_width <= 0:
                continue
        v = _bar_volume(bars, i)
        _add_bar_volume(profile, lo, h, typical, v, bin_width)
        vah, val, poc = _vah_val_from_profile(
            profile, bin_width, last_typical, VALUE_AREA_FRAC
        )
        vah_out[i] = vah
        val_out[i] = val
        poc_out[i] = poc
    return vah_out, val_out, poc_out


def reclaim_side_from_va_extension(
    close: float, vah: float, val: float, min_dev: float, atr: float
) -> int:
    """
    Trade WITH fill into the value area after extension outside VAH/VAL.

    close ≥ VAH + min_dev·ATR → extended above → short reclaim (−1) toward VAH.
    close ≤ VAL − min_dev·ATR → extended below → long reclaim (+1) toward VAL.
    Inside / insufficient extension → 0 (do not arm).
    """
    if not (
        np.isfinite(close)
        and np.isfinite(vah)
        and np.isfinite(val)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_dev > 0
        and vah >= val
    ):
        return 0
    thresh = float(min_dev) * float(atr)
    if close >= float(vah) + thresh:
        return -1
    if close <= float(val) - thresh:
        return 1
    return 0


def touches_level_band(
    high: float,
    low: float,
    level: float,
    band: float,
) -> bool:
    """True when bar range intersects [level − band, level + band]."""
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


def assert_vah_val_reclaim_htf_geometry() -> None:
    """Day VAH/VAL extension → reclaim touch WITH fill; ≠ POC / VWAP / opening-gap."""
    if reclaim_side_from_va_extension(105.0, 100.0, 98.0, 0.50, 2.0) != -1:
        raise RuntimeError("extended above VAH must reclaim short")
    if reclaim_side_from_va_extension(95.0, 100.0, 98.0, 0.50, 2.0) != 1:
        raise RuntimeError("extended below VAL must reclaim long")
    if reclaim_side_from_va_extension(99.0, 100.0, 98.0, 0.50, 2.0) != 0:
        raise RuntimeError("inside VA must not arm")
    if reclaim_side_from_va_extension(100.5, 100.0, 98.0, 0.50, 2.0) != 0:
        raise RuntimeError("insufficient extension above VAH must not arm")
    if not touches_level_band(100.5, 99.5, 100.0, 0.2):
        raise RuntimeError("bar spanning level band must touch")
    if touches_level_band(103.0, 102.5, 100.0, 0.2):
        raise RuntimeError("bar far above band must not touch")
    if abs(MIN_DEV_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_dev must stay locked at 0.50 ATR")
    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if abs(BIN_WIDTH_ATR - 0.05) > 1e-12:
        raise RuntimeError("bin_width must stay locked at 0.05 ATR")
    if abs(VALUE_AREA_FRAC - 0.70) > 1e-12:
        raise RuntimeError("value_area_frac must stay locked at 0.70")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    # Synthetic: heavy volume near 100 → VAH/VAL bracket POC near 100.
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
    t0 = int(datetime(2026, 1, 2, 10, 0, tzinfo=timezone.utc).timestamp())
    rows = [
        (t0 + 0 * 3600, 100.0, 100.5, 99.5, 100.0, 100, 0, 0),
        (t0 + 1 * 3600, 100.0, 100.4, 99.6, 100.1, 100, 0, 0),
        (t0 + 2 * 3600, 99.0, 99.3, 98.7, 99.0, 40, 0, 0),
        (t0 + 3 * 3600, 101.0, 101.3, 100.7, 101.0, 40, 0, 0),
        (t0 + 4 * 3600, 103.0, 103.5, 102.5, 103.0, 5, 0, 0),
    ]
    bars = np.array(rows, dtype=dtype)
    atr = np.full(5, 2.0, dtype=np.float64)

    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        vah, val, poc = compute_day_vah_val(bars, atr)
        if not np.isfinite(poc[4]) or abs(float(poc[4]) - 100.0) > 0.6:
            raise RuntimeError(f"day POC bar4 expected ~100, got {poc[4]}")
        if not (np.isfinite(vah[4]) and np.isfinite(val[4])):
            raise RuntimeError("VAH/VAL must be finite after profile build")
        if float(vah[4]) < float(val[4]) - 1e-12:
            raise RuntimeError("VAH must be ≥ VAL")
        if float(val[4]) > float(poc[4]) + 1e-9 or float(vah[4]) < float(poc[4]) - 1e-9:
            raise RuntimeError("POC must lie inside [VAL, VAH]")
        # Thin bar at 103 should not drag value-area high all the way there.
        if float(vah[4]) > 101.5:
            raise RuntimeError(f"VAH dragged too high by thin volume: {vah[4]}")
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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_vah_val_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC-day VAH/VAL reclaim after ATR extension outside the value area."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "VahValBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    min_dev = float(params.get("min_dev_atr", MIN_DEV_ATR))
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if min_dev <= 0:
        raise ValueError("min_dev_atr must be > 0")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    vah_arr, val_arr, _poc_arr = compute_day_vah_val(bars, atr)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending: (form_i, reclaim_side, arm_day, level)
    pending: Optional[Tuple[int, int, str, float]] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        vah = float(vah_arr[e])
        val = float(val_arr[e])
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(vah)
            and np.isfinite(val)
            and a > 0
            and c > 0
            and vah >= val
        ):
            continue

        if pending is not None:
            form_i, reclaim_side, arm_day, _level = pending
            if day != arm_day:
                pending = None  # day VA reset invalidates pending
            elif e - form_i > retest_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, reclaim_side, arm_day, level = pending
            band = float(touch_band_atr) * a
            if e > form_i and touches_level_band(h, lo, level, band):
                trade_side = reclaim_side
                if mode == "VahValLong" and trade_side != 1:
                    pending = None
                elif mode == "VahValShort" and trade_side != -1:
                    pending = None
                else:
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
                            reason="VAH_VAL_RECLAIM_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm when price is extended outside day VAH/VAL (≠ POC; ≠ VWAP; ≠ gap).
        if pending is None:
            reclaim_side = reclaim_side_from_va_extension(c, vah, val, min_dev, a)
            if reclaim_side == 0:
                continue
            if mode == "VahValLong" and reclaim_side != 1:
                continue
            if mode == "VahValShort" and reclaim_side != -1:
                continue
            level = float(val) if reclaim_side == 1 else float(vah)
            # Do not enter on the extension bar itself — wait for reclaim touch.
            pending = (e, reclaim_side, day, level)
    return _dedup(trades)


def register_vah_val_reclaim_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_vah_val_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"vah_val_reclaim_htf": strat_vah_val_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_DEV_ATR",
    "TOUCH_BAND_ATR",
    "BIN_WIDTH_ATR",
    "VALUE_AREA_FRAC",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_vah_val_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_vah_val",
    "reclaim_side_from_va_extension",
    "touches_level_band",
    "register_vah_val_reclaim_htf_runners",
    "strat_vah_val_reclaim_htf",
]
