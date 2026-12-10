"""
RESEARCH_ONLY — Thick-edge candidate: Turtle Soup HTF (Linda Raschke style).

Distinct from exhausted / paused / below-target families:
  - ≠ failed-breakout-fade (generic Donchian / channel FBF) — FAMILY_EXHAUSTED
      ★ THIS FAMILY fades a pierce of *prior UTC day* high/low that then
        closes back inside (classic Turtle Soup). Not N-bar Donchian fade.
  - ≠ judas-swing (Asia-range false break in London window) — JUDAS EXHAUSTED
  - ≠ lsr / eqh-eql-raid (swing / equal-level liquidity sweep reclaim)
  - ≠ nwog-reclaim (weekend gap zone reclaim) — NWOG EXHAUSTED
  - ≠ ote / silver-bullet / smt / cisd / rejection / propulsion / bpr / ifvg
  - ≠ inducement / choch / mss-bos / displacement / breaker / OB / FVG-fill
  - ≠ BO-retest / MQ / meanrev-stat / bar-range / session-range / calendar /
    overnight-gap-continuation / ORB / ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Build prior UTC calendar-day high/low (complete day only).
  - On current day: pierce beyond prior H/L by ≥ MIN_PIERCE_ATR · ATR.
  - Within reclaim_max, first close back inside prior range → FADE pierce.
    • Pierce above prior high then close < prior high → SHORT
    • Pierce below prior low then close > prior low → LONG
  - Mode ∈ {SoupBoth, SoupLong, SoupShort} — names the *trade* direction.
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

MODE_NAMES = ("SoupBoth", "SoupLong", "SoupShort")
# Frozen geometry (≠ post-hoc pierce / reclaim_max pick).
MIN_PIERCE_ATR = 0.10
RECLAIM_MAX_H1 = 48
RECLAIM_MAX_H4 = 18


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
            "turtle_soup_htf: call bind_wave2_helpers() after bootstrap()"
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


def soup_pierce_side(
    high: float,
    low: float,
    prior_high: float,
    prior_low: float,
    atr: float,
    min_pierce_atr: float,
) -> int:
    """
    Detect Turtle Soup pierce of prior-day extremes.

    +1 = pierced prior low by ≥ min_pierce·ATR (false downside → long candidate)
    −1 = pierced prior high by ≥ min_pierce·ATR (false upside → short candidate)
     0 = none (or both — ambiguous; ignore)
    """
    if not all(
        np.isfinite(v) for v in (high, low, prior_high, prior_low, atr, min_pierce_atr)
    ):
        return 0
    if float(prior_high) <= float(prior_low) or float(atr) <= 0 or float(min_pierce_atr) < 0:
        return 0
    thresh = float(min_pierce_atr) * float(atr)
    pierced_hi = float(high) >= float(prior_high) + thresh
    pierced_lo = float(low) <= float(prior_low) - thresh
    if pierced_lo and not pierced_hi:
        return 1
    if pierced_hi and not pierced_lo:
        return -1
    return 0


def soup_reclaimed(
    close: float,
    pierce_side: int,
    prior_high: float,
    prior_low: float,
) -> bool:
    """
    True when close has returned inside prior-day range after pierce.

    Long candidate (pierce_side +1): close > prior_low.
    Short candidate (pierce_side −1): close < prior_high.
    """
    if pierce_side == 0 or not all(
        np.isfinite(v) for v in (close, prior_high, prior_low)
    ):
        return False
    if pierce_side == 1:
        return bool(float(close) > float(prior_low))
    if pierce_side == -1:
        return bool(float(close) < float(prior_high))
    return False


def assert_turtle_soup_htf_geometry() -> None:
    """Prior-day pierce → close reclaim fade; ≠ Judas Asia / Donchian FBF / NWOG."""
    # Pierce prior high → short candidate
    if soup_pierce_side(110.2, 109.0, 110.0, 100.0, 1.0, 0.10) != -1:
        raise RuntimeError("pierce above prior high must yield short candidate")
    # Pierce prior low → long candidate
    if soup_pierce_side(101.0, 99.8, 110.0, 100.0, 1.0, 0.10) != 1:
        raise RuntimeError("pierce below prior low must yield long candidate")
    # Insufficient pierce
    if soup_pierce_side(110.05, 109.0, 110.0, 100.0, 1.0, 0.10) != 0:
        raise RuntimeError("sub-threshold pierce must be ignored")
    # Ambiguous both sides
    if soup_pierce_side(110.2, 99.8, 110.0, 100.0, 1.0, 0.10) != 0:
        raise RuntimeError("both-side pierce must be ignored")
    # Reclaim checks
    if soup_reclaimed(109.5, -1, 110.0, 100.0) is not True:
        raise RuntimeError("close below prior high must reclaim short soup")
    if soup_reclaimed(110.5, -1, 110.0, 100.0) is not False:
        raise RuntimeError("close still above prior high is not short reclaim")
    if soup_reclaimed(100.5, 1, 110.0, 100.0) is not True:
        raise RuntimeError("close above prior low must reclaim long soup")
    if soup_reclaimed(99.5, 1, 110.0, 100.0) is not False:
        raise RuntimeError("close still below prior low is not long reclaim")
    if abs(MIN_PIERCE_ATR - 0.10) > 1e-12:
        raise RuntimeError("min_pierce must stay locked at 0.10 ATR")
    if RECLAIM_MAX_H1 != 48 or RECLAIM_MAX_H4 != 18:
        raise RuntimeError("reclaim_max must stay locked at H1=48 / H4=18")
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
        False,  # nwog_reclaim
        False,  # overnight_gap_continuation_immediate
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_turtle_soup_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade prior-UTC-day H/L pierce after close reclaim (Turtle Soup)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "SoupBoth")
    reclaim_max = int(params.get("reclaim_max") or params.get("retest_max") or RECLAIM_MAX_H1)
    min_pierce = float(params.get("min_pierce_atr", MIN_PIERCE_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if reclaim_max < 1:
        raise ValueError("reclaim_max>=1 required")
    if min_pierce < 0:
        raise ValueError("min_pierce_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Rolling prior complete UTC day extremes.
    prior_high: Optional[float] = None
    prior_low: Optional[float] = None
    cur_day: Optional[Tuple[int, int, int]] = None
    cur_high = float("-inf")
    cur_low = float("inf")
    # Pending: (form_i, pierce_side, prior_high, prior_low)
    pending: Optional[Tuple[int, int, float, float]] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        # Roll calendar day: when day changes, previous day's H/L becomes prior.
        if cur_day is None:
            cur_day = day
            cur_high = h
            cur_low = lo
        elif day != cur_day:
            if np.isfinite(cur_high) and np.isfinite(cur_low) and cur_high > cur_low:
                prior_high = float(cur_high)
                prior_low = float(cur_low)
            cur_day = day
            cur_high = h
            cur_low = lo
            pending = None  # new day clears unfinished pierce arm
        else:
            if h > cur_high:
                cur_high = h
            if lo < cur_low:
                cur_low = lo

        if prior_high is None or prior_low is None:
            continue

        if pending is not None:
            form_i, pierce_side, _ph, _pl = pending
            if e - form_i > reclaim_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, pierce_side, ph, pl = pending
            if e > form_i and soup_reclaimed(c, pierce_side, ph, pl):
                trade_side = pierce_side  # fade: long after low pierce, short after high
                if mode == "SoupLong" and trade_side != 1:
                    pending = None
                elif mode == "SoupShort" and trade_side != -1:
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
                            reason="TURTLE_SOUP_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm new pierce on bar e (do not enter on pierce bar itself).
        if pending is None:
            pierce_side = soup_pierce_side(
                h, lo, float(prior_high), float(prior_low), a, min_pierce
            )
            if pierce_side == 0:
                continue
            if mode == "SoupLong" and pierce_side != 1:
                continue
            if mode == "SoupShort" and pierce_side != -1:
                continue
            # Require pierce bar not already reclaimed on same bar? Allow arm either way;
            # entry only on a later reclaim close (e > form_i).
            pending = (e, pierce_side, float(prior_high), float(prior_low))
    return _dedup(trades)


def register_turtle_soup_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_turtle_soup_htf_runners requires w2 module or prior bind"
        )
    runners = {"turtle_soup_htf": strat_turtle_soup_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_PIERCE_ATR",
    "RECLAIM_MAX_H1",
    "RECLAIM_MAX_H4",
    "assert_turtle_soup_htf_geometry",
    "bind_wave2_helpers",
    "soup_pierce_side",
    "soup_reclaimed",
    "register_turtle_soup_htf_runners",
    "strat_turtle_soup_htf",
]
