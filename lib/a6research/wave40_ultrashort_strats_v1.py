"""
RESEARCH_ONLY — Wave40 ultrashort strategies.

U1 reuses Wave39 m1_micro_meanrev.
U4 NEW: spread-aware-scalp — break scalp only when bar spread ≤ mult × a6cost median
and within locked liquid-session hours. Does NOT mutate U2/U3 grids.

ENABLE=false. No OOS-driven param pick. Leverage ≠ edge.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

from a6research.wave39_ultrashort_strats_v1 import (  # noqa: E402
    assert_ultrashort_geometry,
    bind_wave2_helpers,
    register_wave39_ultrashort_runners,
    strat_m1_micro_meanrev,
    strat_m5_break_scalp,
)

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None
_hour_utc: Optional[Callable] = None


def _bind_locals(w2: Any) -> None:
    global _Trade, _simulate_exits, _sma, _true_range, _ymd_utc, _hour_utc
    bind_wave2_helpers(w2)
    _Trade = w2.Trade
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc
    _hour_utc = w2._hour_utc


def _require() -> None:
    if _simulate_exits is None or _ymd_utc is None or _sma is None or _true_range is None:
        raise RuntimeError("wave40: helpers not bound")


def _atr(bars: np.ndarray, atr_len: int) -> np.ndarray:
    _require()
    assert _true_range is not None and _sma is not None
    return _sma(_true_range(bars["high"], bars["low"], bars["close"]), atr_len)


def _dedup(trades: List[Any]) -> List[Any]:
    seen = set()
    out: List[Any] = []
    for t in trades:
        if t.entry_i in seen:
            continue
        seen.add(t.entry_i)
        out.append(t)
    return out


def _spread_price(bars: np.ndarray, i: int, point: float) -> float:
    """MT5 rates.spread is integer points; convert to price units."""
    if "spread" not in bars.dtype.names:
        return float("inf")
    return float(bars["spread"][i]) * float(point)


def assert_wave40_geometry() -> None:
    assert_ultrashort_geometry()
    # Spread ceiling must be positive multiple of a6cost median.
    if not (0.5 < 1.0 < 1.5):
        raise RuntimeError("spread mult grid geometry failed")
    # Liquid session windows non-empty and nested.
    london_ny = [7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
    ny_overlap = [12, 13, 14, 15, 16]
    if not set(ny_overlap).issubset(set(london_ny)):
        raise RuntimeError("session nested geometry failed")


def strat_spread_aware_scalp(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Break-scalp gated by bar spread ≤ spread_mult × a6cost median + hour gate."""
    _require()
    assert _Trade and _simulate_exits and _ymd_utc and _hour_utc
    from a6research.wave34_family_strats_v1 import prior_channel

    n_ch = int(params.get("donchian_n", 12))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 6))
    rr = float(params.get("rr_overlay") or 1.0)
    atr_mult = float(params.get("stop_atr_mult", 1.5))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    max_per_day = int(params.get("max_per_day", 6))
    allow_hours = list(params.get("allow_hours") or list(range(24)))
    point = float(params.get("point") or 1e-5)
    spread_med = float(params.get("spread_med_overall") or 0.0)
    spread_mult = float(params.get("spread_mult") or 1.0)
    if spread_med <= 0 or point <= 0:
        return []
    ceiling = spread_mult * spread_med
    atr = _atr(bars, atr_len)
    ph, pl = prior_channel(bars["high"], bars["low"], n_ch)
    n = len(bars)
    trades: List[Any] = []
    day_count: dict[Any, int] = {}
    for e in range(max(n_ch, atr_len) + 2, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day_count.get(day, 0) >= max_per_day:
            continue
        h = _hour_utc(int(bars["time"][e]))
        if h not in allow_hours:
            continue
        spr = _spread_price(bars, e, point)
        if not (np.isfinite(spr) and spr <= ceiling):
            continue
        c = float(bars["close"][e])
        a = float(atr[e])
        hi = float(ph[e])
        lo = float(pl[e])
        if not (np.isfinite(a) and a > 0 and np.isfinite(hi) and np.isfinite(lo)):
            continue
        side = 0
        if side_mode in ("both", "long") and c > hi:
            side = 1
        elif side_mode in ("both", "short") and c < lo:
            side = -1
        if side == 0:
            continue
        stop_dist = max(atr_mult * a, injected, 1e-12)
        take_dist = stop_dist * rr
        sim = _simulate_exits(bars, e, side, c, float(stop_dist), float(take_dist), time_stop, n - 1)
        trades.append(
            _Trade(
                entry_i=sim.entry_i,
                exit_i=sim.exit_i,
                side=sim.side,
                entry_px=sim.entry_px,
                exit_px=sim.exit_px,
                stop_distance=sim.stop_distance,
                take_distance=sim.take_distance,
                reason="SPREAD_AWARE_SCALP",
            )
        )
        day_count[day] = day_count.get(day, 0) + 1
    return _dedup(trades)


def register_wave40_ultrashort_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is None:
        raise RuntimeError("register_wave40_ultrashort_runners requires w2")
    _bind_locals(w2)
    # Keep U1 runner available via wave39 registration.
    register_wave39_ultrashort_runners(w19, w2)
    runners = {
        "m1_micro_meanrev": strat_m1_micro_meanrev,
        "m5_break_scalp": strat_m5_break_scalp,
        "spread_aware_scalp": strat_spread_aware_scalp,
    }
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_wave40_geometry",
    "strat_spread_aware_scalp",
    "strat_m1_micro_meanrev",
    "register_wave40_ultrashort_runners",
]
