"""
RESEARCH_ONLY — Thick-edge candidate: realized-kurtosis-crush HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ realized-skew-fade-htf — third-moment asymmetry; THIS FAMILY = fourth-moment
      excess kurtosis of completed log-returns, then CRUSH (normalize) the fat-tail
      extreme using recent return sign for direction.
  - ≠ MEANREV_STAT_PAUSE — ADF / Hurst / variance-ratio / KPSS / half-life /
      return-autocorr micro-layer (no unit-root / long-memory / VR statistic).
  - ≠ CROSS_RESIDUAL_ISO_PAUSE / cross-* residual iso / paused reopen
  - ≠ pair-spread z-score / holding-cost-wall / range-return / path-efficiency /
      vol-compression / Kaufman ER / MQ / VCB / BAR_OHLC / session-range /
      calendar / opening-gap / MP daytypes / ICT stack / ultrashort / fake leverage

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - r[i] = log(C[i] / C[i−1]) completed close-to-close return.
  - excess_kurt[i] = m4/m2^2 − 3 of r[i−LOOK+1 … i] (need LOOK≥12, finite, m2>0).
    Causal — uses only returns known at bar i close.
  - Extreme when excess_kurt ≥ KURT_HI (locked a priori = 2.00).
  - Direction d = sign(r[i]); flat if r[i]==0.
  - KurtCrush → fade recent return after fat-tail extreme (−d).
  - KurtWith → continue recent return after fat-tail extreme (+d).
  - KurtBoth → With preferred; else Crush.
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

MODE_NAMES = ("KurtCrush", "KurtWith", "KurtBoth")
# Frozen geometry (≠ skew; ≠ ADF/Hurst/VR/KPSS/HL; ≠ autocorr fade; ≠ pair z).
KURT_HI = 2.00
LOOK_H1 = 96  # ≈4 UTC days of H1 closes
LOOK_H4 = 40  # ≈6.7 trading days of H4 closes
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18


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
            "realized_kurtosis_crush_htf: call bind_wave2_helpers() after bootstrap()"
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


def log_returns(close: np.ndarray) -> np.ndarray:
    c = np.asarray(close, dtype=np.float64)
    out = np.full(len(c), np.nan, dtype=np.float64)
    if len(c) < 2:
        return out
    prev = c[:-1]
    cur = c[1:]
    ok = np.isfinite(prev) & np.isfinite(cur) & (prev > 0) & (cur > 0)
    out[1:][ok] = np.log(cur[ok] / prev[ok])
    return out


def rolling_excess_kurtosis(x: np.ndarray, win: int) -> np.ndarray:
    """Causal sample excess kurtosis m4/m2^2 − 3 over trailing `win` finites."""
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if win < 12 or n < win:
        return out
    for i in range(win - 1, n):
        w = x[i - win + 1 : i + 1]
        ok = np.isfinite(w)
        if int(ok.sum()) < win:
            continue
        v = w[ok]
        m = float(v.mean())
        d = v - m
        m2 = float(np.mean(d * d))
        if m2 <= 1e-18:
            continue
        m4 = float(np.mean(d * d * d * d))
        out[i] = m4 / (m2 * m2) - 3.0
    return out


def kurt_side(
    excess_kurt: float,
    last_ret: float,
    mode: str,
    kurt_hi: float = KURT_HI,
) -> int:
    """
    Map excess-kurtosis extreme + last return sign → trade side.
    Crush: fade last return. With: continue. Both: With else Crush.
    """
    if mode not in MODE_NAMES:
        return 0
    if not (
        np.isfinite(excess_kurt)
        and np.isfinite(kurt_hi)
        and kurt_hi > 0
        and np.isfinite(last_ret)
    ):
        return 0
    if float(excess_kurt) < float(kurt_hi):
        return 0
    if last_ret > 0:
        d = 1
    elif last_ret < 0:
        d = -1
    else:
        return 0
    crush = -d
    with_side = d
    if mode == "KurtCrush":
        return crush
    if mode == "KurtWith":
        return with_side
    # KurtBoth: With preferred; else Crush
    return with_side


def assert_realized_kurtosis_crush_htf_geometry() -> None:
    """Toy: fat-tail window → Crush fades last return; With follows; Both→With."""
    rng = np.random.default_rng(11)
    body = rng.normal(0.0, 0.0004, size=88)
    # Inject extreme outliers to lift excess kurtosis
    spikes = np.array([0.012, -0.011, 0.010, -0.009, 0.008, -0.007, 0.006, -0.005])
    r = np.concatenate([body, spikes])
    ek = rolling_excess_kurtosis(r, 96)
    last_k = float(ek[-1])
    if not (np.isfinite(last_k) and last_k > 1.0):
        raise RuntimeError(f"expected high toy excess kurtosis, got {last_k}")
    last_r = float(r[-1])
    if kurt_side(last_k, last_r, "KurtCrush", 1.0) != (-1 if last_r > 0 else 1):
        raise RuntimeError("KurtCrush must fade last return under high kurtosis")
    if kurt_side(last_k, last_r, "KurtWith", 1.0) != (1 if last_r > 0 else -1):
        raise RuntimeError("KurtWith must follow last return under high kurtosis")
    if kurt_side(last_k, last_r, "KurtBoth", 1.0) != (1 if last_r > 0 else -1):
        raise RuntimeError("KurtBoth prefers With under high kurtosis")
    if kurt_side(0.0, 0.001, "KurtCrush", 2.0) != 0:
        raise RuntimeError("non-extreme must be flat")
    if kurt_side(3.0, 0.0, "KurtCrush", 2.0) != 0:
        raise RuntimeError("zero last return must be flat")


def strat_realized_kurtosis_crush_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Realized multi-bar excess-kurtosis extreme → crush / with / both."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "KurtCrush")
    look = int(params.get("kurt_look", LOOK_H1))
    kurt_hi = float(params.get("kurt_hi", KURT_HI))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 12:
        raise ValueError("kurt_look invalid")
    if kurt_hi <= 0:
        raise ValueError("kurt_hi must be > 0")

    atr = _atr(bars, atr_len)
    rets = log_returns(bars["close"])
    ek = rolling_excess_kurtosis(rets, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        k = float(ek[e])
        lr = float(rets[e])
        a = float(atr[e])
        if not (np.isfinite(k) and np.isfinite(lr) and np.isfinite(a) and a > 0):
            continue
        side = kurt_side(k, lr, mode, kurt_hi)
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
                reason="REALIZED_KURTOSIS_CRUSH_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_realized_kurtosis_crush_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_realized_kurtosis_crush_htf_runners requires w2 module or prior bind"
        )
    runners = {"realized_kurtosis_crush_htf": strat_realized_kurtosis_crush_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "LOOK_H1",
    "LOOK_H4",
    "MODE_NAMES",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "KURT_HI",
    "assert_realized_kurtosis_crush_htf_geometry",
    "bind_wave2_helpers",
    "log_returns",
    "register_realized_kurtosis_crush_htf_runners",
    "rolling_excess_kurtosis",
    "kurt_side",
    "strat_realized_kurtosis_crush_htf",
]
