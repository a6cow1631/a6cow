"""
RESEARCH_ONLY — Thick-edge candidate: volume-delta-exhaustion HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-volume-persistence-htf — same-sign RUN LENGTH ≥RUN_MIN (continuation).
  - ≠ order-flow-imbalance-htf — rolling |OFI| LEVEL extreme.
  - ≠ cum-delta-divergence-htf — price HH/LL vs cum_delta path divergence.
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL intensity.
  - ≠ volume-imbalance-htf — body-gap FILL FADE (no signed vol).
  - ≠ jump/skew/kurtosis / MEANREV_STAT / CROSS_RESIDUAL_ISO / amihud / fake leverage

Mechanism (frozen before any cell result):
  - Per-bar signed volume s = V·(2·CLV−1); mag = |s|.
  - Climax when mag[i] ≥ CLIMAX_MULT · mean(mag[i−LOOK+1 … i]) and mag[i] > 0
    (LOOK locked H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Exhaustion/fade after climax: within FADE_MAX bars after climax, mag has fallen
    to ≤ FADE_FRAC · climax_mag (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3) while the
    climax sign remains the reference direction.
  - Direction d = sign(s) at climax bar.
  - ExhaustFade → −d; ExhaustWith → +d; ExhaustBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("ExhaustFade", "ExhaustWith", "ExhaustBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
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
            "volume_delta_exhaustion_htf: call bind_wave2_helpers() after bootstrap()"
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


def signed_bar_signs(signed: np.ndarray) -> np.ndarray:
    out = np.zeros(len(signed), dtype=np.int8)
    for i, v in enumerate(signed):
        if not np.isfinite(v) or abs(float(v)) <= 1e-15:
            out[i] = 0
        elif float(v) > 0:
            out[i] = 1
        else:
            out[i] = -1
    return out


def rolling_mean_mag(mag: np.ndarray, look: int) -> np.ndarray:
    n = len(mag)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 1:
        return out
    csum = np.cumsum(np.nan_to_num(mag, nan=0.0))
    for i in range(n):
        if i + 1 < look:
            continue
        j0 = i - look + 1
        total = float(csum[i] - (csum[j0 - 1] if j0 > 0 else 0.0))
        out[i] = total / float(look)
    return out


def is_climax(mag_i: float, mean_mag_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(mag_i) and np.isfinite(mean_mag_i)):
        return False
    if mag_i <= 1e-15 or mean_mag_i <= 1e-15:
        return False
    return float(mag_i) >= float(climax_mult) * float(mean_mag_i)


def find_exhaustion(
    mag: np.ndarray,
    signs: np.ndarray,
    mean_mag: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search climax in [i-fade_max, i) then require mag[i] ≤ fade_frac·climax_mag.
    Returns (side_sign_at_climax, climax_index) or (0, -1).
    """
    if i < 1 or fade_max < 1:
        return 0, -1
    lo = max(0, i - fade_max)
    best_j = -1
    best_mag = -1.0
    for j in range(lo, i):
        if int(signs[j]) == 0:
            continue
        if not is_climax(float(mag[j]), float(mean_mag[j]), climax_mult):
            continue
        mj = float(mag[j])
        if mj > best_mag:
            best_mag = mj
            best_j = j
    if best_j < 0 or best_mag <= 1e-15:
        return 0, -1
    if float(mag[i]) > float(fade_frac) * best_mag:
        return 0, -1
    # Require fade bar not itself a fresh climax (exhaustion = decay, not new thrust)
    if is_climax(float(mag[i]), float(mean_mag[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def exhaust_side(climax_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if climax_sign not in (-1, 1):
        return 0
    d = int(climax_sign)
    if mode == "ExhaustWith":
        return d
    if mode == "ExhaustFade":
        return -d
    return -d  # ExhaustBoth prefers Fade


def assert_volume_delta_exhaustion_htf_geometry() -> None:
    mag = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = np.array([1, 1, 1, 1, 1, 1], dtype=np.int8)
    mean_mag = rolling_mean_mag(mag, look=4)
    # At i=5: climax at j=4 (mag=5 vs mean), fade to 1.5 ≤ 0.45*5=2.25
    side, j = find_exhaustion(
        mag, signs, mean_mag, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected climax exhaustion at j=4 sign=+1 got side={side} j={j}")
    if exhaust_side(1, "ExhaustFade") != -1:
        raise RuntimeError("ExhaustFade must fade buy climax")
    if exhaust_side(1, "ExhaustWith") != 1:
        raise RuntimeError("ExhaustWith must follow buy climax")
    if exhaust_side(1, "ExhaustBoth") != -1:
        raise RuntimeError("ExhaustBoth prefers fade")
    # No fade if mag still high
    side2, _ = find_exhaustion(
        mag, signs, mean_mag, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire exhaustion")


def strat_volume_delta_exhaustion_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "ExhaustFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1:
        raise ValueError("look/fade_max invalid")

    atr = _atr(bars, atr_len)
    signed, _vol = signed_volume_series(bars)
    mag = np.abs(signed.astype(np.float64))
    signs = signed_bar_signs(signed)
    mean_mag = rolling_mean_mag(mag, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        climax_sign, _j = find_exhaustion(
            mag, signs, mean_mag, e, fade_max, climax_mult, fade_frac
        )
        side = exhaust_side(climax_sign, mode)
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
                reason="VOLUME_DELTA_EXHAUSTION_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_volume_delta_exhaustion_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_volume_delta_exhaustion_htf_runners requires w2 or prior bind"
        )
    runners = {"volume_delta_exhaustion_htf": strat_volume_delta_exhaustion_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "CLIMAX_MULT",
    "FADE_FRAC",
    "LOOK_H1",
    "LOOK_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "MODE_NAMES",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_volume_delta_exhaustion_htf_geometry",
    "bind_wave2_helpers",
    "signed_bar_signs",
    "rolling_mean_mag",
    "is_climax",
    "find_exhaustion",
    "exhaust_side",
    "register_volume_delta_exhaustion_htf_runners",
    "strat_volume_delta_exhaustion_htf",
]
