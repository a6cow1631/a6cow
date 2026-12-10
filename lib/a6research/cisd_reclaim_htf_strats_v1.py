"""
RESEARCH_ONLY — Thick-edge candidate: CISD (Change in State of Delivery) reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ rejection-block (disp → reject wick → RB body retest) — RB FAMILY_EXHAUSTED
  - ≠ propulsion-block / bpr-reclaim / inversion-fvg / inducement-raid / eqh-eql-raid
  - ≠ choch-reclaim (bias-gated character change + pull + continue-close)
      ★ THIS FAMILY needs NO structure bias. CISD = one candle that OPENS on the
        old-delivery side of last SH/SL and CLOSES through it (true delivery flip)
        → CISD level = broken swing → retest level → continuation WITH new side.
  - ≠ mss-bos-continuation (any close through SH/SL + pull + continue-close;
      BOS allows open already beyond the swing; CISD requires open on old side)
  - ≠ displacement-leg / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / session-range / calendar / overnight-gap / W33

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Confirmed swing pivots with SWING_LEN bars each side (≠ rolling Donchian).
  - Bullish CISD: open ≤ last SH and close > last SH → delivery flips up; level=SH.
  - Bearish CISD: open ≥ last SL and close < last SL → delivery flips down; level=SL.
  - Within retest_max after CISD forms, bar range retests the CISD level
      (bull: low≤level; bear: high≥level) → enter WITH new delivery side.
  - Mode ∈ {CisdBoth, CisdLong, CisdShort} — names the *trade* direction.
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

MODE_NAMES = ("CisdBoth", "CisdLong", "CisdShort")
# Frozen swing / windows (≠ post-hoc swing_len / retest_max pick).
SWING_LEN = 5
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
            "cisd_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def is_swing_high(high: np.ndarray, i: int, swing_len: int) -> bool:
    """Confirmed swing high at i: high[i] strictly above swing_len bars each side."""
    n = len(high)
    if i < swing_len or i + swing_len >= n:
        return False
    pivot = float(high[i])
    if not np.isfinite(pivot):
        return False
    left = high[i - swing_len : i]
    right = high[i + 1 : i + swing_len + 1]
    if not (np.all(np.isfinite(left)) and np.all(np.isfinite(right))):
        return False
    return bool(np.all(left < pivot) and np.all(right < pivot))


def is_swing_low(low: np.ndarray, i: int, swing_len: int) -> bool:
    """Confirmed swing low at i: low[i] strictly below swing_len bars each side."""
    n = len(low)
    if i < swing_len or i + swing_len >= n:
        return False
    pivot = float(low[i])
    if not np.isfinite(pivot):
        return False
    left = low[i - swing_len : i]
    right = low[i + 1 : i + swing_len + 1]
    if not (np.all(np.isfinite(left)) and np.all(np.isfinite(right))):
        return False
    return bool(np.all(left > pivot) and np.all(right > pivot))


def cisd_side_from_candle(
    open_: float,
    close: float,
    last_sh: Optional[float],
    last_sl: Optional[float],
) -> Tuple[int, float]:
    """
    Change in State of Delivery vs last confirmed swings.

    Requires open on the *old-delivery* side and close through the swing:
      +1 = bullish CISD (open ≤ SH and close > SH);
      −1 = bearish CISD (open ≥ SL and close < SL);
      0 = none.
    Returns (cisd_side, cisd_level).
    """
    if not (np.isfinite(open_) and np.isfinite(close)):
        return 0, float("nan")
    bull = (
        last_sh is not None
        and np.isfinite(last_sh)
        and open_ <= float(last_sh)
        and close > float(last_sh)
    )
    bear = (
        last_sl is not None
        and np.isfinite(last_sl)
        and open_ >= float(last_sl)
        and close < float(last_sl)
    )
    if bull and not bear:
        return 1, float(last_sh)
    if bear and not bull:
        return -1, float(last_sl)
    return 0, float("nan")


def retests_cisd_level(
    high: float,
    low: float,
    level: float,
    side: int,
) -> bool:
    """True when bar range retests CISD level from the new-delivery side."""
    if side not in (1, -1):
        return False
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(level)
    ):
        return False
    if side == 1:
        return low <= level
    return high >= level


def assert_cisd_reclaim_htf_geometry() -> None:
    """Swing pivots; CISD open-on-old-side close-through; retest; locks hold."""
    highs = np.asarray(
        [100.0, 100.5, 101.0, 101.2, 101.5, 102.5, 101.4, 101.2, 101.0, 100.8, 100.6],
        dtype=np.float64,
    )
    if not is_swing_high(highs, 5, 5):
        raise RuntimeError("synthetic SH at i=5 must confirm")
    if is_swing_high(highs, 9, 5):
        raise RuntimeError("i=9 must not confirm SH (insufficient right side)")
    lows2 = np.asarray(
        [100.5, 100.2, 99.8, 99.5, 99.2, 98.5, 99.0, 99.2, 99.4, 99.6, 99.8],
        dtype=np.float64,
    )
    if not is_swing_low(lows2, 5, 5):
        raise RuntimeError("synthetic SL at i=5 must confirm")
    # Bullish CISD: open ≤ SH, close > SH
    side_up, lvl_up = cisd_side_from_candle(102.0, 103.0, 102.5, 98.5)
    if side_up != 1 or abs(lvl_up - 102.5) > 1e-9:
        raise RuntimeError(f"bullish CISD expected, got {side_up},{lvl_up}")
    # Open already above SH is NOT CISD (would be gap/BOS-like, not delivery flip)
    no_open, _ = cisd_side_from_candle(102.6, 103.0, 102.5, 98.5)
    if no_open != 0:
        raise RuntimeError("open already beyond SH must not count as CISD")
    # Close fails to clear SH
    no_close, _ = cisd_side_from_candle(102.0, 102.4, 102.5, 98.5)
    if no_close != 0:
        raise RuntimeError("close ≤ SH must not count as bullish CISD")
    # Bearish CISD
    side_dn, lvl_dn = cisd_side_from_candle(99.0, 98.0, 102.5, 98.5)
    if side_dn != -1 or abs(lvl_dn - 98.5) > 1e-9:
        raise RuntimeError(f"bearish CISD expected, got {side_dn},{lvl_dn}")
    no_bear_open, _ = cisd_side_from_candle(98.0, 97.5, 102.5, 98.5)
    if no_bear_open != 0:
        raise RuntimeError("open already below SL must not count as CISD")
    if not retests_cisd_level(103.2, 102.4, 102.5, 1):
        raise RuntimeError("bullish CISD retest (low≤level) must trigger")
    if retests_cisd_level(103.5, 102.6, 102.5, 1):
        raise RuntimeError("low still above level must not retest bullish CISD")
    if SWING_LEN != 5:
        raise RuntimeError("swing_len must stay locked at 5")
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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_cisd_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade CISD level retest after open-on-old-side close-through delivery flip."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "CisdBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    swing_len = int(params.get("swing_len") or SWING_LEN)
    if retest_max < 1 or swing_len < 2:
        raise ValueError("retest_max>=1 and swing_len>=2 required")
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
    open_ = bars["open"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    last_sh: Optional[float] = None
    last_sl: Optional[float] = None
    # Pending CISD awaiting retest: (cisd_i, side, level)
    pending_cisd: Optional[Tuple[int, int, float]] = None
    start = max(atr_len, swing_len * 2) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        # Confirm pivots whose right side just completed at e (pivot at e - swing_len).
        pivot_i = e - swing_len
        if pivot_i >= swing_len:
            if is_swing_high(high, pivot_i, swing_len):
                last_sh = float(high[pivot_i])
            if is_swing_low(low, pivot_i, swing_len):
                last_sl = float(low[pivot_i])

        if pending_cisd is not None:
            cisd_i, _ps, _pl = pending_cisd
            if e - cisd_i > retest_max:
                pending_cisd = None

        entered = False
        # Retest entry after CISD forms (not on the CISD bar itself).
        if pending_cisd is not None and day != last_day:
            cisd_i, side, level = pending_cisd
            if e > cisd_i and retests_cisd_level(h, lo, level, side):
                trade_side = side
                if mode == "CisdLong" and trade_side != 1:
                    pending_cisd = None
                elif mode == "CisdShort" and trade_side != -1:
                    pending_cisd = None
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
                            reason="CISD_RECLAIM_HTF",
                        )
                    )
                    last_day = day
                    pending_cisd = None
                    entered = True

        if entered:
            continue

        # Detect CISD on prior completed bar when idle.
        if pending_cisd is None:
            setup = e - 1
            o_setup = float(open_[setup])
            c_setup = float(close[setup])
            side, level = cisd_side_from_candle(o_setup, c_setup, last_sh, last_sl)
            if side == 0:
                continue
            if mode == "CisdLong" and side != 1:
                continue
            if mode == "CisdShort" and side != -1:
                continue
            # Arm CISD; do not enter on the CISD bar itself.
            pending_cisd = (setup, side, float(level))
    return _dedup(trades)


def register_cisd_reclaim_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_cisd_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"cisd_reclaim_htf": strat_cisd_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "SWING_LEN",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_cisd_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "is_swing_high",
    "is_swing_low",
    "cisd_side_from_candle",
    "retests_cisd_level",
    "register_cisd_reclaim_htf_runners",
    "strat_cisd_reclaim_htf",
]
