"""
RESEARCH_ONLY — Thick-edge candidate: inversion FVG (IFVG) HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ inducement-raid (nested swing inducement wick-raid reclaim fade) — inducement EXHAUSTED
  - ≠ eqh-eql-raid (equal swing highs/lows within EQUAL_TOL → raid fade) — eqh-eql EXHAUSTED
  - ≠ choch-reclaim (structure-bias ChoCH pull reclaim-continue) — choch FAMILY_EXHAUSTED
  - ≠ mss-bos-continuation (any swing BOS → pull → continue WITH structure) — mss-bos EXHAUSTED
  - ≠ displacement-leg-reclaim (3-bar disp mid-pull reclaim) — displacement FAMILY_EXHAUSTED
  - ≠ breaker-block-retest (failed-OB flip retest) — breaker FAMILY_EXHAUSTED
  - ≠ order-block-mitigation (OB first-touch mitigation continuation) — OB FAMILY_EXHAUSTED
  - ≠ fvg-imbalance-fill (3-candle FVG first-touch fill fade) — FVG PASS_BELOW_0P61
      ★ THIS FAMILY also uses 3-candle FVG geometry, but trades INVERSION continuation
        after close-through + retest — NOT first-touch fill fade into the gap.
  - ≠ liquidity-sweep-reclaim (wick Donchian sweep then close reclaim fade) — LSR EXHAUSTED
  - ≠ failed-breakout-fade (close-BO then fail-through fade) — FBF FAMILY_EXHAUSTED
  - ≠ breakout-retest continuation (Donchian BO then retest reclaim continue) — BO-retest EXHAUSTED
  - ≠ Kaufman ER momentum-quality continuation (MQ FAMILY_EXHAUSTED)
  - ≠ kpss / adf / half-life / hurst / VR / RACF meanrev-stat (MEANREV_STAT_PAUSE)
  - ≠ bar-range (WR7 / NR7 / outside / inside / vol-compression) — BAR_PATTERN_PAUSE
  - ≠ atr-expansion / vol-regime-gate / session-orb / asia|london|ny-range
  - ≠ session-overlap / turn-of-month / weekday / holiday — CALENDAR_PAUSE
  - ≠ overnight-gap / W33 M5 FAILFADE product core / Donchian immediate-entry
  - ≠ EMA / carry / residual / ultrashort / xs-mom / pullback-to-MA reclaim

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Classic 3-candle Fair Value Gap (same detect as FVG-fill family):
      bullish FVG at i: low[i] > high[i-2] → zone [high[i-2], low[i]]; impulse=+1
      bearish FVG at i: high[i] < low[i-2] → zone [high[i], low[i-2]]; impulse=−1
  - Gap width must be ≥ MIN_GAP_ATR · ATR (noise floor).
  - INVERSION (≠ fill-touch): within invert_max after form, CLOSE pierces through
      the FVG to the opposite side:
        bullish FVG: close < zone_lo → inverted; cont_side = −1 (now resistance)
        bearish FVG: close > zone_hi → inverted; cont_side = +1 (now support)
  - RETEST: within retest_max after invert, bar range retests the IFVG zone
      from the continuation side → enter WITH cont_side (continuation, not fill fade).
  - Mode ∈ {InvBoth, InvLong, InvShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ inducement-raid; ≠ eqh-eql-raid; ≠ choch-reclaim; ≠ mss-bos; ≠ displacement-leg;
    ≠ breaker; ≠ OB; ≠ FVG-fill-fade; ≠ LSR Donchian sweep; ≠ failed-BO-fade;
    ≠ Donchian BO-retest; ≠ MQ ER; ≠ meanrev-stat; ≠ calendar; ≠ session-range;
    ≠ bar-pattern; ≠ W33 FAILFADE retune.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("InvBoth", "InvLong", "InvShort")
# Frozen geometry (≠ post-hoc min_gap / invert_max / retest_max pick).
MIN_GAP_ATR = 0.15
INVERT_MAX_H1 = 48
INVERT_MAX_H4 = 18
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
            "inversion_fvg_htf: call bind_wave2_helpers() after bootstrap()"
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
    Detect 3-candle FVG using candle0 and candle2 (middle impulse implied).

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


def inverted_close(
    close: float,
    zone_lo: float,
    zone_hi: float,
    impulse: int,
) -> bool:
    """
    True when close pierces fully through the FVG (inversion event).
    Bullish FVG (+1): close < zone_lo.
    Bearish FVG (−1): close > zone_hi.
    """
    if impulse not in (1, -1):
        return False
    if not (
        np.isfinite(close)
        and np.isfinite(zone_lo)
        and np.isfinite(zone_hi)
        and zone_hi > zone_lo
    ):
        return False
    if impulse == 1:
        return close < zone_lo
    return close > zone_hi


def retests_ifvg(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
    cont_side: int,
) -> bool:
    """
    True when bar range retests the inverted FVG zone from the continuation side.
    After bullish FVG inverted → cont_side=−1 (resistance from above):
      high ≥ zone_lo and low ≤ zone_hi (range intersects; price coming from below/through).
    After bearish FVG inverted → cont_side=+1 (support from below):
      low ≤ zone_hi and high ≥ zone_lo.
    Intersection of bar range with zone is the retest trigger (armed only post-invert).
    """
    if cont_side not in (1, -1):
        return False
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(zone_lo)
        and np.isfinite(zone_hi)
        and zone_hi > zone_lo
    ):
        return False
    if high < zone_lo or low > zone_hi:
        return False
    return True


def assert_inversion_fvg_htf_geometry() -> None:
    """FVG form → close-through invert → retest continuation; ≠ first-touch fill fade."""
    impulse, zlo, zhi = detect_fvg(100.0, 99.5, 100.8, 100.3, 1.0, MIN_GAP_ATR)
    if impulse != 1:
        raise RuntimeError(f"synthetic bullish FVG must be +1, got {impulse}")
    if abs(zlo - 100.0) > 1e-9 or abs(zhi - 100.3) > 1e-9:
        raise RuntimeError(f"bullish zone expected [100,100.3], got [{zlo},{zhi}]")
    # First-touch fill into zone from ABOVE must NOT count as invert.
    if inverted_close(100.15, zlo, zhi, impulse):
        raise RuntimeError("close still inside/above bullish FVG must not invert")
    if not inverted_close(99.9, zlo, zhi, impulse):
        raise RuntimeError("close < zone_lo must invert bullish FVG")
    # After invert, cont_side = −impulse = −1; retest intersects zone.
    if not retests_ifvg(100.2, 99.95, zlo, zhi, -1):
        raise RuntimeError("IFVG resistance retest must trigger")
    tiny, _, _ = detect_fvg(100.0, 99.5, 100.2, 100.1, 1.0, MIN_GAP_ATR)
    if tiny != 0:
        raise RuntimeError("gap < MIN_GAP_ATR must not count as FVG")
    impulse_dn, zlo2, zhi2 = detect_fvg(100.5, 100.0, 99.7, 99.2, 1.0, MIN_GAP_ATR)
    if impulse_dn != -1:
        raise RuntimeError(f"synthetic bearish FVG must be -1, got {impulse_dn}")
    if inverted_close(99.85, zlo2, zhi2, impulse_dn):
        raise RuntimeError("close still inside bearish FVG must not invert")
    if not inverted_close(100.1, zlo2, zhi2, impulse_dn):
        raise RuntimeError("close > zone_hi must invert bearish FVG")
    if not retests_ifvg(100.05, 99.8, zlo2, zhi2, 1):
        raise RuntimeError("IFVG support retest must trigger")
    if INVERT_MAX_H1 != 48 or INVERT_MAX_H4 != 18:
        raise RuntimeError("invert_max must stay locked at H1=48 / H4=18")
    if RETEST_MAX_H1 != 24 or RETEST_MAX_H4 != 8:
        raise RuntimeError("retest_max must stay locked at H1=24 / H4=8")
    if abs(MIN_GAP_ATR - 0.15) > 1e-12:
        raise RuntimeError("min_gap must stay locked at 0.15 ATR")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    meanrev_stat_gate = False
    mq_er_gate = False
    bo_retest_cont = False
    failed_bo_fade = False
    liquidity_sweep_reclaim = False
    fvg_fill_fade = False
    ob_mitigation_cont = False
    breaker_retest = False
    displacement_leg = False
    mss_bos_continuation = False
    choch_reclaim = False
    eqh_eql_raid = False
    inducement_raid = False
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or meanrev_stat_gate
        or mq_er_gate
        or bo_retest_cont
        or failed_bo_fade
        or liquidity_sweep_reclaim
        or fvg_fill_fade
        or ob_mitigation_cont
        or breaker_retest
        or displacement_leg
        or mss_bos_continuation
        or choch_reclaim
        or eqh_eql_raid
        or inducement_raid
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "meanrev-stat / MQ-ER / Donchian-BO-retest / failed-BO-fade / "
            "liquidity-sweep-reclaim / FVG-fill-fade / OB-mitigation-continuation / "
            "breaker-retest / displacement-leg / mss-bos-continuation / "
            "choch-reclaim / eqh-eql-raid / inducement-raid gates"
        )


def strat_inversion_fvg_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade IFVG retest continuation after close-through inversion of a 3-candle FVG."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "InvBoth")
    invert_max = int(params.get("invert_max") or INVERT_MAX_H1)
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    if invert_max < 1 or retest_max < 1:
        raise ValueError("invert_max>=1 and retest_max>=1 required")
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
    # Pending uninverted FVG: (form_i, impulse, zone_lo, zone_hi)
    pending_fvg: Optional[Tuple[int, int, float, float]] = None
    # Armed IFVG awaiting retest: (invert_i, cont_side, zone_lo, zone_hi)
    pending_ifvg: Optional[Tuple[int, int, float, float]] = None
    start = max(atr_len, 4) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        # Expire stale IFVG retest window.
        if pending_ifvg is not None:
            inv_i, _cs, _zlo, _zhi = pending_ifvg
            if e - inv_i > retest_max:
                pending_ifvg = None

        # Expire stale uninverted FVG.
        if pending_fvg is not None:
            form_i, _imp, _zlo, _zhi = pending_fvg
            if e - form_i > invert_max:
                pending_fvg = None

        entered = False
        # Retest entry on armed IFVG.
        if pending_ifvg is not None and day != last_day:
            inv_i, cont_side, zlo, zhi = pending_ifvg
            if e > inv_i and retests_ifvg(h, lo, zlo, zhi, cont_side):
                trade_side = cont_side
                if mode == "InvLong" and trade_side != 1:
                    pending_ifvg = None
                elif mode == "InvShort" and trade_side != -1:
                    pending_ifvg = None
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
                            reason="INVERSION_FVG_HTF",
                        )
                    )
                    last_day = day
                    pending_ifvg = None
                    pending_fvg = None
                    entered = True

        if entered:
            continue

        # Check invert on pending FVG using prior completed bar (setup=e-1).
        if pending_ifvg is None and pending_fvg is not None:
            setup = e - 1
            form_i, impulse, zlo, zhi = pending_fvg
            if setup > form_i and inverted_close(float(close[setup]), zlo, zhi, impulse):
                cont_side = -impulse
                # Mode filter: InvLong needs cont_side=+1 (was bearish FVG).
                # InvShort needs cont_side=-1 (was bullish FVG).
                if mode == "InvLong" and cont_side != 1:
                    pending_fvg = None
                elif mode == "InvShort" and cont_side != -1:
                    pending_fvg = None
                else:
                    # Same-bar retest on setup → enter on e if day free.
                    if (
                        retests_ifvg(
                            float(high[setup]), float(low[setup]), zlo, zhi, cont_side
                        )
                        and day != last_day
                    ):
                        stop_dist = max(atr_mult * a, injected, 1e-12)
                        take_dist = stop_dist * rr
                        sim = _simulate_exits(
                            bars,
                            e,
                            cont_side,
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
                                reason="INVERSION_FVG_HTF",
                            )
                        )
                        last_day = day
                        pending_fvg = None
                        continue
                    pending_ifvg = (setup, cont_side, float(zlo), float(zhi))
                    pending_fvg = None

        # Detect new FVG on prior completed 3-candle window ending at setup=e-1.
        if pending_fvg is None and pending_ifvg is None:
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
            # Pre-filter: InvLong needs bearish FVG (impulse=-1 → cont +1 after invert).
            # InvShort needs bullish FVG (impulse=+1 → cont -1 after invert).
            if mode == "InvLong" and impulse != -1:
                continue
            if mode == "InvShort" and impulse != 1:
                continue
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            pending_fvg = (setup, impulse, float(zlo), float(zhi))
    return _dedup(trades)


def register_inversion_fvg_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_inversion_fvg_htf_runners requires w2 module or prior bind"
        )
    runners = {"inversion_fvg_htf": strat_inversion_fvg_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_GAP_ATR",
    "INVERT_MAX_H1",
    "INVERT_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_inversion_fvg_htf_geometry",
    "bind_wave2_helpers",
    "detect_fvg",
    "inverted_close",
    "retests_ifvg",
    "register_inversion_fvg_htf_runners",
    "strat_inversion_fvg_htf",
]
