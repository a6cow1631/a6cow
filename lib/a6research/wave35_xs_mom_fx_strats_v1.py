"""
RESEARCH_ONLY — Wave35 E3 FX daily cross-sectional momentum helpers.

Mechanism (frozen before any E3 result):
  - Resample cached M5 → D1 closes for a locked G10 FX basket.
  - Each UTC day: rank by past L-day simple return; long top-k, short bottom-k.
  - Equal risk weight across 2k legs; hold one D1 bar; cost per leg ×1.5 stress.
  - Risk unit = D1 ATR(14) at signal bar (R-unit aligned with stop-based lines).
  - Portfolio day R = mean of leg net R. No per-symbol WF runner.

ENABLE=false. This file does not read OOS results to pick L or k.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np

_sma = None
_true_range = None


def bind_wave2_helpers(w2: Any) -> None:
    global _sma, _true_range
    _sma = w2._sma
    _true_range = w2._true_range


def _require_helpers() -> None:
    if _sma is None or _true_range is None:
        raise RuntimeError("wave35 xs-mom: call bind_wave2_helpers() after bootstrap()")


def atr_series(bars: np.ndarray, atr_len: int = 14) -> np.ndarray:
    _require_helpers()
    assert _true_range is not None and _sma is not None
    tr = _true_range(bars["high"], bars["low"], bars["close"])
    return _sma(tr, atr_len)


def day_key(ts: int) -> int:
    return int(ts) // 86400


def assert_xs_mom_geometry() -> None:
    """Tiny look-ahead / ranking sanity checks (no market data)."""
    closes = np.array(
        [
            [1.0, 1.0, 1.0, 1.0],
            [1.1, 1.0, 0.9, 1.05],
            [1.2, 0.95, 0.85, 1.10],
            [1.3, 0.90, 0.80, 1.00],
            [1.4, 0.85, 0.75, 0.95],
        ],
        dtype=np.float64,
    )
    # L=2 ranking at t=3 uses closes[3]/closes[1]
    mom = closes[3] / closes[1] - 1.0
    order = np.argsort(mom)  # ascending
    # mom ≈ [0.1818, -0.10, -0.111, -0.0476] → bottom = idx2, top = idx0
    if int(order[-1]) != 0 or int(order[0]) != 2:
        raise RuntimeError(f"xs-mom ranking mismatch order={order.tolist()} mom={mom.tolist()}")
    # Forward return uses closes[4]/closes[3] — must not leak into ranking.
    fwd = closes[4] / closes[3] - 1.0
    if abs(float(fwd[0]) - (1.4 / 1.3 - 1.0)) > 1e-12:
        raise RuntimeError("xs-mom forward return mismatch")


def build_aligned_panel(
    series: Dict[str, Dict[str, np.ndarray]],
    *,
    atr_len: int = 14,
) -> Dict[str, Any]:
    """Align D1 closes/ATR on intersection of UTC day keys."""
    if not series:
        raise ValueError("empty series")
    day_sets = []
    for sym, pack in series.items():
        times = np.asarray(pack["time"], dtype=np.int64)
        closes = np.asarray(pack["close"], dtype=np.float64)
        atr = np.asarray(pack["atr"], dtype=np.float64)
        if len(times) != len(closes) or len(times) != len(atr):
            raise ValueError(f"{sym}: time/close/atr length mismatch")
        day_sets.append(set(day_key(int(t)) for t in times.tolist()))
    common = sorted(set.intersection(*day_sets))
    if not common:
        raise RuntimeError("no common D1 days across FX basket")
    symbols = sorted(series.keys())
    n = len(common)
    m = len(symbols)
    close_mat = np.full((n, m), np.nan, dtype=np.float64)
    atr_mat = np.full((n, m), np.nan, dtype=np.float64)
    for j, sym in enumerate(symbols):
        pack = series[sym]
        by_day = {
            day_key(int(t)): (float(c), float(a))
            for t, c, a in zip(pack["time"], pack["close"], pack["atr"])
        }
        for i, d in enumerate(common):
            c, a = by_day[d]
            close_mat[i, j] = c
            atr_mat[i, j] = a
    return {
        "symbols": symbols,
        "days": np.asarray(common, dtype=np.int64),
        "close": close_mat,
        "atr": atr_mat,
        "atr_len": int(atr_len),
        "n_days": n,
        "n_symbols": m,
    }


def xs_mom_daily_r(
    panel: Dict[str, Any],
    *,
    lookback: int,
    top_k: int,
    cost_rt_by_symbol: Dict[str, float],
) -> Dict[str, Any]:
    """Cross-sectional momentum portfolio daily net R series.

    Signal at day t close; PnL from t→t+1 close. Ranking uses past L returns ending at t.
    Equal risk across 2k legs. Cost subtracted in R = cost_rt / ATR[t].
    """
    L = int(lookback)
    k = int(top_k)
    if L < 1:
        raise ValueError("lookback must be >= 1")
    if k < 1:
        raise ValueError("top_k must be >= 1")
    symbols: List[str] = list(panel["symbols"])
    close = np.asarray(panel["close"], dtype=np.float64)
    atr = np.asarray(panel["atr"], dtype=np.float64)
    days = np.asarray(panel["days"], dtype=np.int64)
    n, m = close.shape
    if k * 2 > m:
        raise ValueError(f"top_k={k} needs at least {2*k} symbols, have {m}")
    costs = np.asarray([float(cost_rt_by_symbol[s]) for s in symbols], dtype=np.float64)

    daily_r: List[float] = []
    daily_days: List[int] = []
    daily_gross: List[float] = []
    daily_cost_r: List[float] = []
    n_legs = 2 * k
    w = 1.0 / float(n_legs)

    # Need L history + forward day; ATR must be finite on signal bar.
    for t in range(L, n - 1):
        atr_row = atr[t]
        if not np.all(np.isfinite(atr_row)) or np.any(atr_row <= 0):
            continue
        base = close[t - L]
        px = close[t]
        if not np.all(np.isfinite(base)) or not np.all(np.isfinite(px)):
            continue
        if np.any(base <= 0) or np.any(px <= 0):
            continue
        mom = px / base - 1.0
        order = np.argsort(mom)  # ascending: losers first
        shorts = order[:k]
        longs = order[-k:][::-1]  # strongest first
        nxt = close[t + 1]
        if not np.all(np.isfinite(nxt[list(longs) + list(shorts)])):
            continue
        gross = 0.0
        cost_r = 0.0
        for j in longs:
            gross += w * ((nxt[j] - px[j]) / atr_row[j])
            cost_r += w * (costs[j] / atr_row[j])
        for j in shorts:
            gross += w * ((px[j] - nxt[j]) / atr_row[j])
            cost_r += w * (costs[j] / atr_row[j])
        daily_gross.append(float(gross))
        daily_cost_r.append(float(cost_r))
        daily_r.append(float(gross - cost_r))
        daily_days.append(int(days[t + 1]))  # PnL day (exit)

    arr = np.asarray(daily_r, dtype=np.float64)
    return {
        "lookback": L,
        "top_k": k,
        "symbols": symbols,
        "n_portfolio_days": int(len(arr)),
        "daily_r_net": arr,
        "daily_r_gross": np.asarray(daily_gross, dtype=np.float64),
        "daily_cost_r": np.asarray(daily_cost_r, dtype=np.float64),
        "pnl_days": np.asarray(daily_days, dtype=np.int64),
        "weight_per_leg": w,
        "n_legs": n_legs,
    }


def calendar_split_means(
    daily_r: np.ndarray,
    *,
    is_frac: float = 2.0 / 3.0,
) -> Dict[str, Any]:
    """Split portfolio day R by calendar order; e_r = mean daily net R."""
    arr = np.asarray(daily_r, dtype=np.float64)
    n = int(len(arr))
    if n < 2:
        return {
            "n_total": n,
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "is_frac": float(is_frac),
            "cut": 0,
        }
    cut = int(np.floor(n * float(is_frac)))
    cut = min(max(cut, 1), n - 1)
    is_r = arr[:cut]
    oos_r = arr[cut:]
    return {
        "n_total": n,
        "n_is": int(len(is_r)),
        "n_oos": int(len(oos_r)),
        "e_r_is": float(np.mean(is_r)),
        "e_r_oos": float(np.mean(oos_r)),
        "is_frac": float(is_frac),
        "cut": cut,
        "e_r_full": float(np.mean(arr)),
    }


__all__ = [
    "assert_xs_mom_geometry",
    "atr_series",
    "bind_wave2_helpers",
    "build_aligned_panel",
    "calendar_split_means",
    "day_key",
    "xs_mom_daily_r",
]
