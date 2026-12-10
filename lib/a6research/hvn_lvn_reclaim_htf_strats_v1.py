"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day Volume Profile HVN/LVN deviation → reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ vah-val-reclaim-htf — VAH/VAL are 70% value-area edges; THIS FAMILY is HVN/LVN
      nodes (local volume maxima / minima within UTC-day profile).
  - ≠ poc-reclaim-htf — POC is the single absolute max-volume bin; THIS FAMILY uses
      secondary HVNs (local maxima excluding POC) and LVNs (local minima).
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
  - POC = absolute max-volume bin (scaffolding only; not an entry level).
  - HVN = local volume maximum (strict > both neighbors); exclude POC so nodes
    are secondary HVNs (≠ POC reclaim). LVN = local volume minimum (strict <
    both neighbors). End bins with one neighbor compare against that neighbor.
  - Active node = nearest (HVN∪LVN) center to close; if empty → no arm.
  - Arm when |close − node| ≥ MIN_DEV_ATR·ATR; reclaim_side = sign(node − close)
    (trade WITH fill toward the node).
  - Within retest_max, first touch of node±TOUCH_BAND → enter.
  - Invalidate pending on UTC-day roll or retest_max expiry.
  - Mode ∈ {HvnLvnBoth, HvnLvnLong, HvnLvnShort} — names the *trade* direction.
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

