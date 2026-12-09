"""
RESEARCH_ONLY — Wave36 Family E: session-ORB continuation on H1/H4.

Mechanism (frozen before any Family E result):
  - Resample cached M5 into H1 or H4. No broker fetch. No oil symbols.
  - Build opening range from first `orb_bars` bars whose UTC hour ∈ orb_hours.
  - During entry_hours same UTC day: break OR high → long; OR low → short.
  - One trade per UTC day. Stop = max(OR width, injected cost floor, 0.5*ATR).
  - Take = RR * stop. Time stop in bars of that timeframe.

ENABLE=false. Does not read OOS to pick session, TF, k, or orb_bars.
Reuses the wave25 ORB geometry with HTF-appropriate hour packs.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

_Trade = None
_hour_utc: Optional[Callable] = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _hour_utc, _simulate_exits, _sma, _true_range, _ymd_utc
    _Trade = w2.Trade
    _hour_utc = w2._hour_utc
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc


def _require_helpers() -> None:
    if _simulate_exits is None or _hour_utc is None or _sma is None or _ymd_utc is None:
        raise RuntimeError("wave35 session-orb-htf: call bind_wave2_helpers() after bootstrap()")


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


def assert_session_orb_htf_geometry() -> None:
    packs = {
        "london_h1": {"orb_hours": [7], "entry_hours": [8, 9, 10, 11, 12]},
        "ny_h1": {"orb_hours": [13], "entry_hours": [14, 15, 16, 17, 18]},
        "asia_h1": {"orb_hours": [0], "entry_hours": [1, 2, 3, 4, 5]},
        "london_h4": {"orb_hours": [8], "entry_hours": [12, 16]},
        "ny_h4": {"orb_hours": [12], "entry_hours": [16, 20]},
        "asia_h4": {"orb_hours": [0], "entry_hours": [4, 8]},
    }
    for name, p in packs.items():
        if not p["orb_hours"] or not p["entry_hours"]:
            raise RuntimeError(f"empty hour pack {name}")
        # Non-asia packs: entry hours must start after orb open hour.
        if name.startswith("asia"):
            continue
        if min(p["entry_hours"]) <= max(p["orb_hours"]):
            raise RuntimeError(f"entry not after orb for {name}")


def strat_session_orb_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """HTF session opening-range breakout continuation."""
    _require_helpers()
    assert _hour_utc and _ymd_utc and _simulate_exits and _Trade
    k = float(params.get("k_beyond_atr", 0.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    time_stop = int(params.get("time_stop_bars", 12))
    atr_len = int(params.get("atr_len", 14))
    rr = float(params.get("rr_overlay") or 2.0)
    side_mode = str(params.get("side_mode", "both"))
    orb_hours = list(params.get("orb_hours") or [7])
    entry_hours = list(params.get("entry_hours") or [8, 9, 10, 11])
    orb_bars = int(params.get("orb_bars", 1))
    atr = _atr(bars, atr_len)
    n = len(bars)
    trades: List[Any] = []
    i = atr_len + 2
    while i < n - 2:
        day = _ymd_utc(int(bars["time"][i]))
        or_idx: List[int] = []
        j = i
        while j < n and _ymd_utc(int(bars["time"][j])) == day:
            h = _hour_utc(int(bars["time"][j]))
            if h in orb_hours and len(or_idx) < orb_bars:
                or_idx.append(j)
            j += 1
        if len(or_idx) < max(1, orb_bars // 2):
            i = j if j > i else i + 1
            continue
        or_hi = float(np.max(bars["high"][or_idx]))
        or_lo = float(np.min(bars["low"][or_idx]))
        or_w = max(or_hi - or_lo, 1e-12)
        traded = False
        start_e = or_idx[-1] + 1
        end_e = j
        for e in range(start_e, end_e):
            if traded:
                break
            h = _hour_utc(int(bars["time"][e]))
            if h not in entry_hours:
                continue
            a = float(atr[e]) if np.isfinite(atr[e]) else or_w
            pad = k * a
            hi = float(bars["high"][e])
            lo = float(bars["low"][e])
            c = float(bars["close"][e])
            side = 0
            entry = c
            if side_mode in ("both", "long") and hi > or_hi + pad:
                side = 1
                entry = max(c, or_hi + pad)
            elif side_mode in ("both", "short") and lo < or_lo - pad:
                side = -1
                entry = min(c, or_lo - pad)
            if side == 0:
                continue
            stop_dist = max(injected, or_w, a * 0.5, 1e-12)
            take_dist = stop_dist * rr
            sim = _simulate_exits(
                bars, e, side, float(entry), float(stop_dist), float(take_dist), time_stop, n - 1
            )
            trade = _Trade(
                entry_i=sim.entry_i,
                exit_i=sim.exit_i,
                side=sim.side,
                entry_px=sim.entry_px,
                exit_px=sim.exit_px,
                stop_distance=sim.stop_distance,
                take_distance=sim.take_distance,
                reason="SESSION_ORB_HTF",
            )
            trades.append(trade)
            traded = True
        i = j if j > i else i + 1
    return _dedup(trades)


def register_wave35_orb_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError("register_wave35_orb_htf_runners requires w2 module or prior bind")
    runners = {"session_orb_htf": strat_session_orb_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "assert_session_orb_htf_geometry",
    "bind_wave2_helpers",
    "register_wave35_orb_htf_runners",
    "strat_session_orb_htf",
]
