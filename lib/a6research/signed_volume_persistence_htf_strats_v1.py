"""
RESEARCH_ONLY — Thick-edge candidate: signed-volume-persistence HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ cum-delta-divergence-htf — price vs cum_delta path divergence.
  - ≠ order-flow-imbalance-htf — rolling |OFI| LEVEL extreme.
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL intensity.
  - ≠ volume-imbalance-htf — body-gap FILL FADE (no signed vol).
  - ≠ jump/skew/kurtosis / MEANREV_STAT / CROSS_RESIDUAL_ISO / amihud / fake leverage

Mechanism (frozen before any cell result):
  - Per-bar signed volume s = V·(2·CLV−1); sign_bar = sign(s) ∈ {-1,0,+1}.
  - run_len[i] = consecutive same non-zero sign ending at i (zeros break run).
  - Persist when run_len ≥ RUN_MIN (locked H1=6 / H4=4).
  - Direction d = current sign_bar.
  - PersistWith → +d; PersistFade → −d; PersistBoth → With preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("PersistWith", "PersistFade", "PersistBoth")
RUN_MIN_H1 = 6
RUN_MIN_H4 = 4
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
            "signed_volume_persistence_htf: call bind_wave2_helpers() after bootstrap()"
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


def run_lengths(signs: np.ndarray) -> np.ndarray:
    n = len(signs)
    out = np.zeros(n, dtype=np.int32)
    for i in range(n):
        s = int(signs[i])
        if s == 0:
            out[i] = 0
            continue
        if i > 0 and int(signs[i - 1]) == s:
            out[i] = int(out[i - 1]) + 1
        else:
            out[i] = 1
    return out


def persist_side(sign: int, run_len: int, mode: str, run_min: int) -> int:
    if mode not in MODE_NAMES:
        return 0
    if sign not in (-1, 1):
        return 0
    if int(run_len) < int(run_min):
        return 0
    d = int(sign)
    if mode == "PersistFade":
        return -d
    if mode == "PersistWith":
        return d
    return d  # PersistBoth prefers With


def assert_signed_volume_persistence_htf_geometry() -> None:
    signs = np.array([1, 1, 1, 1, 1, 1, -1], dtype=np.int8)
    runs = run_lengths(signs)
    if list(runs) != [1, 2, 3, 4, 5, 6, 1]:
        raise RuntimeError(f"unexpected runs {list(runs)}")
    if persist_side(1, 6, "PersistWith", RUN_MIN_H1) != 1:
        raise RuntimeError("PersistWith must follow buy run")
    if persist_side(1, 6, "PersistFade", RUN_MIN_H1) != -1:
        raise RuntimeError("PersistFade must fade buy run")
    if persist_side(1, 5, "PersistWith", RUN_MIN_H1) != 0:
        raise RuntimeError("sub-threshold run must be flat")
    if persist_side(0, 6, "PersistWith", RUN_MIN_H1) != 0:
        raise RuntimeError("zero sign must be flat")


def strat_signed_volume_persistence_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "PersistWith")
    run_min = int(params.get("run_min", RUN_MIN_H1))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if run_min < 2:
        raise ValueError("run_min invalid")

    atr = _atr(bars, atr_len)
    signed, _vol = signed_volume_series(bars)
    signs = signed_bar_signs(signed)
    runs = run_lengths(signs)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(run_min, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        side = persist_side(int(signs[e]), int(runs[e]), mode, run_min)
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
                reason="SIGNED_VOLUME_PERSISTENCE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_signed_volume_persistence_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_signed_volume_persistence_htf_runners requires w2 or prior bind"
        )
    runners = {"signed_volume_persistence_htf": strat_signed_volume_persistence_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "RUN_MIN_H1",
    "RUN_MIN_H4",
    "MODE_NAMES",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_signed_volume_persistence_htf_geometry",
    "bind_wave2_helpers",
    "signed_bar_signs",
    "run_lengths",
    "persist_side",
    "register_signed_volume_persistence_htf_runners",
    "strat_signed_volume_persistence_htf",
]
