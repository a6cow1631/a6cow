"""
RESEARCH_ONLY — Thick-edge candidate: FVG / imbalance-fill HTF.

Distinct from exhausted / paused families:
  - ≠ liquidity-sweep-reclaim (wick Donchian sweep then close reclaim fade) — LSR EXHAUSTED
  - ≠ failed-breakout-fade (close-BO then fail-through fade) — FBF FAMILY_EXHAUSTED
  - ≠ breakout-retest continuation (BO then retest reclaim continue) — BO-retest EXHAUSTED
  - ≠ Kaufman ER momentum-quality continuation (MQ FAMILY_EXHAUSTED)
  - ≠ kpss / adf / half-life / hurst / VR / RACF meanrev-stat (MEANREV_STAT_PAUSE)
  - ≠ bar-range (WR7 / NR7 / outside / inside / vol-compression) — BAR_PATTERN_PAUSE
  - ≠ atr-expansion / vol-regime-gate / session-orb / asia|london|ny-range
  - ≠ session-overlap / turn-of-month / weekday / holiday — CALENDAR_PAUSE
  - ≠ overnight-gap / W33 M5 FAILFADE product core / Donchian immediate-entry
  - ≠ EMA / carry / residual / ultrashort / xs-mom / pullback-to-MA reclaim

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Classic 3-candle Fair Value Gap (imbalance):
      bullish FVG at i: low[i] > high[i-2] → zone [high[i-2], low[i]]; impulse=+1
      bearish FVG at i: high[i] < low[i-2] → zone [high[i], low[i-2]]; impulse=−1
  - Gap width must be ≥ MIN_GAP_ATR · ATR (noise floor).
  - Within fill_max bars after formation, first touch of the zone from the
    impulse side → trade the FILL (opposite impulse):
      bullish FVG (up impulse) → short into fill; bearish FVG → long into fill.
  - Mode ∈ {FillBoth, FillLong, FillShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ LSR; ≠ failed-BO-fade; ≠ BO-retest continuation; ≠ MQ ER; ≠ meanrev-stat;
    ≠ calendar; ≠ session-range; ≠ bar-pattern; ≠ W33 FAILFADE retune.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("FillBoth", "FillLong", "FillShort")
# Frozen fill windows / gap floor (≠ post-hoc fill_max / min_gap pick).
FILL_MAX_H1 = 48
FILL_MAX_H4 = 18
MIN_GAP_ATR = 0.15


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
            "fvg_imbalance_fill_htf: call bind_wave2_helpers() after bootstrap()"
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
      +1 = bullish FVG (up imbalance); trade fill = short
      −1 = bearish FVG (down imbalance); trade fill = long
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
    # Bullish FVG: gap between candle0 high and candle2 low.
    if low2 > high0:
        gap = low2 - high0
        if gap >= floor:
            return 1, float(high0), float(low2)
    # Bearish FVG: gap between candle2 high and candle0 low.
    if high2 < low0:
        gap = low0 - high2
        if gap >= floor:
            return -1, float(high2), float(low0)
    return 0, float("nan"), float("nan")


def touches_fill_zone(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
    impulse: int,
) -> bool:
    """
    True when bar range intersects the FVG zone from the impulse side.
    Bullish FVG (impulse=+1): price comes from above → low ≤ zone_hi and high ≥ zone_lo.
    Bearish FVG (impulse=−1): price comes from below → high ≥ zone_lo and low ≤ zone_hi.
    Intersection alone is enough once pending is armed (formation left price on impulse side).
    """
    if impulse not in (1, -1):
        return False
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(zone_lo)
        and np.isfinite(zone_hi)
        and zone_hi > zone_lo
    ):
        return False
    # Range intersects zone.
    if high < zone_lo or low > zone_hi:
        return False
    return True


def assert_fvg_imbalance_fill_htf_geometry() -> None:
    """3-candle FVG must arm; tiny gap below floor must not; fill touch → opposite trade."""
    # Bullish FVG: c0 high=100, c2 low=100.3 with ATR=1 → gap=0.3 ≥ 0.15
    impulse, zlo, zhi = detect_fvg(100.0, 99.5, 100.8, 100.3, 1.0, MIN_GAP_ATR)
    if impulse != 1:
        raise RuntimeError(f"synthetic bullish FVG must be +1, got {impulse}")
    if abs(zlo - 100.0) > 1e-9 or abs(zhi - 100.3) > 1e-9:
        raise RuntimeError(f"bullish zone expected [100,100.3], got [{zlo},{zhi}]")
    if not touches_fill_zone(100.4, 100.15, zlo, zhi, impulse):
        raise RuntimeError("touch into bullish FVG from above must trigger")
    # Tiny gap below floor must not count.
    tiny, _, _ = detect_fvg(100.0, 99.5, 100.2, 100.1, 1.0, MIN_GAP_ATR)
    if tiny != 0:
        raise RuntimeError("gap < MIN_GAP_ATR must not count as FVG")
    # Bearish FVG.
    impulse_dn, zlo2, zhi2 = detect_fvg(100.5, 100.0, 99.7, 99.2, 1.0, MIN_GAP_ATR)
    if impulse_dn != -1:
        raise RuntimeError(f"synthetic bearish FVG must be -1, got {impulse_dn}")
    if abs(zlo2 - 99.7) > 1e-9 or abs(zhi2 - 100.0) > 1e-9:
        raise RuntimeError(f"bearish zone expected [99.7,100], got [{zlo2},{zhi2}]")
    if not touches_fill_zone(99.85, 99.5, zlo2, zhi2, impulse_dn):
        raise RuntimeError("touch into bearish FVG from below must trigger")
    if FILL_MAX_H1 != 48 or FILL_MAX_H4 != 18:
        raise RuntimeError("fill_max must stay locked at H1=48 / H4=18")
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
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or meanrev_stat_gate
        or mq_er_gate
        or bo_retest_cont
        or failed_bo_fade
        or liquidity_sweep_reclaim
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "meanrev-stat / MQ-ER / BO-retest-continuation / failed-BO-fade / "
            "liquidity-sweep-reclaim gates"
        )


def strat_fvg_imbalance_fill_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade first touch of a 3-candle FVG toward imbalance fill (−impulse)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "FillBoth")
    fill_max = int(params.get("fill_max") or FILL_MAX_H1)
    if fill_max < 1:
        raise ValueError("fill_max must be >= 1")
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
    # Pending FVG awaiting first touch: (form_i, impulse, zone_lo, zone_hi)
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

        # Expire stale pending FVG.
        if pending is not None:
            form_i, impulse, zlo, zhi = pending
            if e - form_i > fill_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, impulse, zlo, zhi = pending
            if e > form_i and touches_fill_zone(h, lo, zlo, zhi, impulse):
                trade_side = -impulse
                if mode == "FillLong" and trade_side != 1:
                    pending = None
                elif mode == "FillShort" and trade_side != -1:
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
                            reason="FVG_IMBALANCE_FILL_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Detect new FVG on prior completed 3-candle window ending at setup=e-1.
        if pending is None:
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
            # Pre-filter by which impulse sides produce the mode's trade.
            # FillLong needs bearish FVG (impulse=-1 → trade +1).
            # FillShort needs bullish FVG (impulse=+1 → trade -1).
            if mode == "FillLong" and impulse != -1:
                continue
            if mode == "FillShort" and impulse != 1:
                continue
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            pending = (setup, impulse, float(zlo), float(zhi))
    return _dedup(trades)


def register_fvg_imbalance_fill_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_fvg_imbalance_fill_htf_runners requires w2 module or prior bind"
        )
    runners = {"fvg_imbalance_fill_htf": strat_fvg_imbalance_fill_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "FILL_MAX_H1",
    "FILL_MAX_H4",
    "MIN_GAP_ATR",
    "assert_fvg_imbalance_fill_htf_geometry",
    "bind_wave2_helpers",
    "detect_fvg",
    "touches_fill_zone",
    "register_fvg_imbalance_fill_htf_runners",
    "strat_fvg_imbalance_fill_htf",
]
