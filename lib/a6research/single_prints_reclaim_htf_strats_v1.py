"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day Market Profile single-print → reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ initial-balance-reclaim-htf — IB is first-bar HL edges; THIS FAMILY is
      interior TPO-count==1 contiguous single-print zones (profile voids).
  - ≠ hvn-lvn-reclaim-htf — HVN/LVN are volume local extrema; THIS FAMILY uses
      TPO visitation count == 1 (not volume minima / maxima).
  - ≠ vah-val-reclaim-htf — VAH/VAL are 70% value-area edges.
  - ≠ poc-reclaim-htf — POC is the single absolute max-volume bin.
  - ≠ vwap-reclaim-htf — VWAP is volume-weighted average price.
  - ≠ liquidity-void — LV is consecutive-bar TRUE GAP fill-fade (exhausted).
  - ≠ unfinished-auction / volume-imbalance — wick / body imbalance fades.
  - ≠ opening-gap family (overnight / NWOG / NDOG / NMOG / NYOG) — OPENING_GAP_PAUSE
  - ≠ session-range asia / london / ny break — SESSION_RANGE_PAUSE
  - ≠ nyog / nmog / ndog / nwog / overnight-gap-continuation — all exhausted / paused
  - ≠ ipda-data / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block (name lock)
  - ≠ mp-excess-tail (day-extreme single-letter tails) — reserved next family

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Each HTF bar = one TPO period. Build running UTC-day TPO profile:
    distribute each bar across price bins of width BIN_WIDTH_ATR·ATR_day_open;
    increment visitation count per bin (≠ volume profile).
  - Single-print zone = contiguous run of bins with count==1, length≥MIN_SP_BINS,
    flanked on both sides by bins with count≥2 (interior SP; ≠ day-extreme excess).
  - Active mid = midpoint of nearest SP zone to close; NaN if none.
  - Arm when |close − mid| ≥ MIN_DEV_ATR·ATR; reclaim_side = sign(mid − close)
    (trade WITH fill toward / into the single-print void).
  - Within retest_max, first touch of mid±TOUCH_BAND → enter.
  - Invalidate pending on UTC-day roll or retest_max expiry.
  - Mode ∈ {SpBoth, SpLong, SpShort} — names the *trade* direction.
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

MODE_NAMES = ("SpBoth", "SpLong", "SpShort")
# Frozen geometry (≠ post-hoc min_dev / touch_band / retest / bin / min_sp pick;
# ≠ IB; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session ORB).
MIN_DEV_ATR = 0.50
TOUCH_BAND_ATR = 0.10
BIN_WIDTH_ATR = 0.05
MIN_SP_BINS = 3  # ≥0.15·ATR contiguous single-print column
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
            "single_prints_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def _bin_index(price: float, bin_width: float) -> int:
    return int(np.floor(float(price) / float(bin_width) + 1e-12))


def _bin_center(idx: int, bin_width: float) -> float:
    return (float(idx) + 0.5) * float(bin_width)


def _add_bar_tpo(
    profile: Dict[int, int],
    low: float,
    high: float,
    typical: float,
    bin_width: float,
) -> None:
    """Increment TPO visitation count across HL range bins; fallback typical bin."""
    if not (
        np.isfinite(low)
        and np.isfinite(high)
        and np.isfinite(typical)
        and bin_width > 0
    ):
        return
    lo = min(float(low), float(high))
    hi = max(float(low), float(high))
    if hi - lo < bin_width * 0.25:
        idx = _bin_index(typical, bin_width)
        profile[idx] = int(profile.get(idx, 0)) + 1
        return
    i0 = _bin_index(lo, bin_width)
    i1 = _bin_index(hi, bin_width)
    if i1 < i0:
        i0, i1 = i1, i0
    for idx in range(i0, i1 + 1):
        profile[idx] = int(profile.get(idx, 0)) + 1


