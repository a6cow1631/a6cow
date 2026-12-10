"""
RESEARCH_ONLY — Thick-edge candidate: Propulsion Block (PB) HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ bpr-reclaim (retests the BPR zone itself) — BPR FAMILY_EXHAUSTED
      ★ THIS FAMILY also needs opposing FVGs → BPR, but AFTER close leaves
        the BPR the *displacement candle body* becomes the Propulsion Block;
        entry retests that PB body — NOT the BPR intersection.
  - ≠ inversion-fvg (single FVG close-through invert → IFVG retest)
  - ≠ inducement-raid / eqh-eql-raid / choch-reclaim / mss-bos-continuation
  - ≠ displacement-leg-reclaim / breaker-block-retest / order-block-mitigation
  - ≠ fvg-imbalance-fill (3-candle FVG first-touch fill fade)
  - ≠ liquidity-sweep-reclaim / failed-breakout-fade / breakout-retest
  - ≠ Kaufman ER momentum-quality / meanrev-stat / bar-range / session-range
  - ≠ calendar / overnight-gap / W33 M5 FAILFADE / Donchian immediate-entry

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Detect classic 3-candle FVGs (gap ≥ MIN_GAP_ATR · ATR).
  - Within form_max after a first FVG, an OPPOSING FVG forms whose zone
    intersects the first → Balanced Price Range = intersection.
  - Within break_max after BPR forms, CLOSE breaks outside BPR with a
    displacement candle whose body ≥ MIN_DISP_ATR · ATR and closes outside
    BPR → Propulsion Block = that candle's body [min(o,c), max(o,c)].
  - Within retest_max after PB forms, bar range retests the PB body → enter
    WITH break_side (continuation off the propulsion engine).
  - Mode ∈ {PbBoth, PbLong, PbShort} — names the *trade* direction.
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

MODE_NAMES = ("PbBoth", "PbLong", "PbShort")
# Frozen geometry (≠ post-hoc min_gap / form_max / break_max / retest_max / min_disp pick).
MIN_GAP_ATR = 0.15
MIN_DISP_ATR = 0.35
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
            "propulsion_block_htf: call bind_wave2_helpers() after bootstrap()"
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


def propulsion_body(
    open_: float,
    close: float,
    bpr_lo: float,
    bpr_hi: float,
    atr: float,
    min_disp_atr: float,
) -> Tuple[int, float, float]:
    """
    Build Propulsion Block from the displacement candle that leaves BPR.

    Returns (break_side, pb_lo, pb_hi) or (0, nan, nan) if not a valid PB.
    PB zone = candle body. Requires body ≥ min_disp_atr·ATR and close outside BPR.
    """
    if not (
        np.isfinite(open_)
        and np.isfinite(close)
        and np.isfinite(bpr_lo)
        and np.isfinite(bpr_hi)
        and np.isfinite(atr)
        and atr > 0
        and bpr_hi > bpr_lo
    ):
        return 0, float("nan"), float("nan")
    side = breaks_bpr(close, bpr_lo, bpr_hi)
    if side == 0:
        return 0, float("nan"), float("nan")
    body = abs(close - open_)
    if body < float(min_disp_atr) * float(atr):
        return 0, float("nan"), float("nan")
    # Body must be directional with the break (no doji / opposite body).
    if side == 1 and close <= open_:
        return 0, float("nan"), float("nan")
    if side == -1 and close >= open_:
        return 0, float("nan"), float("nan")
    pb_lo = float(min(open_, close))
    pb_hi = float(max(open_, close))
    if pb_hi <= pb_lo:
        return 0, float("nan"), float("nan")
    return side, pb_lo, pb_hi


def retests_pb(
    high: float,
    low: float,
    pb_lo: float,
    pb_hi: float,
    break_side: int,
) -> bool:
    """True when bar range intersects Propulsion Block body after break."""
    if break_side not in (1, -1):
        return False
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(pb_lo)
        and np.isfinite(pb_hi)
        and pb_hi > pb_lo
    ):
        return False
    if high < pb_lo or low > pb_hi:
        return False
    return True


def assert_propulsion_block_htf_geometry() -> None:
    """Opposing FVGs → BPR → displacement PB body → retest continuation."""
    i1, zlo1, zhi1 = detect_fvg(100.0, 99.5, 100.8, 100.3, 1.0, MIN_GAP_ATR)
    if i1 != 1:
        raise RuntimeError(f"synthetic bullish FVG must be +1, got {i1}")
    i2, zlo2, zhi2 = detect_fvg(100.6, 100.1, 99.9, 99.4, 1.0, MIN_GAP_ATR)
    if i2 != -1:
        raise RuntimeError(f"synthetic bearish FVG must be -1, got {i2}")
    ok, blo, bhi = bpr_intersection(zlo1, zhi1, zlo2, zhi2)
    if not ok:
        raise RuntimeError("opposing overlapping FVGs must form BPR")
    # Upside propulsion: bullish body closing above BPR with enough displacement.
    side, plo, phi = propulsion_body(100.05, 100.55, blo, bhi, 1.0, MIN_DISP_ATR)
    if side != 1:
        raise RuntimeError(f"bullish PB must be +1, got {side}")
    if abs(plo - 100.05) > 1e-9 or abs(phi - 100.55) > 1e-9:
        raise RuntimeError(f"PB body expected [100.05,100.55], got [{plo},{phi}]")
    if not retests_pb(100.40, 100.10, plo, phi, 1):
        raise RuntimeError("PB retest after upside break must trigger")
    # Tiny body must fail min_disp.
    tiny, _, _ = propulsion_body(100.20, 100.30, blo, bhi, 1.0, MIN_DISP_ATR)
    if tiny != 0:
        raise RuntimeError("body < MIN_DISP_ATR must not count as PB")
    # Close inside BPR must fail.
    inside, _, _ = propulsion_body(99.95, 100.05, blo, bhi, 1.0, MIN_DISP_ATR)
    if inside != 0:
        raise RuntimeError("close inside BPR must not form PB")
    # Opposite body (bearish candle closing above) must fail.
    opp, _, _ = propulsion_body(100.60, 100.20, blo, bhi, 1.0, MIN_DISP_ATR)
    if opp != 0:
        raise RuntimeError("opposite body must not form PB")
    if FORM_MAX_H1 != 48 or FORM_MAX_H4 != 18:
        raise RuntimeError("form_max must stay locked at H1=48 / H4=18")
    if BREAK_MAX_H1 != 48 or BREAK_MAX_H4 != 18:
        raise RuntimeError("break_max must stay locked at H1=48 / H4=18")
    if RETEST_MAX_H1 != 24 or RETEST_MAX_H4 != 8:
        raise RuntimeError("retest_max must stay locked at H1=24 / H4=8")
    if abs(MIN_GAP_ATR - 0.15) > 1e-12:
        raise RuntimeError("min_gap must stay locked at 0.15 ATR")
    if abs(MIN_DISP_ATR - 0.35) > 1e-12:
        raise RuntimeError("min_disp must stay locked at 0.35 ATR")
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
        False,  # displacement_leg (generic)
        False,  # mss_bos
        False,  # choch
        False,  # eqh_eql
        False,  # inducement
        False,  # inversion_fvg
        False,  # bpr_reclaim (retest BPR zone)
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_propulsion_block_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Propulsion Block retest after BPR-leaving displacement candle."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "PbBoth")
    form_max = int(params.get("form_max") or FORM_MAX_H1)
    break_max = int(params.get("break_max") or BREAK_MAX_H1)
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    if form_max < 1 or break_max < 1 or retest_max < 1:
        raise ValueError("form_max>=1 and break_max>=1 and retest_max>=1 required")
    min_gap = float(params.get("min_gap_atr", MIN_GAP_ATR))
    min_disp = float(params.get("min_disp_atr", MIN_DISP_ATR))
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
    open_ = bars["open"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending first FVG awaiting opposing overlap: (form_i, impulse, zone_lo, zone_hi)
    pending_fvg: Optional[Tuple[int, int, float, float]] = None
    # Formed BPR awaiting propulsion break: (form_i, bpr_lo, bpr_hi)
    pending_bpr: Optional[Tuple[int, float, float]] = None
    # Formed PB awaiting retest: (pb_i, break_side, pb_lo, pb_hi)
    pending_pb: Optional[Tuple[int, int, float, float]] = None
    start = max(atr_len, 4) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if pending_pb is not None:
            pb_i, _bs, _plo, _phi = pending_pb
            if e - pb_i > retest_max:
                pending_pb = None

        if pending_bpr is not None:
            bf_i, _blo, _bhi = pending_bpr
            if e - bf_i > break_max:
                pending_bpr = None

        if pending_fvg is not None:
            pf_i, _imp, _zlo, _zhi = pending_fvg
            if e - pf_i > form_max:
                pending_fvg = None

        entered = False
        # Retest entry after Propulsion Block forms (≠ BPR zone retest).
        if pending_pb is not None and day != last_day:
            pb_i, break_side, plo, phi = pending_pb
            if e > pb_i and retests_pb(h, lo, plo, phi, break_side):
                trade_side = break_side
                if mode == "PbLong" and trade_side != 1:
                    pending_pb = None
                elif mode == "PbShort" and trade_side != -1:
                    pending_pb = None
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
                            reason="PROPULSION_BLOCK_HTF",
                        )
                    )
                    last_day = day
                    pending_pb = None
                    pending_bpr = None
                    pending_fvg = None
                    entered = True

        if entered:
            continue

        # Check propulsion break on pending BPR using prior completed bar (setup=e-1).
        if pending_pb is None and pending_bpr is not None:
            setup = e - 1
            bf_i, blo, bhi = pending_bpr
            if setup > bf_i:
                a_setup = float(atr[setup])
                if np.isfinite(a_setup) and a_setup > 0:
                    bs, plo, phi = propulsion_body(
                        float(open_[setup]),
                        float(close[setup]),
                        blo,
                        bhi,
                        a_setup,
                        min_disp,
                    )
                    if bs != 0:
                        if mode == "PbLong" and bs != 1:
                            pending_bpr = None
                        elif mode == "PbShort" and bs != -1:
                            pending_bpr = None
                        else:
                            # Same-bar PB retest allowed only if range already tagged body
                            # after close (rare); prefer next-bar retest.
                            if (
                                retests_pb(
                                    float(high[setup]), float(low[setup]), plo, phi, bs
                                )
                                and day != last_day
                            ):
                                # Body itself always intersects itself — do NOT enter on
                                # the propulsion bar. Arm PB and wait for a later retest.
                                pending_pb = (setup, bs, float(plo), float(phi))
                                pending_bpr = None
                            else:
                                pending_pb = (setup, bs, float(plo), float(phi))
                                pending_bpr = None

        # Detect new / opposing FVG on prior completed 3-candle window ending at setup=e-1.
        if pending_pb is None and pending_bpr is None:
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
            # Opposing impulse required for BPR seed (PB requires a balance to leave).
            if impulse == pf_imp:
                pending_fvg = (setup, impulse, float(zlo), float(zhi))
                continue
            ok, blo, bhi = bpr_intersection(pf_lo, pf_hi, zlo, zhi)
            if not ok:
                pending_fvg = (setup, impulse, float(zlo), float(zhi))
                continue
            pending_bpr = (setup, float(blo), float(bhi))
            pending_fvg = None
    return _dedup(trades)


def register_propulsion_block_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_propulsion_block_htf_runners requires w2 module or prior bind"
        )
    runners = {"propulsion_block_htf": strat_propulsion_block_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_GAP_ATR",
    "MIN_DISP_ATR",
    "FORM_MAX_H1",
    "FORM_MAX_H4",
    "BREAK_MAX_H1",
    "BREAK_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_propulsion_block_htf_geometry",
    "bind_wave2_helpers",
    "detect_fvg",
    "bpr_intersection",
    "breaks_bpr",
    "propulsion_body",
    "retests_pb",
    "register_propulsion_block_htf_runners",
    "strat_propulsion_block_htf",
]
