"""
RESEARCH_ONLY — Thick-edge candidate: cum-delta-divergence HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ order-flow-imbalance-htf — rolling |OFI| LEVEL extreme (Σs/ΣV threshold).
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL=V/mean(V) intensity surge.
  - ≠ volume-imbalance-htf — body-gap FILL FADE geometry (no signed vol).
  - ≠ signed-jump / jump-intensity / kurtosis / skew return-moment families.
  - ≠ MEANREV_STAT_PAUSE / CROSS_RESIDUAL_ISO_PAUSE / paused reopen
  - ≠ amihud illiquidity / fake leverage / ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Per-bar signed volume s = V·(2·CLV−1) (same CLV proxy as OFI; FX tick_volume).
  - cum_delta[i] = Σ s[0…i] (causal cumulative delta).
  - Swing lookback SWING bars (exclude current for prior extreme):
      price_hh = close[i] ≥ max(close[i−SWING … i−1])
      price_ll = close[i] ≤ min(close[i−SWING … i−1])
      delta_hh = cum_delta[i] ≥ max(cum_delta[i−SWING … i−1])
      delta_ll = cum_delta[i] ≤ min(cum_delta[i−SWING … i−1])
  - Bearish divergence: price_hh ∧ ¬delta_hh → fade side = −1
  - Bullish divergence: price_ll ∧ ¬delta_ll → fade side = +1
  - DivFade → trade divergence side (fade price extreme).
  - DivWith → continue price extreme (−fade).
  - DivBoth → Fade preferred; else With.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.order_flow_imbalance_htf_strats_v1 import (
    bar_signed_volume,
    signed_volume_series,
    volume_series,
)

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("DivFade", "DivWith", "DivBoth")
SWING_H1 = 24
SWING_H4 = 12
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
            "cum_delta_divergence_htf: call bind_wave2_helpers() after bootstrap()"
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


def cumulative_delta(signed: np.ndarray) -> np.ndarray:
    s = np.asarray(signed, dtype=np.float64)
    out = np.cumsum(np.nan_to_num(s, nan=0.0))
    return out


def detect_cum_delta_divergence(
    close: float,
    prior_closes: np.ndarray,
    cum_i: float,
    prior_cums: np.ndarray,
) -> int:
    """
    Returns divergence impulse side for FADE:
      +1 = bullish div (price LL without delta LL) → fade long
      −1 = bearish div (price HH without delta HH) → fade short
       0 = none
    Prefer bearish if both (rare).
    """
    if not np.isfinite(close) or not np.isfinite(cum_i):
        return 0
    if len(prior_closes) < 2 or len(prior_cums) < 2:
        return 0
    pc = prior_closes[np.isfinite(prior_closes)]
    pd = prior_cums[np.isfinite(prior_cums)]
    if len(pc) < 2 or len(pd) < 2:
        return 0
    price_hh = float(close) >= float(np.max(pc))
    price_ll = float(close) <= float(np.min(pc))
    delta_hh = float(cum_i) >= float(np.max(pd))
    delta_ll = float(cum_i) <= float(np.min(pd))
    bear = price_hh and (not delta_hh)
    bull = price_ll and (not delta_ll)
    if bear:
        return -1
    if bull:
        return 1
    return 0


def div_side(fade_impulse: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if fade_impulse not in (-1, 1):
        return 0
    fade = int(fade_impulse)
    with_side = -fade
    if mode == "DivFade":
        return fade
    if mode == "DivWith":
        return with_side
    # DivBoth: Fade preferred
    return fade


def assert_cum_delta_divergence_htf_geometry() -> None:
    """Toy: price HH while cum_delta flat → bearish DivFade shorts."""
    # prior closes rising then new high; cum_delta stalls
    prior_c = np.array([100.0, 101.0, 102.0, 103.0])
    prior_d = np.array([10.0, 20.0, 25.0, 24.0])  # last prior not making HH with price path
    # At i: close=104 (HH) but cum=24.5 < max(prior_d)=25 → bearish
    impulse = detect_cum_delta_divergence(104.0, prior_c, 24.5, prior_d)
    if impulse != -1:
        raise RuntimeError(f"bearish div expected -1, got {impulse}")
    if div_side(impulse, "DivFade") != -1:
        raise RuntimeError("DivFade must short bearish divergence")
    if div_side(impulse, "DivWith") != 1:
        raise RuntimeError("DivWith must continue price HH (long)")
    if div_side(impulse, "DivBoth") != -1:
        raise RuntimeError("DivBoth prefers Fade")
    # Bullish: price LL without delta LL
    impulse_b = detect_cum_delta_divergence(
        99.0,
        np.array([103.0, 102.0, 101.0, 100.0]),
        -5.0,
        np.array([-1.0, -2.0, -8.0, -6.0]),
    )
    if impulse_b != 1:
        raise RuntimeError(f"bullish div expected +1, got {impulse_b}")
    # Confirmed HH with delta HH → no divergence
    none = detect_cum_delta_divergence(104.0, prior_c, 30.0, prior_d)
    if none != 0:
        raise RuntimeError("confirmed HH+deltaHH must not diverge")
    # Distinctness: uses cum_delta path vs price path — not |OFI| level
    _ = bar_signed_volume(101.0, 100.0, 101.0, 1000.0)
    if abs(cumulative_delta(np.array([1.0, -1.0, 2.0]))[-1] - 2.0) > 1e-9:
        raise RuntimeError("cum_delta sum failed")


def strat_cum_delta_divergence_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Price vs cumulative signed-volume divergence → fade / with / both."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "DivFade")
    swing = int(params.get("swing_look", SWING_H1))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if swing < 4:
        raise ValueError("swing_look invalid")

    atr = _atr(bars, atr_len)
    signed, _vol = signed_volume_series(bars)
    cum = cumulative_delta(signed)
    closes = np.asarray(bars["close"], dtype=np.float64)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(swing, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(closes[e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        prior_c = closes[e - swing : e]
        prior_d = cum[e - swing : e]
        impulse = detect_cum_delta_divergence(c, prior_c, float(cum[e]), prior_d)
        side = div_side(impulse, mode)
        if side == 0:
            continue
        stop_dist = max(atr_mult * aa, injected, 1e-12)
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
                reason="CUM_DELTA_DIVERGENCE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_cum_delta_divergence_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_cum_delta_divergence_htf_runners requires w2 module or prior bind"
        )
    runners = {"cum_delta_divergence_htf": strat_cum_delta_divergence_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "SWING_H1",
    "SWING_H4",
    "MODE_NAMES",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_cum_delta_divergence_htf_geometry",
    "bind_wave2_helpers",
    "cumulative_delta",
    "detect_cum_delta_divergence",
    "div_side",
    "register_cum_delta_divergence_htf_runners",
    "strat_cum_delta_divergence_htf",
    "volume_series",
    "signed_volume_series",
]
