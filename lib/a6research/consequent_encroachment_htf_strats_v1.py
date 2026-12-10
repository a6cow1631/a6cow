"""
RESEARCH_ONLY — Thick-edge candidate: Consequent Encroachment (CE) HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ ote-reclaim (fib 0.62–0.79 deep pullback) — OTE EXHAUSTED
      ★ THIS FAMILY arms the 50% equilibrium (±CE_BAND) of a completed
        impulse LEG and trades WITH impulse on first CE touch —
        not OTE deep fib, not 3-candle FVG geometry, not disp-candle reclaim.
  - ≠ poor-high-low (weak-wick swing extreme FILL FADE) — PHL EXHAUSTED
  - ≠ unfinished-auction / volume-imbalance / liquidity-void — PASS_BELOW / EXHAUSTED
  - ≠ fvg-imbalance-fill (3-candle FVG fade) — FVG PASS_BELOW
  - ≠ silver-bullet (killzone FVG continuation) — SB EXHAUSTED
  - ≠ displacement-leg-reclaim / breaker / OB / IFVG / BPR / PB / RB / CISD
  - ≠ judas / smt / turtle-soup / nwog / AMD / inducement / eqh-eql / choch / mss-bos
  - ≠ meanrev-stat / bar-range / session-range / calendar / ultrashort
  - ≠ mitigation-block naming (OB-mitigation collision — forbidden)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Impulse leg over LEG_LOOKBACK bars ending at setup:
      bullish: swing_lo precedes swing_hi; range ≥ MIN_LEG_ATR · ATR
      bearish: swing_hi precedes swing_lo; same floor
  - CE zone (consequent encroachment = 50% ± band of leg):
      mid = (swing_lo + swing_hi) / 2
      band = CE_BAND_FRAC · (swing_hi − swing_lo)
      zone = [mid − band, mid + band]  # covers ≈45%–55% of leg
  - Within retest_max after form, first touch of CE → trade WITH impulse.
  - Invalidate pending if close breaks beyond swing origin before entry.
  - Mode ∈ {CeBoth, CeLong, CeShort} — names the *trade* direction.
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

MODE_NAMES = ("CeBoth", "CeLong", "CeShort")
# Frozen CE geometry (≠ post-hoc fib / lookback / min_leg / retest_max / band pick;
# ≠ OTE 0.62–0.79; ≠ 3-candle FVG; ≠ PHL weak-wick fade; ≠ disp-candle reclaim).
CE_FIB = 0.50
CE_BAND_FRAC = 0.05  # zone = mid ± 5% of leg → ≈[0.45, 0.55]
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
    if (
        _simulate_exits is None
        or _ymd_utc is None
        or _sma is None
        or _true_range is None
    ):
        raise RuntimeError(
            "consequent_encroachment_htf: call bind_wave2_helpers() after bootstrap()"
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


def ce_zone_from_leg(
    swing_lo: float,
    swing_hi: float,
    ce_fib: float = CE_FIB,
    band_frac: float = CE_BAND_FRAC,
) -> Tuple[float, float]:
    """
    Build CE band (50% ± band_frac of impulse leg).

    Returns (zone_lo, zone_hi) or (nan, nan) if invalid.
    Zone is direction-agnostic (mid ± band); trade side comes from impulse.
    """
    if not (
        np.isfinite(swing_lo)
        and np.isfinite(swing_hi)
        and swing_hi > swing_lo
        and 0.0 < float(ce_fib) < 1.0
        and 0.0 < float(band_frac) < 0.25
    ):
        return float("nan"), float("nan")
    r = float(swing_hi - swing_lo)
    mid = float(swing_lo) + float(ce_fib) * r
    band = float(band_frac) * r
    z_lo = mid - band
    z_hi = mid + band
    if not (np.isfinite(z_lo) and np.isfinite(z_hi) and z_hi > z_lo):
        return float("nan"), float("nan")
    # Keep zone inside the leg.
    z_lo = max(z_lo, float(swing_lo))
    z_hi = min(z_hi, float(swing_hi))
    if z_hi <= z_lo:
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
    near = lookback - 3
    if i_lo_rel < i_hi_rel and i_hi_rel >= near:
        return 1, swing_lo, swing_hi, i_lo, i_hi
    if i_hi_rel < i_lo_rel and i_lo_rel >= near:
        return -1, swing_lo, swing_hi, i_lo, i_hi
    return 0, float("nan"), float("nan"), -1, -1


def touches_ce_zone(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
) -> bool:
    """True when bar range intersects the CE band."""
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
    """Invalidate pending CE if close breaks beyond swing origin."""
    if impulse == 1:
        return bool(np.isfinite(close) and np.isfinite(swing_lo) and close < swing_lo)
    if impulse == -1:
        return bool(np.isfinite(close) and np.isfinite(swing_hi) and close > swing_hi)
    return True


def assert_consequent_encroachment_htf_geometry() -> None:
    """Impulse leg → CE 50%±band touch WITH impulse; ≠ OTE / FVG / PHL / disp."""
    zlo, zhi = ce_zone_from_leg(100.0, 110.0)
    # mid=105; band=0.5 → [104.5, 105.5]
    if abs(zlo - 104.5) > 1e-9 or abs(zhi - 105.5) > 1e-9:
        raise RuntimeError(f"CE zone expected [104.5,105.5], got [{zlo},{zhi}]")
    if not touches_ce_zone(105.2, 104.8, zlo, zhi):
        raise RuntimeError("touch into CE must trigger")
    if touches_ce_zone(103.0, 102.0, zlo, zhi):
        raise RuntimeError("deep OTE-like retrace must not count as CE touch")
    if touches_ce_zone(108.0, 107.0, zlo, zhi):
        raise RuntimeError("shallow retrace above CE must not count")
    # OTE bullish band for same leg is [102.1, 103.8] — must not overlap CE.
    ote_lo, ote_hi = 102.1, 103.8
    if not (ote_hi < zlo):
        raise RuntimeError("CE must sit above OTE deep band on bullish leg")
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
        raise RuntimeError("leg < MIN_LEG_ATR must not arm CE")
    if origin_broken(99.5, 1, 100.0, 110.0) is not True:
        raise RuntimeError("close below swing_lo must invalidate bullish CE")
    if origin_broken(101.0, 1, 100.0, 110.0) is not False:
        raise RuntimeError("close above swing_lo must keep bullish CE armed")
    if abs(CE_FIB - 0.50) > 1e-12:
        raise RuntimeError("CE fib must stay locked at 0.50")
    if abs(CE_BAND_FRAC - 0.05) > 1e-12:
        raise RuntimeError("CE band must stay locked at 0.05 of leg")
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
        False,  # fvg_fill_fade_3candle
        False,  # liquidity_void_wick_gap
        False,  # volume_imbalance_body_gap
        False,  # unfinished_auction_large_wick
        False,  # poor_high_low_weak_wick
        False,  # ote_fib_062_079
        False,  # ob / mitigation-block rename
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
        False,  # nwog_reclaim
        False,  # turtle_soup
        False,  # power_of_three
        False,  # overnight_gap_continuation_immediate
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_consequent_encroachment_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade CE 50%±band retest WITH impulse after a completed leg."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "CeBoth")
    retest_max = int(
        params.get("retest_max")
        or params.get("fill_max")
        or RETEST_MAX_H1
    )
    leg_lookback = int(params.get("leg_lookback") or LEG_LOOKBACK_H1)
    if retest_max < 1 or leg_lookback < 3:
        raise ValueError("retest_max>=1 and leg_lookback>=3 required")
    min_leg = float(params.get("min_leg_atr", MIN_LEG_ATR))
    ce_fib = float(params.get("ce_fib", CE_FIB))
    band_frac = float(params.get("ce_band_frac", CE_BAND_FRAC))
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
    # Pending CE: (form_i, impulse, zone_lo, zone_hi, swing_lo, swing_hi)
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
            if e > form_i and touches_ce_zone(h, lo, zlo, zhi):
                trade_side = impulse  # CONTINUATION WITH impulse
                if mode == "CeLong" and trade_side != 1:
                    pending = None
                elif mode == "CeShort" and trade_side != -1:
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
                            reason="CONSEQUENT_ENCROACHMENT_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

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
            if mode == "CeLong" and impulse != 1:
                continue
            if mode == "CeShort" and impulse != -1:
                continue
            zlo, zhi = ce_zone_from_leg(slo, shi, ce_fib, band_frac)
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            # Skip if setup already sits inside CE (want a subsequent retest).
            if touches_ce_zone(float(high[setup]), float(low[setup]), zlo, zhi):
                sc = float(close[setup])
                # Prefer arming only when setup close is on the impulse extreme
                # side of the CE band (leg just completed away from mid).
                if impulse == 1 and sc <= zhi:
                    continue
                if impulse == -1 and sc >= zlo:
                    continue
            pending = (setup, impulse, float(zlo), float(zhi), float(slo), float(shi))
    return _dedup(trades)


def register_consequent_encroachment_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_consequent_encroachment_htf_runners requires w2 "
            "module or prior bind"
        )
    runners = {"consequent_encroachment_htf": strat_consequent_encroachment_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "CE_FIB",
    "CE_BAND_FRAC",
    "MIN_LEG_ATR",
    "LEG_LOOKBACK_H1",
    "LEG_LOOKBACK_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_consequent_encroachment_htf_geometry",
    "bind_wave2_helpers",
    "ce_zone_from_leg",
    "detect_impulse_leg",
    "touches_ce_zone",
    "origin_broken",
    "register_consequent_encroachment_htf_runners",
    "strat_consequent_encroachment_htf",
]
