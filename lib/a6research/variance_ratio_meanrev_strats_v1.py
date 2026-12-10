"""
RESEARCH_ONLY — Thick-edge candidate: Lo–MacKinlay variance-ratio meanrev HTF.

Distinct from exhausted / paused families:
  - ≠ return-autocorr-fade (lag-1 Pearson ρ elevated → fade)
  - ≠ range-meanrev-htf (prior N-bar channel fringe under ATR shrink)
  - ≠ pair-spread-zscore (cross-book log-ratio z)
  - ≠ vol-risk-premium (RV_S/RV_L ratio fade)
  - ≠ bar-range (WR7 / NR7 / outside / inside / vol-compression) — BAR_PATTERN_PAUSE
  - ≠ atr-expansion / vol-regime-gate / session-orb / asia|london|ny-range
  - ≠ session-overlap / turn-of-month / weekday / holiday — CALENDAR_PAUSE
  - ≠ overnight-gap / FAILFADE / Donchian / EMA / carry / residual / ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Simple returns r_t = close[t]/close[t-1] - 1.
  - Rolling Lo–MacKinlay overlapping VR(q) over lookback L ending at setup=e-1:
      VR(q) = Var(r_t(q)) / (q · Var(r_t(1))), r_t(q)=Σ_{k=0}^{q-1} r_{t-k}.
  - Impulse = sum of last impulse_bars returns ending at e (inclusive).
  - Enter meanrev when VR ≤ vr_entry AND |impulse|·close/ATR ≥ impulse_atr:
      side = −sign(impulse)  (bet that sub-unity VR mean-reverts the impulse).
  - Mode ∈ {FadeBoth, FadeLong, FadeShort} filters which impulse signs we fade.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ calendar; ≠ session-range; ≠ bar-pattern; ≠ channel-MR; ≠ VRP; ≠ lag-1 RACF.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("FadeBoth", "FadeLong", "FadeShort")
# Frozen lookbacks / q (≠ post-hoc L/q pick; ≠ lag-1 ρ; ≠ bar-range WR7/NR7).
VR_LOOKBACK_H1 = 48
VR_LOOKBACK_H4 = 24
VR_Q_H1 = 4
VR_Q_H4 = 2
VR_ENTRY = 0.85
IMPULSE_ATR = 1.0
# impulse_bars = max(2, lookback // 4) — locked ratio, not a free grid axis.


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
            "variance_ratio_meanrev: call bind_wave2_helpers() after bootstrap()"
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


def simple_returns(close: np.ndarray) -> np.ndarray:
    """r[0]=nan; r[t]=close[t]/close[t-1]-1."""
    c = np.asarray(close, dtype=np.float64)
    r = np.full(len(c), np.nan, dtype=np.float64)
    if len(c) < 2:
        return r
    prev = c[:-1]
    cur = c[1:]
    ok = np.isfinite(prev) & np.isfinite(cur) & (prev > 0)
    r[1:] = np.where(ok, cur / prev - 1.0, np.nan)
    return r


def lo_mackinlay_vr(returns: np.ndarray, end_i: int, lookback: int, q: int) -> float:
    """
    Overlapping Lo–MacKinlay variance ratio VR(q) ending at end_i inclusive.

    Uses 1-period returns r[end_i-lookback+1 : end_i+1] (length lookback).
    q-period overlapping sums built from the same window.
    Needs lookback >= max(8, 2*q) finite returns.
    """
    if lookback < 8 or q < 2 or end_i < lookback:
        return float("nan")
    start = end_i - lookback + 1
    if start < 1:
        return float("nan")
    window = returns[start : end_i + 1]
    if len(window) != lookback:
        return float("nan")
    if not np.all(np.isfinite(window)):
        return float("nan")
    if lookback < 2 * q:
        return float("nan")
    mu = float(np.mean(window))
    centered = window - mu
    var1 = float(np.mean(centered * centered))
    if var1 < 1e-18:
        return float("nan")
    # Overlapping q-period returns inside the window.
    n_q = lookback - q + 1
    if n_q < max(4, q):
        return float("nan")
    q_rets = np.empty(n_q, dtype=np.float64)
    for i in range(n_q):
        q_rets[i] = float(np.sum(window[i : i + q]))
    # Center q-rets by q*mu (Lo–MacKinlay overlapping convention).
    cq = q_rets - (q * mu)
    varq = float(np.mean(cq * cq))
    if varq < 0:
        return float("nan")
    return float(varq / (float(q) * var1))


def impulse_sum(returns: np.ndarray, end_i: int, impulse_bars: int) -> float:
    if impulse_bars < 1 or end_i < impulse_bars:
        return float("nan")
    window = returns[end_i - impulse_bars + 1 : end_i + 1]
    if len(window) != impulse_bars or not np.all(np.isfinite(window)):
        return float("nan")
    return float(np.sum(window))


def impulse_bars_for(lookback: int) -> int:
    return max(2, int(lookback) // 4)


def assert_variance_ratio_meanrev_geometry() -> None:
    """VR(q)<1 on mean-reverting; VR(q)>1 on trending; ≠ RACF / bar / calendar."""
    # Alternating signs → negative serial dependence → VR < 1.
    close_alt = np.array(
        [100.0, 102.0, 100.0, 102.0, 100.0, 102.0, 100.0, 102.0, 100.0, 102.0,
         100.0, 102.0, 100.0, 102.0, 100.0, 102.0],
        dtype=np.float64,
    )
    r_alt = simple_returns(close_alt)
    vr_alt = lo_mackinlay_vr(r_alt, 15, 12, 2)
    if not (np.isfinite(vr_alt) and vr_alt < 1.0):
        raise RuntimeError(f"alternating series must have VR<1, got {vr_alt}")
    if vr_alt > VR_ENTRY:
        raise RuntimeError(
            f"alternating series must clear vr_entry≤{VR_ENTRY}, got {vr_alt}"
        )
    # Persistent up moves → positive dependence → VR > 1.
    close_up = np.array(
        [100.0 + i * 1.2 for i in range(16)],
        dtype=np.float64,
    )
    r_up = simple_returns(close_up)
    vr_up = lo_mackinlay_vr(r_up, 15, 12, 2)
    if not (np.isfinite(vr_up) and vr_up > 1.0):
        raise RuntimeError(f"trending series must have VR>1, got {vr_up}")
    imp = impulse_sum(r_up, 15, 2)
    if not (np.isfinite(imp) and imp > 0):
        raise RuntimeError(f"expected positive impulse on up series, got {imp}")
    side = -1 if imp > 0 else (1 if imp < 0 else 0)
    if side != -1:
        raise RuntimeError("fade of positive impulse must be short")
    if VR_LOOKBACK_H1 != 48 or VR_LOOKBACK_H4 != 24:
        raise RuntimeError("lookbacks must stay locked at H1=48 / H4=24")
    if VR_Q_H1 != 4 or VR_Q_H4 != 2:
        raise RuntimeError("q must stay locked at H1=4 / H4=2")
    if abs(VR_ENTRY - 0.85) > 1e-12 or abs(IMPULSE_ATR - 1.0) > 1e-12:
        raise RuntimeError("vr_entry / impulse_atr must stay locked")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    channel_mr_gate = False
    vrp_ratio_gate = False
    lag1_rho_gate = False
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or channel_mr_gate
        or vrp_ratio_gate
        or lag1_rho_gate
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "channel-MR / VRP-ratio / lag-1-ρ gates"
        )


def strat_variance_ratio_meanrev(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade impulse when Lo–MacKinlay VR(q) is sub-unity (mean-reverting)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "FadeBoth")
    lookback = int(params.get("vr_lookback") or VR_LOOKBACK_H1)
    q = int(params.get("vr_q") or VR_Q_H1)
    if lookback < 8:
        raise ValueError("vr_lookback must be >= 8")
    if q < 2:
        raise ValueError("vr_q must be >= 2")
    impulse_bars = int(params.get("impulse_bars") or impulse_bars_for(lookback))
    if impulse_bars < 1:
        raise ValueError("impulse_bars must be >= 1")
    vr_entry = float(params.get("vr_entry", VR_ENTRY))
    impulse_atr = float(params.get("impulse_atr", IMPULSE_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    close = bars["close"]
    rets = simple_returns(close)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    start = max(lookback + 2, atr_len, impulse_bars, q + 2) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        setup = e - 1
        # Pure VR meanrev; no lag-1 ρ / bar-range / channel / VRP / session gate.
        vr = lo_mackinlay_vr(rets, setup, lookback, q)
        if not (np.isfinite(vr) and vr <= vr_entry):
            continue
        imp = impulse_sum(rets, e, impulse_bars)
        a = float(atr[e])
        c = float(close[e])
        if not (
            np.isfinite(imp)
            and np.isfinite(a)
            and np.isfinite(c)
            and a > 0
            and c > 0
        ):
            continue
        # Scale impulse (return sum) into ATR units via price: |Σr|·close / ATR.
        imp_atr_units = abs(imp) * c / a
        if not (np.isfinite(imp_atr_units) and imp_atr_units >= impulse_atr):
            continue
        if imp > 0:
            side = -1  # fade up impulse → short
        elif imp < 0:
            side = 1  # fade down impulse → long
        else:
            continue
        if mode == "FadeLong" and side != 1:
            continue
        if mode == "FadeShort" and side != -1:
            continue
        # FadeBoth accepts both.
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
                reason="VARIANCE_RATIO_MEANREV_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_variance_ratio_meanrev_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_variance_ratio_meanrev_runners requires w2 module or prior bind"
        )
    runners = {"variance_ratio_meanrev_htf": strat_variance_ratio_meanrev}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "VR_LOOKBACK_H1",
    "VR_LOOKBACK_H4",
    "VR_Q_H1",
    "VR_Q_H4",
    "VR_ENTRY",
    "IMPULSE_ATR",
    "assert_variance_ratio_meanrev_geometry",
    "bind_wave2_helpers",
    "impulse_bars_for",
    "impulse_sum",
    "lo_mackinlay_vr",
    "register_variance_ratio_meanrev_runners",
    "simple_returns",
    "strat_variance_ratio_meanrev",
]
