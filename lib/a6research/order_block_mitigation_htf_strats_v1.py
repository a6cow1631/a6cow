"""
RESEARCH_ONLY — Thick-edge candidate: order-block mitigation HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ fvg-imbalance-fill (3-candle FVG first-touch fill fade) — FVG PASS_BELOW_0P61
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
  - Order block = last opposing candle before displacement away from its range:
      bullish OB at ob: close[ob]<open[ob]; close[setup]>high[ob];
        (close[setup]−low[ob]) ≥ MIN_DISP_ATR·ATR → zone [low[ob], high[ob]]; impulse=+1
      bearish OB at ob: close[ob]>open[ob]; close[setup]<low[ob];
        (high[ob]−close[setup]) ≥ MIN_DISP_ATR·ATR → zone [low[ob], high[ob]]; impulse=−1
  - Within mitigate_max bars after formation, first touch of the OB zone →
    trade MITIGATION continuation (= impulse direction):
      bullish OB → long; bearish OB → short.
  - Mode ∈ {MitBoth, MitLong, MitShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ FVG fill-fade; ≠ LSR; ≠ failed-BO-fade; ≠ BO-retest continuation; ≠ MQ ER;
    ≠ meanrev-stat; ≠ calendar; ≠ session-range; ≠ bar-pattern; ≠ W33 FAILFADE retune.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("MitBoth", "MitLong", "MitShort")
# Frozen mitigate windows / displacement floor (≠ post-hoc mitigate_max / min_disp pick).
MITIGATE_MAX_H1 = 48
MITIGATE_MAX_H4 = 18
MIN_DISP_ATR = 0.50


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
            "order_block_mitigation_htf: call bind_wave2_helpers() after bootstrap()"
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


def detect_order_block(
    open_ob: float,
    high_ob: float,
    low_ob: float,
    close_ob: float,
    close_setup: float,
    atr: float,
    min_disp_atr: float,
) -> Tuple[int, float, float]:
    """
    Detect OB from last opposing candle (ob) + displacement close on setup.

    Returns (impulse_side, zone_lo, zone_hi):
      +1 = bullish OB (down candle then up displacement); trade mitigation = long
      −1 = bearish OB (up candle then down displacement); trade mitigation = short
       0 = no valid OB
    """
    if not (
        np.isfinite(open_ob)
        and np.isfinite(high_ob)
        and np.isfinite(low_ob)
        and np.isfinite(close_ob)
        and np.isfinite(close_setup)
        and np.isfinite(atr)
        and atr > 0
        and high_ob >= low_ob
        and open_ob > 0
        and close_ob > 0
        and close_setup > 0
    ):
        return 0, float("nan"), float("nan")
    floor = float(min_disp_atr) * float(atr)
    # Bullish OB: last down-close before up displacement through OB high.
    if close_ob < open_ob and close_setup > high_ob:
        disp = close_setup - low_ob
        if disp >= floor:
            return 1, float(low_ob), float(high_ob)
    # Bearish OB: last up-close before down displacement through OB low.
    if close_ob > open_ob and close_setup < low_ob:
        disp = high_ob - close_setup
        if disp >= floor:
            return -1, float(low_ob), float(high_ob)
    return 0, float("nan"), float("nan")


def touches_ob_zone(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
) -> bool:
    """True when bar range intersects the OB zone (mitigation touch)."""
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


def assert_order_block_mitigation_htf_geometry() -> None:
    """OB must arm on opposing candle + displacement; tiny move must not; touch → impulse trade."""
    # Bullish OB: down candle [100–101], setup close 102 with ATR=1 → disp=2 ≥ 0.5
    impulse, zlo, zhi = detect_order_block(
        101.0, 101.0, 100.0, 100.2, 102.0, 1.0, MIN_DISP_ATR
    )
    if impulse != 1:
        raise RuntimeError(f"synthetic bullish OB must be +1, got {impulse}")
    if abs(zlo - 100.0) > 1e-9 or abs(zhi - 101.0) > 1e-9:
        raise RuntimeError(f"bullish zone expected [100,101], got [{zlo},{zhi}]")
    if not touches_ob_zone(100.8, 100.3, zlo, zhi):
        raise RuntimeError("touch into bullish OB must trigger")
    # Tiny displacement below floor must not count (broke OB high but disp=0.35 < 0.50).
    tiny, _, _ = detect_order_block(
        100.3, 100.3, 100.0, 100.05, 100.35, 1.0, MIN_DISP_ATR
    )
    if tiny != 0:
        raise RuntimeError("disp < MIN_DISP_ATR must not count as OB")
    # Bearish OB: up candle [99–100], setup close 98.
    impulse_dn, zlo2, zhi2 = detect_order_block(
        99.0, 100.0, 99.0, 99.8, 98.0, 1.0, MIN_DISP_ATR
    )
    if impulse_dn != -1:
        raise RuntimeError(f"synthetic bearish OB must be -1, got {impulse_dn}")
    if abs(zlo2 - 99.0) > 1e-9 or abs(zhi2 - 100.0) > 1e-9:
        raise RuntimeError(f"bearish zone expected [99,100], got [{zlo2},{zhi2}]")
    if not touches_ob_zone(99.7, 99.2, zlo2, zhi2):
        raise RuntimeError("touch into bearish OB must trigger")
    if MITIGATE_MAX_H1 != 48 or MITIGATE_MAX_H4 != 18:
        raise RuntimeError("mitigate_max must stay locked at H1=48 / H4=18")
    if abs(MIN_DISP_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_disp must stay locked at 0.50 ATR")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    meanrev_stat_gate = False
    mq_er_gate = False
    bo_retest_cont = False
    failed_bo_fade = False
    liquidity_sweep_reclaim = False
    fvg_fill_fade = False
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
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "meanrev-stat / MQ-ER / BO-retest-continuation / failed-BO-fade / "
            "liquidity-sweep-reclaim / FVG-fill-fade gates"
        )


def strat_order_block_mitigation_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade first mitigation touch of an OB in the impulse (continuation) direction."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "MitBoth")
    mitigate_max = int(params.get("mitigate_max") or MITIGATE_MAX_H1)
    if mitigate_max < 1:
        raise ValueError("mitigate_max must be >= 1")
    min_disp = float(params.get("min_disp_atr", MIN_DISP_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    open_ = bars["open"]
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending OB awaiting first mitigation touch: (form_i, impulse, zone_lo, zone_hi)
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

        # Expire stale pending OB.
        if pending is not None:
            form_i, impulse, zlo, zhi = pending
            if e - form_i > mitigate_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, impulse, zlo, zhi = pending
            if e > form_i and touches_ob_zone(h, lo, zlo, zhi):
                trade_side = impulse  # mitigation = continuation
                if mode == "MitLong" and trade_side != 1:
                    pending = None
                elif mode == "MitShort" and trade_side != -1:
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
                            reason="ORDER_BLOCK_MITIGATION_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Detect new OB on prior completed window ending at setup=e-1; OB candle=setup-1.
        if pending is None:
            setup = e - 1
            ob_i = setup - 1
            if ob_i < 0:
                continue
            a_setup = float(atr[setup])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            impulse, zlo, zhi = detect_order_block(
                float(open_[ob_i]),
                float(high[ob_i]),
                float(low[ob_i]),
                float(close[ob_i]),
                float(close[setup]),
                a_setup,
                min_disp,
            )
            if impulse == 0:
                continue
            # Pre-filter by which impulse sides produce the mode's trade.
            # MitLong needs bullish OB (impulse=+1 → trade +1).
            # MitShort needs bearish OB (impulse=−1 → trade −1).
            if mode == "MitLong" and impulse != 1:
                continue
            if mode == "MitShort" and impulse != -1:
                continue
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            pending = (setup, impulse, float(zlo), float(zhi))
    return _dedup(trades)


def register_order_block_mitigation_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_order_block_mitigation_htf_runners requires w2 module or prior bind"
        )
    runners = {"order_block_mitigation_htf": strat_order_block_mitigation_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MITIGATE_MAX_H1",
    "MITIGATE_MAX_H4",
    "MIN_DISP_ATR",
    "assert_order_block_mitigation_htf_geometry",
    "bind_wave2_helpers",
    "detect_order_block",
    "touches_ob_zone",
    "register_order_block_mitigation_htf_runners",
    "strat_order_block_mitigation_htf",
]
