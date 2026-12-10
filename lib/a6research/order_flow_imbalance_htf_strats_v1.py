"""
RESEARCH_ONLY — Thick-edge candidate: order-flow-imbalance HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL=V/mean(V) intensity surge.
  - ≠ volume-imbalance-htf — body-gap FILL FADE geometry (open vs prior close; no signed vol).
  - ≠ signed-jump-asymmetry-htf — SIGNED jump-member Σr/Σ|r| (return-based).
  - ≠ jump-intensity-decay-htf — UNSIGNED jump-intensity FRACTION of |r|.
  - ≠ realized-kurtosis-crush-htf — fourth-moment excess kurtosis of returns.
  - ≠ realized-skew-fade-htf — third-moment skew of returns.
  - ≠ MEANREV_STAT_PAUSE — ADF / Hurst / VR / KPSS / half-life / autocorr.
  - ≠ CROSS_RESIDUAL_ISO_PAUSE / cross-* residual iso / paused reopen
  - ≠ pair-spread z-score / holding-cost-wall / range-return / path-efficiency /
      vol-compression / Kaufman ER / MQ / VCB / BAR_OHLC / session-range /
      calendar / opening-gap / MP daytypes / ICT stack / ultrashort / fake leverage

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Volume proxy = tick_volume (summed under resample; FX-safe).
  - Per-bar signed volume (CLV order-flow proxy):
      range = high−low; if range≤0 → s=0
      else s = V · (2·(close−low)/range − 1) ∈ [−V, +V]
  - Rolling OFI ratio over LOOK prior+current bars:
      OFI[i] = Σs[i−LOOK+1 … i] / ΣV[i−LOOK+1 … i]  ∈ [−1, +1]
  - Extreme when |OFI| ≥ OFI_HI (locked a priori = 0.40).
  - Direction d = sign(OFI); require finite OFI and |OFI|≥OFI_HI.
  - OfiWith → continue imbalance (+d).
  - OfiFade → fade imbalance (−d).
  - OfiBoth → With preferred; else Fade.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("OfiWith", "OfiFade", "OfiBoth")
# Frozen geometry (≠ RVOL unsigned; ≠ body-gap VI; ≠ jump / skew / kurtosis).
OFI_HI = 0.40
LOOK_H1 = 48  # ≈2 UTC days of H1 (local order-flow window)
LOOK_H4 = 24  # ≈4 trading days of H4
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
            "order_flow_imbalance_htf: call bind_wave2_helpers() after bootstrap()"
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


def volume_series(bars: np.ndarray) -> np.ndarray:
    """Prefer tick_volume; fall back to real_volume if tick is all zero."""
    tick = np.asarray(bars["tick_volume"], dtype=np.float64)
    if np.nanmax(tick) > 0:
        return tick
    return np.asarray(bars["real_volume"], dtype=np.float64)


def bar_signed_volume(
    high: float,
    low: float,
    close: float,
    vol: float,
) -> float:
    """
    CLV signed-volume order-flow proxy for one bar.
    Distinct from unsigned RVOL and from body-gap volume-imbalance (no volume).
    """
    if not all(np.isfinite(x) for x in (high, low, close, vol)):
        return 0.0
    if float(vol) < 0:
        return 0.0
    rng = float(high) - float(low)
    if rng <= 1e-12:
        return 0.0
    clv = (float(close) - float(low)) / rng  # ∈ [0,1] for close in [low,high]
    # signed fraction ∈ [-1,+1]
    signed_frac = 2.0 * clv - 1.0
    return float(vol) * float(signed_frac)


def rolling_ofi_ratio(
    signed: np.ndarray,
    vol: np.ndarray,
    win: int,
) -> np.ndarray:
    """
    Causal OFI[i] = Σ signed[i−win+1 … i] / Σ vol[i−win+1 … i].
    Uses inclusive current bar (standard rolling imbalance).
    """
    n = len(vol)
    out = np.full(n, np.nan, dtype=np.float64)
    if win < 4 or n < win:
        return out
    for i in range(win - 1, n):
        s = signed[i - win + 1 : i + 1]
        v = vol[i - win + 1 : i + 1]
        ok = np.isfinite(s) & np.isfinite(v) & (v >= 0)
        if int(ok.sum()) < win:
            continue
        vsum = float(np.sum(v[ok]))
        if vsum <= 1e-12:
            continue
        out[i] = float(np.sum(s[ok])) / vsum
    return out


def ofi_direction(ofi: float) -> int:
    if not np.isfinite(ofi):
        return 0
    if ofi > 0:
        return 1
    if ofi < 0:
        return -1
    return 0


def ofi_side(
    ofi: float,
    mode: str,
    ofi_hi: float = OFI_HI,
) -> int:
    """Map extreme order-flow imbalance → trade side."""
    if mode not in MODE_NAMES:
        return 0
    if not (np.isfinite(ofi) and np.isfinite(ofi_hi) and ofi_hi > 0):
        return 0
    if abs(float(ofi)) < float(ofi_hi):
        return 0
    d = ofi_direction(ofi)
    if d == 0:
        return 0
    fade = -d
    with_side = d
    if mode == "OfiFade":
        return fade
    if mode == "OfiWith":
        return with_side
    # OfiBoth: With preferred
    return with_side


def assert_order_flow_imbalance_htf_geometry() -> None:
    """Toy: strong buy-pressure bars → OFI≥0.40; With longs; Fade shorts."""
    # Perfect buy bars: close=high, V=1000 → signed=+1000 each
    n = 60
    high = np.full(n, 101.0)
    low = np.full(n, 100.0)
    close = np.full(n, 101.0)  # close at high → full buy pressure
    vol = np.full(n, 1000.0)
    signed = np.array(
        [bar_signed_volume(high[i], low[i], close[i], vol[i]) for i in range(n)],
        dtype=np.float64,
    )
    if abs(float(signed[-1]) - 1000.0) > 1e-9:
        raise RuntimeError(f"buy-bar signed vol expected 1000, got {signed[-1]}")
    ofi = rolling_ofi_ratio(signed, vol, LOOK_H1)
    last = float(ofi[-1])
    if not (np.isfinite(last) and last >= OFI_HI):
        raise RuntimeError(f"expected OFI≥{OFI_HI}, got {last}")
    if abs(last - 1.0) > 1e-9:
        raise RuntimeError(f"expected OFI≈1.0 on all-buy window, got {last}")
    if ofi_side(last, "OfiWith", OFI_HI) != 1:
        raise RuntimeError("OfiWith must follow buy imbalance")
    if ofi_side(last, "OfiFade", OFI_HI) != -1:
        raise RuntimeError("OfiFade must fade buy imbalance")
    if ofi_side(last, "OfiBoth", OFI_HI) != 1:
        raise RuntimeError("OfiBoth prefers With under buy imbalance")
    if ofi_side(0.20, "OfiWith", OFI_HI) != 0:
        raise RuntimeError("sub-threshold OFI must be flat")
    # Sell bar: close=low → signed = −V
    sell = bar_signed_volume(101.0, 100.0, 100.0, 500.0)
    if abs(sell + 500.0) > 1e-9:
        raise RuntimeError(f"sell-bar signed vol expected -500, got {sell}")
    # Distinctness vs RVOL: OFI uses signed frac; unsigned intensity alone is not enough
    if not (last > OFI_HI):
        raise RuntimeError("OFI extreme must exceed threshold")
    # Mid-bar (close midpoint) → signed≈0
    mid = bar_signed_volume(102.0, 100.0, 101.0, 1000.0)
    if abs(mid) > 1e-9:
        raise RuntimeError(f"mid-close signed vol expected 0, got {mid}")


def signed_volume_series(bars: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    vol = volume_series(bars)
    n = len(bars)
    signed = np.zeros(n, dtype=np.float64)
    for i in range(n):
        signed[i] = bar_signed_volume(
            float(bars["high"][i]),
            float(bars["low"][i]),
            float(bars["close"][i]),
            float(vol[i]),
        )
    return signed, vol


def strat_order_flow_imbalance_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Rolling CLV signed-volume OFI extreme → continuation / fade / both."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "OfiWith")
    look = int(params.get("ofi_look", LOOK_H1))
    ofi_hi = float(params.get("ofi_hi", OFI_HI))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4:
        raise ValueError("ofi_look invalid")
    if ofi_hi <= 0 or ofi_hi >= 1.0:
        raise ValueError("ofi_hi must be in (0,1)")

    atr = _atr(bars, atr_len)
    signed, vol = signed_volume_series(bars)
    ofi = rolling_ofi_ratio(signed, vol, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        ov = float(ofi[e])
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(ov) and np.isfinite(aa) and aa > 0):
            continue
        side = ofi_side(ov, mode, ofi_hi)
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
                reason="ORDER_FLOW_IMBALANCE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_order_flow_imbalance_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_order_flow_imbalance_htf_runners requires w2 module or prior bind"
        )
    runners = {"order_flow_imbalance_htf": strat_order_flow_imbalance_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "LOOK_H1",
    "LOOK_H4",
    "MODE_NAMES",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "OFI_HI",
    "assert_order_flow_imbalance_htf_geometry",
    "bind_wave2_helpers",
    "volume_series",
    "bar_signed_volume",
    "rolling_ofi_ratio",
    "ofi_direction",
    "ofi_side",
    "signed_volume_series",
    "register_order_flow_imbalance_htf_runners",
    "strat_order_flow_imbalance_htf",
]
