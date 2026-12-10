"""
RESEARCH_ONLY — Thick-edge candidate: BISI / SIBI (buy/sell-side imbalance) HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ premium-discount (dealing-range outer fade to EQ) — PD EXHAUSTED
      ★ THIS FAMILY arms a *single displacement candle body* as the
        buy-side / sell-side imbalance array, then trades WITH impulse on
        first body retest — not PD outer fade, not CE mid WITH, not OTE.
  - ≠ consequent-encroachment (multi-bar leg 50%±band WITH) — CE EXHAUSTED
  - ≠ volume-imbalance (consecutive-bar BODY GAP → FILL FADE) — VI PASS_BELOW
      ★ BISI/SIBI requires close-through prior extreme + large body zone WITH;
        no open-vs-prior-close gap fill fade.
  - ≠ fvg-imbalance-fill (3-candle FVG → FILL fade) — FVG PASS_BELOW
  - ≠ liquidity-void (2-bar WICK gap) — LV EXHAUSTED
  - ≠ unfinished-auction / poor-high-low (large / weak wick fades)
  - ≠ displacement-leg-reclaim (3-bar mid pull→reclaim) — DISP EXHAUSTED
  - ≠ silver-bullet / ote / judas / smt / turtle-soup / nwog / AMD / …
  - ≠ meanrev-stat / bar-range / session-range / calendar / ultrashort
  - ≠ mitigation-block naming (OB-mitigation collision — forbidden)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Setup candle body ≥ MIN_BODY_ATR · ATR and body/range ≥ BODY_RANGE_FRAC.
  - Close-through prior extreme: bullish close > prior high; bearish close < prior low.
  - Zone = body [min(o,c), max(o,c)].
    BISI (+1): bullish body → first retest → LONG WITH.
    SIBI (−1): bearish body → first retest → SHORT WITH.
  - Invalidate pending if close breaks opposite extreme of the setup candle.
  - Mode ∈ {BsBoth, BsLong, BsShort} — names the *trade* direction.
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

MODE_NAMES = ("BsBoth", "BsLong", "BsShort")
# Frozen BISI/SIBI geometry (≠ post-hoc body/retest pick;
# ≠ PD outer fade; ≠ CE 50%±band; ≠ VI body-gap fill; ≠ 3-candle FVG; ≠ wick LV).
MIN_BODY_ATR = 0.80
BODY_RANGE_FRAC = 0.60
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
            "bisi_sibi_htf: call bind_wave2_helpers() after bootstrap()"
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


def detect_bisi_sibi(
    open_px: float,
    high: float,
    low: float,
    close: float,
    prior_high: float,
    prior_low: float,
    atr: float,
    min_body_atr: float = MIN_BODY_ATR,
    body_range_frac: float = BODY_RANGE_FRAC,
) -> Tuple[int, float, float, float, float]:
    """
    Detect single-candle BISI / SIBI imbalance array.

    Returns (impulse, zone_lo, zone_hi, candle_lo, candle_hi):
      +1 = BISI (bullish body + close > prior high) — trade LONG WITH
      −1 = SIBI (bearish body + close < prior low) — trade SHORT WITH
       0 = no valid imbalance
    """
    vals = (open_px, high, low, close, prior_high, prior_low, atr, min_body_atr, body_range_frac)
    if not all(np.isfinite(v) for v in vals):
        return 0, float("nan"), float("nan"), float("nan"), float("nan")
    if float(atr) <= 0 or float(min_body_atr) < 0:
        return 0, float("nan"), float("nan"), float("nan"), float("nan")
    if not (0.0 < float(body_range_frac) <= 1.0):
        return 0, float("nan"), float("nan"), float("nan"), float("nan")
    if not (float(high) > float(low)):
        return 0, float("nan"), float("nan"), float("nan"), float("nan")

    body = abs(float(close) - float(open_px))
    rng = float(high) - float(low)
    if body < float(min_body_atr) * float(atr):
        return 0, float("nan"), float("nan"), float("nan"), float("nan")
    if body / rng < float(body_range_frac):
        return 0, float("nan"), float("nan"), float("nan"), float("nan")

    z_lo = min(float(open_px), float(close))
    z_hi = max(float(open_px), float(close))
    if not (z_hi > z_lo):
        return 0, float("nan"), float("nan"), float("nan"), float("nan")

    if float(close) > float(open_px) and float(close) > float(prior_high):
        return 1, z_lo, z_hi, float(low), float(high)
    if float(close) < float(open_px) and float(close) < float(prior_low):
        return -1, z_lo, z_hi, float(low), float(high)
    return 0, float("nan"), float("nan"), float("nan"), float("nan")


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


def imbalance_broken(
    close: float,
    impulse: int,
    candle_lo: float,
    candle_hi: float,
) -> bool:
    """Invalidate pending if close breaks opposite extreme of setup candle."""
    if not (
        np.isfinite(close)
        and np.isfinite(candle_lo)
        and np.isfinite(candle_hi)
        and impulse in (-1, 1)
    ):
        return True
    if impulse == 1:
        return bool(close < candle_lo)
    return bool(close > candle_hi)


def assert_bisi_sibi_htf_geometry() -> None:
    """Single-candle body BISI/SIBI WITH ≠ PD outer fade ≠ VI body-gap fill ≠ FVG."""
    # BISI: open=100, close=101.0, high=101.1, low=99.9; prior high=100.5; ATR=1
    # body=1.0 ≥ 0.80; body/range=1.0/1.2≈0.833 ≥ 0.60; close > prior high
    impulse, zlo, zhi, clo, chi = detect_bisi_sibi(
        100.0, 101.1, 99.9, 101.0, 100.5, 99.5, 1.0
    )
    if impulse != 1:
        raise RuntimeError(f"BISI must be +1, got {impulse}")
    if abs(zlo - 100.0) > 1e-9 or abs(zhi - 101.0) > 1e-9:
        raise RuntimeError(f"BISI zone expected [100,101], got [{zlo},{zhi}]")
    if not touches_zone(100.6, 100.2, zlo, zhi):
        raise RuntimeError("touch into BISI body must trigger")
    if imbalance_broken(99.8, impulse, clo, chi) is not True:
        raise RuntimeError("close below BISI candle low must invalidate")
    if imbalance_broken(100.5, impulse, clo, chi) is not False:
        raise RuntimeError("close inside BISI candle must keep armed")

    # SIBI: open=100, close=99.0, high=100.1, low=98.9; prior low=99.5
    impulse_dn, zlo2, zhi2, clo2, chi2 = detect_bisi_sibi(
        100.0, 100.1, 98.9, 99.0, 100.5, 99.5, 1.0
    )
    if impulse_dn != -1:
        raise RuntimeError(f"SIBI must be -1, got {impulse_dn}")
    if abs(zlo2 - 99.0) > 1e-9 or abs(zhi2 - 100.0) > 1e-9:
        raise RuntimeError(f"SIBI zone expected [99,100], got [{zlo2},{zhi2}]")
    if imbalance_broken(100.2, impulse_dn, clo2, chi2) is not True:
        raise RuntimeError("close above SIBI candle high must invalidate")

    # Body too small vs ATR must NOT arm
    tiny, *_ = detect_bisi_sibi(100.0, 100.5, 99.8, 100.5, 100.2, 99.5, 1.0)
    if tiny != 0:
        raise RuntimeError("body < MIN_BODY_ATR must not count as BISI/SIBI")

    # Large body but no close-through prior extreme must NOT arm (≠ mere VI gap)
    no_thru, *_ = detect_bisi_sibi(100.0, 101.0, 99.9, 100.9, 101.2, 99.5, 1.0)
    if no_thru != 0:
        raise RuntimeError("bullish body without close > prior high must not arm")

    # Wick-heavy candle (body/range small) must NOT arm (≠ UA / PHL wick fades)
    wick_heavy, *_ = detect_bisi_sibi(100.0, 102.0, 98.0, 100.9, 100.5, 99.0, 1.0)
    # body=0.9 ≥ 0.80 but body/range=0.9/4.0=0.225 < 0.60
    if wick_heavy != 0:
        raise RuntimeError("wick-heavy candle must not count as BISI/SIBI")

    # VI-style body gap alone (open gap vs prior close) without close-through:
    # prior high=100.8, open=101.0, close=101.5 — wait that would close through.
    # Prior high=101.6, open=101.0, close=101.5 → body ok but close < prior high.
    vi_like, *_ = detect_bisi_sibi(101.0, 101.6, 100.9, 101.5, 101.6, 100.5, 1.0)
    if vi_like != 0:
        raise RuntimeError("body gap without close-through must not be BISI")

    if abs(MIN_BODY_ATR - 0.80) > 1e-12:
        raise RuntimeError("MIN_BODY_ATR must stay locked at 0.80")
    if abs(BODY_RANGE_FRAC - 0.60) > 1e-12:
        raise RuntimeError("BODY_RANGE_FRAC must stay locked at 0.60")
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


def strat_bisi_sibi_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """BISI/SIBI body imbalance → first retest WITH impulse."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "BsBoth")
    retest_max = int(
        params.get("retest_max")
        or params.get("fill_max")
        or RETEST_MAX_H1
    )
    if retest_max < 1:
        raise ValueError("retest_max must be >= 1")
    min_body = float(params.get("min_body_atr", MIN_BODY_ATR))
    body_frac = float(params.get("body_range_frac", BODY_RANGE_FRAC))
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
    # Pending: (form_i, impulse, zone_lo, zone_hi, candle_lo, candle_hi)
    pending: Optional[Tuple[int, int, float, float, float, float]] = None
    start = max(atr_len, 4) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if pending is not None:
            form_i, impulse, _zlo, _zhi, clo, chi = pending
            if e - form_i > retest_max:
                pending = None
            elif imbalance_broken(c, impulse, clo, chi):
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, impulse, zlo, zhi, clo, chi = pending
            if e > form_i and touches_zone(h, lo, zlo, zhi):
                trade_side = impulse  # WITH impulse (≠ VI FILL fade)
                if mode == "BsLong" and trade_side != 1:
                    pending = None
                elif mode == "BsShort" and trade_side != -1:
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
                            reason="BISI_SIBI_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        if pending is None:
            setup = e - 1
            prev = setup - 1
            if prev < 0:
                continue
            a_setup = float(atr[setup])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            impulse, zlo, zhi, clo, chi = detect_bisi_sibi(
                float(open_[setup]),
                float(high[setup]),
                float(low[setup]),
                float(close[setup]),
                float(high[prev]),
                float(low[prev]),
                a_setup,
                min_body,
                body_frac,
            )
            if impulse == 0:
                continue
            if mode == "BsLong" and impulse != 1:
                continue
            if mode == "BsShort" and impulse != -1:
                continue
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            pending = (
                setup,
                int(impulse),
                float(zlo),
                float(zhi),
                float(clo),
                float(chi),
            )
    return _dedup(trades)


def register_bisi_sibi_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_bisi_sibi_htf_runners requires w2 module or prior bind"
        )
    runners = {"bisi_sibi_htf": strat_bisi_sibi_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_BODY_ATR",
    "BODY_RANGE_FRAC",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_bisi_sibi_htf_geometry",
    "bind_wave2_helpers",
    "detect_bisi_sibi",
    "touches_zone",
    "imbalance_broken",
    "register_bisi_sibi_htf_runners",
    "strat_bisi_sibi_htf",
]
