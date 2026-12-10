"""
RESEARCH_ONLY — Thick-edge candidate: FX carry with broker swap pins.

Distinct from exhausted families:
  - ≠ xasset-leadlag / pair-spread z-fade / overnight-gap
  - ≠ xs-mom-fx-daily / basket-resid-mom / range-MR / FAILFADE / ultrashort

Mechanism (frozen before any cell result):
  - Side locked by live a6cost swap_history points (carry-best side only).
  - Modes: carry_hold (daily enter carry side) / carry_trend (SMA filter with carry).
  - Multi-day HTF time_stop so overnight swap accrues; oil_mass=0.
  - ENABLE=false; no invented swap rates; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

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
            "fx_carry_swap_pinned: call bind_wave2_helpers() after bootstrap()"
        )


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


def carry_side_from_swap(swap_long: float, swap_short: float) -> int:
    """+1 long / -1 short — pick the less-punitive (higher points) side."""
    if float(swap_long) > float(swap_short):
        return 1
    if float(swap_short) > float(swap_long):
        return -1
    # Tie: prefer short (retail long usually more punitive); disclosed.
    return -1


def assert_fx_carry_geometry() -> None:
    """Carry-best side prefers credit / least debit; fade≠carry."""
    if carry_side_from_swap(-5.9, 0.0) != -1:
        raise RuntimeError("EURUSD-like pin should prefer short (0 > -5.9)")
    if carry_side_from_swap(0.0, -14.8) != 1:
        raise RuntimeError("USDJPY-like pin should prefer long (0 > -14.8)")
    if carry_side_from_swap(-1.6, -1.0) != -1:
        raise RuntimeError("GBPUSD-like pin should prefer short (-1.0 > -1.6)")


def strat_fx_carry_swap_pinned(bars: np.ndarray, params: dict[str, Any]) -> list:
    """FX carry HTF — side locked by swap pin; optional SMA trend filter."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade and _sma
    mode = str(params.get("mode") or "carry_hold")
    side = int(params.get("carry_side") or 0)
    lookback = int(params.get("lookback_bars") or 48)
    time_stop = int(params.get("time_stop_bars") or 48)
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len") or 14)
    atr_mult = float(params.get("stop_atr_mult") or 2.0)
    injected = float(params.get("stop_distance_price") or 0.0)
    if side not in (1, -1):
        raise ValueError("carry_side must be +1 or -1 from swap pin")
    if mode not in ("carry_hold", "carry_trend"):
        raise ValueError(f"unknown mode: {mode}")
    if time_stop < 2:
        raise ValueError("time_stop_bars invalid")

    atr = _atr(bars, atr_len)
    close = bars["close"].astype(np.float64)
    sma = _sma(close, lookback) if mode == "carry_trend" else None
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(lookback if mode == "carry_trend" else 1, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        a = float(atr[e])
        if not (np.isfinite(a) and a > 0):
            continue
        c = float(close[e])
        if not np.isfinite(c):
            continue
        if mode == "carry_trend":
            assert sma is not None
            m = float(sma[e])
            if not np.isfinite(m):
                continue
            # Only enter when price agrees with carry direction.
            if side > 0 and not (c > m):
                continue
            if side < 0 and not (c < m):
                continue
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
                reason="FX_CARRY_SWAP_PINNED_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_fx_carry_swap_pinned_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    w19.RUNNERS["fx_carry_swap_pinned_htf"] = strat_fx_carry_swap_pinned
    return {"runner": "fx_carry_swap_pinned_htf", "ENABLE": False}
