"""
RESEARCH_ONLY — Slow-trend / vol-regime independent sleeve strategies.

Distinct from exhausted families:
  - ≠ W33 FAILFADE / Seal B same-source TF lift
  - ≠ E1 H4/D1 Donchian N∈{20,55,100}
  - ≠ Wave38 W1 Donchian / D1 MA-pullback
  - ≠ Wave36 vol-gate on W33 champion trades

Mechanism (frozen before any sleeve result):
  - Resample cached M5 → H1 / H4.
  - Dual EMA trend cross (fast vs slow) with slow-EMA slope confirm.
  - Same-TF ATR percentile regime gate vs prior K bars (signal bar excluded).
  - One trade per UTC day. Stop = max(2·ATR, cost floor). Take = RR·stop.
  - Long time_stop so clock hold naturally clears the cost wall.

ENABLE=false. No OOS-driven param pick. No oil. No ultrashort.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None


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
            "slow_trend_regime: call bind_wave2_helpers() after bootstrap()"
        )


def _atr(bars: np.ndarray, atr_len: int) -> np.ndarray:
    _require_helpers()
    assert _true_range is not None and _sma is not None
    tr = _true_range(bars["high"], bars["low"], bars["close"])
    return _sma(tr, atr_len)


def _ema(arr: np.ndarray, n: int) -> np.ndarray:
    """Causal EMA; NaN until warm-up bar n-1."""
    out = np.full(len(arr), np.nan, dtype=np.float64)
    if n < 1 or len(arr) < n:
        return out
    x = np.asarray(arr, dtype=np.float64)
    alpha = 2.0 / (float(n) + 1.0)
    seed = float(np.mean(x[:n]))
    out[n - 1] = seed
    prev = seed
    for i in range(n, len(x)):
        prev = alpha * float(x[i]) + (1.0 - alpha) * prev
        out[i] = prev
    return out


def atr_percentile_prior(atr: np.ndarray, k: int) -> np.ndarray:
    """Percentile of atr[i] vs atr[i-k:i] (excludes bar i). NaN until ready."""
    n = len(atr)
    out = np.full(n, np.nan, dtype=np.float64)
    if k < 5 or n <= k:
        return out
    for i in range(k, n):
        a = float(atr[i])
        window = atr[i - k : i]
        if not np.isfinite(a) or np.any(~np.isfinite(window)):
            continue
        out[i] = float(np.mean(window <= a))
    return out


def regime_ok(pct: float, mode: str) -> bool:
    if not np.isfinite(pct):
        return False
    if mode == "high_q50":
        return pct >= 0.50
    if mode == "mid_q20_80":
        return 0.20 <= pct <= 0.80
    raise ValueError(f"unknown regime mode {mode}")


def _dedup(trades: List[Any]) -> List[Any]:
    seen = set()
    out: List[Any] = []
    for t in trades:
        if t.entry_i in seen:
            continue
        seen.add(t.entry_i)
        out.append(t)
    return out


def assert_slow_trend_regime_geometry() -> None:
    # EMA seed = mean of first n; after warm-up reacts to last print.
    x = np.array([1.0, 1.0, 1.0, 1.0, 5.0], dtype=np.float64)
    e = _ema(x, 4)
    if not np.isnan(e[2]):
        raise RuntimeError("EMA warm-up failed")
    if abs(float(e[3]) - 1.0) > 1e-9:
        raise RuntimeError(f"EMA seed mismatch {e[3]}")
    if not (float(e[4]) > 1.0):
        raise RuntimeError("EMA did not rise on spike")
    # ATR pct: constant window → mid; spike at end → high.
    atr = np.array([1.0, 1.0, 1.0, 1.0, 1.0, 3.0], dtype=np.float64)
    pct = atr_percentile_prior(atr, 4)
    if abs(float(pct[5]) - 1.0) > 1e-9:
        raise RuntimeError(f"ATR pct spike mismatch {pct[5]}")
    if not regime_ok(0.6, "high_q50"):
        raise RuntimeError("high_q50 regime failed")
    if regime_ok(0.1, "mid_q20_80"):
        raise RuntimeError("mid_q20_80 should reject low pct")


def strat_ema_trend_vol_regime(bars: np.ndarray, params: dict[str, Any]) -> list:
    """EMA cross + slope + ATR-percentile regime; mid/low-frequency hold."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    fast_n = int(params.get("ema_fast", 20))
    slow_n = int(params.get("ema_slow", 50))
    atr_len = int(params.get("atr_len", 14))
    k_bars = int(params.get("regime_k_bars", 100))
    mode = str(params.get("regime_mode", "high_q50"))
    time_stop = int(params.get("time_stop_bars", 72))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    if fast_n < 2 or slow_n <= fast_n:
        raise ValueError("ema_fast/ema_slow invalid")
    atr = _atr(bars, atr_len)
    fast = _ema(bars["close"].astype(np.float64), fast_n)
    slow = _ema(bars["close"].astype(np.float64), slow_n)
    pct = atr_percentile_prior(atr, k_bars)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(slow_n, atr_len, k_bars) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        f = float(fast[e])
        f_prev = float(fast[e - 1])
        s = float(slow[e])
        s_prev = float(slow[e - 1])
        a = float(atr[e])
        p = float(pct[e])
        if not (
            np.isfinite(f)
            and np.isfinite(f_prev)
            and np.isfinite(s)
            and np.isfinite(s_prev)
            and np.isfinite(a)
            and a > 0
        ):
            continue
        if not regime_ok(p, mode):
            continue
        slope_up = s > s_prev
        slope_dn = s < s_prev
        cross_up = f_prev <= s_prev and f > s
        cross_dn = f_prev >= s_prev and f < s
        side = 0
        if side_mode in ("both", "long") and cross_up and slope_up:
            side = 1
        elif side_mode in ("both", "short") and cross_dn and slope_dn:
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
                reason="EMA_TREND_VOL_REGIME",
            )
        )
        last_day = day
    return _dedup(trades)


def register_slow_trend_regime_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_slow_trend_regime_runners requires w2 module or prior bind"
        )
    runners = {"ema_trend_vol_regime": strat_ema_trend_vol_regime}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_slow_trend_regime_geometry",
    "atr_percentile_prior",
    "bind_wave2_helpers",
    "register_slow_trend_regime_runners",
    "regime_ok",
    "strat_ema_trend_vol_regime",
]
