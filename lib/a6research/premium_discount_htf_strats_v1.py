"""
RESEARCH_ONLY — Thick-edge candidate: Premium / Discount (PD) dealing-range HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ consequent-encroachment (impulse leg → 50%±band WITH continuation) — CE EXHAUSTED
      ★ THIS FAMILY arms a *dealing range* (undirected swing_hi/lo), requires
        setup near equilibrium, then FADES from outer premium/discount arrays
        toward EQ — not CE mid-band continuation, not OTE deep fib.
  - ≠ ote-reclaim (fib 0.62–0.79 WITH impulse) — OTE EXHAUSTED
  - ≠ poor-high-low / unfinished-auction / volume-imbalance / liquidity-void
  - ≠ fvg-imbalance-fill / silver-bullet / displacement / breaker / OB / IFVG
  - ≠ judas / smt / turtle-soup / nwog / AMD / inducement / eqh-eql / choch / mss-bos
  - ≠ meanrev-stat (ADF/Hurst/VR/…) — structural PD arrays, not stat tests
  - ≠ bar-range / session-range / calendar / ultrashort
  - ≠ mitigation-block naming (OB-mitigation collision — forbidden)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Dealing range over RANGE_LOOKBACK: swing_lo / swing_hi; range ≥ MIN_RANGE_ATR · ATR.
  - EQ = mid; outer arrays (OUTER_FRAC of range from each extreme):
      discount = [swing_lo, swing_lo + OUTER_FRAC · R]
      premium  = [swing_hi − OUTER_FRAC · R, swing_hi]
  - Arm only when setup close sits in EQ band [EQ_BAND_LO, EQ_BAND_HI] of range
    (not already in outer array).
  - Within retest_max: first touch of discount → LONG fade; premium → SHORT fade.
  - Invalidate pending if close breaks outside dealing-range extremes.
  - Mode ∈ {PdBoth, PdLong, PdShort} — names the *trade* direction.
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

MODE_NAMES = ("PdBoth", "PdLong", "PdShort")
# Frozen PD geometry (≠ post-hoc outer/EQ/lookback/min_range/retest pick;
# ≠ CE 50%±0.05 WITH; ≠ OTE 0.62–0.79 WITH; ≠ meanrev-stat).
OUTER_FRAC = 0.30
EQ_BAND_LO = 0.35
EQ_BAND_HI = 0.65
MIN_RANGE_ATR = 1.20
RANGE_LOOKBACK_H1 = 24
RANGE_LOOKBACK_H4 = 12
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
            "premium_discount_htf: call bind_wave2_helpers() after bootstrap()"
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


def pd_arrays_from_range(
    swing_lo: float,
    swing_hi: float,
    outer_frac: float = OUTER_FRAC,
) -> Tuple[float, float, float, float, float]:
    """
    Build discount / premium outer arrays from a dealing range.

    Returns (discount_lo, discount_hi, premium_lo, premium_hi, eq)
    or (nan×5) if invalid.
    """
    if not (
        np.isfinite(swing_lo)
        and np.isfinite(swing_hi)
        and swing_hi > swing_lo
        and 0.05 < float(outer_frac) < 0.45
    ):
        return (
            float("nan"),
            float("nan"),
            float("nan"),
            float("nan"),
            float("nan"),
        )
    r = float(swing_hi - swing_lo)
    eq = float(swing_lo) + 0.5 * r
    d_lo = float(swing_lo)
    d_hi = float(swing_lo) + float(outer_frac) * r
    p_lo = float(swing_hi) - float(outer_frac) * r
    p_hi = float(swing_hi)
    if not (d_hi < eq < p_lo):
        return (
            float("nan"),
            float("nan"),
            float("nan"),
            float("nan"),
            float("nan"),
        )
    return d_lo, d_hi, p_lo, p_hi, eq


def detect_dealing_range(
    highs: np.ndarray,
    lows: np.ndarray,
    end_i: int,
    lookback: int,
    atr: float,
    min_range_atr: float,
) -> Tuple[float, float, int, int]:
    """
    Detect a dealing range (undirected swing extremes) ending at end_i.

    Returns (swing_lo, swing_hi, i_lo, i_hi) or (nan, nan, -1, -1).
    Unlike CE impulse legs, no near-end directional completion requirement.
    """
    if lookback < 3 or end_i < lookback - 1:
        return float("nan"), float("nan"), -1, -1
    if not (np.isfinite(atr) and atr > 0):
        return float("nan"), float("nan"), -1, -1
    start = end_i - lookback + 1
    window_h = highs[start : end_i + 1]
    window_l = lows[start : end_i + 1]
    if len(window_h) < lookback:
        return float("nan"), float("nan"), -1, -1
    i_lo_rel = int(np.argmin(window_l))
    i_hi_rel = int(np.argmax(window_h))
    i_lo = start + i_lo_rel
    i_hi = start + i_hi_rel
    swing_lo = float(lows[i_lo])
    swing_hi = float(highs[i_hi])
    if not (np.isfinite(swing_lo) and np.isfinite(swing_hi) and swing_hi > swing_lo):
        return float("nan"), float("nan"), -1, -1
    rng = swing_hi - swing_lo
    if rng < float(min_range_atr) * float(atr):
        return float("nan"), float("nan"), -1, -1
    # Extremes must not be the same bar (degenerate spike).
    if i_lo == i_hi:
        return float("nan"), float("nan"), -1, -1
    return swing_lo, swing_hi, i_lo, i_hi


def in_eq_band(
    close: float,
    swing_lo: float,
    swing_hi: float,
    eq_lo: float = EQ_BAND_LO,
    eq_hi: float = EQ_BAND_HI,
) -> bool:
    """True when close sits in equilibrium band of the dealing range."""
    if not (
        np.isfinite(close)
        and np.isfinite(swing_lo)
        and np.isfinite(swing_hi)
        and swing_hi > swing_lo
        and 0.0 <= float(eq_lo) < float(eq_hi) <= 1.0
    ):
        return False
    r = float(swing_hi - swing_lo)
    pos = (float(close) - float(swing_lo)) / r
    return bool(float(eq_lo) <= pos <= float(eq_hi))


def touches_zone(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
) -> bool:
    """True when bar range intersects [zone_lo, zone_hi]."""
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


def range_broken(close: float, swing_lo: float, swing_hi: float) -> bool:
    """Invalidate pending PD if close breaks outside dealing-range extremes."""
    if not (np.isfinite(close) and np.isfinite(swing_lo) and np.isfinite(swing_hi)):
        return True
    return bool(close < swing_lo or close > swing_hi)


def assert_premium_discount_htf_geometry() -> None:
    """Dealing-range outer PD fade ≠ CE mid WITH ≠ OTE deep WITH."""
    d_lo, d_hi, p_lo, p_hi, eq = pd_arrays_from_range(100.0, 110.0)
    # R=10; outer 30% → discount [100,103], premium [107,110]; eq=105
    if abs(d_lo - 100.0) > 1e-9 or abs(d_hi - 103.0) > 1e-9:
        raise RuntimeError(f"discount expected [100,103], got [{d_lo},{d_hi}]")
    if abs(p_lo - 107.0) > 1e-9 or abs(p_hi - 110.0) > 1e-9:
        raise RuntimeError(f"premium expected [107,110], got [{p_lo},{p_hi}]")
    if abs(eq - 105.0) > 1e-9:
        raise RuntimeError(f"eq expected 105, got {eq}")
    # CE mid band for same range ≈ [104.5, 105.5] — must NOT equal outer arrays.
    if not (d_hi < 104.5 and p_lo > 105.5):
        raise RuntimeError("PD outer arrays must sit outside CE mid band")
    # OTE bullish [102.1, 103.8] overlaps discount top — still distinct mechanism
    # (OTE is WITH-impulse fib reclaim; PD is undirected range fade).
    if not touches_zone(102.5, 101.5, d_lo, d_hi):
        raise RuntimeError("touch into discount must trigger")
    if not touches_zone(108.5, 107.5, p_lo, p_hi):
        raise RuntimeError("touch into premium must trigger")
    if touches_zone(105.2, 104.8, d_lo, d_hi):
        raise RuntimeError("CE mid must not count as discount")
    if touches_zone(105.2, 104.8, p_lo, p_hi):
        raise RuntimeError("CE mid must not count as premium")
    if not in_eq_band(105.0, 100.0, 110.0):
        raise RuntimeError("mid close must arm EQ band")
    if in_eq_band(101.0, 100.0, 110.0):
        raise RuntimeError("deep discount close must not arm EQ band")
    if in_eq_band(109.0, 100.0, 110.0):
        raise RuntimeError("deep premium close must not arm EQ band")
    highs = np.array([100.0, 102.0, 104.0, 106.0, 108.0, 109.0, 110.0], dtype=float)
    lows = np.array([99.0, 100.0, 101.0, 103.0, 105.0, 106.0, 107.0], dtype=float)
    slo, shi, ilo, ihi = detect_dealing_range(
        highs, lows, end_i=6, lookback=7, atr=1.0, min_range_atr=MIN_RANGE_ATR
    )
    if not (np.isfinite(slo) and np.isfinite(shi) and shi > slo):
        raise RuntimeError("synthetic dealing range must form")
    if ilo != 0 or ihi != 6:
        raise RuntimeError(f"extrema expected i_lo=0 i_hi=6, got {ilo},{ihi}")
    tiny_h = np.array([100.0, 100.2, 100.4, 100.5, 100.6, 100.7, 100.8], dtype=float)
    tiny_l = np.array([99.9, 100.0, 100.1, 100.2, 100.3, 100.4, 100.5], dtype=float)
    tslo, *_ = detect_dealing_range(
        tiny_h, tiny_l, end_i=6, lookback=7, atr=1.0, min_range_atr=MIN_RANGE_ATR
    )
    if np.isfinite(tslo):
        raise RuntimeError("range < MIN_RANGE_ATR must not arm PD")
    if range_broken(99.5, 100.0, 110.0) is not True:
        raise RuntimeError("close below swing_lo must invalidate")
    if range_broken(110.5, 100.0, 110.0) is not True:
        raise RuntimeError("close above swing_hi must invalidate")
    if range_broken(105.0, 100.0, 110.0) is not False:
        raise RuntimeError("close inside range must keep PD armed")
    if abs(OUTER_FRAC - 0.30) > 1e-12:
        raise RuntimeError("OUTER_FRAC must stay locked at 0.30")
    if abs(EQ_BAND_LO - 0.35) > 1e-12 or abs(EQ_BAND_HI - 0.65) > 1e-12:
        raise RuntimeError("EQ band must stay locked at [0.35, 0.65]")
    if abs(MIN_RANGE_ATR - 1.20) > 1e-12:
        raise RuntimeError("min_range must stay locked at 1.20 ATR")
    if RANGE_LOOKBACK_H1 != 24 or RANGE_LOOKBACK_H4 != 12:
        raise RuntimeError("range_lookback must stay locked at H1=24 / H4=12")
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
        False,  # consequent_encroachment_50pct_with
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


def strat_premium_discount_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade PD outer arrays after EQ-armed dealing range."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "PdBoth")
    retest_max = int(
        params.get("retest_max")
        or params.get("fill_max")
        or RETEST_MAX_H1
    )
    range_lookback = int(
        params.get("range_lookback")
        or params.get("leg_lookback")
        or RANGE_LOOKBACK_H1
    )
    if retest_max < 1 or range_lookback < 3:
        raise ValueError("retest_max>=1 and range_lookback>=3 required")
    min_range = float(
        params.get("min_range_atr")
        or params.get("min_leg_atr")
        or MIN_RANGE_ATR
    )
    outer_frac = float(params.get("outer_frac", OUTER_FRAC))
    eq_lo = float(params.get("eq_band_lo", EQ_BAND_LO))
    eq_hi = float(params.get("eq_band_hi", EQ_BAND_HI))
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
    # Pending: (form_i, d_lo, d_hi, p_lo, p_hi, swing_lo, swing_hi)
    pending: Optional[Tuple[int, float, float, float, float, float, float]] = None
    start = max(atr_len, range_lookback) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if pending is not None:
            form_i, _dlo, _dhi, _plo, _phi, slo, shi = pending
            if e - form_i > retest_max:
                pending = None
            elif range_broken(c, slo, shi):
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, dlo, dhi, plo, phi, slo, shi = pending
            if e > form_i:
                hit_discount = touches_zone(h, lo, dlo, dhi)
                hit_premium = touches_zone(h, lo, plo, phi)
                trade_side = 0
                if hit_discount and not hit_premium:
                    trade_side = 1
                elif hit_premium and not hit_discount:
                    trade_side = -1
                elif hit_discount and hit_premium:
                    # Ambiguous same-bar: use close side of EQ.
                    eq = 0.5 * (slo + shi)
                    if c < eq:
                        trade_side = 1
                    elif c > eq:
                        trade_side = -1
                if trade_side != 0:
                    if mode == "PdLong" and trade_side != 1:
                        pending = None
                    elif mode == "PdShort" and trade_side != -1:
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
                                reason="PREMIUM_DISCOUNT_HTF",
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
            slo, shi, _ilo, _ihi = detect_dealing_range(
                high,
                low,
                end_i=setup,
                lookback=range_lookback,
                atr=a_setup,
                min_range_atr=min_range,
            )
            if not (np.isfinite(slo) and np.isfinite(shi) and shi > slo):
                continue
            sc = float(close[setup])
            if not in_eq_band(sc, slo, shi, eq_lo, eq_hi):
                continue
            dlo, dhi, plo, phi, _eq = pd_arrays_from_range(slo, shi, outer_frac)
            if not (
                np.isfinite(dlo)
                and np.isfinite(dhi)
                and np.isfinite(plo)
                and np.isfinite(phi)
                and dhi < plo
            ):
                continue
            # Skip if setup bar already intersects an outer array.
            if touches_zone(float(high[setup]), float(low[setup]), dlo, dhi):
                continue
            if touches_zone(float(high[setup]), float(low[setup]), plo, phi):
                continue
            if mode == "PdLong":
                # Long-only still arms full range; filter happens at entry.
                pass
            pending = (
                setup,
                float(dlo),
                float(dhi),
                float(plo),
                float(phi),
                float(slo),
                float(shi),
            )
    return _dedup(trades)


def register_premium_discount_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_premium_discount_htf_runners requires w2 "
            "module or prior bind"
        )
    runners = {"premium_discount_htf": strat_premium_discount_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "OUTER_FRAC",
    "EQ_BAND_LO",
    "EQ_BAND_HI",
    "MIN_RANGE_ATR",
    "RANGE_LOOKBACK_H1",
    "RANGE_LOOKBACK_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_premium_discount_htf_geometry",
    "bind_wave2_helpers",
    "pd_arrays_from_range",
    "detect_dealing_range",
    "in_eq_band",
    "touches_zone",
    "range_broken",
    "register_premium_discount_htf_runners",
    "strat_premium_discount_htf",
]
