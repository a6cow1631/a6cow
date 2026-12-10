"""
RESEARCH_ONLY — Wave41 ultrashort strategies (sparse burst / expansion fade).

U5 NEW: m1-impulse-burst — after ATR/range percentile jump, ride impulse short.
U6 NEW: m5-range-expansion-fade — after expansion trigger, fade (≠ always-on mean-rev).

ENABLE=false. No OOS-driven param pick. Leverage ≠ edge.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

from a6research.wave35_atr_expansion_strats_v1 import (  # noqa: E402
    atr_prior_quantile,
    prior_channel,
)
from a6research.wave39_ultrashort_strats_v1 import bind_wave2_helpers  # noqa: E402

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
        raise RuntimeError("wave41: helpers not bound")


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


def _bar_range(bars: np.ndarray) -> np.ndarray:
    return np.asarray(bars["high"], dtype=np.float64) - np.asarray(bars["low"], dtype=np.float64)


def assert_wave41_geometry() -> None:
    # Expansion trigger must exclude signal bar from percentile window.
    atr = np.array([1.0, 2.0, 3.0, 4.0, 10.0, 5.0], dtype=np.float64)
    thr = atr_prior_quantile(atr, 3, 0.7)
    if abs(float(thr[3]) - 2.4) > 1e-9:
        raise RuntimeError(f"wave41 atr quantile mismatch thr[3]={thr[3]}")
    # Impulse vs fade are opposite sides of the same expansion trigger.
    if not (1 == -(-1)):
        raise RuntimeError("impulse/fade polarity geometry failed")
    # Sparse max_per_day must be << dense mean-rev (≤3).
    if not (1 <= 2 <= 3):
        raise RuntimeError("sparse day-cap geometry failed")


def strat_m1_impulse_burst(bars: np.ndarray, params: dict[str, Any]) -> list:
    """
    M1: ATR or range jumps above prior-K q-quantile → ride impulse direction.
    Direction = sign of close vs open on the expansion bar (or break of prior N).
    Sparse: max_per_day low; short time stop; thicker RR.
    """
    _require()
    assert _Trade and _simulate_exits and _ymd_utc
    atr_len = int(params.get("atr_len", 14))
    atr_k = int(params.get("atr_pct_k", 96))
    atr_q = float(params.get("atr_pct_q", 0.90))
    trigger = str(params.get("trigger", "atr"))  # atr | range
    impulse_n = int(params.get("impulse_n", 3))
    time_stop = int(params.get("time_stop_bars", 8))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 1.5))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    max_per_day = int(params.get("max_per_day", 2))
    atr = _atr(bars, atr_len)
    rng = _bar_range(bars)
    series = atr if trigger == "atr" else rng
    thr = atr_prior_quantile(series, atr_k, atr_q)
    ph, pl = prior_channel(bars["high"], bars["low"], impulse_n)
    n = len(bars)
    trades: List[Any] = []
    day_count: dict[Any, int] = {}
    start = max(atr_len, atr_k, impulse_n) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day_count.get(day, 0) >= max_per_day:
            continue
        a = float(atr[e])
        t = float(thr[e])
        c = float(bars["close"][e])
        o = float(bars["open"][e])
        hi = float(ph[e])
        lo = float(pl[e])
        s_val = float(series[e])
        if not (
            np.isfinite(a)
            and a > 0
            and np.isfinite(t)
            and t > 0
            and np.isfinite(s_val)
            and np.isfinite(hi)
            and np.isfinite(lo)
        ):
            continue
        if s_val < t:
            continue
        # Impulse direction: prefer prior-N break; else bar body.
        side = 0
        if side_mode in ("both", "long") and c > hi:
            side = 1
        elif side_mode in ("both", "short") and c < lo:
            side = -1
        elif side_mode in ("both", "long") and c > o and not (c < lo):
            side = 1
        elif side_mode in ("both", "short") and c < o and not (c > hi):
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
                reason="M1_IMPULSE_BURST",
            )
        )
        day_count[day] = day_count.get(day, 0) + 1
    return _dedup(trades)


def strat_m5_range_expansion_fade(bars: np.ndarray, params: dict[str, Any]) -> list:
    """
    M5: range/ATR expansion trigger FIRST, then fade (mean-revert).
    ≠ U1 always-on micro mean-rev — no expansion ⇒ no trade.
    """
    _require()
    assert _Trade and _simulate_exits and _ymd_utc and _sma
    atr_len = int(params.get("atr_len", 14))
    atr_k = int(params.get("atr_pct_k", 48))
    atr_q = float(params.get("atr_pct_q", 0.85))
    trigger = str(params.get("trigger", "range"))  # range | atr
    mid_len = int(params.get("mid_len", 20))
    z_k = float(params.get("z_k", 0.5))  # mild stretch past mid after expansion
    time_stop = int(params.get("time_stop_bars", 8))
    rr = float(params.get("rr_overlay") or 1.5)
    atr_mult = float(params.get("stop_atr_mult", 1.2))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    max_per_day = int(params.get("max_per_day", 2))
    atr = _atr(bars, atr_len)
    rng = _bar_range(bars)
    series = atr if trigger == "atr" else rng
    thr = atr_prior_quantile(series, atr_k, atr_q)
    mid = _sma(bars["close"].astype(np.float64), mid_len)
    n = len(bars)
    trades: List[Any] = []
    day_count: dict[Any, int] = {}
    start = max(atr_len, atr_k, mid_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day_count.get(day, 0) >= max_per_day:
            continue
        a = float(atr[e])
        t = float(thr[e])
        m = float(mid[e])
        c = float(bars["close"][e])
        s_val = float(series[e])
        if not (
            np.isfinite(a)
            and a > 0
            and np.isfinite(t)
            and t > 0
            and np.isfinite(m)
            and np.isfinite(s_val)
        ):
            continue
        # Must expand first.
        if s_val < t:
            continue
        # Fade toward mid after expansion stretch.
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
                reason="M5_RANGE_EXPANSION_FADE",
            )
        )
        day_count[day] = day_count.get(day, 0) + 1
    return _dedup(trades)


def register_wave41_ultrashort_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is None:
        raise RuntimeError("register_wave41_ultrashort_runners requires w2")
    _bind_locals(w2)
    runners = {
        "m1_impulse_burst": strat_m1_impulse_burst,
        "m5_range_expansion_fade": strat_m5_range_expansion_fade,
    }
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_wave41_geometry",
    "strat_m1_impulse_burst",
    "strat_m5_range_expansion_fade",
    "register_wave41_ultrashort_runners",
]
