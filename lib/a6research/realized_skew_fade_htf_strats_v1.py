"""
RESEARCH_ONLY — Thick-edge candidate: realized-skew-fade HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ MEANREV_STAT_PAUSE — ADF / Hurst / variance-ratio / KPSS / half-life /
      return-autocorr micro-layer. THIS FAMILY = third-moment asymmetry of
      completed log-returns (realized skew), then FADE the extreme.
  - ≠ CROSS_RESIDUAL_ISO_PAUSE / cross-* residual iso / paused reopen
  - ≠ pair-spread z-score (cross-book log-ratio level) — this is single-book
      rolling return-skew
  - ≠ holding-cost-wall / range-return / path-efficiency / vol-compression /
      Kaufman ER / MQ / VCB / BAR_OHLC / session-range / calendar / opening-gap /
      MP daytypes / ICT stack / ultrashort / fake leverage

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - r[i] = log(C[i] / C[i−1]) completed close-to-close return.
  - skew[i] = sample skewness of r[i−LOOK+1 … i] (m3 / m2^1.5; need LOOK≥8,
    finite, m2>0). Causal — uses only returns known at bar i close.
  - Extreme when |skew| ≥ SKEW_HI (locked a priori = 0.80).
  - SkewFade → skew≥+HI short (fade right-tail dominance); skew≤−HI long.
  - SkewWith → opposite (continue the skew extreme).
  - SkewBoth → With preferred; else Fade.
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

MODE_NAMES = ("SkewFade", "SkewWith", "SkewBoth")
# Frozen geometry (≠ ADF/Hurst/VR/KPSS/HL; ≠ autocorr fade; ≠ pair z).
SKEW_HI = 0.80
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
            "realized_skew_fade_htf: call bind_wave2_helpers() after bootstrap()"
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


def rolling_sample_skew(x: np.ndarray, win: int) -> np.ndarray:
    """Causal sample skewness m3/m2^1.5 over trailing `win` finite observations."""
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if win < 8 or n < win:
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
        m3 = float(np.mean(d * d * d))
        out[i] = m3 / (m2 ** 1.5)
    return out


def skew_side(skew: float, mode: str, skew_hi: float = SKEW_HI) -> int:
    """
    Map realized skew extreme → trade side.
    Fade: +skew → short; −skew → long. With: opposite. Both: With else Fade.
    """
    if mode not in MODE_NAMES:
        return 0
    if not (np.isfinite(skew) and np.isfinite(skew_hi) and skew_hi > 0):
        return 0
    extreme_pos = float(skew) >= float(skew_hi)
    extreme_neg = float(skew) <= -float(skew_hi)
    if not (extreme_pos or extreme_neg):
        return 0
    fade = -1 if extreme_pos else 1
    with_side = -fade
    if mode == "SkewFade":
        return fade
    if mode == "SkewWith":
        return with_side
    # SkewBoth: With preferred; else Fade (convention of InvBoth/HcwBoth)
    return with_side


def assert_realized_skew_fade_htf_geometry() -> None:
    """Toy: right-skew window → Fade shorts; With longs; Both follows With."""
    # Construct returns with positive skew: many small neg + few large pos.
    rng = np.random.default_rng(7)
    neg = rng.normal(-0.001, 0.0003, size=80)
    pos = rng.normal(0.004, 0.0005, size=16)
    r = np.concatenate([neg, pos])
    sk = rolling_sample_skew(r, 96)
    last = float(sk[-1])
    if not (np.isfinite(last) and last > 0.2):
        raise RuntimeError(f"expected positive toy skew, got {last}")
    if skew_side(last, "SkewFade", 0.20) != -1:
        raise RuntimeError("SkewFade must short positive skew")
    if skew_side(last, "SkewWith", 0.20) != 1:
        raise RuntimeError("SkewWith must long positive skew")
    if skew_side(last, "SkewBoth", 0.20) != 1:
        raise RuntimeError("SkewBoth prefers With on positive skew")
    if skew_side(0.0, "SkewFade", 0.80) != 0:
        raise RuntimeError("non-extreme must be flat")


def strat_realized_skew_fade_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Realized multi-bar return-skew extreme → fade / with / both."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "SkewFade")
    look = int(params.get("skew_look", LOOK_H1))
    skew_hi = float(params.get("skew_hi", SKEW_HI))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 8:
        raise ValueError("skew_look invalid")
    if skew_hi <= 0:
        raise ValueError("skew_hi must be > 0")

    atr = _atr(bars, atr_len)
    rets = log_returns(bars["close"])
    skew = rolling_sample_skew(rets, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        sk = float(skew[e])
        a = float(atr[e])
        if not (np.isfinite(sk) and np.isfinite(a) and a > 0):
            continue
        side = skew_side(sk, mode, skew_hi)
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
                reason="REALIZED_SKEW_FADE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_realized_skew_fade_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_realized_skew_fade_htf_runners requires w2 module or prior bind"
        )
    runners = {"realized_skew_fade_htf": strat_realized_skew_fade_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "LOOK_H1",
    "LOOK_H4",
    "MODE_NAMES",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "SKEW_HI",
    "assert_realized_skew_fade_htf_geometry",
    "bind_wave2_helpers",
    "log_returns",
    "register_realized_skew_fade_htf_runners",
    "rolling_sample_skew",
    "skew_side",
    "strat_realized_skew_fade_htf",
]
