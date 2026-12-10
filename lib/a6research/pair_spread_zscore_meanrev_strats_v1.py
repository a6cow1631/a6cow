"""
RESEARCH_ONLY — Thick-edge candidate: pair-spread z-score mean-reversion HTF.

Distinct from exhausted families:
  - ≠ xasset-leadlag (same-sign lag momentum)
  - ≠ basket-resid-mom (cross-section residual momentum)
  - ≠ range-meanrev-htf (single-asset range MR)
  - ≠ FAILFADE / Donchian / EMA trend / ORB / xs-mom / overnight-gap / ultrashort

Mechanism (frozen before any cell result):
  - Peer + traded M5 → resample H1/H4; align on common timestamps.
  - ratio = log(close_traded / close_peer).
  - z = (ratio - SMA(ratio,L)) / STD(ratio,L); require STD>0.
  - Fade extremes: z ≥ +z_entry → short traded; z ≤ −z_entry → long traded.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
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

# peer_tf_key -> close-by-time map (set by scan before each book)
_PEER_CLOSE_BY_TIME: Dict[str, Dict[int, float]] = {}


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
            "pair_spread_zscore_meanrev: call bind_wave2_helpers() after bootstrap()"
        )


def clear_peer_cache() -> None:
    _PEER_CLOSE_BY_TIME.clear()


def set_peer_bars(peer: str, tf: str, bars: np.ndarray) -> None:
    key = f"{peer}|{tf}"
    close_map: Dict[int, float] = {}
    for i in range(len(bars)):
        close_map[int(bars["time"][i])] = float(bars["close"][i])
    _PEER_CLOSE_BY_TIME[key] = close_map


def _atr(bars: np.ndarray, atr_len: int) -> np.ndarray:
    _require_helpers()
    assert _true_range is not None and _sma is not None
    tr = _true_range(bars["high"], bars["low"], bars["close"])
    return _sma(tr, atr_len)


def _rolling_mean_std(x: np.ndarray, win: int) -> tuple[np.ndarray, np.ndarray]:
    n = len(x)
    mean = np.full(n, np.nan, dtype=np.float64)
    std = np.full(n, np.nan, dtype=np.float64)
    if win < 2 or n < win:
        return mean, std
    csum = np.cumsum(np.where(np.isfinite(x), x, 0.0))
    csum2 = np.cumsum(np.where(np.isfinite(x), x * x, 0.0))
    cnt = np.cumsum(np.isfinite(x).astype(np.float64))
    for i in range(win - 1, n):
        j = i - win
        s = csum[i] - (csum[j] if j >= 0 else 0.0)
        s2 = csum2[i] - (csum2[j] if j >= 0 else 0.0)
        c = cnt[i] - (cnt[j] if j >= 0 else 0.0)
        if c < win:
            continue
        m = s / c
        var = max(s2 / c - m * m, 0.0)
        mean[i] = m
        std[i] = float(np.sqrt(var))
    return mean, std


def _dedup(trades: List[Any]) -> List[Any]:
    seen = set()
    out: List[Any] = []
    for t in trades:
        if t.entry_i in seen:
            continue
        seen.add(t.entry_i)
        out.append(t)
    return out


def assert_pair_spread_zscore_geometry() -> None:
    """Causal z-score: uses only past ratio window; fade ≠ momentum."""
    # Toy: traded rich vs peer → z positive → short traded (fade).
    ratio = np.array([0.0, 0.0, 0.0, 0.0, 1.0], dtype=np.float64)
    mean, std = _rolling_mean_std(ratio, 4)
    z = (ratio[-1] - mean[-1]) / std[-1]
    if not (z > 0):
        raise RuntimeError(f"expected positive z for rich traded, got {z}")
    side = -1 if z >= 1.0 else 0
    if side != -1:
        raise RuntimeError("fade geometry failed: rich should short traded")


def strat_pair_spread_zscore_meanrev(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Pair-spread z-score mean-reversion on the traded symbol."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    peer = str(params.get("peer") or "")
    tf = str(params.get("timeframe") or params.get("tf") or "")
    lookback = int(params.get("lookback_bars", 48))
    z_entry = float(params.get("z_entry", 2.0))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    if not peer or not tf:
        raise ValueError("peer and timeframe required")
    if lookback < 5:
        raise ValueError("lookback_bars invalid")
    if z_entry <= 0:
        raise ValueError("z_entry must be > 0")
    key = f"{peer}|{tf}"
    peer_map = _PEER_CLOSE_BY_TIME.get(key)
    if not peer_map:
        raise RuntimeError(f"peer bars not set for {key}")

    atr = _atr(bars, atr_len)
    n = len(bars)
    ratio = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        t = int(bars["time"][i])
        pc = peer_map.get(t)
        tc = float(bars["close"][i])
        if pc is None or not (np.isfinite(pc) and np.isfinite(tc) and pc > 0 and tc > 0):
            continue
        ratio[i] = float(np.log(tc / pc))
    mean, std = _rolling_mean_std(ratio, lookback)

    trades: List[Any] = []
    last_day = None
    warm = max(lookback, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        r = float(ratio[e])
        m = float(mean[e])
        s = float(std[e])
        if not (np.isfinite(r) and np.isfinite(m) and np.isfinite(s) and s > 1e-12):
            continue
        z = (r - m) / s
        a = float(atr[e])
        if not (np.isfinite(a) and a > 0):
            continue
        side = 0
        if z >= z_entry and side_mode in ("both", "short"):
            side = -1  # traded rich → fade short
        elif z <= -z_entry and side_mode in ("both", "long"):
            side = 1  # traded cheap → fade long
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
                reason="PAIR_SPREAD_ZSCORE_MEANREV_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_pair_spread_zscore_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_pair_spread_zscore_runners requires w2 module or prior bind"
        )
    runners = {"pair_spread_zscore_meanrev_htf": strat_pair_spread_zscore_meanrev}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_pair_spread_zscore_geometry",
    "bind_wave2_helpers",
    "clear_peer_cache",
    "register_pair_spread_zscore_runners",
    "set_peer_bars",
    "strat_pair_spread_zscore_meanrev",
]
