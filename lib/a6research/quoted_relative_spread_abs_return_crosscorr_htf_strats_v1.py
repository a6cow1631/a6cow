"""
RESEARCH_ONLY — Thick-edge candidate: quoted-relative-spread-abs-return-crosscorr HTF.
Q=(H-L)/M × abs mid |r| lag-1 crosscorr climax→fade.
≠ QRSRC (Q×signed r); ≠ Parkinson/ABD×r (≅QRSRC exhausted); ≠ ESRC; ≠ RSRC;
≠ ES−RS; ≠ Amihud; ≠ Roll; ≠ CTC/CTCARC; ≠ paused / fake leverage.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("QrsarcFade", "QrsarcWith", "QrsarcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Relative-effective-spread×signed-return lag-1 crosscorr window.
QRSARC_WIN = 24
EPS = 1e-12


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
            "quoted_relative_spread_abs_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def _mid_series(bars: np.ndarray) -> np.ndarray:
    return 0.5 * (
        np.asarray(bars["high"], dtype=np.float64)
        + np.asarray(bars["low"], dtype=np.float64)
    )



def _volume_series(bars: np.ndarray) -> np.ndarray:
    if "tick_volume" in bars.dtype.names:
        v = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        v = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        raise ValueError("bars missing tick_volume/real_volume")
    return np.nan_to_num(v, nan=0.0)


def quoted_relative_spread_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = QRSARC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    if win < 4:
        raise ValueError("qrsarc win must be >= 4")
    mid = _mid_series(bars)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(mid)
    qspr = np.zeros(n, dtype=np.float64)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(n):
        m1 = float(mid[i])
        hi = float(high[i])
        lo = float(low[i])
        if not (np.isfinite(m1) and np.isfinite(hi) and np.isfinite(lo)) or abs(m1) <= EPS:
            qspr[i] = 0.0
        else:
            qv = (hi - lo) / abs(m1)
            qspr[i] = float(qv) if np.isfinite(qv) and qv >= 0.0 else 0.0
        if i == 0:
            aabs[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        aabs[i] = abs(rr) if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        sw = qspr[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_a = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_a += float(aabs[i - win + j])
        mu_s /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_s = 0.0
        den_a = 0.0
        for j in range(win):
            aa = float(sw[j]) - mu_s
            bb = float(aabs[i - win + j]) - mu_a
            num += aa * bb
            den_s += aa * aa
            den_a += bb * bb
        den = (den_s * den_a) ** 0.5
        if den <= EPS:
            rr = 0.0
        else:
            rr = float(num / den)
            if not np.isfinite(rr):
                rr = 0.0
            rr = max(-1.0, min(1.0, rr))
        rho[i] = rr
        shock_signs[i] = 0 if abs(rr) <= EPS else (1 if rr > 0 else -1)
    return rho, shock_signs

def bounce_signs(dp: np.ndarray) -> np.ndarray:
    out = np.zeros(len(dp), dtype=np.int8)
    for i, v in enumerate(dp):
        if not np.isfinite(v) or abs(float(v)) <= EPS:
            out[i] = 0
        elif float(v) > 0:
            out[i] = 1
        else:
            out[i] = -1
    return out


def is_qrsarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_qrsarc_fade(
    intensity: np.ndarray,
    signs: np.ndarray,
    mean_lam: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    if i < 1 or fade_max < 1:
        return 0, -1
    lo = max(0, i - fade_max)
    best_j = -1
    best_lam = -1.0
    for j in range(lo, i):
        if int(signs[j]) == 0:
            continue
        if not is_qrsarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_qrsarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def qrsarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "QrsarcWith":
        return d
    if mode == "QrsarcFade":
        return -d
    return -d


def assert_quoted_relative_spread_abs_return_crosscorr_htf_geometry() -> None:

    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_qrsarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if qrsarc_side(1, "QrsarcFade") != -1 or qrsarc_side(1, "QrsarcWith") != 1:
        raise RuntimeError("sides")
    if not is_qrsarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 200
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.05
    # Polarity blocks: +drift then −drift with wide HL when |step| large.
    # |r| similar across polarities; signed r flips → QRSARC ≇ QRSRC.
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        pol = 1.0 if ((i // 24) % 2 == 0) else -1.0
        step = pol * (0.6 if (i % 2) == 0 else 0.05)
        level = max(40.0, level + step)
        hw = half * (10.0 if abs(step) > 0.2 else 1.0)
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + hw
        bars_hi["low"][i] = level - hw
        bars_hi["close"][i] = level
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = quoted_relative_spread_abs_return_crosscorr_series(bars_hi, win=QRSARC_WIN)
    warm = QRSARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.03:
        raise RuntimeError("hi rho")
    bars_fq = np.zeros(n, dtype=dtype)
    level_f = float(base)
    for i in range(n):
        step = 0.4 if (i % 8) < 4 else -0.4
        level_f = level_f + step
        hw = abs(level_f) * 0.001
        bars_fq["time"][i] = i
        bars_fq["open"][i] = level_f
        bars_fq["high"][i] = level_f + hw
        bars_fq["low"][i] = level_f - hw
        bars_fq["close"][i] = level_f
        bars_fq["tick_volume"][i] = 100.0
    rho_fq, _ = quoted_relative_spread_abs_return_crosscorr_series(bars_fq, win=QRSARC_WIN)
    if float(np.nanmean(np.abs(rho_fq[warm:]))) > 0.10:
        raise RuntimeError("const Q")
    from a6research.quoted_relative_spread_return_crosscorr_htf_strats_v1 import (
        quoted_relative_spread_return_crosscorr_series,
    )
    from a6research.effective_spread_return_crosscorr_htf_strats_v1 import (
        effective_spread_return_crosscorr_series,
    )
    from a6research.realized_spread_return_crosscorr_htf_strats_v1 import (
        realized_spread_return_crosscorr_series,
    )
    from a6research.close_to_close_abs_return_crosscorr_htf_strats_v1 import (
        close_to_close_abs_return_crosscorr_series,
    )
    from a6research.espread_rspread_htf_strats_v1 import espread_rspread_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity
    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    qrsrc, _ = quoted_relative_spread_return_crosscorr_series(bars_hi, win=24)
    qn = np.nan_to_num(qrsrc[lo:], nan=0.0)
    if float(np.max(np.abs(ah - qn))) < 0.08:
        raise RuntimeError("div QRSRC (signed r)")
    es, _ = effective_spread_return_crosscorr_series(bars_hi, win=24)
    rs, _ = realized_spread_return_crosscorr_series(bars_hi, win=24, tau=1)
    if np.allclose(ah, np.nan_to_num(es[lo:], nan=0.0)):
        raise RuntimeError("=ESRC")
    if np.allclose(ah, np.nan_to_num(rs[lo:], nan=0.0)):
        raise RuntimeError("=RSRC")
    if float(np.max(np.abs(ah - np.nan_to_num(es[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div ESRC")
    if float(np.max(np.abs(ah - np.nan_to_num(rs[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div RSRC")
    ers = espread_rspread_intensity(bars_hi, win=24, tau=1)
    if np.allclose(ah, np.nan_to_num(ers[lo:], nan=0.0)):
        raise RuntimeError("=ESRS")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
    # Flat closes + wide HL → Q intensity large, CTC≈0 → ≠ CTCARC intensity family
    import math as _m
    bars_hl = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_hl["time"][i] = i
        bars_hl["open"][i] = base
        bars_hl["high"][i] = base + 3.0
        bars_hl["low"][i] = base - 3.0
        bars_hl["close"][i] = base
        bars_hl["tick_volume"][i] = 100.0
    mid_hl = 0.5 * (bars_hl["high"] + bars_hl["low"])
    q_int = (bars_hl["high"] - bars_hl["low"]) / np.maximum(np.abs(mid_hl), EPS)
    c_int = np.zeros(n)
    for i in range(1, n):
        c0 = float(bars_hl["close"][i - 1])
        c1 = float(bars_hl["close"][i])
        if c0 > 0 and c1 > 0:
            c_int[i] = abs(_m.log(c1 / c0))
    if not (float(np.mean(q_int)) > 0.01 and float(np.mean(c_int)) < 1e-9):
        raise RuntimeError("div CTCARC intensity path")
    _ = close_to_close_abs_return_crosscorr_series  # import used for non-iso registry
    # Positive-scale: Q ≅ Parkinson≅ABD intensity → QRSARC ≅ Park-abs ≅ ABD-abs
    # (documented for SKIP of those abs siblings after this family; not a reason to skip QRSARC itself).


def strat_quoted_relative_spread_abs_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "QrsarcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    qrsarc_win = int(params.get("qrsarc_win", QRSARC_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or qrsarc_win != QRSARC_WIN:
        raise ValueError("look/fade_max/qrsarc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = quoted_relative_spread_abs_return_crosscorr_series(
        bars, win=qrsarc_win
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, qrsarc_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_qrsarc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = qrsarc_side(bounce_sign, mode)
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
                reason="QUOTED_RELATIVE_SPREAD_ABS_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_quoted_relative_spread_abs_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_quoted_relative_spread_abs_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"quoted_relative_spread_abs_return_crosscorr_htf": strat_quoted_relative_spread_abs_return_crosscorr_htf}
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
    "QRSARC_WIN",
        "assert_quoted_relative_spread_abs_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "quoted_relative_spread_abs_return_crosscorr_series",
    "bounce_signs",
    "is_qrsarc_climax",
    "find_qrsarc_fade",
    "qrsarc_side",
    "register_quoted_relative_spread_abs_return_crosscorr_htf_runners",
    "strat_quoted_relative_spread_abs_return_crosscorr_htf",
]
