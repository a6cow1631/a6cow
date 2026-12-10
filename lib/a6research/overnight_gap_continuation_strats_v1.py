"""
RESEARCH_ONLY — Overnight / weekend gap CONTINUATION (HTF).

Distinct from exhausted families:
  - ≠ Wave30 "gap-close" (that wave closed an equity-to-100k gap, not price gaps)
  - ≠ FAILFADE / mean-reversion gap *fade* / fill
  - ≠ ema-trend-vol-regime / xasset-leadlag / Donchian / ORB / xs-mom / ultrashort

Mechanism (frozen before any cell result):
  - Resample cached M5 → H1 / H4.
  - Detect calendar/time holes: overnight (6h ≤ Δt < 48h) or weekend (Δt ≥ 48h).
  - Gap = open[i] − close[i−1]; require |gap| ≥ min_gap_atr · ATR[i−1].
  - Enter SAME SIGN as the gap (continuation), not fade.
  - One trade per gap event. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

OVERNIGHT_MIN_SEC = 6 * 3600
WEEKEND_MIN_SEC = 48 * 3600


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
            "overnight_gap_continuation: call bind_wave2_helpers() after bootstrap()"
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


def _gap_kind_ok(dt_sec: int, gap_kind: str) -> bool:
    if gap_kind == "overnight":
        return OVERNIGHT_MIN_SEC <= dt_sec < WEEKEND_MIN_SEC
    if gap_kind == "weekend":
        return dt_sec >= WEEKEND_MIN_SEC
    raise ValueError(f"unknown gap_kind {gap_kind}")


def assert_overnight_gap_continuation_geometry() -> None:
    """Causal gap: sign uses open[i] vs close[i-1]; continuation ≠ fade."""
    # Prior close 100, gap-up open 102 → continuation side = +1 (not fade −1)
    prev_close = 100.0
    gap_open = 102.0
    gap = gap_open - prev_close
    side = 1 if gap > 0 else (-1 if gap < 0 else 0)
    if side != 1:
        raise RuntimeError(f"expected continuation long, got {side}")
    # Overnight window vs weekend window mutually exclusive on dt
    if _gap_kind_ok(7 * 3600, "overnight") is not True:
        raise RuntimeError("overnight window failed")
    if _gap_kind_ok(7 * 3600, "weekend") is not False:
        raise RuntimeError("weekend must reject short hole")
    if _gap_kind_ok(60 * 3600, "weekend") is not True:
        raise RuntimeError("weekend window failed")
    if _gap_kind_ok(60 * 3600, "overnight") is not False:
        raise RuntimeError("overnight must reject weekend hole")


def strat_overnight_gap_continuation(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Price-gap continuation after overnight/weekend time holes."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    gap_kind = str(params.get("gap_kind") or "overnight")
    min_gap_atr = float(params.get("min_gap_atr") or 0.5)
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    if min_gap_atr <= 0:
        raise ValueError("min_gap_atr must be > 0")
    atr = _atr(bars, atr_len)
    n = len(bars)
    trades: List[Any] = []
    warm = atr_len + 2
    for e in range(max(warm, 1), n - 2):
        dt = int(bars["time"][e]) - int(bars["time"][e - 1])
        if not _gap_kind_ok(dt, gap_kind):
            continue
        a = float(atr[e - 1])
        if not (np.isfinite(a) and a > 0):
            continue
        prev_c = float(bars["close"][e - 1])
        gap_open = float(bars["open"][e])
        if not (np.isfinite(prev_c) and np.isfinite(gap_open)):
            continue
        gap_px = gap_open - prev_c
        if abs(gap_px) < min_gap_atr * a:
            continue
        side = 0
        if gap_px > 0 and side_mode in ("both", "long"):
            side = 1
        elif gap_px < 0 and side_mode in ("both", "short"):
            side = -1
        if side == 0:
            continue
        # Enter at gap open (causal at hole open); stop/take from ATR.
        entry_px = gap_open
        stop_dist = max(atr_mult * a, injected, 1e-12)
        take_dist = stop_dist * rr
        sim = _simulate_exits(
            bars, e, side, entry_px, float(stop_dist), float(take_dist), time_stop, n - 1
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
                reason="OVERNIGHT_GAP_CONTINUATION_HTF",
            )
        )
    return _dedup(trades)


def register_overnight_gap_continuation_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_overnight_gap_continuation_runners requires w2 or prior bind"
        )
    runners = {"overnight_gap_continuation_htf": strat_overnight_gap_continuation}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_overnight_gap_continuation_geometry",
    "bind_wave2_helpers",
    "register_overnight_gap_continuation_runners",
    "strat_overnight_gap_continuation",
    "OVERNIGHT_MIN_SEC",
    "WEEKEND_MIN_SEC",
]
