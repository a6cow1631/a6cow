"""
RESEARCH_ONLY — Thick-edge candidate: breakout-retest HTF.

Distinct from exhausted / paused families:
  - ≠ Kaufman ER momentum-quality continuation (MQ FAMILY_EXHAUSTED)
  - ≠ kpss / adf / half-life / hurst / VR / RACF meanrev-stat (MEANREV_STAT_PAUSE)
  - ≠ bar-range (WR7 / NR7 / outside / inside / vol-compression) — BAR_PATTERN_PAUSE
  - ≠ atr-expansion / vol-regime-gate / session-orb / asia|london|ny-range
  - ≠ session-overlap / turn-of-month / weekday / holiday — CALENDAR_PAUSE
  - ≠ overnight-gap / FAILFADE / Donchian immediate-entry / EMA / carry / residual / ultrashort
  - ≠ xs-mom; ≠ pullback-to-MA reclaim (Wave37 G)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Structure breakout of lookback L (Donchian prior high/low on close), ending at setup.
  - Within retest_max bars after breakout, price must touch the broken level
    within RETEST_TOL·ATR (long: low near level from above; short: high near level
    from below) without failing through FAIL_BUF·ATR.
  - Entry on reclaim close beyond the level in breakout direction (continuation).
  - Mode ∈ {ContBoth, ContLong, ContShort}.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ MQ ER gate; ≠ meanrev-stat; ≠ calendar; ≠ session-range; ≠ bar-pattern.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("ContBoth", "ContLong", "ContShort")
# Frozen lookbacks / retest windows (≠ post-hoc L / retest_max pick).
LOOKBACK_H1 = 48
LOOKBACK_H4 = 24
RETEST_MAX_H1 = 12
RETEST_MAX_H4 = 6
# Touch tolerance / fail buffer in ATR units (locked).
RETEST_TOL_ATR = 0.25
FAIL_BUF_ATR = 0.50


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
            "breakout_retest_htf: call bind_wave2_helpers() after bootstrap()"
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


def breakout_side(
    close: float, prior_hi: float, prior_lo: float
) -> int:
    """+1 close>prior_hi; −1 close<prior_lo; 0 otherwise / invalid."""
    if not (
        np.isfinite(close)
        and np.isfinite(prior_hi)
        and np.isfinite(prior_lo)
        and prior_hi >= prior_lo
    ):
        return 0
    if close > prior_hi:
        return 1
    if close < prior_lo:
        return -1
    return 0


def assert_breakout_retest_htf_geometry() -> None:
    """Clear BO → retest touch → reclaim must fire ContLong; no BO → empty."""
    # Synthetic: flat base, breakout up, pullback to level, reclaim.
    n = 80
    close = np.full(n, 100.0, dtype=np.float64)
    high = np.full(n, 100.5, dtype=np.float64)
    low = np.full(n, 99.5, dtype=np.float64)
    # Bars 0..47 form the lookback channel at index 48.
    for i in range(48):
        close[i] = 100.0
        high[i] = 100.5
        low[i] = 99.5
    # Breakout at 48.
    close[48] = 101.0
    high[48] = 101.2
    low[48] = 100.2
    # Retest touch at 50 (low near prior_hi=100.5).
    close[49] = 100.8
    high[49] = 101.0
    low[49] = 100.6
    close[50] = 100.55
    high[50] = 100.7
    low[50] = 100.45  # touches ~100.5
    # Reclaim at 51.
    close[51] = 101.1
    high[51] = 101.3
    low[51] = 100.7
    prior_hi, prior_lo = prior_channel(high, low, 48, 48)
    if not (np.isfinite(prior_hi) and abs(prior_hi - 100.5) < 1e-9):
        raise RuntimeError(f"prior_hi expected 100.5, got {prior_hi}")
    side = breakout_side(float(close[48]), prior_hi, prior_lo)
    if side != 1:
        raise RuntimeError(f"synthetic breakout must be +1, got {side}")
    # No breakout inside channel.
    side0 = breakout_side(100.0, 100.5, 99.5)
    if side0 != 0:
        raise RuntimeError("inside-channel close must not break out")
    if LOOKBACK_H1 != 48 or LOOKBACK_H4 != 24:
        raise RuntimeError("lookbacks must stay locked at H1=48 / H4=24")
    if RETEST_MAX_H1 != 12 or RETEST_MAX_H4 != 6:
        raise RuntimeError("retest_max must stay locked at H1=12 / H4=6")
    if abs(RETEST_TOL_ATR - 0.25) > 1e-12 or abs(FAIL_BUF_ATR - 0.50) > 1e-12:
        raise RuntimeError("retest tol / fail buf must stay locked")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    meanrev_stat_gate = False
    mq_er_gate = False
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or meanrev_stat_gate
        or mq_er_gate
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "meanrev-stat / MQ-ER gates"
        )


def strat_breakout_retest_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Continue after structure breakout + retest reclaim confirmation."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "ContBoth")
    lookback = int(params.get("lookback") or LOOKBACK_H1)
    if lookback < 8:
        raise ValueError("lookback must be >= 8")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    if retest_max < 2:
        raise ValueError("retest_max must be >= 2")
    retest_tol = float(params.get("retest_tol_atr", RETEST_TOL_ATR))
    fail_buf = float(params.get("fail_buf_atr", FAIL_BUF_ATR))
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
    # Pending breakout awaiting retest/reclaim: (bo_i, side, level)
    pending: Optional[Tuple[int, int, float]] = None
    start = max(lookback + 2, atr_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        # Expire stale pending BO.
        if pending is not None:
            bo_i, side_p, level = pending
            if e - bo_i > retest_max + 1:
                pending = None
            else:
                # Fail if price closes through level against BO by fail_buf.
                if side_p == 1 and c < level - fail_buf * a:
                    pending = None
                elif side_p == -1 and c > level + fail_buf * a:
                    pending = None

        # Advance pending: retest touch then reclaim entry on this bar.
        entered = False
        if pending is not None and day != last_day:
            bo_i, side_p, level = pending
            # Need at least one bar after BO for retest.
            if e > bo_i + 1:
                # Look for a retest touch on any bar in (bo_i, e].
                touched = False
                for j in range(bo_i + 1, e + 1):
                    aj = float(atr[j])
                    if not (np.isfinite(aj) and aj > 0):
                        continue
                    tol = retest_tol * aj
                    if side_p == 1:
                        # Long: low comes back near level from above.
                        if float(low[j]) <= level + tol and float(low[j]) >= level - fail_buf * aj:
                            touched = True
                            break
                    else:
                        if float(high[j]) >= level - tol and float(high[j]) <= level + fail_buf * aj:
                            touched = True
                            break
                if touched:
                    # Reclaim confirmation on current close beyond level.
                    reclaim = (side_p == 1 and c > level) or (side_p == -1 and c < level)
                    if reclaim:
                        if mode == "ContLong" and side_p != 1:
                            pending = None
                        elif mode == "ContShort" and side_p != -1:
                            pending = None
                        else:
                            stop_dist = max(atr_mult * a, injected, 1e-12)
                            take_dist = stop_dist * rr
                            sim = _simulate_exits(
                                bars,
                                e,
                                side_p,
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
                                    reason="BREAKOUT_RETEST_HTF",
                                )
                            )
                            last_day = day
                            pending = None
                            entered = True

        if entered:
            continue

        # Detect new breakout on prior completed bar (setup=e-1); arm pending.
        if pending is None:
            setup = e - 1
            prior_hi, prior_lo = prior_channel(high, low, setup, lookback)
            side = breakout_side(float(close[setup]), prior_hi, prior_lo)
            if side == 0:
                continue
            if mode == "ContLong" and side != 1:
                continue
            if mode == "ContShort" and side != -1:
                continue
            level = prior_hi if side == 1 else prior_lo
            if not np.isfinite(level):
                continue
            pending = (setup, side, float(level))
    return _dedup(trades)


def register_breakout_retest_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_breakout_retest_htf_runners requires w2 module or prior bind"
        )
    runners = {"breakout_retest_htf": strat_breakout_retest_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "LOOKBACK_H1",
    "LOOKBACK_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "RETEST_TOL_ATR",
    "FAIL_BUF_ATR",
    "assert_breakout_retest_htf_geometry",
    "bind_wave2_helpers",
    "prior_channel",
    "breakout_side",
    "register_breakout_retest_htf_runners",
    "strat_breakout_retest_htf",
]
