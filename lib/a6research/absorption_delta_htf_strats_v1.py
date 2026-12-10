"""
RESEARCH_ONLY — Thick-edge candidate: absorption-delta HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ volume-delta-exhaustion-htf — |s| CLIMAX then FADE over time (sequence).
  - ≠ signed-volume-persistence-htf — same-sign RUN LENGTH ≥RUN_MIN.
  - ≠ order-flow-imbalance-htf — rolling |OFI| LEVEL extreme.
  - ≠ cum-delta-divergence-htf — price HH/LL vs cum_delta path divergence.
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL intensity.
  - ≠ volume-imbalance-htf — body-gap FILL FADE (no signed vol).
  - ≠ amihud |r|/V illiquidity spike (unsigned return / volume).
  - ≠ jump/skew/kurtosis / MEANREV_STAT / CROSS_RESIDUAL_ISO / fake leverage

Mechanism (frozen before any cell result):
  - Per-bar signed volume s = V·(2·CLV−1); mag = |s|; rng = high−low.
  - Effort high when mag[i] ≥ EFFORT_MULT · mean(mag[i−LOOK+1 … i]) and mag[i] > 0.
  - Result low when rng[i] ≤ RANGE_FRAC · mean(rng[i−LOOK+1 … i]) and mean_rng > 0.
  - Absorption = effort∧result on SAME bar (effort≠result; joint dual threshold).
  - Direction d = sign(s) on absorption bar.
  - AbsorbFade → −d; AbsorbWith → +d; AbsorbBoth → Fade preferred.
  - LOOK locked H1=24 / H4=12; EFFORT_MULT=1.75; RANGE_FRAC=0.60 a priori.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series
from a6research.volume_delta_exhaustion_htf_strats_v1 import (
    rolling_mean_mag,
    signed_bar_signs,
)

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("AbsorbFade", "AbsorbWith", "AbsorbBoth")
EFFORT_MULT = 1.75
RANGE_FRAC = 0.60
LOOK_H1 = 24
LOOK_H4 = 12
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
            "absorption_delta_htf: call bind_wave2_helpers() after bootstrap()"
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


def bar_range_series(bars: np.ndarray) -> np.ndarray:
    hi = bars["high"].astype(np.float64)
    lo = bars["low"].astype(np.float64)
    rng = hi - lo
    rng[~np.isfinite(rng)] = 0.0
    rng[rng < 0.0] = 0.0
    return rng


def is_high_effort(mag_i: float, mean_mag_i: float, effort_mult: float) -> bool:
    if not (np.isfinite(mag_i) and np.isfinite(mean_mag_i)):
        return False
    if mag_i <= 1e-15 or mean_mag_i <= 1e-15:
        return False
    return float(mag_i) >= float(effort_mult) * float(mean_mag_i)


def is_compressed_range(rng_i: float, mean_rng_i: float, range_frac: float) -> bool:
    if not (np.isfinite(rng_i) and np.isfinite(mean_rng_i)):
        return False
    if mean_rng_i <= 1e-15:
        return False
    # Zero/near-zero range with positive mean range counts as compressed.
    return float(rng_i) <= float(range_frac) * float(mean_rng_i)


def find_absorption(
    mag: np.ndarray,
    rng: np.ndarray,
    signs: np.ndarray,
    mean_mag: np.ndarray,
    mean_rng: np.ndarray,
    i: int,
    effort_mult: float,
    range_frac: float,
) -> int:
    """
    Same-bar absorption: high |signed-vol| effort AND compressed range.
    Returns sign of absorbed delta or 0.
    """
    if i < 0 or i >= len(mag):
        return 0
    if int(signs[i]) == 0:
        return 0
    if not is_high_effort(float(mag[i]), float(mean_mag[i]), effort_mult):
        return 0
    if not is_compressed_range(float(rng[i]), float(mean_rng[i]), range_frac):
        return 0
    return int(signs[i])


def absorb_side(delta_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if delta_sign not in (-1, 1):
        return 0
    d = int(delta_sign)
    if mode == "AbsorbWith":
        return d
    if mode == "AbsorbFade":
        return -d
    return -d  # AbsorbBoth prefers Fade


def assert_absorption_delta_htf_geometry() -> None:
    # Synthetic: look=4; at i=4 mag spikes + range compresses vs mean.
    mag = np.array([1.0, 1.0, 1.0, 1.0, 3.0], dtype=np.float64)
    rng = np.array([2.0, 2.0, 2.0, 2.0, 0.8], dtype=np.float64)
    signs = np.array([1, 1, 1, 1, 1], dtype=np.int8)
    mean_mag = rolling_mean_mag(mag, look=4)
    mean_rng = rolling_mean_mag(rng, look=4)
    # i=4: mean_mag over [1..4] wait look=4 uses [1,2,3,4] indices 1..4? look=4 at i=4 uses i-3..i = [1,2,3,4]
    # Actually rolling_mean_mag at i=4 with look=4 uses indices 1..4: (1+1+1+3)/4=1.5; 3>=1.75*1.5=2.625 OK
    # mean_rng: (2+2+2+0.8)/4=1.7; 0.8 <= 0.60*1.7=1.02 OK
    side = find_absorption(
        mag, rng, signs, mean_mag, mean_rng, i=4, effort_mult=1.75, range_frac=0.60
    )
    if side != 1:
        raise RuntimeError(f"expected absorption +1 at i=4 got {side}")
    # High effort but wide range → no absorb
    rng_wide = np.array([2.0, 2.0, 2.0, 2.0, 3.0], dtype=np.float64)
    mean_rng_w = rolling_mean_mag(rng_wide, look=4)
    side2 = find_absorption(
        mag, rng_wide, signs, mean_mag, mean_rng_w, i=4, effort_mult=1.75, range_frac=0.60
    )
    if side2 != 0:
        raise RuntimeError("wide range must not fire absorption")
    # Low effort + compress → no absorb
    mag_low = np.array([1.0, 1.0, 1.0, 1.0, 1.1], dtype=np.float64)
    mean_mag_l = rolling_mean_mag(mag_low, look=4)
    side3 = find_absorption(
        mag_low, rng, signs, mean_mag_l, mean_rng, i=4, effort_mult=1.75, range_frac=0.60
    )
    if side3 != 0:
        raise RuntimeError("low effort must not fire absorption")
    if absorb_side(1, "AbsorbFade") != -1:
        raise RuntimeError("AbsorbFade must fade buy absorption")
    if absorb_side(1, "AbsorbWith") != 1:
        raise RuntimeError("AbsorbWith must follow buy absorption")
    if absorb_side(1, "AbsorbBoth") != -1:
        raise RuntimeError("AbsorbBoth prefers fade")
    # Distinct from VDE: no temporal climax→fade required; same-bar joint gate.
    if not is_high_effort(3.0, 1.5, 1.75):
        raise RuntimeError("effort gate broken")
    if not is_compressed_range(0.8, 1.7, 0.60):
        raise RuntimeError("range gate broken")


def strat_absorption_delta_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "AbsorbFade")
    look = int(params.get("look", LOOK_H1))
    effort_mult = float(params.get("effort_mult", EFFORT_MULT))
    range_frac = float(params.get("range_frac", RANGE_FRAC))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4:
        raise ValueError("look invalid")
    if effort_mult <= 1.0 or range_frac <= 0.0 or range_frac >= 1.0:
        raise ValueError("effort_mult/range_frac invalid")

    atr = _atr(bars, atr_len)
    signed, _vol = signed_volume_series(bars)
    mag = np.abs(signed.astype(np.float64))
    signs = signed_bar_signs(signed)
    rng = bar_range_series(bars)
    mean_mag = rolling_mean_mag(mag, look)
    mean_rng = rolling_mean_mag(rng, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        delta_sign = find_absorption(
            mag, rng, signs, mean_mag, mean_rng, e, effort_mult, range_frac
        )
        side = absorb_side(delta_sign, mode)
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
                reason="ABSORPTION_DELTA_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_absorption_delta_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_absorption_delta_htf_runners requires w2 or prior bind"
        )
    runners = {"absorption_delta_htf": strat_absorption_delta_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "EFFORT_MULT",
    "RANGE_FRAC",
    "LOOK_H1",
    "LOOK_H4",
    "MODE_NAMES",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_absorption_delta_htf_geometry",
    "bind_wave2_helpers",
    "bar_range_series",
    "is_high_effort",
    "is_compressed_range",
    "find_absorption",
    "absorb_side",
    "register_absorption_delta_htf_runners",
    "strat_absorption_delta_htf",
]
