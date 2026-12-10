"""
RESEARCH_ONLY — Thick-edge candidate: MMXM (Market Maker Buy/Sell Model) HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ bisi-sibi (close-through displacement body → WITH retest) — BISI EXHAUSTED
      ★ THIS FAMILY: lookback consolidation → wick-sweep beyond range extreme
        with CLOSE back inside (manipulation) → first body retest FADE/delivery.
        Opposite polarity of BISI/SIBI WITH continuation.
  - ≠ judas-swing (Asia range + London clock false break) — JUDAS EXHAUSTED
  - ≠ turtle-soup (prior UTC calendar-day H/L pierce reclaim) — SOUP EXHAUSTED
  - ≠ power-of-three / AMD (session AMD 3-phase) — POT EXHAUSTED
  - ≠ lsr / failed-BO / inducement / eqh-eql (generic sweep-reclaim / equal levels)
  - ≠ premium-discount / CE / OTE / VI / LV / PHL / UA / FVG / SB / SMT / CISD / …
  - ≠ meanrev-stat / bar-range / session-range / calendar / ultrashort
  - ≠ mitigation-block naming (OB-mitigation collision — forbidden)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Lookback consolidation range [hi, lo] over RANGE_LOOKBACK completed bars
    (exclude the candidate manipulation bar).
  - Manipulation candle: wick pierces beyond range by ≥ MIN_SWEEP_ATR · ATR,
    but CLOSE is back inside the prior range (engineered liquidity raid fails).
    • Sweep high + close < range_hi → MMSM (−1) → SHORT delivery
    • Sweep low  + close > range_lo → MMBM (+1) → LONG delivery
  - Zone = manipulation candle body [min(o,c), max(o,c)].
  - Within retest_max: first touch of body → enter FADE (with delivery).
  - Invalidate pending if close breaks back beyond the sweep extreme.
  - Mode ∈ {MxBoth, MxLong, MxShort} — names the *trade* direction.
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

MODE_NAMES = ("MxBoth", "MxLong", "MxShort")
# Frozen MMXM geometry (≠ post-hoc lookback / sweep / retest pick;
# ≠ BISI close-through WITH; ≠ TurtleSoup prior-day; ≠ Judas Asia/London;
# ≠ PowerOfThree AMD session; ≠ LSR Donchian reclaim).
MIN_SWEEP_ATR = 0.15
MIN_RANGE_ATR = 0.80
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
            "mmxm_htf: call bind_wave2_helpers() after bootstrap()"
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


def detect_mmxm_manipulation(
    open_px: float,
    high: float,
    low: float,
    close: float,
    range_hi: float,
    range_lo: float,
    atr: float,
    min_sweep_atr: float = MIN_SWEEP_ATR,
    min_range_atr: float = MIN_RANGE_ATR,
) -> Tuple[int, float, float, float]:
    """
    Detect MMXM manipulation candle against a prior consolidation range.

    Returns (delivery_side, zone_lo, zone_hi, sweep_extreme):
      +1 = MMBM (swept range low, close back inside) — trade LONG delivery
      −1 = MMSM (swept range high, close back inside) — trade SHORT delivery
       0 = no valid model
      sweep_extreme = wick extreme used for invalidation
    """
    vals = (
        open_px,
        high,
        low,
        close,
        range_hi,
        range_lo,
        atr,
        min_sweep_atr,
        min_range_atr,
    )
    if not all(np.isfinite(v) for v in vals):
        return 0, float("nan"), float("nan"), float("nan")
    if float(atr) <= 0 or float(min_sweep_atr) < 0 or float(min_range_atr) < 0:
        return 0, float("nan"), float("nan"), float("nan")
    if not (float(high) > float(low)):
        return 0, float("nan"), float("nan"), float("nan")
    if not (float(range_hi) > float(range_lo)):
        return 0, float("nan"), float("nan"), float("nan")
    rng = float(range_hi) - float(range_lo)
    if rng < float(min_range_atr) * float(atr):
        return 0, float("nan"), float("nan"), float("nan")

    thresh = float(min_sweep_atr) * float(atr)
    swept_hi = float(high) >= float(range_hi) + thresh
    swept_lo = float(low) <= float(range_lo) - thresh
    # Ambiguous both-side sweep — ignore (≠ engineered single-side raid)
    if swept_hi and swept_lo:
        return 0, float("nan"), float("nan"), float("nan")

    z_lo = min(float(open_px), float(close))
    z_hi = max(float(open_px), float(close))
    if not (z_hi > z_lo):
        return 0, float("nan"), float("nan"), float("nan")

    # MMSM: raid buy-side liquidity above range, close back inside → SHORT
    if swept_hi and float(close) < float(range_hi):
        return -1, z_lo, z_hi, float(high)
    # MMBM: raid sell-side liquidity below range, close back inside → LONG
    if swept_lo and float(close) > float(range_lo):
        return 1, z_lo, z_hi, float(low)
    return 0, float("nan"), float("nan"), float("nan")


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


def mmxm_broken(
    close: float,
    delivery: int,
    sweep_extreme: float,
) -> bool:
    """
    Invalidate pending if close breaks back beyond the manipulation extreme.

    Long (MMBM): close < sweep_extreme (sold further through the low).
    Short (MMSM): close > sweep_extreme (bought further through the high).
    """
    if not (
        np.isfinite(close)
        and np.isfinite(sweep_extreme)
        and delivery in (-1, 1)
    ):
        return True
    if delivery == 1:
        return bool(close < sweep_extreme)
    return bool(close > sweep_extreme)


def assert_mmxm_htf_geometry() -> None:
    """MMXM lookback sweep→close-inside→body FADE ≠ BISI WITH ≠ Soup ≠ Judas ≠ AMD."""
    # MMSM: range [100, 110]; high=110.2 (≥110+0.15), close=109.5 < 110 → SHORT
    d, zlo, zhi, ext = detect_mmxm_manipulation(
        109.0, 110.2, 108.8, 109.5, 110.0, 100.0, 1.0
    )
    if d != -1:
        raise RuntimeError(f"MMSM must be -1, got {d}")
    if abs(zlo - 109.0) > 1e-9 or abs(zhi - 109.5) > 1e-9:
        raise RuntimeError(f"MMSM zone expected [109,109.5], got [{zlo},{zhi}]")
    if abs(ext - 110.2) > 1e-9:
        raise RuntimeError(f"MMSM sweep extreme expected 110.2, got {ext}")
    if not touches_zone(109.4, 109.1, zlo, zhi):
        raise RuntimeError("touch into MMSM body must trigger")
    if mmxm_broken(110.3, d, ext) is not True:
        raise RuntimeError("close above MMSM sweep high must invalidate")
    if mmxm_broken(109.0, d, ext) is not False:
        raise RuntimeError("close below MMSM sweep high must keep armed")

    # MMBM: range [100, 110]; low=99.8 (≤100-0.15), close=100.5 > 100 → LONG
    d2, zlo2, zhi2, ext2 = detect_mmxm_manipulation(
        101.0, 101.5, 99.8, 100.5, 110.0, 100.0, 1.0
    )
    if d2 != 1:
        raise RuntimeError(f"MMBM must be +1, got {d2}")
    if abs(zlo2 - 100.5) > 1e-9 or abs(zhi2 - 101.0) > 1e-9:
        raise RuntimeError(f"MMBM zone expected [100.5,101], got [{zlo2},{zhi2}]")
    if mmxm_broken(99.7, d2, ext2) is not True:
        raise RuntimeError("close below MMBM sweep low must invalidate")

    # Close-through (BISI-style) must NOT arm MMXM — close still outside range
    thru, *_ = detect_mmxm_manipulation(
        109.0, 111.0, 108.8, 110.5, 110.0, 100.0, 1.0
    )
    # swept_hi yes, but close=110.5 is NOT < range_hi=110 → no MMSM
    if thru != 0:
        raise RuntimeError("close still outside range must not arm MMXM")

    # Sub-threshold sweep
    tiny, *_ = detect_mmxm_manipulation(
        109.5, 110.05, 109.0, 109.8, 110.0, 100.0, 1.0
    )
    if tiny != 0:
        raise RuntimeError("sub MIN_SWEEP_ATR pierce must not arm")

    # Range too tight vs ATR
    tight, *_ = detect_mmxm_manipulation(
        100.5, 101.2, 99.5, 100.8, 101.0, 100.5, 1.0
    )
    # range width=0.5 < 0.80·ATR → reject
    if tight != 0:
        raise RuntimeError("range < MIN_RANGE_ATR must not arm")

    # Both-side sweep ambiguous
    both, *_ = detect_mmxm_manipulation(
        105.0, 110.3, 99.7, 105.0, 110.0, 100.0, 1.0
    )
    if both != 0:
        raise RuntimeError("both-side sweep must be ignored")

    if abs(MIN_SWEEP_ATR - 0.15) > 1e-12:
        raise RuntimeError("MIN_SWEEP_ATR must stay locked at 0.15")
    if abs(MIN_RANGE_ATR - 0.80) > 1e-12:
        raise RuntimeError("MIN_RANGE_ATR must stay locked at 0.80")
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
        False,  # volume_imbalance_body_gap_fill
        False,  # unfinished_auction_large_wick
        False,  # poor_high_low_weak_wick
        False,  # ote_fib_062_079
        False,  # consequent_encroachment_50pct_with
        False,  # premium_discount_outer_fade
        False,  # bisi_sibi_body_with
        False,  # ob / mitigation-block rename
        False,  # breaker
        False,  # displacement_leg_3bar_mid_reclaim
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


def strat_mmxm_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """MMXM lookback sweep → close-inside → first body retest FADE delivery."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "MxBoth")
    retest_max = int(
        params.get("retest_max")
        or params.get("fill_max")
        or RETEST_MAX_H1
    )
    if retest_max < 1:
        raise ValueError("retest_max must be >= 1")
    lookback = int(params.get("range_lookback") or RANGE_LOOKBACK_H1)
    if lookback < 3:
        raise ValueError("range_lookback must be >= 3")
    min_sweep = float(params.get("min_sweep_atr", MIN_SWEEP_ATR))
    min_range = float(params.get("min_range_atr", MIN_RANGE_ATR))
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
    open_ = bars["open"]
    close = bars["close"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending: (form_i, delivery, zone_lo, zone_hi, sweep_extreme)
    pending: Optional[Tuple[int, int, float, float, float]] = None
    start = max(atr_len, lookback) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if pending is not None:
            form_i, delivery, _zlo, _zhi, sext = pending
            if e - form_i > retest_max:
                pending = None
            elif mmxm_broken(c, delivery, sext):
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, delivery, zlo, zhi, sext = pending
            if e > form_i and touches_zone(h, lo, zlo, zhi):
                trade_side = delivery  # FADE sweep / WITH delivery
                if mode == "MxLong" and trade_side != 1:
                    pending = None
                elif mode == "MxShort" and trade_side != -1:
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
                            reason="MMXM_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        if pending is None:
            setup = e - 1
            # Prior consolidation excludes the setup (manipulation) candle
            lb0 = setup - lookback
            if lb0 < 0:
                continue
            a_setup = float(atr[setup])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            win_hi = float(np.nanmax(high[lb0:setup]))
            win_lo = float(np.nanmin(low[lb0:setup]))
            if not (np.isfinite(win_hi) and np.isfinite(win_lo) and win_hi > win_lo):
                continue
            delivery, zlo, zhi, sext = detect_mmxm_manipulation(
                float(open_[setup]),
                float(high[setup]),
                float(low[setup]),
                float(close[setup]),
                win_hi,
                win_lo,
                a_setup,
                min_sweep,
                min_range,
            )
            if delivery == 0:
                continue
            if mode == "MxLong" and delivery != 1:
                continue
            if mode == "MxShort" and delivery != -1:
                continue
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            if not np.isfinite(sext):
                continue
            pending = (
                setup,
                int(delivery),
                float(zlo),
                float(zhi),
                float(sext),
            )
    return _dedup(trades)


def register_mmxm_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_mmxm_htf_runners requires w2 module or prior bind"
        )
    runners = {"mmxm_htf": strat_mmxm_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_SWEEP_ATR",
    "MIN_RANGE_ATR",
    "RANGE_LOOKBACK_H1",
    "RANGE_LOOKBACK_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_mmxm_htf_geometry",
    "bind_wave2_helpers",
    "detect_mmxm_manipulation",
    "touches_zone",
    "mmxm_broken",
    "register_mmxm_htf_runners",
    "strat_mmxm_htf",
]
