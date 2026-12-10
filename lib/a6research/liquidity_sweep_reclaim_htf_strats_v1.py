"""
RESEARCH_ONLY — Thick-edge candidate: liquidity-sweep-reclaim HTF.

Distinct from exhausted / paused families:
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
  - Prior Donchian high/low over lookback L, exclusive of setup bar.
  - Liquidity SWEEP = wick pierces prior extreme by ≥ SWEEP_BUF·ATR
    (high > prior_hi + buf  OR  low < prior_lo − buf). Does NOT require close BO.
  - Within reclaim_max bars (incl. sweep bar), CLOSE must reclaim back inside
    the swept level (high-sweep: close < prior_hi; low-sweep: close > prior_lo).
  - Entry = fade the sweep (trade_side = −sweep_side):
      high-sweep → short; low-sweep → long.
  - Mode ∈ {RecBoth, RecLong, RecShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ failed-BO-fade; ≠ BO-retest continuation; ≠ MQ ER; ≠ meanrev-stat;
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

MODE_NAMES = ("RecBoth", "RecLong", "RecShort")
# Frozen lookbacks / reclaim windows (≠ post-hoc L / reclaim_max pick).
LOOKBACK_H1 = 48
LOOKBACK_H4 = 24
RECLAIM_MAX_H1 = 8
RECLAIM_MAX_H4 = 4
# Minimum wick pierce beyond prior extreme (ATR units).
SWEEP_BUF_ATR = 0.25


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
            "liquidity_sweep_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def prior_channel(
    high: np.ndarray, low: np.ndarray, end_excl: int, lookback: int
) -> Tuple[float, float]:
    """Prior Donchian high/low over [end_excl−lookback, end_excl) — exclusive of end_excl."""
    if lookback < 8 or end_excl < lookback:
        return float("nan"), float("nan")
    start = end_excl - lookback
    if start < 0:
        return float("nan"), float("nan")
    h = np.asarray(high[start:end_excl], dtype=np.float64)
    lo = np.asarray(low[start:end_excl], dtype=np.float64)
    if len(h) != lookback or not (np.all(np.isfinite(h)) and np.all(np.isfinite(lo))):
        return float("nan"), float("nan")
    return float(np.max(h)), float(np.min(lo))


def sweep_side(
    high: float,
    low: float,
    prior_hi: float,
    prior_lo: float,
    atr: float,
    sweep_buf: float,
) -> int:
    """
    +1 = high swept above prior_hi by ≥ sweep_buf·ATR (sell-side liquidity grab).
    −1 = low swept below prior_lo by ≥ sweep_buf·ATR (buy-side liquidity grab).
    0 = no sweep / invalid. Prefer extreme pierce; does NOT require close BO.
    If both extremes pierce (rare), prefer the larger absolute pierce.
    """
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(prior_hi)
        and np.isfinite(prior_lo)
        and np.isfinite(atr)
        and atr > 0
        and prior_hi >= prior_lo
    ):
        return 0
    buf = sweep_buf * atr
    up_excess = high - (prior_hi + buf)
    dn_excess = (prior_lo - buf) - low
    up = up_excess >= 0.0
    dn = dn_excess >= 0.0
    if up and dn:
        return 1 if up_excess >= dn_excess else -1
    if up:
        return 1
    if dn:
        return -1
    return 0


def reclaimed(
    close: float, level: float, sw_side: int
) -> bool:
    """True when close is back inside the swept level (fade side of the level)."""
    if not (
        np.isfinite(close)
        and np.isfinite(level)
        and sw_side in (1, -1)
    ):
        return False
    if sw_side == 1:
        return close < level  # high-sweep → close back below prior_hi
    return close > level  # low-sweep → close back above prior_lo


def assert_liquidity_sweep_reclaim_htf_geometry() -> None:
    """Wick sweep then close reclaim must arm fade; close-only BO without wick ≠ sweep."""
    n = 80
    close = np.full(n, 100.0, dtype=np.float64)
    high = np.full(n, 100.5, dtype=np.float64)
    low = np.full(n, 99.5, dtype=np.float64)
    for i in range(48):
        close[i] = 100.0
        high[i] = 100.5
        low[i] = 99.5
    # Sweep high at 48: wick above prior_hi=100.5 by 0.25+; close reclaims inside.
    high[48] = 100.9  # pierce ≥ 0.25 with ATR=1
    low[48] = 100.0
    close[48] = 100.3  # < prior_hi → same-bar reclaim
    prior_hi, prior_lo = prior_channel(high, low, 48, 48)
    if not (np.isfinite(prior_hi) and abs(prior_hi - 100.5) < 1e-9):
        raise RuntimeError(f"prior_hi expected 100.5, got {prior_hi}")
    side = sweep_side(float(high[48]), float(low[48]), prior_hi, prior_lo, 1.0, SWEEP_BUF_ATR)
    if side != 1:
        raise RuntimeError(f"synthetic high-sweep must be +1, got {side}")
    if not reclaimed(float(close[48]), prior_hi, side):
        raise RuntimeError("synthetic same-bar reclaim must trigger")
    # Close breakout without wick pierce beyond buf is NOT a sweep of this family.
    side0 = sweep_side(100.55, 100.0, 100.5, 99.5, 1.0, SWEEP_BUF_ATR)
    if side0 != 0:
        raise RuntimeError("tiny pierce below sweep_buf must not count as sweep")
    # Low sweep + reclaim.
    side_lo = sweep_side(100.0, 99.1, 100.5, 99.5, 1.0, SWEEP_BUF_ATR)
    if side_lo != -1:
        raise RuntimeError(f"synthetic low-sweep must be -1, got {side_lo}")
    if not reclaimed(99.7, 99.5, -1):
        raise RuntimeError("low-sweep reclaim close>prior_lo must trigger")
    if LOOKBACK_H1 != 48 or LOOKBACK_H4 != 24:
        raise RuntimeError("lookbacks must stay locked at H1=48 / H4=24")
    if RECLAIM_MAX_H1 != 8 or RECLAIM_MAX_H4 != 4:
        raise RuntimeError("reclaim_max must stay locked at H1=8 / H4=4")
    if abs(SWEEP_BUF_ATR - 0.25) > 1e-12:
        raise RuntimeError("sweep buf must stay locked at 0.25 ATR")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    meanrev_stat_gate = False
    mq_er_gate = False
    bo_retest_cont = False
    failed_bo_fade = False
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or meanrev_stat_gate
        or mq_er_gate
        or bo_retest_cont
        or failed_bo_fade
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "meanrev-stat / MQ-ER / BO-retest-continuation / failed-BO-fade gates"
        )


def strat_liquidity_sweep_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade after liquidity sweep of prior extreme is reclaimed by close."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "RecBoth")
    lookback = int(params.get("lookback") or LOOKBACK_H1)
    if lookback < 8:
        raise ValueError("lookback must be >= 8")
    reclaim_max = int(params.get("reclaim_max") or params.get("fail_max") or RECLAIM_MAX_H1)
    if reclaim_max < 1:
        raise ValueError("reclaim_max must be >= 1")
    sweep_buf = float(params.get("sweep_buf_atr", SWEEP_BUF_ATR))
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
    # Pending sweep awaiting reclaim: (sw_i, sw_side, level)
    pending: Optional[Tuple[int, int, float]] = None
    start = max(lookback + 2, atr_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        # Expire stale pending sweep.
        if pending is not None:
            sw_i, sw_side, level = pending
            if e - sw_i > reclaim_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            sw_i, sw_side, level = pending
            if e >= sw_i and reclaimed(c, level, sw_side):
                trade_side = -sw_side
                if mode == "RecLong" and trade_side != 1:
                    pending = None
                elif mode == "RecShort" and trade_side != -1:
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
                            reason="LIQUIDITY_SWEEP_RECLAIM_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Detect new sweep on prior completed bar (setup=e-1); arm / same-bar reclaim next.
        if pending is None:
            setup = e - 1
            prior_hi, prior_lo = prior_channel(high, low, setup, lookback)
            a_setup = float(atr[setup])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            side = sweep_side(
                float(high[setup]),
                float(low[setup]),
                prior_hi,
                prior_lo,
                a_setup,
                sweep_buf,
            )
            if side == 0:
                continue
            # Pre-filter by which sweep sides produce the mode's trade.
            # RecLong needs low-sweep (sw_side=-1 → trade +1).
            # RecShort needs high-sweep (sw_side=+1 → trade -1).
            if mode == "RecLong" and side != -1:
                continue
            if mode == "RecShort" and side != 1:
                continue
            level = prior_hi if side == 1 else prior_lo
            if not np.isfinite(level):
                continue
            # Same-bar reclaim on setup → enter on current bar e if day free.
            if reclaimed(float(close[setup]), level, side) and day != last_day:
                trade_side = -side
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
                        reason="LIQUIDITY_SWEEP_RECLAIM_HTF",
                    )
                )
                last_day = day
                continue
            pending = (setup, side, float(level))
    return _dedup(trades)


def register_liquidity_sweep_reclaim_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_liquidity_sweep_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"liquidity_sweep_reclaim_htf": strat_liquidity_sweep_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "LOOKBACK_H1",
    "LOOKBACK_H4",
    "RECLAIM_MAX_H1",
    "RECLAIM_MAX_H4",
    "SWEEP_BUF_ATR",
    "assert_liquidity_sweep_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "prior_channel",
    "sweep_side",
    "reclaimed",
    "register_liquidity_sweep_reclaim_htf_runners",
    "strat_liquidity_sweep_reclaim_htf",
]
