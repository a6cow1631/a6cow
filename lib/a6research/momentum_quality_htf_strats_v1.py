"""
RESEARCH_ONLY — Thick-edge candidate: momentum-quality HTF.

Distinct from exhausted / paused families:
  - ≠ kpss-confirm / adf-gated / half-life / hurst / variance-ratio / RACF meanrev-stat
    (MEANREV_STAT_PAUSE)
  - ≠ range-meanrev-htf / pair-spread-zscore / vol-risk-premium
  - ≠ bar-range (WR7 / NR7 / outside / inside / vol-compression) — BAR_PATTERN_PAUSE
  - ≠ atr-expansion / vol-regime-gate / session-orb / asia|london|ny-range
  - ≠ session-overlap / turn-of-month / weekday / holiday — CALENDAR_PAUSE
  - ≠ overnight-gap / FAILFADE / Donchian / EMA / carry / residual / ultrashort
  - ≠ xs-mom cross-sectional rank; ≠ basket residual mom

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Kaufman Efficiency Ratio over lookback L ending at setup=e-1:
      ER = |close_e−1 − close_{e−1−L}| / Σ |Δclose| over L steps.
  - Quality gate: ER ≥ ER_MIN (locked) → directional path, not chop.
  - Net displacement sign at setup → CONTINUATION side (not fade).
  - Mode ∈ {ContBoth, ContLong, ContShort} filters which signs we take.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ KPSS/ADF/HL/Hurst/VR/RACF; ≠ calendar; ≠ session-range; ≠ bar-pattern.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("ContBoth", "ContLong", "ContShort")
# Frozen lookbacks / ER floor (≠ post-hoc L / ER_MIN pick).
ER_LOOKBACK_H1 = 48
ER_LOOKBACK_H4 = 24
# Kaufman ER quality floor: path must be ≥40% efficient to admit continuation.
ER_MIN = 0.40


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
            "momentum_quality_htf: call bind_wave2_helpers() after bootstrap()"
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


def kaufman_er(close: np.ndarray, end_i: int, lookback: int) -> float:
    """
    Kaufman Efficiency Ratio on close window ending at end_i inclusive.

    ER = |net| / path；path = Σ |Δclose| over lookback steps.
    Returns nan on failure.
    """
    if lookback < 8 or end_i < lookback:
        return float("nan")
    start = end_i - lookback
    if start < 0:
        return float("nan")
    c = np.asarray(close[start : end_i + 1], dtype=np.float64)
    if len(c) != lookback + 1 or not np.all(np.isfinite(c)):
        return float("nan")
    net = float(c[-1] - c[0])
    path = float(np.sum(np.abs(np.diff(c))))
    if not np.isfinite(path) or path < 1e-18:
        return float("nan")
    er = abs(net) / path
    if not np.isfinite(er):
        return float("nan")
    return float(er)


def net_sign(close: np.ndarray, end_i: int, lookback: int) -> int:
    """Sign of close[end_i] − close[end_i − lookback]; 0 if flat/invalid."""
    if lookback < 1 or end_i < lookback:
        return 0
    a = float(close[end_i - lookback])
    b = float(close[end_i])
    if not (np.isfinite(a) and np.isfinite(b)):
        return 0
    d = b - a
    if d > 0:
        return 1
    if d < 0:
        return -1
    return 0


def assert_momentum_quality_htf_geometry() -> None:
    """Straight run → high ER + continuation; chop → low ER reject."""
    # Monotone up → ER ≈ 1 → ContLong.
    up = np.linspace(100.0, 110.0, 49)
    er_up = kaufman_er(up, 48, 48)
    if not (np.isfinite(er_up) and er_up >= ER_MIN):
        raise RuntimeError(f"monotone up must clear ER_MIN, got {er_up}")
    if net_sign(up, 48, 48) != 1:
        raise RuntimeError("monotone up must be +1 continuation")
    # Pure oscillation → ER near 0.
    chop = np.array([100.0 + (1.0 if i % 2 == 0 else -1.0) for i in range(49)], dtype=np.float64)
    er_chop = kaufman_er(chop, 48, 48)
    if not (np.isfinite(er_chop) and er_chop < ER_MIN):
        raise RuntimeError(f"chop must fail ER gate, got {er_chop}")
    # Down monotone → ContShort.
    down = np.linspace(110.0, 100.0, 25)
    if net_sign(down, 24, 24) != -1:
        raise RuntimeError("monotone down must be −1 continuation")
    if ER_LOOKBACK_H1 != 48 or ER_LOOKBACK_H4 != 24:
        raise RuntimeError("lookbacks must stay locked at H1=48 / H4=24")
    if abs(ER_MIN - 0.40) > 1e-12:
        raise RuntimeError("ER_MIN must stay locked at 0.40")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    meanrev_stat_gate = False
    fade_gate = False
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or meanrev_stat_gate
        or fade_gate
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "meanrev-stat / fade gates"
        )


def strat_momentum_quality_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Continue when Kaufman ER quality gate clears on directional path."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "ContBoth")
    lookback = int(params.get("er_lookback") or ER_LOOKBACK_H1)
    if lookback < 8:
        raise ValueError("er_lookback must be >= 8")
    er_min = float(params.get("er_min", ER_MIN))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    close = bars["close"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    start = max(lookback + 2, atr_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        setup = e - 1
        # Pure ER quality + continuation; no meanrev / bar / session / calendar.
        er = kaufman_er(close, setup, lookback)
        if not (np.isfinite(er) and er >= er_min):
            continue
        side = net_sign(close, setup, lookback)
        if side == 0:
            continue
        if mode == "ContLong" and side != 1:
            continue
        if mode == "ContShort" and side != -1:
            continue
        a = float(atr[e])
        c = float(close[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue
        stop_dist = max(atr_mult * a, injected, 1e-12)
        take_dist = stop_dist * rr
        sim = _simulate_exits(
            bars, e, side, c, float(stop_dist), float(take_dist), time_stop, n - 1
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
                reason="MOMENTUM_QUALITY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_momentum_quality_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_momentum_quality_htf_runners requires w2 module or prior bind"
        )
    runners = {"momentum_quality_htf": strat_momentum_quality_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "ER_LOOKBACK_H1",
    "ER_LOOKBACK_H4",
    "ER_MIN",
    "assert_momentum_quality_htf_geometry",
    "bind_wave2_helpers",
    "kaufman_er",
    "net_sign",
    "register_momentum_quality_htf_runners",
    "strat_momentum_quality_htf",
]
