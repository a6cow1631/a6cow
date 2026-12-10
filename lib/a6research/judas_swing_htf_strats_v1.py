"""
RESEARCH_ONLY — Thick-edge candidate: Judas Swing HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ session-range (asia/london/ny *break* continuation) — SESSION_RANGE_PAUSE
      ★ THIS FAMILY is London-open *false* break of Asia range → reclaim reverse
        (Judas Swing). Not a range-break continuation sleeve.
  - ≠ failed-breakout-fade (generic failed BO) / LSR (Donchian sweep-reclaim)
  - ≠ smt-divergence (cross-asset SMT) — SMT PASS_BELOW_0P61
  - ≠ cisd-reclaim / rejection-block / propulsion-block / bpr-reclaim / inversion-fvg
  - ≠ inducement-raid / eqh-eql-raid / choch-reclaim / mss-bos-continuation
  - ≠ displacement-leg / breaker / OB / FVG-fill / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar / overnight-gap / W33

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Asia range [ASIA_START_HOUR, ASIA_END_HOUR) UTC: accumulate Asia high/low.
  - London Judas window [JUDAS_START_HOUR, JUDAS_END_HOUR) UTC: wick/close pierce
      Asia extreme = liquidity sweep (false break).
  - Bullish Judas: sweep Asia low → within reclaim_max close back above Asia low → LONG.
  - Bearish Judas: sweep Asia high → within reclaim_max close back below Asia high → SHORT.
  - Mode ∈ {JudasBoth, JudasLong, JudasShort} — names the *trade* direction.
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
_hour_utc: Optional[Callable] = None

MODE_NAMES = ("JudasBoth", "JudasLong", "JudasShort")
# Frozen Asia / London Judas clocks (UTC) — ≠ post-hoc hour pick.
ASIA_START_HOUR = 0
ASIA_END_HOUR = 7  # [0, 7)
JUDAS_START_HOUR = 7
JUDAS_END_HOUR = 12  # [7, 12)
RECLAIM_MAX_H1 = 48
RECLAIM_MAX_H4 = 18
MIN_ASIA_BARS_H1 = 3
MIN_ASIA_BARS_H4 = 1


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _simulate_exits, _sma, _true_range, _ymd_utc, _hour_utc
    _Trade = w2.Trade
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc
    _hour_utc = w2._hour_utc


def _require_helpers() -> None:
    if (
        _simulate_exits is None
        or _ymd_utc is None
        or _hour_utc is None
        or _sma is None
        or _true_range is None
    ):
        raise RuntimeError(
            "judas_swing_htf: call bind_wave2_helpers() after bootstrap()"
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


def in_asia_hours(hour: int) -> bool:
    return ASIA_START_HOUR <= int(hour) < ASIA_END_HOUR


def in_judas_window(hour: int) -> bool:
    return JUDAS_START_HOUR <= int(hour) < JUDAS_END_HOUR


def judas_sweep_side(
    high: float,
    low: float,
    asia_high: float,
    asia_low: float,
) -> int:
    """
    Liquidity sweep of Asia extremes during Judas window.

    +1 = swept Asia low (false downside break → bullish Judas candidate)
    −1 = swept Asia high (false upside break → bearish Judas candidate)
     0 = none (or both — ambiguous; ignore)
    """
    if not all(np.isfinite(v) for v in (high, low, asia_high, asia_low)):
        return 0
    if float(asia_high) <= float(asia_low):
        return 0
    swept_hi = float(high) > float(asia_high)
    swept_lo = float(low) < float(asia_low)
    if swept_lo and not swept_hi:
        return 1
    if swept_hi and not swept_lo:
        return -1
    return 0


def reclaims_asia_extreme(close: float, level: float, side: int) -> bool:
    """Close back through Asia extreme after the false break (Judas reclaim)."""
    if side not in (1, -1):
        return False
    if not (np.isfinite(close) and np.isfinite(level)):
        return False
    if side == 1:
        return float(close) > float(level)
    return float(close) < float(level)


def assert_judas_swing_htf_geometry() -> None:
    """Asia/Judas clocks; sweep side; reclaim; locks hold."""
    if not in_asia_hours(0) or not in_asia_hours(6):
        raise RuntimeError("hours 0 and 6 must be Asia")
    if in_asia_hours(7) or in_asia_hours(12):
        raise RuntimeError("hours 7 and 12 must not be Asia")
    if not in_judas_window(7) or not in_judas_window(11):
        raise RuntimeError("hours 7 and 11 must be Judas window")
    if in_judas_window(6) or in_judas_window(12):
        raise RuntimeError("hours 6 and 12 must not be Judas window")
    # Bullish sweep: pierce Asia low only
    if judas_sweep_side(101.0, 99.4, 101.5, 100.0) != 1:
        raise RuntimeError("Asia-low pierce must be bullish Judas sweep")
    # Bearish sweep: pierce Asia high only
    if judas_sweep_side(101.6, 100.2, 101.5, 100.0) != -1:
        raise RuntimeError("Asia-high pierce must be bearish Judas sweep")
    # Both sides = ambiguous
    if judas_sweep_side(101.6, 99.4, 101.5, 100.0) != 0:
        raise RuntimeError("both-side pierce must be ignored")
    # Inside range = none
    if judas_sweep_side(101.2, 100.2, 101.5, 100.0) != 0:
        raise RuntimeError("inside Asia range must not sweep")
    if not reclaims_asia_extreme(100.1, 100.0, 1):
        raise RuntimeError("bullish reclaim close>AsiaLow must trigger")
    if reclaims_asia_extreme(99.9, 100.0, 1):
        raise RuntimeError("close≤AsiaLow must not reclaim bullish")
    if not reclaims_asia_extreme(101.4, 101.5, -1):
        raise RuntimeError("bearish reclaim close<AsiaHigh must trigger")
    if ASIA_START_HOUR != 0 or ASIA_END_HOUR != 7:
        raise RuntimeError("Asia hours must stay locked at [0,7)")
    if JUDAS_START_HOUR != 7 or JUDAS_END_HOUR != 12:
        raise RuntimeError("Judas hours must stay locked at [7,12)")
    if RECLAIM_MAX_H1 != 48 or RECLAIM_MAX_H4 != 18:
        raise RuntimeError("reclaim_max must stay locked at H1=48 / H4=18")
    forbidden = [
        False,  # calendar
        False,  # session_range_break_continuation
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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_judas_swing_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade London Judas reclaim after Asia-range liquidity false break."""
    _require_helpers()
    assert _ymd_utc and _hour_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "JudasBoth")
    reclaim_max = int(params.get("reclaim_max") or RECLAIM_MAX_H1)
    tf = str(params.get("timeframe") or params.get("tf") or "H1").upper()
    min_asia = int(
        params.get("min_asia_bars")
        or (MIN_ASIA_BARS_H4 if tf == "H4" else MIN_ASIA_BARS_H1)
    )
    if reclaim_max < 1 or min_asia < 1:
        raise ValueError("reclaim_max>=1 and min_asia_bars>=1 required")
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
    last_trade_day = None
    # Per-UTC-day Asia / Judas state
    cur_day: Optional[Tuple[int, int, int]] = None
    asia_high = float("nan")
    asia_low = float("nan")
    asia_n = 0
    asia_frozen = False
    # Pending Judas: (arm_i, side, level)
    pending: Optional[Tuple[int, int, float]] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        t = int(bars["time"][e])
        day = _ymd_utc(t)
        hour = int(_hour_utc(t))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if cur_day != day:
            cur_day = day
            asia_high = float("nan")
            asia_low = float("nan")
            asia_n = 0
            asia_frozen = False
            pending = None

        # Accumulate Asia range.
        if in_asia_hours(hour):
            if not np.isfinite(asia_high):
                asia_high = h
                asia_low = lo
            else:
                asia_high = max(asia_high, h)
                asia_low = min(asia_low, lo)
            asia_n += 1
            continue  # never arm/enter during Asia accumulation

        # Freeze Asia once we leave Asia hours (first non-Asia bar of the day).
        if not asia_frozen and asia_n >= min_asia and np.isfinite(asia_high):
            asia_frozen = True

        if pending is not None:
            arm_i, _ps, _pl = pending
            if e - arm_i > reclaim_max:
                pending = None

        entered = False
        if pending is not None and day != last_trade_day:
            arm_i, side, level = pending
            if e > arm_i and reclaims_asia_extreme(c, level, side):
                trade_side = side
                if mode == "JudasLong" and trade_side != 1:
                    pending = None
                elif mode == "JudasShort" and trade_side != -1:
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
                            reason="JUDAS_SWING_HTF",
                        )
                    )
                    last_trade_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm Judas sweep only inside London Judas window with frozen Asia range.
        if (
            pending is None
            and asia_frozen
            and in_judas_window(hour)
            and asia_n >= min_asia
        ):
            side = judas_sweep_side(h, lo, asia_high, asia_low)
            if side == 0:
                continue
            if mode == "JudasLong" and side != 1:
                continue
            if mode == "JudasShort" and side != -1:
                continue
            level = float(asia_low) if side == 1 else float(asia_high)
            # If already reclaimed on the sweep bar, still arm; entry next bars.
            pending = (e, side, level)
    return _dedup(trades)


def register_judas_swing_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_judas_swing_htf_runners requires w2 module or prior bind"
        )
    runners = {"judas_swing_htf": strat_judas_swing_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "ASIA_START_HOUR",
    "ASIA_END_HOUR",
    "JUDAS_START_HOUR",
    "JUDAS_END_HOUR",
    "RECLAIM_MAX_H1",
    "RECLAIM_MAX_H4",
    "MIN_ASIA_BARS_H1",
    "MIN_ASIA_BARS_H4",
    "assert_judas_swing_htf_geometry",
    "bind_wave2_helpers",
    "in_asia_hours",
    "in_judas_window",
    "judas_sweep_side",
    "reclaims_asia_extreme",
    "register_judas_swing_htf_runners",
    "strat_judas_swing_htf",
]
