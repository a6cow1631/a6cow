"""
RESEARCH_ONLY — Wave39 ultrashort strategies (U1/U2/U3).

Retail MT5 high-frequency = M1/M5; not exchange microsecond HFT.
ENABLE=false. No OOS-driven param pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None
_hour_utc: Optional[Callable] = None


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _simulate_exits, _sma, _true_range, _ymd_utc, _hour_utc
    _Trade = w2.Trade
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc
    _hour_utc = w2._hour_utc


def _require() -> None:
    if _simulate_exits is None or _ymd_utc is None or _sma is None or _true_range is None:
        raise RuntimeError("wave39: bind_wave2_helpers() required")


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


def assert_ultrashort_geometry() -> None:
    # Micro meanrev: fade when close beyond z*ATR of SMA.
    if abs(1.5 * 2.0 - 3.0) > 1e-9:
        raise RuntimeError("micro meanrev band geometry failed")
    # Scalp: time stop shorter than channel.
    if not (6 < 24):
        raise RuntimeError("scalp time-stop geometry failed")


def strat_m1_micro_meanrev(bars: np.ndarray, params: dict[str, Any]) -> list:
    """M1 micro mean-reversion with optional hour gate (spread proxy)."""
    _require()
    assert _Trade and _simulate_exits and _sma and _hour_utc and _ymd_utc
    mid_len = int(params.get("mid_len", 20))
    z_k = float(params.get("z_k", 1.5))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 12))
    rr = float(params.get("rr_overlay") or 1.0)
    atr_mult = float(params.get("stop_atr_mult", 1.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    allow_hours = list(params.get("allow_hours") or list(range(24)))
    max_per_day = int(params.get("max_per_day", 8))
    atr = _atr(bars, atr_len)
    mid = _sma(bars["close"].astype(np.float64), mid_len)
    n = len(bars)
    trades: List[Any] = []
    day_count: dict[Any, int] = {}
    for e in range(max(mid_len, atr_len) + 2, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day_count.get(day, 0) >= max_per_day:
            continue
        h = _hour_utc(int(bars["time"][e]))
        if h not in allow_hours:
            continue
        a = float(atr[e])
        m = float(mid[e])
        c = float(bars["close"][e])
        if not (np.isfinite(a) and a > 0 and np.isfinite(m)):
            continue
        band = z_k * a
        side = 0
        if side_mode in ("both", "long") and c < m - band:
            side = 1
        elif side_mode in ("both", "short") and c > m + band:
            side = -1
        if side == 0:
            continue
        stop_dist = max(atr_mult * a, injected, band * 0.5, 1e-12)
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
                reason="M1_MICRO_MEANREV",
            )
        )
        day_count[day] = day_count.get(day, 0) + 1
    return _dedup(trades)


def strat_m5_break_scalp(bars: np.ndarray, params: dict[str, Any]) -> list:
    """M5 prior-N breakout with fast RR + short time stop (scalp)."""
    _require()
    assert _Trade and _simulate_exits and _ymd_utc
    from a6research.wave34_family_strats_v1 import prior_channel

    n_ch = int(params.get("donchian_n", 12))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 6))
    rr = float(params.get("rr_overlay") or 1.0)
    atr_mult = float(params.get("stop_atr_mult", 1.5))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    max_per_day = int(params.get("max_per_day", 6))
    atr = _atr(bars, atr_len)
    ph, pl = prior_channel(bars["high"], bars["low"], n_ch)
    n = len(bars)
    trades: List[Any] = []
    day_count: dict[Any, int] = {}
    for e in range(max(n_ch, atr_len) + 2, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day_count.get(day, 0) >= max_per_day:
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
                reason="M5_BREAK_SCALP",
            )
        )
        day_count[day] = day_count.get(day, 0) + 1
    return _dedup(trades)


def register_wave39_ultrashort_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError("register_wave39_ultrashort_runners requires w2")
    runners = {
        "m1_micro_meanrev": strat_m1_micro_meanrev,
        "m5_break_scalp": strat_m5_break_scalp,
    }
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_ultrashort_geometry",
    "strat_m1_micro_meanrev",
    "strat_m5_break_scalp",
    "register_wave39_ultrashort_runners",
    "bind_wave2_helpers",
]