MODE_NAMES = ("HvnLvnBoth", "HvnLvnLong", "HvnLvnShort")
# Frozen geometry (≠ post-hoc min_dev / touch_band / retest / bin pick;
# ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG; ≠ PD outer fade).
MIN_DEV_ATR = 0.50
TOUCH_BAND_ATR = 0.10
BIN_WIDTH_ATR = 0.05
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
            "hvn_lvn_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def _hvn_lvn_nodes_from_profile(
    profile: Dict[int, float],
    bin_width: float,
    anchor: float,
) -> Tuple[List[float], List[float], float]:
    """
    Return (hvn_centers, lvn_centers, poc_center).

    Plateau-aware local extrema over bins present in the profile (ordered by
    index). Equal-volume runs collapse to one plateau; HVN if both flanking
    different-volume neighbors are strictly lower; LVN if both are strictly
    higher. Node = center of the plateau's mid bin. HVN excludes any plateau
    that contains the absolute POC (≠ POC reclaim). Contiguous missing bins
    are not neighbors — only keys present in the profile.
    """
    if not profile or bin_width <= 0:
        return [], [], float("nan")
    poc_idx = _poc_idx_from_profile(profile, bin_width, anchor)
    if poc_idx is None:
        return [], [], float("nan")
    ordered = sorted(int(k) for k in profile.keys())
    if len(ordered) < 2:
        return [], [], float(_bin_center(poc_idx, bin_width))
    vols = [float(profile[i]) for i in ordered]
    n = len(ordered)
    hvn: List[float] = []
    lvn: List[float] = []
    j = 0
    while j < n:
        k = j
        while k + 1 < n and abs(vols[k + 1] - vols[j]) <= 1e-15:
            k += 1
        # Plateau [j, k] inclusive.
        # Require BOTH flanks so thin exploring bars at profile edges cannot
        # mint a chasing LVN/HVN glued to the current extreme (≠ edge artifact).
        if j == 0 or k + 1 >= n:
            j = k + 1
            continue
        left_v = vols[j - 1]
        right_v = vols[k + 1]
        v = vols[j]
        higher_than_flanks = (v > left_v + 1e-15) and (v > right_v + 1e-15)
        lower_than_flanks = (v + 1e-15 < left_v) and (v + 1e-15 < right_v)
        mid = ordered[(j + k) // 2]
        plateau_idxs = set(ordered[t] for t in range(j, k + 1))
        contains_poc = int(poc_idx) in plateau_idxs
        if higher_than_flanks and not contains_poc:
            hvn.append(_bin_center(mid, bin_width))
        if lower_than_flanks:
            lvn.append(_bin_center(mid, bin_width))
        j = k + 1
    return hvn, lvn, float(_bin_center(poc_idx, bin_width))


def _nearest_node(nodes: List[float], price: float) -> Optional[float]:
    if not nodes or not np.isfinite(price):
        return None
    best = None
    best_d = float("inf")
    for n in nodes:
        if not np.isfinite(n):
            continue
        d = abs(float(n) - float(price))
        if d < best_d:
            best_d = d
            best = float(n)
    return best


def compute_day_hvn_lvn_node(
    bars: np.ndarray, atr: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Running UTC-day nearest active HVN∪LVN node + POC (debug).

    Bin width locks to BIN_WIDTH_ATR · ATR at the first valid bar of each UTC day.
    Resets at each UTC calendar-day boundary. Returns (node, poc) arrays.
    node is NaN when no secondary HVN and no LVN exist yet.
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "hvn_lvn_reclaim_htf: bind_wave2_helpers() required before compute_day_hvn_lvn_node"
        )
    n = len(bars)
    node_out = np.full(n, np.nan, dtype=np.float64)
    poc_out = np.full(n, np.nan, dtype=np.float64)
    if n == 0:
        return node_out, poc_out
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
        hvn, lvn, poc = _hvn_lvn_nodes_from_profile(profile, bin_width, last_typical)
        poc_out[i] = poc
        node = _nearest_node(list(hvn) + list(lvn), c)
        if node is not None:
            node_out[i] = float(node)
    return node_out, poc_out


def reclaim_side_from_node_extension(
    close: float, node: float, min_dev: float, atr: float
) -> int:
    """
    Trade WITH fill toward the HVN/LVN node after ATR extension away from it.

    close ≥ node + min_dev·ATR → extended above → short reclaim (−1) toward node.
    close ≤ node − min_dev·ATR → extended below → long reclaim (+1) toward node.
    Insufficient extension → 0 (do not arm).
    """
    if not (
        np.isfinite(close)
        and np.isfinite(node)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_dev > 0
    ):
        return 0
    thresh = float(min_dev) * float(atr)
    if close >= float(node) + thresh:
        return -1
    if close <= float(node) - thresh:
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


def assert_hvn_lvn_reclaim_htf_geometry() -> None:
    """Day HVN/LVN extension → reclaim touch WITH fill; ≠ VAH/VAL / POC / VWAP / gap."""
    if reclaim_side_from_node_extension(105.0, 100.0, 0.50, 2.0) != -1:
        raise RuntimeError("extended above node must reclaim short")
    if reclaim_side_from_node_extension(95.0, 100.0, 0.50, 2.0) != 1:
        raise RuntimeError("extended below node must reclaim long")
    if reclaim_side_from_node_extension(100.5, 100.0, 0.50, 2.0) != 0:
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
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    # Synthetic: tight HL → single-bin volumes; POC@100, secondary HVN@101, LVN@99.5.
    # Bridge bins at 99.7 / 100.5 give both flanks for interior extrema.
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
    # bin_width = 0.05·ATR = 0.10; tight ranges (H−L < 0.025) → single typical bin.
    rows = [
        (t0 + 0 * 3600, 100.00, 100.01, 99.99, 100.00, 200, 0, 0),  # POC
        (t0 + 1 * 3600, 100.50, 100.51, 100.49, 100.50, 40, 0, 0),  # bridge
        (t0 + 2 * 3600, 101.00, 101.01, 100.99, 101.00, 120, 0, 0),  # secondary HVN
        (t0 + 3 * 3600, 99.70, 99.71, 99.69, 99.70, 40, 0, 0),  # bridge below
        (t0 + 4 * 3600, 99.50, 99.51, 99.49, 99.50, 15, 0, 0),  # LVN pocket
        (t0 + 5 * 3600, 99.20, 99.21, 99.19, 99.20, 40, 0, 0),  # flank below LVN
        (t0 + 6 * 3600, 102.50, 102.51, 102.49, 102.50, 5, 0, 0),  # extension above
    ]
    bars = np.array(rows, dtype=dtype)
    atr = np.full(7, 2.0, dtype=np.float64)

    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        node, poc = compute_day_hvn_lvn_node(bars, atr)
        if not np.isfinite(poc[2]) or abs(float(poc[2]) - 100.0) > 0.3:
            raise RuntimeError(f"day POC bar2 expected ~100, got {poc[2]}")
        # By bar2 (secondary mass at 101 + bridge) we should have an interior HVN.
        if not np.isfinite(node[2]):
            raise RuntimeError("expected HVN/LVN node by bar2")
        # Nearest node to close≈102.5 (bar6) should be secondary HVN ~101, not POC.
        if abs(float(node[6]) - 101.0) > 0.3:
            raise RuntimeError(f"nearest node at bar6 expected ~101 HVN, got {node[6]}")
        if abs(float(node[6]) - float(poc[6])) < 1e-9:
            raise RuntimeError("active node must exclude POC when secondary HVN exists")
        hvn, lvn, _ = _hvn_lvn_nodes_from_profile(
            {0: 1.0, 1: 5.0, 2: 2.0, 3: 8.0, 4: 1.5},
            1.0,
            3.5,
        )
        # bins: idx3=8 POC; idx1=5 local max → HVN; idx2=2 local min → LVN;
        # ends idx0/4 need both flanks → not nodes.
        if not any(abs(x - 1.5) < 1e-9 for x in hvn):
            raise RuntimeError(f"expected secondary HVN at bin1 center 1.5, got {hvn}")
        if any(abs(x - 3.5) < 1e-9 for x in hvn):
            raise RuntimeError("POC bin must not appear in HVN list")
        if not any(abs(x - 2.5) < 1e-9 for x in lvn):
            raise RuntimeError(f"expected LVN at bin2 center 2.5, got {lvn}")
        if any(abs(x - 0.5) < 1e-9 for x in lvn) or any(abs(x - 4.5) < 1e-9 for x in lvn):
            raise RuntimeError("endpoint bins must not mint LVN without both flanks")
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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_hvn_lvn_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC-day HVN/LVN reclaim after ATR extension away from the node."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "HvnLvnBoth")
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
    node_arr, _poc_arr = compute_day_hvn_lvn_node(bars, atr)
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
        node = float(node_arr[e])
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(node)
            and a > 0
            and c > 0
        ):
            continue

        if pending is not None:
            form_i, reclaim_side, arm_day, _level = pending
            if day != arm_day:
                pending = None  # day profile reset invalidates pending
            elif e - form_i > retest_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, reclaim_side, arm_day, level = pending
            band = float(touch_band_atr) * a
            if e > form_i and touches_level_band(h, lo, level, band):
                trade_side = reclaim_side
                if mode == "HvnLvnLong" and trade_side != 1:
                    pending = None
                elif mode == "HvnLvnShort" and trade_side != -1:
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
                            reason="HVN_LVN_RECLAIM_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm when price is extended away from day HVN/LVN (≠ VAH/VAL; ≠ POC; ≠ VWAP).
        if pending is None:
            reclaim_side = reclaim_side_from_node_extension(c, node, min_dev, a)
            if reclaim_side == 0:
                continue
            if mode == "HvnLvnLong" and reclaim_side != 1:
                continue
            if mode == "HvnLvnShort" and reclaim_side != -1:
                continue
            level = float(node)
            # Do not enter on the extension bar itself — wait for reclaim touch.
            pending = (e, reclaim_side, day, level)
    return _dedup(trades)


def register_hvn_lvn_reclaim_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_hvn_lvn_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"hvn_lvn_reclaim_htf": strat_hvn_lvn_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_DEV_ATR",
    "TOUCH_BAND_ATR",
    "BIN_WIDTH_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_hvn_lvn_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_hvn_lvn_node",
    "reclaim_side_from_node_extension",
    "touches_level_band",
    "register_hvn_lvn_reclaim_htf_runners",
    "strat_hvn_lvn_reclaim_htf",
]
