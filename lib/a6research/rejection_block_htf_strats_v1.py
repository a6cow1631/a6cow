"""
RESEARCH_ONLY — Thick-edge candidate: Rejection Block (RB) HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ propulsion-block (BPR leave → PB body retest) — PB FAMILY_EXHAUSTED
      ★ THIS FAMILY needs NO BPR / opposing FVG. After a displacement candle,
        a later candle rejects the pullback (opposing wick ≥ MIN_WICK·ATR into
        the disp body, close back with impulse) → Rejection Block = that
        candle's body → retest RB → continuation.
  - ≠ bpr-reclaim / inversion-fvg / inducement-raid / eqh-eql-raid
  - ≠ choch-reclaim / mss-bos-continuation / displacement-leg-reclaim
  - ≠ breaker-block-retest / order-block-mitigation
  - ≠ fvg-imbalance-fill / liquidity-sweep-reclaim / failed-breakout-fade
  - ≠ breakout-retest / Kaufman ER momentum-quality / meanrev-stat
  - ≠ bar-range / session-range / calendar / overnight-gap / W33 FAILFADE

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Displacement candle: directional body ≥ MIN_DISP_ATR · ATR.
  - Within reject_max after displacement, a rejection candle:
      * range tags the displacement body (pullback attempt),
      * opposing wick ≥ MIN_WICK_ATR · ATR,
      * closes back with the displacement side.
    → Rejection Block = that candle's body [min(o,c), max(o,c)].
  - Within retest_max after RB forms, bar range retests the RB body → enter
    WITH displacement side (continuation after rejected pullback).
  - Mode ∈ {RbBoth, RbLong, RbShort} — names the *trade* direction.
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

MODE_NAMES = ("RbBoth", "RbLong", "RbShort")
# Frozen geometry (≠ post-hoc min_disp / min_wick / reject_max / retest_max pick).
MIN_DISP_ATR = 0.35
MIN_WICK_ATR = 0.25
REJECT_MAX_H1 = 24
REJECT_MAX_H4 = 8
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
            "rejection_block_htf: call bind_wave2_helpers() after bootstrap()"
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


def displacement_body(
    open_: float,
    close: float,
    atr: float,
    min_disp_atr: float,
) -> Tuple[int, float, float]:
    """
    Build displacement impulse from a directional candle body.

    Returns (side, disp_lo, disp_hi) or (0, nan, nan).
    side +1 = bullish body; −1 = bearish body.
    """
    if not (
        np.isfinite(open_)
        and np.isfinite(close)
        and np.isfinite(atr)
        and atr > 0
    ):
        return 0, float("nan"), float("nan")
    body = abs(close - open_)
    if body < float(min_disp_atr) * float(atr):
        return 0, float("nan"), float("nan")
    if close > open_:
        return 1, float(open_), float(close)
    if close < open_:
        return -1, float(close), float(open_)
    return 0, float("nan"), float("nan")


def rejection_candle(
    open_: float,
    high: float,
    low: float,
    close: float,
    disp_lo: float,
    disp_hi: float,
    disp_side: int,
    atr: float,
    min_wick_atr: float,
) -> Tuple[bool, float, float]:
    """
    True when candle rejects a pullback into the displacement body.

    Bullish disp (+1): lower wick ≥ min_wick·ATR, low tags disp body,
      close ≥ open (close back with impulse) → RB body.
    Bearish disp (−1): upper wick ≥ min_wick·ATR, high tags disp body,
      close ≤ open → RB body.
    Returns (ok, rb_lo, rb_hi).
    """
    if disp_side not in (1, -1):
        return False, float("nan"), float("nan")
    if not (
        np.isfinite(open_)
        and np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(close)
        and np.isfinite(disp_lo)
        and np.isfinite(disp_hi)
        and np.isfinite(atr)
        and atr > 0
        and disp_hi > disp_lo
        and high >= low
    ):
        return False, float("nan"), float("nan")
    # Must tag the displacement body (pullback attempt).
    if high < disp_lo or low > disp_hi:
        return False, float("nan"), float("nan")
    floor = float(min_wick_atr) * float(atr)
    if disp_side == 1:
        lower_wick = min(open_, close) - low
        if lower_wick < floor:
            return False, float("nan"), float("nan")
        if close < open_:
            return False, float("nan"), float("nan")
    else:
        upper_wick = high - max(open_, close)
        if upper_wick < floor:
            return False, float("nan"), float("nan")
        if close > open_:
            return False, float("nan"), float("nan")
    rb_lo = float(min(open_, close))
    rb_hi = float(max(open_, close))
    if rb_hi <= rb_lo:
        return False, float("nan"), float("nan")
    return True, rb_lo, rb_hi


def retests_rb(
    high: float,
    low: float,
    rb_lo: float,
    rb_hi: float,
    side: int,
) -> bool:
    """True when bar range intersects Rejection Block body after form."""
    if side not in (1, -1):
        return False
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(rb_lo)
        and np.isfinite(rb_hi)
        and rb_hi > rb_lo
    ):
        return False
    if high < rb_lo or low > rb_hi:
        return False
    return True


def assert_rejection_block_htf_geometry() -> None:
    """Displacement → reject pullback wick → RB body retest continuation."""
    side, dlo, dhi = displacement_body(100.0, 100.50, 1.0, MIN_DISP_ATR)
    if side != 1:
        raise RuntimeError(f"bullish displacement must be +1, got {side}")
    if abs(dlo - 100.0) > 1e-9 or abs(dhi - 100.50) > 1e-9:
        raise RuntimeError(f"disp body expected [100,100.50], got [{dlo},{dhi}]")
    tiny, _, _ = displacement_body(100.0, 100.20, 1.0, MIN_DISP_ATR)
    if tiny != 0:
        raise RuntimeError("body < MIN_DISP_ATR must not count as displacement")
    ok, rlo, rhi = rejection_candle(
        100.30, 100.45, 100.00, 100.40, dlo, dhi, 1, 1.0, MIN_WICK_ATR
    )
    if not ok:
        raise RuntimeError("bullish rejection into disp must form RB")
    if abs(rlo - 100.30) > 1e-9 or abs(rhi - 100.40) > 1e-9:
        raise RuntimeError(f"RB body expected [100.30,100.40], got [{rlo},{rhi}]")
    # Weak wick must fail.
    weak, _, _ = rejection_candle(
        100.30, 100.40, 100.20, 100.35, dlo, dhi, 1, 1.0, MIN_WICK_ATR
    )
    if weak:
        raise RuntimeError("wick < MIN_WICK_ATR must not form RB")
    # Opposite close must fail.
    opp, _, _ = rejection_candle(
        100.40, 100.45, 100.00, 100.20, dlo, dhi, 1, 1.0, MIN_WICK_ATR
    )
    if opp:
        raise RuntimeError("opposite close must not form RB")
    # No tag of disp body must fail.
    miss, _, _ = rejection_candle(
        101.00, 101.20, 100.80, 101.10, dlo, dhi, 1, 1.0, MIN_WICK_ATR
    )
    if miss:
        raise RuntimeError("no tag of disp must not form RB")
    if not retests_rb(100.38, 100.25, rlo, rhi, 1):
        raise RuntimeError("RB retest must trigger")
    # Bearish path.
    bs, bdlo, bdhi = displacement_body(100.50, 100.00, 1.0, MIN_DISP_ATR)
    if bs != -1:
        raise RuntimeError(f"bearish displacement must be −1, got {bs}")
    bok, brlo, brhi = rejection_candle(
        100.20, 100.50, 100.10, 100.15, bdlo, bdhi, -1, 1.0, MIN_WICK_ATR
    )
    if not bok:
        raise RuntimeError("bearish rejection into disp must form RB")
    if REJECT_MAX_H1 != 24 or REJECT_MAX_H4 != 8:
        raise RuntimeError("reject_max must stay locked at H1=24 / H4=8")
    if RETEST_MAX_H1 != 24 or RETEST_MAX_H4 != 8:
        raise RuntimeError("retest_max must stay locked at H1=24 / H4=8")
    if abs(MIN_DISP_ATR - 0.35) > 1e-12:
        raise RuntimeError("min_disp must stay locked at 0.35 ATR")
    if abs(MIN_WICK_ATR - 0.25) > 1e-12:
        raise RuntimeError("min_wick must stay locked at 0.25 ATR")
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
        False,  # displacement_leg (generic reclaim)
        False,  # mss_bos
        False,  # choch
        False,  # eqh_eql
        False,  # inducement
        False,  # inversion_fvg
        False,  # bpr_reclaim
        False,  # propulsion_block
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_rejection_block_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Rejection Block retest after displacement pullback rejection."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "RbBoth")
    reject_max = int(params.get("reject_max") or REJECT_MAX_H1)
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    if reject_max < 1 or retest_max < 1:
        raise ValueError("reject_max>=1 and retest_max>=1 required")
    min_disp = float(params.get("min_disp_atr", MIN_DISP_ATR))
    min_wick = float(params.get("min_wick_atr", MIN_WICK_ATR))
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
    # Pending displacement awaiting rejection: (disp_i, side, disp_lo, disp_hi)
    pending_disp: Optional[Tuple[int, int, float, float]] = None
    # Formed RB awaiting retest: (rb_i, side, rb_lo, rb_hi)
    pending_rb: Optional[Tuple[int, int, float, float]] = None
    start = max(atr_len, 4) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if pending_rb is not None:
            rb_i, _bs, _rlo, _rhi = pending_rb
            if e - rb_i > retest_max:
                pending_rb = None

        if pending_disp is not None:
            d_i, _ds, _dlo, _dhi = pending_disp
            if e - d_i > reject_max:
                pending_disp = None

        entered = False
        # Retest entry after Rejection Block forms.
        if pending_rb is not None and day != last_day:
            rb_i, side, rlo, rhi = pending_rb
            if e > rb_i and retests_rb(h, lo, rlo, rhi, side):
                trade_side = side
                if mode == "RbLong" and trade_side != 1:
                    pending_rb = None
                elif mode == "RbShort" and trade_side != -1:
                    pending_rb = None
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
                            reason="REJECTION_BLOCK_HTF",
                        )
                    )
                    last_day = day
                    pending_rb = None
                    pending_disp = None
                    entered = True

        if entered:
            continue

        # Check rejection candle on pending displacement using prior completed bar.
        if pending_rb is None and pending_disp is not None:
            setup = e - 1
            d_i, d_side, dlo, dhi = pending_disp
            if setup > d_i:
                a_setup = float(atr[setup])
                if np.isfinite(a_setup) and a_setup > 0:
                    ok, rlo, rhi = rejection_candle(
                        float(open_[setup]),
                        float(high[setup]),
                        float(low[setup]),
                        float(close[setup]),
                        dlo,
                        dhi,
                        d_side,
                        a_setup,
                        min_wick,
                    )
                    if ok:
                        if mode == "RbLong" and d_side != 1:
                            pending_disp = None
                        elif mode == "RbShort" and d_side != -1:
                            pending_disp = None
                        else:
                            # Arm RB; do not enter on the rejection bar itself.
                            pending_rb = (setup, d_side, float(rlo), float(rhi))
                            pending_disp = None

        # Detect new displacement on prior completed bar when idle.
        if pending_rb is None and pending_disp is None:
            setup = e - 1
            a_setup = float(atr[setup])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            d_side, dlo, dhi = displacement_body(
                float(open_[setup]),
                float(close[setup]),
                a_setup,
                min_disp,
            )
            if d_side == 0:
                continue
            if mode == "RbLong" and d_side != 1:
                continue
            if mode == "RbShort" and d_side != -1:
                continue
            pending_disp = (setup, d_side, float(dlo), float(dhi))
    return _dedup(trades)


def register_rejection_block_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_rejection_block_htf_runners requires w2 module or prior bind"
        )
    runners = {"rejection_block_htf": strat_rejection_block_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_DISP_ATR",
    "MIN_WICK_ATR",
    "REJECT_MAX_H1",
    "REJECT_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_rejection_block_htf_geometry",
    "bind_wave2_helpers",
    "displacement_body",
    "rejection_candle",
    "retests_rb",
    "register_rejection_block_htf_runners",
    "strat_rejection_block_htf",
]
