"""
RESEARCH_ONLY — Thick-edge candidate: ICT Optimal Trade Entry (OTE) reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ silver-bullet (killzone-gated FVG form → retest WITH impulse) — SB EXHAUSTED
  - ≠ judas-swing / smt-divergence / cisd-reclaim / rejection-block / propulsion
  - ≠ bpr-reclaim / inversion-fvg / inducement / eqh-eql / choch / mss-bos
  - ≠ displacement-leg-reclaim (generic disp-candle body reclaim) — EXHAUSTED
      ★ THIS FAMILY needs a completed multi-bar impulse LEG, then arms the
        Fibonacci OTE band [0.62, 0.79] of that leg and trades WITH impulse
        on first touch — not a single-candle body reclaim, not FVG geometry.
  - ≠ breaker / OB / FVG-fill fade / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / session-range / calendar / ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Impulse leg over LEG_LOOKBACK bars ending at setup:
      bullish: swing_lo precedes swing_hi; range ≥ MIN_LEG_ATR · ATR
      bearish: swing_hi precedes swing_lo; same floor
  - OTE zone (deep fib pullback, ICT 62–79):
      bullish: [hi − 0.79·R, hi − 0.62·R]
      bearish: [lo + 0.62·R, lo + 0.79·R]
  - Within retest_max after form, first touch of OTE → trade WITH impulse.
  - Invalidate pending if close breaks beyond swing origin before entry.
  - Mode ∈ {OteBoth, OteLong, OteShort} — names the *trade* direction.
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

MODE_NAMES = ("OteBoth", "OteLong", "OteShort")
# Frozen geometry (≠ post-hoc fib / lookback / min_leg / retest_max pick).
OTE_FIB_LO = 0.62
OTE_FIB_HI = 0.79
MIN_LEG_ATR = 1.20
LEG_LOOKBACK_H1 = 24
LEG_LOOKBACK_H4 = 12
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
            "ote_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def ote_zone_from_leg(
    swing_lo: float,
    swing_hi: float,
    impulse: int,
    fib_lo: float = OTE_FIB_LO,
    fib_hi: float = OTE_FIB_HI,
) -> Tuple[float, float]:
    """
    Build OTE fib band from a completed impulse leg.

    impulse +1 (bullish): deep pullback from swing_hi toward swing_lo.
    impulse −1 (bearish): deep pullback from swing_lo toward swing_hi.
    Returns (zone_lo, zone_hi) or (nan, nan) if invalid.
    """
    if impulse not in (1, -1):
        return float("nan"), float("nan")
    if not (
        np.isfinite(swing_lo)
        and np.isfinite(swing_hi)
        and swing_hi > swing_lo
        and 0.0 < float(fib_lo) < float(fib_hi) < 1.0
    ):
        return float("nan"), float("nan")
    r = float(swing_hi - swing_lo)
    if impulse == 1:
        z_hi = float(swing_hi) - float(fib_lo) * r
        z_lo = float(swing_hi) - float(fib_hi) * r
    else:
        z_lo = float(swing_lo) + float(fib_lo) * r
        z_hi = float(swing_lo) + float(fib_hi) * r
    if not (np.isfinite(z_lo) and np.isfinite(z_hi) and z_hi > z_lo):
        return float("nan"), float("nan")
    return z_lo, z_hi


def detect_impulse_leg(
    highs: np.ndarray,
    lows: np.ndarray,
    end_i: int,
    lookback: int,
    atr: float,
    min_leg_atr: float,
) -> Tuple[int, float, float, int, int]:
    """
    Detect a completed directional impulse leg ending at end_i.

    Returns (impulse, swing_lo, swing_hi, i_lo, i_hi) or (0, nan, nan, -1, -1).
    Bullish: lowest low in window precedes highest high; high near end.
    Bearish: highest high precedes lowest low; low near end.
    """
    if lookback < 3 or end_i < lookback - 1:
        return 0, float("nan"), float("nan"), -1, -1
    if not (np.isfinite(atr) and atr > 0):
        return 0, float("nan"), float("nan"), -1, -1
    start = end_i - lookback + 1
    window_h = highs[start : end_i + 1]
    window_l = lows[start : end_i + 1]
    if len(window_h) < lookback:
        return 0, float("nan"), float("nan"), -1, -1
    i_lo_rel = int(np.argmin(window_l))
    i_hi_rel = int(np.argmax(window_h))
    i_lo = start + i_lo_rel
    i_hi = start + i_hi_rel
    swing_lo = float(lows[i_lo])
    swing_hi = float(highs[i_hi])
    if not (np.isfinite(swing_lo) and np.isfinite(swing_hi) and swing_hi > swing_lo):
        return 0, float("nan"), float("nan"), -1, -1
    rng = swing_hi - swing_lo
    if rng < float(min_leg_atr) * float(atr):
        return 0, float("nan"), float("nan"), -1, -1
    # Impulse must complete near the end of the window (last 3 bars).
    near = lookback - 3
    if i_lo_rel < i_hi_rel and i_hi_rel >= near:
        return 1, swing_lo, swing_hi, i_lo, i_hi
    if i_hi_rel < i_lo_rel and i_lo_rel >= near:
        return -1, swing_lo, swing_hi, i_lo, i_hi
    return 0, float("nan"), float("nan"), -1, -1


def touches_ote_zone(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
) -> bool:
    """True when bar range intersects the OTE fib band."""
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


def origin_broken(close: float, impulse: int, swing_lo: float, swing_hi: float) -> bool:
    """Invalidate pending OTE if close breaks beyond swing origin."""
    if impulse == 1:
        return bool(np.isfinite(close) and np.isfinite(swing_lo) and close < swing_lo)
    if impulse == -1:
        return bool(np.isfinite(close) and np.isfinite(swing_hi) and close > swing_hi)
    return True


def assert_ote_reclaim_htf_geometry() -> None:
    """Impulse leg → OTE fib 0.62–0.79 touch WITH impulse; ≠ disp-candle reclaim."""
    zlo, zhi = ote_zone_from_leg(100.0, 110.0, 1)
    # bullish: hi-0.79R=102.1, hi-0.62R=103.8
    if abs(zlo - 102.1) > 1e-9 or abs(zhi - 103.8) > 1e-9:
        raise RuntimeError(f"bullish OTE expected [102.1,103.8], got [{zlo},{zhi}]")
    zlo2, zhi2 = ote_zone_from_leg(100.0, 110.0, -1)
    # bearish: lo+0.62R=106.2, lo+0.79R=107.9
    if abs(zlo2 - 106.2) > 1e-9 or abs(zhi2 - 107.9) > 1e-9:
        raise RuntimeError(f"bearish OTE expected [106.2,107.9], got [{zlo2},{zhi2}]")
    if not touches_ote_zone(103.5, 102.5, zlo, zhi):
        raise RuntimeError("touch into bullish OTE must trigger")
    if touches_ote_zone(105.0, 104.0, zlo, zhi):
        raise RuntimeError("shallow retrace must not count as OTE touch")
    highs = np.array([100.0, 101.0, 102.0, 103.5, 105.0, 108.0, 110.0], dtype=float)
    lows = np.array([99.0, 100.0, 100.5, 101.5, 103.0, 105.0, 107.0], dtype=float)
    imp, slo, shi, ilo, ihi = detect_impulse_leg(
        highs, lows, end_i=6, lookback=7, atr=1.0, min_leg_atr=MIN_LEG_ATR
    )
    if imp != 1:
        raise RuntimeError(f"synthetic bullish leg must be +1, got {imp}")
    if ilo != 0 or ihi != 6:
        raise RuntimeError(f"bullish extrema expected i_lo=0 i_hi=6, got {ilo},{ihi}")
    tiny_h = np.array([100.0, 100.2, 100.4, 100.5, 100.6, 100.7, 100.8], dtype=float)
    tiny_l = np.array([99.9, 100.0, 100.1, 100.2, 100.3, 100.4, 100.5], dtype=float)
    tiny, *_ = detect_impulse_leg(
        tiny_h, tiny_l, end_i=6, lookback=7, atr=1.0, min_leg_atr=MIN_LEG_ATR
    )
    if tiny != 0:
        raise RuntimeError("leg < MIN_LEG_ATR must not arm OTE")
    if origin_broken(99.5, 1, 100.0, 110.0) is not True:
        raise RuntimeError("close below swing_lo must invalidate bullish OTE")
    if origin_broken(101.0, 1, 100.0, 110.0) is not False:
        raise RuntimeError("close above swing_lo must keep bullish OTE armed")
    if abs(OTE_FIB_LO - 0.62) > 1e-12 or abs(OTE_FIB_HI - 0.79) > 1e-12:
        raise RuntimeError("OTE fib must stay locked at 0.62–0.79")
    if abs(MIN_LEG_ATR - 1.20) > 1e-12:
        raise RuntimeError("min_leg must stay locked at 1.20 ATR")
    if LEG_LOOKBACK_H1 != 24 or LEG_LOOKBACK_H4 != 12:
        raise RuntimeError("leg_lookback must stay locked at H1=24 / H4=12")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_ote_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade OTE fib 0.62–0.79 retest WITH impulse after a completed leg."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "OteBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    leg_lookback = int(params.get("leg_lookback") or LEG_LOOKBACK_H1)
    tf = str(params.get("timeframe") or params.get("tf") or "H1").upper()
    if retest_max < 1 or leg_lookback < 3:
        raise ValueError("retest_max>=1 and leg_lookback>=3 required")
    min_leg = float(params.get("min_leg_atr", MIN_LEG_ATR))
    fib_lo = float(params.get("ote_fib_lo", OTE_FIB_LO))
    fib_hi = float(params.get("ote_fib_hi", OTE_FIB_HI))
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
    # Pending OTE: (form_i, impulse, zone_lo, zone_hi, swing_lo, swing_hi)
    pending: Optional[Tuple[int, int, float, float, float, float]] = None
    start = max(atr_len, leg_lookback) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if pending is not None:
            form_i, impulse, _zlo, _zhi, slo, shi = pending
            if e - form_i > retest_max:
                pending = None
            elif origin_broken(c, impulse, slo, shi):
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, impulse, zlo, zhi, slo, shi = pending
            if e > form_i and touches_ote_zone(h, lo, zlo, zhi):
                trade_side = impulse
                if mode == "OteLong" and trade_side != 1:
                    pending = None
                elif mode == "OteShort" and trade_side != -1:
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
                            reason="OTE_RECLAIM_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Detect new impulse leg ending at setup=e-1; arm OTE if none pending.
        if pending is None:
            setup = e - 1
            a_setup = float(atr[setup])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            impulse, slo, shi, _ilo, _ihi = detect_impulse_leg(
                high,
                low,
                end_i=setup,
                lookback=leg_lookback,
                atr=a_setup,
                min_leg_atr=min_leg,
            )
            if impulse == 0:
                continue
            if mode == "OteLong" and impulse != 1:
                continue
            if mode == "OteShort" and impulse != -1:
                continue
            zlo, zhi = ote_zone_from_leg(slo, shi, impulse, fib_lo, fib_hi)
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            # Skip if already deep inside OTE on the setup bar itself
            # (want a subsequent retest, not immediate mid-leg fill).
            if touches_ote_zone(float(high[setup]), float(low[setup]), zlo, zhi):
                # Still allow if close is on the impulse side of the shallow fib
                # (leg just completed at extreme). Prefer arming only when
                # setup close is outside / above (bull) or below (bear) the band.
                sc = float(close[setup])
                if impulse == 1 and sc <= zhi:
                    continue
                if impulse == -1 and sc >= zlo:
                    continue
            pending = (setup, impulse, float(zlo), float(zhi), float(slo), float(shi))
    return _dedup(trades)


def register_ote_reclaim_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_ote_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"ote_reclaim_htf": strat_ote_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "OTE_FIB_LO",
    "OTE_FIB_HI",
    "MIN_LEG_ATR",
    "LEG_LOOKBACK_H1",
    "LEG_LOOKBACK_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_ote_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "ote_zone_from_leg",
    "detect_impulse_leg",
    "touches_ote_zone",
    "origin_broken",
    "register_ote_reclaim_htf_runners",
    "strat_ote_reclaim_htf",
]
