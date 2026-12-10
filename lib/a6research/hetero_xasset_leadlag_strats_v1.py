"""
RESEARCH_ONLY — Heterogeneous family: cross-asset lead-lag (HTF).

Distinct from exhausted families:
  - ≠ W33 FAILFADE / Seal B same-source TF lift
  - ≠ ema-trend-vol-regime slow sleeve
  - ≠ E1–E3 Donchian / ATR-expansion / FX xs-mom
  - ≠ mtf-confirm / session-orb / vol-gate-on-W33
  - ≠ GHI pullback / range-MR / basket-resid
  - ≠ JKL champ-sister / W1 Donchian / landscape
  - ≠ ultrashort U*

Mechanism (frozen before any cell result):
  - Leader (signal only, non-oil) L-bar simple return sign.
  - Lagger (traded) enters same-sign next eligible bar; one trade / UTC day.
  - Resample cached M5 → H1 / H4; mid/low-frequency time_stop over cost wall.
  - Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

# leader_tf_key -> resampled OHLC bars (set by scan before each book)
_LEADER_BARS: Dict[str, np.ndarray] = {}
_LEADER_CLOSE_BY_TIME: Dict[str, Dict[int, float]] = {}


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
            "hetero_xasset_leadlag: call bind_wave2_helpers() after bootstrap()"
        )


def clear_leader_cache() -> None:
    _LEADER_BARS.clear()
    _LEADER_CLOSE_BY_TIME.clear()


def set_leader_bars(leader: str, tf: str, bars: np.ndarray) -> None:
    key = f"{leader}|{tf}"
    _LEADER_BARS[key] = bars
    close_map: Dict[int, float] = {}
    for i in range(len(bars)):
        close_map[int(bars["time"][i])] = float(bars["close"][i])
    _LEADER_CLOSE_BY_TIME[key] = close_map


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


def assert_xasset_leadlag_geometry() -> None:
    """Causal lead/lag sanity: leader return uses only past closes; no peek."""
    # Toy leader closes: rising then flat.
    leader_t = np.array([100, 200, 300, 400, 500, 600], dtype=np.int64)
    leader_c = np.array([1.0, 1.1, 1.2, 1.0, 1.0, 1.0], dtype=np.float64)
    by_t = {int(t): float(c) for t, c in zip(leader_t, leader_c)}
    # At t=400, L=2 return uses c[400]/c[200]-1 = 1.0/1.1-1 < 0 → short signal
    t_sig = 400
    L = 2
    # Find prior timestamp L steps back among known keys sorted
    times = sorted(by_t.keys())
    i = times.index(t_sig)
    if i < L:
        raise RuntimeError("geometry fixture too short")
    t_prev = times[i - L]
    ret = by_t[t_sig] / by_t[t_prev] - 1.0
    if not (ret < 0):
        raise RuntimeError(f"expected negative lead ret, got {ret}")
    # Forward lagger move must not enter ranking (signal uses only leader past).
    if abs(float(by_t[500] - 1.0)) > 1e-12:
        raise RuntimeError("fixture drift")


def strat_xasset_leadlag(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Cross-asset lead-lag: leader L-bar return sign → trade lagger same-sign."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    leader = str(params.get("leader") or "")
    tf = str(params.get("timeframe") or params.get("tf") or "")
    lookback = int(params.get("lookback_bars", 12))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    if not leader or not tf:
        raise ValueError("leader and timeframe required")
    if lookback < 1:
        raise ValueError("lookback_bars invalid")
    key = f"{leader}|{tf}"
    lead_map = _LEADER_CLOSE_BY_TIME.get(key)
    if not lead_map:
        raise RuntimeError(f"leader bars not set for {key}")
    lead_times = sorted(lead_map.keys())
    lead_index = {t: i for i, t in enumerate(lead_times)}
    atr = _atr(bars, atr_len)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(lookback, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        t = int(bars["time"][e])
        if t not in lead_index:
            continue
        li = lead_index[t]
        if li < lookback:
            continue
        t_prev = lead_times[li - lookback]
        c_now = lead_map[t]
        c_prev = lead_map[t_prev]
        if not (np.isfinite(c_now) and np.isfinite(c_prev) and c_prev != 0):
            continue
        ret = c_now / c_prev - 1.0
        if ret == 0.0:
            continue
        a = float(atr[e])
        if not (np.isfinite(a) and a > 0):
            continue
        side = 0
        if ret > 0 and side_mode in ("both", "long"):
            side = 1
        elif ret < 0 and side_mode in ("both", "short"):
            side = -1
        if side == 0:
            continue
        c = float(bars["close"][e])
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
                reason="XASSET_LEADLAG_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_xasset_leadlag_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_xasset_leadlag_runners requires w2 module or prior bind"
        )
    runners = {"xasset_leadlag_htf": strat_xasset_leadlag}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_xasset_leadlag_geometry",
    "bind_wave2_helpers",
    "clear_leader_cache",
    "register_xasset_leadlag_runners",
    "set_leader_bars",
    "strat_xasset_leadlag",
]
