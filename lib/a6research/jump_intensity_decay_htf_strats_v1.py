"""
RESEARCH_ONLY — Thick-edge candidate: jump-intensity-decay HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ realized-kurtosis-crush-htf — fourth-moment excess kurtosis; THIS FAMILY =
      realized JUMP INTENSITY (fraction of large |log-return| exceedances vs rolling
      σ), then DECAY (normalize) after the intensity extreme using recent return sign.
  - ≠ realized-skew-fade-htf — third-moment asymmetry.
  - ≠ MEANREV_STAT_PAUSE — ADF / Hurst / variance-ratio / KPSS / half-life /
      return-autocorr micro-layer (no unit-root / long-memory / VR statistic).
  - ≠ CROSS_RESIDUAL_ISO_PAUSE / cross-* residual iso / paused reopen
  - ≠ pair-spread z-score / holding-cost-wall / range-return / path-efficiency /
      vol-compression / Kaufman ER / MQ / VCB / BAR_OHLC / session-range /
      calendar / opening-gap / MP daytypes / ICT stack / ultrashort / fake leverage

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - r[i] = log(C[i] / C[i−1]) completed close-to-close return.
  - Robust scale s[i] = 1.4826·MAD(r[i−LOOK+1 … i]) (need LOOK≥12, finite, s>0).
    Causal; MAD resists fat-tail inflation (≠ sample σ used inside kurtosis path).
  - jump flag j[k]=1 iff |r[k]| ≥ JUMP_Z · s[i] for k in the same window.
  - intensity[i] = mean(j) over the LOOK window (fraction of exceedances ∈[0,1]).
  - Extreme when intensity ≥ JUMP_HI (locked a priori = 0.12).
  - Direction d = sign(r[i]); flat if r[i]==0.
  - JumpDecay → fade recent return after jump-intensity extreme (−d).
  - JumpWith → continue recent return after jump-intensity extreme (+d).
  - JumpBoth → With preferred; else Decay.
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

MODE_NAMES = ("JumpDecay", "JumpWith", "JumpBoth")
# Frozen geometry (≠ kurtosis; ≠ skew; ≠ ADF/Hurst/VR/KPSS/HL; ≠ autocorr fade; ≠ pair z).
JUMP_Z = 2.50
JUMP_HI = 0.12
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
            "jump_intensity_decay_htf: call bind_wave2_helpers() after bootstrap()"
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


def rolling_jump_intensity(x: np.ndarray, win: int, jump_z: float = JUMP_Z) -> np.ndarray:
    """
    Causal realized jump intensity = fraction of |r| ≥ jump_z·s over trailing `win`.
    s = 1.4826·MAD (robust continuous-vol proxy; ≠ sample σ / 4th-moment kurtosis).
    Distinct from excess kurtosis (4th moment) and skew (3rd moment).
    """
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if win < 12 or n < win or jump_z <= 0:
        return out
    for i in range(win - 1, n):
        w = x[i - win + 1 : i + 1]
        ok = np.isfinite(w)
        if int(ok.sum()) < win:
            continue
        v = w[ok]
        med = float(np.median(v))
        mad = float(np.median(np.abs(v - med)))
        scale = 1.4826 * mad
        if scale <= 1e-18:
            continue
        thr = float(jump_z) * scale
        jumps = np.abs(v) >= thr
        out[i] = float(np.mean(jumps.astype(np.float64)))
    return out


def jump_side(
    intensity: float,
    last_ret: float,
    mode: str,
    jump_hi: float = JUMP_HI,
) -> int:
    """
    Map jump-intensity extreme + last return sign → trade side.
    Decay: fade last return. With: continue. Both: With else Decay.
    """
    if mode not in MODE_NAMES:
        return 0
    if not (
        np.isfinite(intensity)
        and np.isfinite(jump_hi)
        and jump_hi > 0
        and np.isfinite(last_ret)
    ):
        return 0
    if float(intensity) < float(jump_hi):
        return 0
    if last_ret > 0:
        d = 1
    elif last_ret < 0:
        d = -1
    else:
        return 0
    decay = -d
    with_side = d
    if mode == "JumpDecay":
        return decay
    if mode == "JumpWith":
        return with_side
    # JumpBoth: With preferred; else Decay
    return with_side


def assert_jump_intensity_decay_htf_geometry() -> None:
    """Toy: high jump intensity → Decay fades last return; With follows; Both→With."""
    rng = np.random.default_rng(17)
    # Quiet body + dense large spikes so ≥JUMP_HI of |r| clear JUMP_Z·σ
    body = rng.normal(0.0, 0.00015, size=72)
    spikes = np.array(
        [
            0.006,
            -0.0065,
            0.007,
            -0.0058,
            0.0062,
            -0.0068,
            0.0059,
            -0.0061,
            0.0064,
            -0.0057,
            0.0071,
            -0.0066,
            0.0056,
            -0.0063,
            0.0067,
            -0.0055,
            0.0069,
            -0.0060,
            0.0058,
            -0.0072,
            0.0063,
            -0.0059,
            0.0066,
            -0.0064,
        ]
    )
    r = np.concatenate([body, spikes])
    ji = rolling_jump_intensity(r, 96, JUMP_Z)
    last_j = float(ji[-1])
    if not (np.isfinite(last_j) and last_j >= JUMP_HI):
        raise RuntimeError(f"expected high toy jump intensity ≥{JUMP_HI}, got {last_j}")
    last_r = float(r[-1])
    if jump_side(last_j, last_r, "JumpDecay", JUMP_HI) != (-1 if last_r > 0 else 1):
        raise RuntimeError("JumpDecay must fade last return under high intensity")
    if jump_side(last_j, last_r, "JumpWith", JUMP_HI) != (1 if last_r > 0 else -1):
        raise RuntimeError("JumpWith must follow last return under high intensity")
    if jump_side(last_j, last_r, "JumpBoth", JUMP_HI) != (1 if last_r > 0 else -1):
        raise RuntimeError("JumpBoth prefers With under high intensity")
    if jump_side(0.0, 0.001, "JumpDecay", JUMP_HI) != 0:
        raise RuntimeError("non-extreme must be flat")
    if jump_side(0.20, 0.0, "JumpDecay", JUMP_HI) != 0:
        raise RuntimeError("zero last return must be flat")
    # Distinctness: intensity is a fraction in [0,1], not a moment
    if not (0.0 <= last_j <= 1.0):
        raise RuntimeError("jump intensity must be a fraction in [0,1]")


def strat_jump_intensity_decay_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Realized multi-bar jump-intensity extreme → decay / with / both."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "JumpDecay")
    look = int(params.get("jump_look", LOOK_H1))
    jump_hi = float(params.get("jump_hi", JUMP_HI))
    jump_z = float(params.get("jump_z", JUMP_Z))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 12:
        raise ValueError("jump_look invalid")
    if jump_hi <= 0 or jump_hi > 1.0:
        raise ValueError("jump_hi must be in (0,1]")
    if jump_z <= 0:
        raise ValueError("jump_z must be > 0")

    atr = _atr(bars, atr_len)
    rets = log_returns(bars["close"])
    ji = rolling_jump_intensity(rets, look, jump_z)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        intensity = float(ji[e])
        lr = float(rets[e])
        a = float(atr[e])
        if not (np.isfinite(intensity) and np.isfinite(lr) and np.isfinite(a) and a > 0):
            continue
        side = jump_side(intensity, lr, mode, jump_hi)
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
                reason="JUMP_INTENSITY_DECAY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_jump_intensity_decay_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_jump_intensity_decay_htf_runners requires w2 module or prior bind"
        )
    runners = {"jump_intensity_decay_htf": strat_jump_intensity_decay_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "LOOK_H1",
    "LOOK_H4",
    "MODE_NAMES",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "JUMP_Z",
    "JUMP_HI",
    "assert_jump_intensity_decay_htf_geometry",
    "bind_wave2_helpers",
    "log_returns",
    "register_jump_intensity_decay_htf_runners",
    "rolling_jump_intensity",
    "jump_side",
    "strat_jump_intensity_decay_htf",
]
