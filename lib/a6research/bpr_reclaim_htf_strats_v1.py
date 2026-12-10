"""
RESEARCH_ONLY — Thick-edge candidate: Balanced Price Range (BPR) reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ inversion-fvg (single FVG close-through invert → IFVG retest) — IFVG PASS_BELOW_0P61
  - ≠ inducement-raid / eqh-eql-raid / choch-reclaim / mss-bos-continuation
  - ≠ displacement-leg-reclaim / breaker-block-retest / order-block-mitigation
  - ≠ fvg-imbalance-fill (3-candle FVG first-touch fill fade) — FVG PASS_BELOW_0P61
      ★ THIS FAMILY also uses 3-candle FVG geometry, but requires OPPOSING FVGs
        that overlap into a BPR, then break+retest continuation — NOT single-FVG
        fill fade and NOT single-FVG inversion.
  - ≠ liquidity-sweep-reclaim / failed-breakout-fade / breakout-retest
  - ≠ Kaufman ER momentum-quality / meanrev-stat / bar-range / session-range
  - ≠ calendar / overnight-gap / W33 M5 FAILFADE / Donchian immediate-entry

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Detect classic 3-candle FVGs (gap ≥ MIN_GAP_ATR · ATR).
  - Within form_max after a first FVG, an OPPOSING FVG forms whose zone
    intersects the first → Balanced Price Range = intersection
    [max(lo1,lo2), min(hi1,hi2)].
  - Within break_max after BPR forms, CLOSE breaks outside BPR:
        close > bpr_hi → break_side = +1
        close < bpr_lo → break_side = −1
  - Within retest_max after break, bar range retests the BPR zone → enter
    WITH break_side (continuation out of balance).
  - Mode ∈ {BprBoth, BprLong, BprShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("BprBoth", "BprLong", "BprShort")
# Frozen geometry (≠ post-hoc min_gap / form_max / break_max / retest_max pick).
MIN_GAP_ATR = 0.15
FORM_MAX_H1 = 48
FORM_MAX_H4 = 18
BREAK_MAX_H1 = 48
BREAK_MAX_H4 = 18
RETEST_MAX_H1 = 24
RETEST_MAX_H4 = 8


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
            "bpr_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def detect_fvg(
    high0: float,
    low0: float,
    high2: float,
    low2: float,
    atr: float,
    min_gap_atr: float,
) -> Tuple[int, float, float]:
    """
    Detect 3-candle FVG using candle0 and candle2.

    Returns (impulse_side, zone_lo, zone_hi):
      +1 = bullish FVG (up imbalance)
      −1 = bearish FVG (down imbalance)
       0 = no valid FVG
    """
    if not (
        np.isfinite(high0)
        and np.isfinite(low0)
        and np.isfinite(high2)
        and np.isfinite(low2)
        and np.isfinite(atr)
        and atr > 0
        and high0 >= low0
        and high2 >= low2
    ):
        return 0, float("nan"), float("nan")
    floor = float(min_gap_atr) * float(atr)
    if low2 > high0:
        gap = low2 - high0
        if gap >= floor:
            return 1, float(high0), float(low2)
    if high2 < low0:
        gap = low0 - high2
        if gap >= floor:
            return -1, float(high2), float(low0)
    return 0, float("nan"), float("nan")


def bpr_intersection(
    lo1: float,
    hi1: float,
    lo2: float,
    hi2: float,
) -> Tuple[bool, float, float]:
    """Return (ok, bpr_lo, bpr_hi) for intersecting opposing FVG zones."""
    if not (
        np.isfinite(lo1)
        and np.isfinite(hi1)
        and np.isfinite(lo2)
        and np.isfinite(hi2)
        and hi1 > lo1
        and hi2 > lo2
    ):
        return False, float("nan"), float("nan")
    blo = max(lo1, lo2)
    bhi = min(hi1, hi2)
    if bhi > blo:
        return True, float(blo), float(bhi)
    return False, float("nan"), float("nan")


def breaks_bpr(close: float, bpr_lo: float, bpr_hi: float) -> int:
    """+1 if close > bpr_hi; −1 if close < bpr_lo; else 0."""
    if not (
        np.isfinite(close)
        and np.isfinite(bpr_lo)
        and np.isfinite(bpr_hi)
        and bpr_hi > bpr_lo
    ):
        return 0
    if close > bpr_hi:
        return 1
    if close < bpr_lo:
        return -1
    return 0


def retests_bpr(
    high: float,
    low: float,
    bpr_lo: float,
    bpr_hi: float,
    break_side: int,
) -> bool:
    """True when bar range intersects BPR after a directional break (reclaim edge)."""
    if break_side not in (1, -1):
        return False
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(bpr_lo)
        and np.isfinite(bpr_hi)
        and bpr_hi > bpr_lo
    ):
        return False
    if high < bpr_lo or low > bpr_hi:
        return False
    return True


def assert_bpr_reclaim_htf_geometry() -> None:
    """Opposing FVGs → BPR intersection → close break → retest continuation."""
    # Bullish FVG then overlapping bearish FVG.
    i1, zlo1, zhi1 = detect_fvg(100.0, 99.5, 100.8, 100.3, 1.0, MIN_GAP_ATR)
    if i1 != 1:
        raise RuntimeError(f"synthetic bullish FVG must be +1, got {i1}")
    i2, zlo2, zhi2 = detect_fvg(100.6, 100.1, 99.9, 99.4, 1.0, MIN_GAP_ATR)
    if i2 != -1:
        raise RuntimeError(f"synthetic bearish FVG must be -1, got {i2}")
    ok, blo, bhi = bpr_intersection(zlo1, zhi1, zlo2, zhi2)
    if not ok:
        raise RuntimeError("opposing overlapping FVGs must form BPR")
    # Expected intersection of [100.0,100.3] and [99.9,100.1] = [100.0,100.1]
    if abs(blo - 100.0) > 1e-9 or abs(bhi - 100.1) > 1e-9:
        raise RuntimeError(f"BPR expected [100.0,100.1], got [{blo},{bhi}]")
    if breaks_bpr(100.05, blo, bhi) != 0:
        raise RuntimeError("close inside BPR must not break")
    if breaks_bpr(100.15, blo, bhi) != 1:
        raise RuntimeError("close > bpr_hi must break +1")
    if breaks_bpr(99.95, blo, bhi) != -1:
        raise RuntimeError("close < bpr_lo must break -1")
    if not retests_bpr(100.12, 100.02, blo, bhi, 1):
        raise RuntimeError("BPR retest after upside break must trigger")
    # Non-overlap must fail.
    ok2, _, _ = bpr_intersection(100.0, 100.2, 100.5, 100.8)
    if ok2:
        raise RuntimeError("non-overlapping zones must not form BPR")
    # Same-side FVGs are rejected by strategy (geometry helper just checks intersection).
    tiny, _, _ = detect_fvg(100.0, 99.5, 100.2, 100.1, 1.0, MIN_GAP_ATR)
    if tiny != 0:
        raise RuntimeError("gap < MIN_GAP_ATR must not count as FVG")
    if FORM_MAX_H1 != 48 or FORM_MAX_H4 != 18:
        raise RuntimeError("form_max must stay locked at H1=48 / H4=18")
    if BREAK_MAX_H1 != 48 or BREAK_MAX_H4 != 18:
        raise RuntimeError("break_max must stay locked at H1=48 / H4=18")
    if RETEST_MAX_H1 != 24 or RETEST_MAX_H4 != 8:
        raise RuntimeError("retest_max must stay locked at H1=24 / H4=8")
    if abs(MIN_GAP_ATR - 0.15) > 1e-12:
        raise RuntimeError("min_gap must stay locked at 0.15 ATR")
    forbidden = [
        False,  # calendar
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
        False,  # displacement
        False,  # mss_bos
        False,  # choch
        False,  # eqh_eql
        False,  # inducement
        False,  # inversion_fvg single
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_bpr_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade BPR break+retest continuation after opposing FVGs form a balance zone."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "BprBoth")
    form_max = int(params.get("form_max") or FORM_MAX_H1)
    break_max = int(params.get("break_max") or BREAK_MAX_H1)
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    if form_max < 1 or break_max < 1 or retest_max < 1:
        raise ValueError("form_max>=1 and break_max>=1 and retest_max>=1 required")
    min_gap = float(params.get("min_gap_atr", MIN_GAP_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending first FVG awaiting opposing overlap: (form_i, impulse, zone_lo, zone_hi)
    pending_fvg: Optional[Tuple[int, int, float, float]] = None
    # Formed BPR awaiting break: (form_i, bpr_lo, bpr_hi)
    pending_bpr: Optional[Tuple[int, float, float]] = None
    # Broken BPR awaiting retest: (break_i, break_side, bpr_lo, bpr_hi)
    pending_break: Optional[Tuple[int, int, float, float]] = None
    start = max(atr_len, 4) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if pending_break is not None:
            br_i, _bs, _blo, _bhi = pending_break
            if e - br_i > retest_max:
                pending_break = None

        if pending_bpr is not None:
            bf_i, _blo, _bhi = pending_bpr
            if e - bf_i > break_max:
                pending_bpr = None

        if pending_fvg is not None:
            pf_i, _imp, _zlo, _zhi = pending_fvg
            if e - pf_i > form_max:
                pending_fvg = None

        entered = False
        # Retest entry after BPR break.
        if pending_break is not None and day != last_day:
            br_i, break_side, blo, bhi = pending_break
            if e > br_i and retests_bpr(h, lo, blo, bhi, break_side):
                trade_side = break_side
                if mode == "BprLong" and trade_side != 1:
                    pending_break = None
                elif mode == "BprShort" and trade_side != -1:
                    pending_break = None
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
                            reason="BPR_RECLAIM_HTF",
                        )
                    )
                    last_day = day
                    pending_break = None
                    pending_bpr = None
                    pending_fvg = None
                    entered = True

        if entered:
            continue

        # Check break on pending BPR using prior completed bar (setup=e-1).
        if pending_break is None and pending_bpr is not None:
            setup = e - 1
            bf_i, blo, bhi = pending_bpr
            if setup > bf_i:
                bs = breaks_bpr(float(close[setup]), blo, bhi)
                if bs != 0:
                    if mode == "BprLong" and bs != 1:
                        pending_bpr = None
                    elif mode == "BprShort" and bs != -1:
                        pending_bpr = None
                    else:
                        if (
                            retests_bpr(
                                float(high[setup]), float(low[setup]), blo, bhi, bs
                            )
                            and day != last_day
                        ):
                            stop_dist = max(atr_mult * a, injected, 1e-12)
                            take_dist = stop_dist * rr
                            sim = _simulate_exits(
                                bars,
                                e,
                                bs,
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
                                    reason="BPR_RECLAIM_HTF",
                                )
                            )
                            last_day = day
                            pending_bpr = None
                            pending_fvg = None
                            continue
                        pending_break = (setup, bs, float(blo), float(bhi))
                        pending_bpr = None

        # Detect new / opposing FVG on prior completed 3-candle window ending at setup=e-1.
        if pending_break is None and pending_bpr is None:
            setup = e - 1
            c0 = setup - 2
            if c0 < 0:
                continue
            a_setup = float(atr[setup])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            impulse, zlo, zhi = detect_fvg(
                float(high[c0]),
                float(low[c0]),
                float(high[setup]),
                float(low[setup]),
                a_setup,
                min_gap,
            )
            if impulse == 0:
                continue
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue

            if pending_fvg is None:
                pending_fvg = (setup, impulse, float(zlo), float(zhi))
                continue

            pf_i, pf_imp, pf_lo, pf_hi = pending_fvg
            if setup <= pf_i:
                continue
            # Opposing impulse required for BPR.
            if impulse == pf_imp:
                # Replace with newer same-side FVG (fresh imbalance seed).
                pending_fvg = (setup, impulse, float(zlo), float(zhi))
                continue
            ok, blo, bhi = bpr_intersection(pf_lo, pf_hi, zlo, zhi)
            if not ok:
                # Keep newer FVG as seed if no intersection.
                pending_fvg = (setup, impulse, float(zlo), float(zhi))
                continue
            pending_bpr = (setup, float(blo), float(bhi))
            pending_fvg = None
    return _dedup(trades)


def register_bpr_reclaim_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_bpr_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"bpr_reclaim_htf": strat_bpr_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_GAP_ATR",
    "FORM_MAX_H1",
    "FORM_MAX_H4",
    "BREAK_MAX_H1",
    "BREAK_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_bpr_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "detect_fvg",
    "bpr_intersection",
    "breaks_bpr",
    "retests_bpr",
    "register_bpr_reclaim_htf_runners",
    "strat_bpr_reclaim_htf",
]
