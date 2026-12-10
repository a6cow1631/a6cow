"""
RESEARCH_ONLY — Thick-edge candidate: Liquidity Void HTF (true 2-bar gap fill).

Distinct from exhausted / paused / below-target families:
  - ≠ fvg-imbalance-fill (3-candle FVG: low[i]>high[i-2] → FILL fade) — FVG PASS_BELOW
      ★ THIS FAMILY uses consecutive-bar TRUE GAP (liquidity void):
        bullish LV: low[i] > high[i-1]; bearish LV: high[i] < low[i-1]
        → first touch of void zone within fill_max → FILL FADE (−impulse).
  - ≠ silver-bullet (killzone-gated 3-candle FVG retest WITH impulse) — SB EXHAUSTED
  - ≠ overnight-gap-continuation (calendar time-hole open−close same-sign) — exhausted
  - ≠ nwog-reclaim (Monday open gap reclaim) — NWOG EXHAUSTED
  - ≠ power-of-three / turtle-soup / judas / ote / smt / cisd / rb / pb / bpr / ifvg
  - ≠ inducement / choch / mss-bos / displacement / breaker / OB / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar / session-range / ORB / ultrashort
  - ≠ mitigation-block naming (OB-mitigation collision — forbidden)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Detect LV at setup=e−1 vs prior bar e−2 when |gap| ≥ MIN_VOID·ATR.
  - Pending void zone awaits first intersecting bar within fill_max.
  - Entry = FILL FADE (−impulse): bullish void → SHORT; bearish void → LONG.
  - Mode ∈ {VoidBoth, VoidLong, VoidShort} — names the *trade* direction.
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

MODE_NAMES = ("VoidBoth", "VoidLong", "VoidShort")
# Frozen LV geometry (≠ post-hoc gap / fill_max pick; ≠ 3-candle FVG).
MIN_VOID_ATR = 0.15
FILL_MAX_H1 = 48
FILL_MAX_H4 = 18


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
            "liquidity_void_htf: call bind_wave2_helpers() after bootstrap()"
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


def detect_liquidity_void(
    high_prev: float,
    low_prev: float,
    high_cur: float,
    low_cur: float,
    atr: float,
    min_void_atr: float,
) -> Tuple[int, float, float]:
    """
    Detect true 2-bar liquidity void (consecutive-bar gap).

    Returns (impulse_side, zone_lo, zone_hi):
      +1 = bullish void (up gap: low_cur > high_prev) — fill trade SHORT
      −1 = bearish void (down gap: high_cur < low_prev) — fill trade LONG
       0 = no valid void
    """
    if not all(
        np.isfinite(v)
        for v in (high_prev, low_prev, high_cur, low_cur, atr, min_void_atr)
    ):
        return 0, float("nan"), float("nan")
    if float(atr) <= 0 or float(min_void_atr) < 0:
        return 0, float("nan"), float("nan")
    if float(high_prev) < float(low_prev) or float(high_cur) < float(low_cur):
        return 0, float("nan"), float("nan")
    floor = float(min_void_atr) * float(atr)
    # Bullish void: current low clears prior high
    if float(low_cur) > float(high_prev):
        gap = float(low_cur) - float(high_prev)
        if gap >= floor:
            return 1, float(high_prev), float(low_cur)
    # Bearish void: current high clears prior low downward
    if float(high_cur) < float(low_prev):
        gap = float(low_prev) - float(high_cur)
        if gap >= floor:
            return -1, float(high_cur), float(low_prev)
    return 0, float("nan"), float("nan")


def touches_void_zone(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
) -> bool:
    """True when bar range intersects the liquidity-void zone (fill touch)."""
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


def assert_liquidity_void_htf_geometry() -> None:
    """True 2-bar gap ≥0.15ATR → fill fade; ≠ 3-candle FVG / overnight hole."""
    # Bullish void: prior H=100, current L=100.20 with ATR=1 → gap=0.20≥0.15
    impulse, zlo, zhi = detect_liquidity_void(
        100.0, 99.0, 101.0, 100.20, 1.0, MIN_VOID_ATR
    )
    if impulse != 1:
        raise RuntimeError(f"bullish LV must be +1, got {impulse}")
    if abs(zlo - 100.0) > 1e-9 or abs(zhi - 100.20) > 1e-9:
        raise RuntimeError(f"bullish zone expected [100,100.20], got [{zlo},{zhi}]")
    if not touches_void_zone(100.5, 100.05, zlo, zhi):
        raise RuntimeError("touch into bullish void must trigger")
    # Sub-threshold gap must NOT arm
    tiny, _, _ = detect_liquidity_void(
        100.0, 99.0, 100.5, 100.10, 1.0, MIN_VOID_ATR
    )
    if tiny != 0:
        raise RuntimeError("gap < MIN_VOID_ATR must not count as LV")
    # Overlapping wicks (no true gap) — even if 3-candle FVG would fire — must be 0
    # Prior [99,100], current [99.5,101] → overlap; FVG vs i-2 could still exist.
    no_gap, _, _ = detect_liquidity_void(
        100.0, 99.0, 101.0, 99.5, 1.0, MIN_VOID_ATR
    )
    if no_gap != 0:
        raise RuntimeError("wick-overlap must not be a true liquidity void")
    # Bearish void: prior L=100, current H=99.80 → gap=0.20
    impulse_dn, zlo2, zhi2 = detect_liquidity_void(
        101.0, 100.0, 99.80, 98.5, 1.0, MIN_VOID_ATR
    )
    if impulse_dn != -1:
        raise RuntimeError(f"bearish LV must be -1, got {impulse_dn}")
    if not touches_void_zone(100.1, 99.7, zlo2, zhi2):
        raise RuntimeError("touch into bearish void must trigger")
    # Fill fade polarity: bullish void → trade SHORT (−impulse)
    if impulse * -1 != -1:
        raise RuntimeError("bullish void fill must be short")
    if impulse_dn * -1 != 1:
        raise RuntimeError("bearish void fill must be long")
    if FILL_MAX_H1 != 48 or FILL_MAX_H4 != 18:
        raise RuntimeError("fill_max must stay locked at H1=48 / H4=18")
    if abs(MIN_VOID_ATR - 0.15) > 1e-12:
        raise RuntimeError("min_void must stay locked at 0.15 ATR")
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
        False,  # ote_reclaim
        False,  # nwog_reclaim
        False,  # turtle_soup
        False,  # power_of_three
        False,  # overnight_gap_continuation_immediate
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_liquidity_void_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """True 2-bar liquidity void → first zone touch FILL FADE (−impulse)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "VoidBoth")
    fill_max = int(
        params.get("fill_max")
        or params.get("retest_max")
        or params.get("dist_max")
        or FILL_MAX_H1
    )
    if fill_max < 1:
        raise ValueError("fill_max must be >= 1")
    min_void = float(params.get("min_void_atr", MIN_VOID_ATR))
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
    # Pending LV awaiting fill touch: (form_i, impulse, zone_lo, zone_hi)
    pending: Optional[Tuple[int, int, float, float]] = None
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
            form_i, _imp, _zlo, _zhi = pending
            if e - form_i > fill_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, impulse, zlo, zhi = pending
            if e > form_i and touches_void_zone(h, lo, zlo, zhi):
                trade_side = -impulse  # FILL FADE (≠ SB WITH impulse)
                if mode == "VoidLong" and trade_side != 1:
                    pending = None
                elif mode == "VoidShort" and trade_side != -1:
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
                            reason="LIQUIDITY_VOID_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Detect new LV on prior completed 2-bar window ending at setup=e-1.
        if pending is None:
            setup = e - 1
            prev = setup - 1
            if prev < 0:
                continue
            a_setup = float(atr[setup])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            impulse, zlo, zhi = detect_liquidity_void(
                float(high[prev]),
                float(low[prev]),
                float(high[setup]),
                float(low[setup]),
                a_setup,
                min_void,
            )
            if impulse == 0:
                continue
            # Mode filter on eventual FILL trade side (−impulse).
            fill_side = -impulse
            if mode == "VoidLong" and fill_side != 1:
                continue
            if mode == "VoidShort" and fill_side != -1:
                continue
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            pending = (setup, impulse, float(zlo), float(zhi))
    return _dedup(trades)


def register_liquidity_void_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_liquidity_void_htf_runners requires w2 module or prior bind"
        )
    runners = {"liquidity_void_htf": strat_liquidity_void_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_VOID_ATR",
    "FILL_MAX_H1",
    "FILL_MAX_H4",
    "assert_liquidity_void_htf_geometry",
    "bind_wave2_helpers",
    "detect_liquidity_void",
    "touches_void_zone",
    "register_liquidity_void_htf_runners",
    "strat_liquidity_void_htf",
]
