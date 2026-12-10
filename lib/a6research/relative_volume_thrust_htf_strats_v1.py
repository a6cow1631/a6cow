"""
RESEARCH_ONLY — Thick-edge candidate: relative-volume-thrust HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-jump-asymmetry-htf — SIGNED jump-member Σr/Σ|r| (return-based).
  - ≠ jump-intensity-decay-htf — UNSIGNED jump-intensity FRACTION of |r|.
  - ≠ realized-kurtosis-crush-htf — fourth-moment excess kurtosis of returns.
  - ≠ realized-skew-fade-htf — third-moment skew of returns.
  - ≠ volume-imbalance-htf — body-gap FILL FADE geometry (open vs prior close).
  - ≠ MEANREV_STAT_PAUSE — ADF / Hurst / VR / KPSS / half-life / autocorr.
  - ≠ CROSS_RESIDUAL_ISO_PAUSE / cross-* residual iso / paused reopen
  - ≠ pair-spread z-score / holding-cost-wall / range-return / path-efficiency /
      vol-compression / Kaufman ER / MQ / VCB / BAR_OHLC / session-range /
      calendar / opening-gap / MP daytypes / ICT stack / ultrashort / fake leverage

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Volume proxy = tick_volume (summed under resample; FX-safe).
  - Baseline = mean(V[i−LOOK … i−1]) over LOOK prior bars (exclude current).
  - Relative volume RVOL[i] = V[i] / baseline; finite, baseline>0.
  - Thrust when RVOL ≥ RVOL_HI (locked a priori = 2.0).
  - Direction d = sign(close−open); if flat, sign(close−close_prev).
  - Require |close−open| ≥ MIN_BODY_ATR·ATR (locked = 0.05) so direction is defined.
  - ThrustWith → continue body (+d).
  - ThrustFade → fade body (−d).
  - ThrustBoth → With preferred; else Fade.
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

MODE_NAMES = ("ThrustWith", "ThrustFade", "ThrustBoth")
# Frozen geometry (≠ jump intensity; ≠ signed jump asym; ≠ kurtosis; ≠ skew; ≠ body-gap VI).
RVOL_HI = 2.0
MIN_BODY_ATR = 0.05
LOOK_H1 = 96  # ≈4 UTC days of H1
LOOK_H4 = 40  # ≈6.7 trading days of H4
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
            "relative_volume_thrust_htf: call bind_wave2_helpers() after bootstrap()"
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


def rolling_relative_volume(vol: np.ndarray, win: int) -> np.ndarray:
    """
    Causal RVOL[i] = V[i] / mean(V[i−win … i−1]).
    Distinct from jump intensity (return fraction) and body-gap volume-imbalance.
    """
    n = len(vol)
    out = np.full(n, np.nan, dtype=np.float64)
    if win < 8 or n < win + 1:
        return out
    for i in range(win, n):
        base = vol[i - win : i]
        ok = np.isfinite(base) & (base >= 0)
        if int(ok.sum()) < win:
            continue
        mu = float(np.mean(base[ok]))
        vi = float(vol[i])
        if not (np.isfinite(vi) and vi >= 0 and mu > 1e-12):
            continue
        out[i] = vi / mu
    return out


def body_direction(
    open_: float,
    close: float,
    prev_close: float,
) -> int:
    """Signed body; flat bar falls back to close vs prior close."""
    if not all(np.isfinite(x) for x in (open_, close, prev_close)):
        return 0
    d = close - open_
    if d > 0:
        return 1
    if d < 0:
        return -1
    dd = close - prev_close
    if dd > 0:
        return 1
    if dd < 0:
        return -1
    return 0


def thrust_side(
    rvol: float,
    direction: int,
    mode: str,
    rvol_hi: float = RVOL_HI,
) -> int:
    """Map relative-volume thrust + body direction → trade side."""
    if mode not in MODE_NAMES:
        return 0
    if not (np.isfinite(rvol) and np.isfinite(rvol_hi) and rvol_hi > 0):
        return 0
    if float(rvol) < float(rvol_hi):
        return 0
    if direction not in (-1, 1):
        return 0
    d = int(direction)
    fade = -d
    with_side = d
    if mode == "ThrustFade":
        return fade
    if mode == "ThrustWith":
        return with_side
    # ThrustBoth: With preferred; else Fade
    return with_side


def assert_relative_volume_thrust_htf_geometry() -> None:
    """Toy: quiet volume then 3× surge + bullish body → With longs; Fade shorts."""
    quiet = np.full(100, 1000.0, dtype=np.float64)
    surge = np.array([3000.0])  # 3× mean of prior 96 if padded
    vol = np.concatenate([quiet, surge])
    # Pad to LOOK=96 baseline: use last 97 points ending with surge
    rvol = rolling_relative_volume(vol[-97:], 96)
    last = float(rvol[-1])
    if not (np.isfinite(last) and last >= RVOL_HI):
        raise RuntimeError(f"expected RVOL≥{RVOL_HI}, got {last}")
    if abs(last - 3.0) > 1e-9:
        raise RuntimeError(f"expected RVOL≈3.0, got {last}")
    if thrust_side(last, 1, "ThrustWith", RVOL_HI) != 1:
        raise RuntimeError("ThrustWith must follow bullish body under RVOL surge")
    if thrust_side(last, 1, "ThrustFade", RVOL_HI) != -1:
        raise RuntimeError("ThrustFade must fade bullish body under RVOL surge")
    if thrust_side(last, 1, "ThrustBoth", RVOL_HI) != 1:
        raise RuntimeError("ThrustBoth prefers With under bullish surge")
    if thrust_side(1.5, 1, "ThrustWith", RVOL_HI) != 0:
        raise RuntimeError("sub-threshold RVOL must be flat")
    if thrust_side(last, 0, "ThrustWith", RVOL_HI) != 0:
        raise RuntimeError("undefined direction must be flat")
    if body_direction(100.0, 100.5, 100.0) != 1:
        raise RuntimeError("bullish body expected")
    if body_direction(100.0, 99.5, 100.0) != -1:
        raise RuntimeError("bearish body expected")
    # Distinctness: RVOL is volume ratio, not a return moment / jump fraction
    if not (last > 1.0):
        raise RuntimeError("RVOL thrust must exceed 1")


def strat_relative_volume_thrust_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Relative-volume surge → continuation / fade / both."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "ThrustWith")
    look = int(params.get("vol_look", LOOK_H1))
    rvol_hi = float(params.get("rvol_hi", RVOL_HI))
    min_body = float(params.get("min_body_atr", MIN_BODY_ATR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 8:
        raise ValueError("vol_look invalid")
    if rvol_hi <= 1.0:
        raise ValueError("rvol_hi must be > 1")
    if min_body < 0:
        raise ValueError("min_body_atr must be ≥0")

    atr = _atr(bars, atr_len)
    vol = volume_series(bars)
    rvol = rolling_relative_volume(vol, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        rv = float(rvol[e])
        aa = float(atr[e])
        o = float(bars["open"][e])
        c = float(bars["close"][e])
        pc = float(bars["close"][e - 1])
        if not (np.isfinite(rv) and np.isfinite(aa) and aa > 0):
            continue
        if abs(c - o) < float(min_body) * aa:
            continue
        direction = body_direction(o, c, pc)
        side = thrust_side(rv, direction, mode, rvol_hi)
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
                reason="RELATIVE_VOLUME_THRUST_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_relative_volume_thrust_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_relative_volume_thrust_htf_runners requires w2 module or prior bind"
        )
    runners = {"relative_volume_thrust_htf": strat_relative_volume_thrust_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "LOOK_H1",
    "LOOK_H4",
    "MODE_NAMES",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "RVOL_HI",
    "MIN_BODY_ATR",
    "assert_relative_volume_thrust_htf_geometry",
    "bind_wave2_helpers",
    "volume_series",
    "register_relative_volume_thrust_htf_runners",
    "rolling_relative_volume",
    "body_direction",
    "thrust_side",
    "strat_relative_volume_thrust_htf",
]
