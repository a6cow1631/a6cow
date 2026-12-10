"""
RESEARCH_ONLY — Thick-edge candidate: mid/low-freq volatility risk premium (VRP) HTF.

Distinct from exhausted families:
  - ≠ atr-expansion-breakout (trades WITH ATR percentile expansion + breakout)
  - ≠ vol-regime-gate (gates W33 FAILFADE by D1 ATR%)
  - ≠ range-meanrev-htf / FAILFADE / Donchian / EMA / ORB / ultrashort / overnight-gap
  - ≠ pair-spread / fx-carry / commodity-fx-residual / xasset-leadlag

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - r = log returns; RV_L = rolling std(r, L); RV_S = rolling std(r, max(5,⌊L/4⌋)).
  - ratio = RV_S / RV_L (short-horizon vol elevated vs long baseline).
  - When ratio ≥ ratio_entry: fade the short-window impulse
    (impulse = sum r over short window; +impulse → short; −impulse → long).
  - Narrative: harvest vol-risk premium via mean-reversion after vol spike
    (no options IV; realized-vol ratio proxy only).
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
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
            "vol_risk_premium: call bind_wave2_helpers() after bootstrap()"
        )


def _atr(bars: np.ndarray, atr_len: int) -> np.ndarray:
    _require_helpers()
    assert _true_range is not None and _sma is not None
    tr = _true_range(bars["high"], bars["low"], bars["close"])
    return _sma(tr, atr_len)


def _rolling_std(x: np.ndarray, win: int) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if win < 2 or n < win:
        return out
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
        out[i] = float(np.sqrt(var))
    return out


def _short_lookback(lookback: int) -> int:
    return max(5, int(lookback // 4))


def _dedup(trades: List[Any]) -> List[Any]:
    seen = set()
    out: List[Any] = []
    for t in trades:
        if t.entry_i in seen:
            continue
        seen.add(t.entry_i)
        out.append(t)
    return out


def assert_vol_risk_premium_geometry() -> None:
    """Vol spike + positive impulse → fade short (≠ atr-expansion breakout long)."""
    # Long near-zero noise then a short signed burst: short-window std rises.
    rng = np.random.default_rng(0)
    calm = list(rng.normal(0.0, 0.0005, size=20))
    burst = [0.03, -0.02, 0.04, -0.03, 0.05]  # high short-horizon vol, net +impulse
    r = np.array(calm + burst, dtype=np.float64)
    L = 20
    S = _short_lookback(L)  # 5
    rv_l = _rolling_std(r, L)
    rv_s = _rolling_std(r, S)
    ratio = float(rv_s[-1] / rv_l[-1])
    if not (np.isfinite(ratio) and ratio > 1.0):
        raise RuntimeError(f"expected elevated short/long RV ratio, got {ratio}")
    impulse = float(np.nansum(r[-S:]))
    if impulse <= 0:
        raise RuntimeError("expected positive impulse in toy path")
    side = -1 if impulse > 0 else 1  # fade
    if side != -1:
        raise RuntimeError("VRP fade geometry failed")
    # atr-expansion breakout would go WITH +impulse → long; we must differ.
    atr_expansion_side = 1
    if side == atr_expansion_side:
        raise RuntimeError("geometry collided with atr-expansion breakout")


def strat_vol_risk_premium(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade short-horizon vol spikes vs long RV baseline (realized VRP proxy)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    lookback = int(params.get("lookback_bars", 48))
    ratio_entry = float(params.get("ratio_entry", 1.5))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    side_mode = str(params.get("side_mode", "both"))
    if lookback < 8:
        raise ValueError("lookback_bars invalid")
    if ratio_entry <= 1.0:
        raise ValueError("ratio_entry must be > 1")
    short_L = _short_lookback(lookback)
    atr = _atr(bars, atr_len)
    n = len(bars)
    close = np.asarray(bars["close"], dtype=np.float64)
    r = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        c0, c1 = close[i - 1], close[i]
        if np.isfinite(c0) and np.isfinite(c1) and c0 > 0 and c1 > 0:
            r[i] = float(np.log(c1 / c0))
    rv_long = _rolling_std(r, lookback)
    rv_short = _rolling_std(r, short_L)

    trades: List[Any] = []
    last_day = None
    warm = max(lookback, atr_len, short_L) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        rl = float(rv_long[e])
        rs = float(rv_short[e])
        if not (np.isfinite(rl) and np.isfinite(rs) and rl > 1e-12):
            continue
        ratio = rs / rl
        if ratio < ratio_entry:
            continue
        impulse = float(np.nansum(r[e - short_L + 1 : e + 1]))
        if not np.isfinite(impulse) or abs(impulse) < 1e-15:
            continue
        a = float(atr[e])
        if not (np.isfinite(a) and a > 0):
            continue
        side = 0
        if impulse > 0 and side_mode in ("both", "short"):
            side = -1  # vol spike up-move → fade short (sell VRP)
        elif impulse < 0 and side_mode in ("both", "long"):
            side = 1  # vol spike down-move → fade long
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
                reason="VOL_RISK_PREMIUM_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_vol_risk_premium_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_vol_risk_premium_runners requires w2 module or prior bind"
        )
    runners = {"vol_risk_premium_htf": strat_vol_risk_premium}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_vol_risk_premium_geometry",
    "bind_wave2_helpers",
    "register_vol_risk_premium_runners",
    "strat_vol_risk_premium",
    "_short_lookback",
]
