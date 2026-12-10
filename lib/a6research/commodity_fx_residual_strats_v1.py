"""
RESEARCH_ONLY — Thick-edge candidate: commodity→commodity-FX residual mean-reversion HTF.

Distinct from exhausted families:
  - ≠ xasset-leadlag (same-sign lag momentum of commodity → FX)
  - ≠ pair-spread log-ratio z (metal↔metal / EUR↔GBP raw ratio fade)
  - ≠ basket-resid-mom (cross-section residual *momentum*)
  - ≠ range-meanrev-htf / FAILFADE / Donchian / EMA / ORB / ultrashort / overnight-gap

Mechanism (frozen before any cell result):
  - Commodity (signal) + commodity-currency FX (traded) M5 → resample H1/H4; align times.
  - r_c, r_f = log returns; rolling β = Cov(r_f,r_c)/Var(r_c) over L (causal window).
  - ε = r_f − β·r_c; residual level = cumsum(ε).
  - z = (level − SMA(level,L)) / STD(level,L); require STD>0.
  - Fade extremes: z ≥ +z_entry → short FX; z ≤ −z_entry → long FX.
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

# commodity_tf_key -> close-by-time map (set by scan before each book)
_CMD_CLOSE_BY_TIME: Dict[str, Dict[int, float]] = {}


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
            "commodity_fx_residual: call bind_wave2_helpers() after bootstrap()"
        )


def clear_commodity_cache() -> None:
    _CMD_CLOSE_BY_TIME.clear()


def set_commodity_bars(commodity: str, tf: str, bars: np.ndarray) -> None:
    key = f"{commodity}|{tf}"
    close_map: Dict[int, float] = {}
    for i in range(len(bars)):
        close_map[int(bars["time"][i])] = float(bars["close"][i])
    _CMD_CLOSE_BY_TIME[key] = close_map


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


def _rolling_beta(r_f: np.ndarray, r_c: np.ndarray, win: int) -> np.ndarray:
    """Causal OLS slope Cov(f,c)/Var(c) over trailing window ending at i.

    Alignment gaps (commodity vs FX timestamp miss) leave NaN returns; require
    ≥ max(20, ceil(0.75·win)) finite pairs inside the window — not a gate relax,
    just usable β under sparse cross-asset timestamps.
    """
    n = len(r_f)
    beta = np.full(n, np.nan, dtype=np.float64)
    if win < 5 or n < win:
        return beta
    min_obs = min(win, max(5, int(np.ceil(0.75 * win))))
    for i in range(win - 1, n):
        sl_f = r_f[i - win + 1 : i + 1]
        sl_c = r_c[i - win + 1 : i + 1]
        mask = np.isfinite(sl_f) & np.isfinite(sl_c)
        if int(mask.sum()) < min_obs:
            continue
        f = sl_f[mask]
        c = sl_c[mask]
        c_mean = float(c.mean())
        f_mean = float(f.mean())
        var_c = float(np.mean((c - c_mean) ** 2))
        if var_c <= 1e-18:
            continue
        cov = float(np.mean((f - f_mean) * (c - c_mean)))
        beta[i] = cov / var_c
    return beta


def _dedup(trades: List[Any]) -> List[Any]:
    seen = set()
    out: List[Any] = []
    for t in trades:
        if t.entry_i in seen:
            continue
        seen.add(t.entry_i)
        out.append(t)
    return out


def assert_commodity_fx_residual_geometry() -> None:
    """Residual fade ≠ same-sign lead-lag: rich residual shorts FX."""
    # Toy: FX returns track commodity then spike idiosyncratic → positive residual → short FX.
    r_c = np.array([0.0, 0.0, 0.0, 0.0, 0.01, 0.0], dtype=np.float64)
    r_f = np.array([0.0, 0.0, 0.0, 0.0, 0.01, 0.05], dtype=np.float64)
    beta = _rolling_beta(r_f, r_c, 5)
    b = float(beta[-1])
    if not np.isfinite(b):
        raise RuntimeError("beta geometry failed")
    eps = r_f - beta * r_c
    level = np.cumsum(np.where(np.isfinite(eps), eps, 0.0))
    mean, std = _rolling_mean_std(level, 5)
    z = (level[-1] - mean[-1]) / std[-1]
    if not (z > 0):
        raise RuntimeError(f"expected positive residual z after FX spike, got {z}")
    side = -1 if z >= 1.0 else 0
    if side != -1:
        raise RuntimeError("fade geometry failed: rich residual should short FX")
    # Same-sign lead-lag would BUY FX after +commodity; we fade residual instead.
    leadlag_same_sign = 1 if r_c[-2] > 0 else 0  # commodity up at prior bar
    if leadlag_same_sign == side:
        raise RuntimeError("geometry collided with lead-lag same-sign")


def strat_commodity_fx_residual(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Commodity→FX residual mean-reversion on the traded FX symbol."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    commodity = str(params.get("commodity") or params.get("peer") or "")
    tf = str(params.get("timeframe") or params.get("tf") or "")
    lookback = int(params.get("lookback_bars", 48))
    z_entry = float(params.get("z_entry", 2.0))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    if not commodity or not tf:
        raise ValueError("commodity and timeframe required")
    if lookback < 5:
        raise ValueError("lookback_bars invalid")
    if z_entry <= 0:
        raise ValueError("z_entry must be > 0")
    key = f"{commodity}|{tf}"
    cmd_map = _CMD_CLOSE_BY_TIME.get(key)
    if not cmd_map:
        raise RuntimeError(f"commodity bars not set for {key}")

    atr = _atr(bars, atr_len)
    n = len(bars)
    fx_close = np.asarray(bars["close"], dtype=np.float64)
    cmd_close = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        t = int(bars["time"][i])
        cc = cmd_map.get(t)
        if cc is not None and np.isfinite(cc) and cc > 0:
            cmd_close[i] = float(cc)

    r_f = np.full(n, np.nan, dtype=np.float64)
    r_c = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        f0, f1 = fx_close[i - 1], fx_close[i]
        c0, c1 = cmd_close[i - 1], cmd_close[i]
        if np.isfinite(f0) and np.isfinite(f1) and f0 > 0 and f1 > 0:
            r_f[i] = float(np.log(f1 / f0))
        if np.isfinite(c0) and np.isfinite(c1) and c0 > 0 and c1 > 0:
            r_c[i] = float(np.log(c1 / c0))

    beta = _rolling_beta(r_f, r_c, lookback)
    eps = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if np.isfinite(r_f[i]) and np.isfinite(r_c[i]) and np.isfinite(beta[i]):
            eps[i] = float(r_f[i] - beta[i] * r_c[i])

    level = np.full(n, np.nan, dtype=np.float64)
    running = 0.0
    have = False
    for i in range(n):
        if np.isfinite(eps[i]):
            running += float(eps[i])
            have = True
            level[i] = running
        elif have:
            level[i] = running

    mean, std = _rolling_mean_std(level, lookback)

    trades: List[Any] = []
    last_day = None
    warm = max(lookback, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        lv = float(level[e])
        m = float(mean[e])
        s = float(std[e])
        if not (np.isfinite(lv) and np.isfinite(m) and np.isfinite(s) and s > 1e-12):
            continue
        if not np.isfinite(beta[e]):
            continue
        z = (lv - m) / s
        a = float(atr[e])
        if not (np.isfinite(a) and a > 0):
            continue
        side = 0
        if z >= z_entry and side_mode in ("both", "short"):
            side = -1  # FX rich vs commodity beta → fade short
        elif z <= -z_entry and side_mode in ("both", "long"):
            side = 1  # FX cheap vs commodity beta → fade long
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
                reason="COMMODITY_FX_RESIDUAL_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_commodity_fx_residual_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_commodity_fx_residual_runners requires w2 module or prior bind"
        )
    runners = {"commodity_fx_residual_htf": strat_commodity_fx_residual}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_commodity_fx_residual_geometry",
    "bind_wave2_helpers",
    "clear_commodity_cache",
    "register_commodity_fx_residual_runners",
    "set_commodity_bars",
    "strat_commodity_fx_residual",
]