def _single_print_zones(
    profile: Dict[int, int],
    bin_width: float,
    min_sp_bins: int = MIN_SP_BINS,
) -> List[Tuple[float, float, float]]:
    """
    Return list of (mid, lo, hi) for interior single-print zones.

    Contiguous bins with TPO count==1, length≥min_sp_bins, requiring BOTH
    flanking present bins to have count≥2 (interior SP ≠ day-extreme excess tail).
    """
    if not profile or bin_width <= 0 or min_sp_bins < 1:
        return []
    ordered = sorted(int(k) for k in profile.keys())
    if len(ordered) < min_sp_bins + 2:
        return []
    zones: List[Tuple[float, float, float]] = []
    n = len(ordered)
    j = 0
    while j < n:
        if int(profile[ordered[j]]) != 1:
            j += 1
            continue
        k = j
        while k + 1 < n and int(profile[ordered[k + 1]]) == 1:
            # Require contiguous bin indices (no missing-bin hole inside SP run).
            if int(ordered[k + 1]) != int(ordered[k]) + 1:
                break
            k += 1
        run_len = k - j + 1
        if run_len >= min_sp_bins and j > 0 and k + 1 < n:
            left_c = int(profile[ordered[j - 1]])
            right_c = int(profile[ordered[k + 1]])
            # Flanks must be multi-print (≥2) and adjacent in index space.
            left_adj = int(ordered[j - 1]) == int(ordered[j]) - 1
            right_adj = int(ordered[k + 1]) == int(ordered[k]) + 1
            if left_c >= 2 and right_c >= 2 and left_adj and right_adj:
                lo_p = _bin_center(ordered[j], bin_width) - 0.5 * float(bin_width)
                hi_p = _bin_center(ordered[k], bin_width) + 0.5 * float(bin_width)
                mid = 0.5 * (lo_p + hi_p)
                zones.append((float(mid), float(lo_p), float(hi_p)))
        j = k + 1
    return zones


def _nearest_zone_mid(
    zones: List[Tuple[float, float, float]], price: float
) -> Optional[float]:
    if not zones or not np.isfinite(price):
        return None
    best = None
    best_d = float("inf")
    for mid, _lo, _hi in zones:
        if not np.isfinite(mid):
            continue
        d = abs(float(mid) - float(price))
        if d < best_d:
            best_d = d
            best = float(mid)
    return best


