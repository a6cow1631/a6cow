"""
RESEARCH_ONLY — Wave37 Family I: mixed-basket residual momentum (≠ E3 pure FX xs-mom).

Mechanism (frozen before any Family I result):
  - Basket = FX + indices + metals (non-oil), D1 from cached M5.
  - Each day: L-day simple return per name; basket = equal-weight mean return.
  - Residual = asset_ret − basket_ret. Rank residuals; long top-k, short bottom-k.
  - Equal risk across 2k legs; hold 1 D1 bar; cost per leg ×1.5 stress / ATR.
  - Distinct from E3 which ranks raw returns on FX-only basket.

ENABLE=false. Does not read OOS to pick L or k.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

import numpy as np

_sma = None
_true_range = None


def bind_wave2_helpers(w2: Any) -> None:
    global _sma, _true_range
    _sma = w2._sma
    _true_range = w2._true_range


def _require_helpers() -> None:
    if _sma is None or _true_range is None:
        raise RuntimeError("wave37 basket-resid-mom: call bind_wave2_helpers() after bootstrap()")


def atr_series(bars: np.ndarray, atr_len: int = 14) -> np.ndarray:
    _require_helpers()
    assert _true_range is not None and _sma is not None
    tr = _true_range(bars["high"], bars["low"], bars["close"])
    return _sma(tr, atr_len)


def day_key(ts: int) -> int:
    return int(ts) // 86400


def assert_basket_resid_mom_geometry() -> None:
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
    mom = closes[3] / closes[1] - 1.0
    basket = float(np.mean(mom))
    resid = mom - basket
    order = np.argsort(resid)
    # Strongest residual should still be idx0 in this toy panel.
    if int(order[-1]) != 0:
        raise RuntimeError(f"resid ranking mismatch order={order.tolist()} resid={resid.tolist()}")
    fwd = closes[4] / closes[3] - 1.0
    if abs(float(fwd[0]) - (1.4 / 1.3 - 1.0)) > 1e-12:
        raise RuntimeError("resid forward return mismatch")


def build_aligned_panel(
    series: Dict[str, Dict[str, np.ndarray]],
    *,
    atr_len: int = 14,
) -> Dict[str, Any]:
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
        raise RuntimeError("no common D1 days across basket")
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


def basket_resid_mom_daily_r(
    panel: Dict[str, Any],
    *,
    lookback: int,
    top_k: int,
    cost_rt_by_symbol: Dict[str, float],
) -> Dict[str, Any]:
    """Residual-vs-basket momentum portfolio daily net R.

    Signal at day t close; PnL t→t+1. Ranking uses residual of L-day returns vs
    equal-weight basket mean (not raw cross-section like E3).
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
        raise ValueError(f"top_k={k} needs at least {2 * k} symbols, have {m}")
    costs = np.asarray([float(cost_rt_by_symbol[s]) for s in symbols], dtype=np.float64)

    daily_r: List[float] = []
    daily_days: List[int] = []
    daily_gross: List[float] = []
    daily_cost_r: List[float] = []
    n_legs = 2 * k
    w = 1.0 / float(n_legs)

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
        basket = float(np.mean(mom))
        resid = mom - basket
        order = np.argsort(resid)  # ascending residuals
        shorts = order[:k]
        longs = order[-k:][::-1]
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
        daily_days.append(int(days[t + 1]))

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
        "signal": "residual_vs_equal_weight_basket",
    }


def calendar_split_means(
    daily_r: np.ndarray,
    *,
    is_frac: float = 2.0 / 3.0,
) -> Dict[str, Any]:
    arr = np.asarray(daily_r, dtype=np.float64)
    n = int(len(arr))
    if n == 0:
        return {
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "cut": 0,
        }
    cut = int(max(1, min(n - 1, round(n * float(is_frac)))))
    is_part = arr[:cut]
    oos_part = arr[cut:]
    return {
        "n_is": int(len(is_part)),
        "n_oos": int(len(oos_part)),
        "e_r_is": float(np.mean(is_part)) if len(is_part) else 0.0,
        "e_r_oos": float(np.mean(oos_part)) if len(oos_part) else 0.0,
        "cut": cut,
    }


__all__ = [
    "assert_basket_resid_mom_geometry",
    "atr_series",
    "basket_resid_mom_daily_r",
    "bind_wave2_helpers",
    "build_aligned_panel",
    "calendar_split_means",
    "day_key",
]
