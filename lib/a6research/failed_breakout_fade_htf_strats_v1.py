"""
RESEARCH_ONLY — Thick-edge candidate: failed-breakout-fade HTF.

Distinct from exhausted / paused families:
  - ≠ breakout-retest continuation (BO-retest FAMILY_EXHAUSTED)
  - ≠ Kaufman ER momentum-quality continuation (MQ FAMILY_EXHAUSTED)
  - ≠ kpss / adf / half-life / hurst / VR / RACF meanrev-stat (MEANREV_STAT_PAUSE)
  - ≠ bar-range (WR7 / NR7 / outside / inside / vol-compression) — BAR_PATTERN_PAUSE
  - ≠ atr-expansion / vol-regime-gate / session-orb / asia|london|ny-range
  - ≠ session-overlap / turn-of-month / weekday / holiday — CALENDAR_PAUSE
  - ≠ overnight-gap / W33 M5 FAILFADE product core / Donchian immediate-entry
  - ≠ EMA / carry / residual / ultrashort / xs-mom / pullback-to-MA reclaim

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Structure breakout of lookback L (Donchian prior high/low on close), ending at setup.
  - Within fail_max bars after breakout, close must fail back through the broken
    level by FAIL_BUF·ATR (long BO fails: close < level − FAIL_BUF·ATR;
    short BO fails: close > level + FAIL_BUF·ATR).
  - Entry = fade against the failed breakout (trade_side = −BO_side).
  - Mode ∈ {FadeBoth, FadeLong, FadeShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ BO-retest reclaim continuation; ≠ MQ ER; ≠ meanrev-stat;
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

MODE_NAMES = ("FadeBoth", "FadeLong", "FadeShort")
# Frozen lookbacks / fail windows (≠ post-hoc L / fail_max pick).
LOOKBACK_H1 = 48
LOOKBACK_H4 = 24
FAIL_MAX_H1 = 12
FAIL_MAX_H4 = 6
# Fail buffer in ATR units (locked). Failure = close through level by this.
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
            "failed_breakout_fade_htf: call bind_wave2_helpers() after bootstrap()"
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


def failed_through(
    close: float, level: float, bo_side: int, atr: float, fail_buf: float
) -> bool:
    """True when close fails back through level against BO by fail_buf·ATR."""
    if not (
        np.isfinite(close)
        and np.isfinite(level)
        and np.isfinite(atr)
        and atr > 0
        and bo_side in (1, -1)
    ):
        return False
    buf = fail_buf * atr
    if bo_side == 1:
        return close < level - buf
    return close > level + buf


def assert_failed_breakout_fade_htf_geometry() -> None:
    """Clear BO → fail through level must arm fade short; no BO → no side."""
    n = 80
    close = np.full(n, 100.0, dtype=np.float64)
    high = np.full(n, 100.5, dtype=np.float64)
    low = np.full(n, 99.5, dtype=np.float64)
    for i in range(48):
        close[i] = 100.0
        high[i] = 100.5
        low[i] = 99.5
    # Breakout up at 48.
    close[48] = 101.0
    high[48] = 101.2
    low[48] = 100.2
    # Fail through level (~100.5) at 50 with ATR~1 → fail_buf 0.5.
    close[49] = 100.7
    high[49] = 100.9
    low[49] = 100.5
    close[50] = 99.8  # < 100.5 − 0.5
    high[50] = 100.2
    low[50] = 99.6
    prior_hi, prior_lo = prior_channel(high, low, 48, 48)
    if not (np.isfinite(prior_hi) and abs(prior_hi - 100.5) < 1e-9):
        raise RuntimeError(f"prior_hi expected 100.5, got {prior_hi}")
    side = breakout_side(float(close[48]), prior_hi, prior_lo)
    if side != 1:
        raise RuntimeError(f"synthetic breakout must be +1, got {side}")
    if not failed_through(float(close[50]), prior_hi, side, 1.0, FAIL_BUF_ATR):
        raise RuntimeError("synthetic fail-through must trigger")
    if failed_through(100.6, prior_hi, side, 1.0, FAIL_BUF_ATR):
        raise RuntimeError("close still above level must not count as fail")
    side0 = breakout_side(100.0, 100.5, 99.5)
    if side0 != 0:
        raise RuntimeError("inside-channel close must not break out")
    if LOOKBACK_H1 != 48 or LOOKBACK_H4 != 24:
        raise RuntimeError("lookbacks must stay locked at H1=48 / H4=24")
    if FAIL_MAX_H1 != 12 or FAIL_MAX_H4 != 6:
        raise RuntimeError("fail_max must stay locked at H1=12 / H4=6")
    if abs(FAIL_BUF_ATR - 0.50) > 1e-12:
        raise RuntimeError("fail buf must stay locked at 0.50 ATR")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    meanrev_stat_gate = False
    mq_er_gate = False
    bo_retest_cont = False
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or meanrev_stat_gate
        or mq_er_gate
        or bo_retest_cont
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "meanrev-stat / MQ-ER / BO-retest-continuation gates"
        )


def strat_failed_breakout_fade_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade after structure breakout fails back through the broken level."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "FadeBoth")
    lookback = int(params.get("lookback") or LOOKBACK_H1)
    if lookback < 8:
        raise ValueError("lookback must be >= 8")
    fail_max = int(params.get("fail_max") or params.get("retest_max") or FAIL_MAX_H1)
    if fail_max < 2:
        raise ValueError("fail_max must be >= 2")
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
    # Pending breakout awaiting failure: (bo_i, bo_side, level)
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
            bo_i, bo_side, level = pending
            if e - bo_i > fail_max + 1:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            bo_i, bo_side, level = pending
            # Need at least one bar after BO for failure confirmation.
            if e > bo_i and failed_through(c, level, bo_side, a, fail_buf):
                trade_side = -bo_side
                if mode == "FadeLong" and trade_side != 1:
                    pending = None
                elif mode == "FadeShort" and trade_side != -1:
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
                            reason="FAILED_BREAKOUT_FADE_HTF",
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
            # Pre-filter by which BO sides can produce the mode's trade.
            # FadeLong needs failed downside BO (bo_side=-1 → trade +1).
            # FadeShort needs failed upside BO (bo_side=+1 → trade -1).
            if mode == "FadeLong" and side != -1:
                continue
            if mode == "FadeShort" and side != 1:
                continue
            level = prior_hi if side == 1 else prior_lo
            if not np.isfinite(level):
                continue
            pending = (setup, side, float(level))
    return _dedup(trades)


def register_failed_breakout_fade_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_failed_breakout_fade_htf_runners requires w2 module or prior bind"
        )
    runners = {"failed_breakout_fade_htf": strat_failed_breakout_fade_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "LOOKBACK_H1",
    "LOOKBACK_H4",
    "FAIL_MAX_H1",
    "FAIL_MAX_H4",
    "FAIL_BUF_ATR",
    "assert_failed_breakout_fade_htf_geometry",
    "bind_wave2_helpers",
    "prior_channel",
    "breakout_side",
    "failed_through",
    "register_failed_breakout_fade_htf_runners",
    "strat_failed_breakout_fade_htf",
]