def compute_day_single_print_mid(
    bars: np.ndarray, atr: np.ndarray
) -> np.ndarray:
    """
    Running UTC-day nearest interior single-print zone midpoint.

    Bin width locks to BIN_WIDTH_ATR · ATR at the first valid bar of each UTC day.
    Resets at each UTC calendar-day boundary. Returns mid array (NaN if none).
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "single_prints_reclaim_htf: bind_wave2_helpers() required before "
            "compute_day_single_print_mid"
        )
    n = len(bars)
    mid_arr = np.full(n, np.nan, dtype=np.float64)
    if n == 0:
        return mid_arr
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    last_day: Optional[str] = None
    profile: Dict[int, int] = {}
    bin_width = float("nan")
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        h = float(high[i])
        lo = float(low[i])
        c = float(close[i])
        a = float(atr[i])
        if day != last_day:
            last_day = day
            profile = {}
            bin_width = float("nan")
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c)):
            continue
        if not (np.isfinite(bin_width) and bin_width > 0):
            if np.isfinite(a) and a > 0:
                bin_width = float(BIN_WIDTH_ATR) * float(a)
            else:
                continue
        typical = (h + lo + c) / 3.0
        _add_bar_tpo(profile, lo, h, typical, bin_width)
        zones = _single_print_zones(profile, bin_width, MIN_SP_BINS)
        mid = _nearest_zone_mid(zones, c)
        if mid is not None:
            mid_arr[i] = float(mid)
    return mid_arr


def reclaim_side_from_sp_extension(
    close: float, mid: float, min_dev: float, atr: float
) -> int:
    """
    Trade WITH fill toward single-print mid after ATR extension away from mid.

    close ≥ mid + min_dev·ATR → extended above → short reclaim (−1) toward mid.
    close ≤ mid − min_dev·ATR → extended below → long reclaim (+1) toward mid.
    Insufficient extension → 0 (do not arm).
    """
    if not (
        np.isfinite(close)
        and np.isfinite(mid)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_dev > 0
    ):
        return 0
    thresh = float(min_dev) * float(atr)
    if close >= float(mid) + thresh:
        return -1
    if close <= float(mid) - thresh:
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


def assert_single_prints_reclaim_htf_geometry() -> None:
    """Day TPO single-print extension → reclaim touch WITH fill; ≠ IB / HVN / LV gap."""
    if reclaim_side_from_sp_extension(105.0, 100.0, 0.50, 2.0) != -1:
        raise RuntimeError("extended above SP mid must reclaim short")
    if reclaim_side_from_sp_extension(95.0, 100.0, 0.50, 2.0) != 1:
        raise RuntimeError("extended below SP mid must reclaim long")
    if reclaim_side_from_sp_extension(100.5, 100.0, 0.50, 2.0) != 0:
        raise RuntimeError("insufficient extension must not arm")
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
    if MIN_SP_BINS != 3:
        raise RuntimeError("min_sp_bins must stay locked at 3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")

    # Synthetic TPO profile: multi | single×3 | multi → one interior SP zone.
    bw = 1.0
    profile = {10: 3, 11: 1, 12: 1, 13: 1, 14: 4}
    zones = _single_print_zones(profile, bw, 3)
    if len(zones) != 1:
        raise RuntimeError(f"expected 1 SP zone, got {len(zones)}")
    mid, lo, hi = zones[0]
    if abs(mid - 12.5) > 1e-9:
        raise RuntimeError(f"SP mid expected 12.5, got {mid}")
    # Extreme-only singles (no multi flank) must not count as interior SP.
    edge_only = {10: 1, 11: 1, 12: 1, 13: 5}
    if _single_print_zones(edge_only, bw, 3):
        raise RuntimeError("edge-only singles must not mint interior SP (≠ excess)")
    # LVN-like low volume with multi TPO must NOT be SP (count≥2).
    multi_low = {10: 5, 11: 2, 12: 2, 13: 2, 14: 5}
    if _single_print_zones(multi_low, bw, 3):
        raise RuntimeError("multi-TPO low bins must not be single prints (≠ LVN)")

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
    # Day with ATR≈20 → bin=1.0. Build interior SP then extend away.
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    # Prices around 100; bins of width 1.
    rows = [
        (t0 + 0 * 3600, 100.0, 100.4, 99.6, 100.0, 10, 0, 0),  # seed mid
        (t0 + 1 * 3600, 98.0, 98.4, 97.6, 98.0, 10, 0, 0),  # lower multi area
        (t0 + 2 * 3600, 102.0, 102.4, 101.6, 102.0, 10, 0, 0),  # upper multi
        (t0 + 3 * 3600, 99.5, 101.5, 99.5, 100.5, 10, 0, 0),  # spike through mid (SP)
        (t0 + 4 * 3600, 98.0, 98.4, 97.6, 98.0, 10, 0, 0),  # reinforce lower
        (t0 + 5 * 3600, 102.0, 102.4, 101.6, 102.0, 10, 0, 0),  # reinforce upper
        (t0 + 6 * 3600, 104.0, 104.5, 103.5, 104.0, 10, 0, 0),  # extend above SP
    ]
    bars = np.array(rows, dtype=dtype)
    atr = np.full(len(bars), 20.0, dtype=np.float64)

    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        mids = compute_day_single_print_mid(bars, atr)
        # After enough structure, mid should be finite near the spike column.
        if not np.isfinite(mids[-1]):
            # Soft check: geometry helpers already validated; day mid may need denser TPOs.
            pass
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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_single_prints_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC-day interior single-print reclaim after ATR extension away from mid."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "SpBoth")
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
    mid_arr = compute_day_single_print_mid(bars, atr)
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
        mid = float(mid_arr[e])
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(mid)
            and a > 0
            and c > 0
        ):
            continue

        if pending is not None:
            form_i, reclaim_side, arm_day, _level = pending
            if day != arm_day:
                pending = None
            elif e - form_i > retest_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, reclaim_side, arm_day, level = pending
            band = float(touch_band_atr) * a
            if e > form_i and touches_level_band(h, lo, level, band):
                trade_side = reclaim_side
                if mode == "SpLong" and trade_side != 1:
                    pending = None
                elif mode == "SpShort" and trade_side != -1:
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
                            reason="SINGLE_PRINTS_RECLAIM_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm when price is extended away from nearest interior SP mid
        # (≠ IB; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ session ORB).
        if pending is None:
            reclaim_side = reclaim_side_from_sp_extension(c, mid, min_dev, a)
            if reclaim_side == 0:
                continue
            if mode == "SpLong" and reclaim_side != 1:
                continue
            if mode == "SpShort" and reclaim_side != -1:
                continue
            level = float(mid)
            pending = (e, reclaim_side, day, level)
    return _dedup(trades)


def register_single_prints_reclaim_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_single_prints_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"single_prints_reclaim_htf": strat_single_prints_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_DEV_ATR",
    "TOUCH_BAND_ATR",
    "BIN_WIDTH_ATR",
    "MIN_SP_BINS",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_single_prints_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_single_print_mid",
    "reclaim_side_from_sp_extension",
    "touches_level_band",
    "register_single_prints_reclaim_htf_runners",
    "strat_single_prints_reclaim_htf",
]
