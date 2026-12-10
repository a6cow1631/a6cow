"""
RESEARCH_ONLY — Thick-edge candidate: quote-slope-abs-return-crosscorr HTF.

Depth-proxy quote slope λ=((H−L)/mid)/log1p(V) × |r| lag-1 crosscorr climax→fade.
≠ QSRC (λ×r); ≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ HGARC/HGRC;
≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC;
≠ OFIRC/OFIARC; ≠ QS climax; ≠ Amihud |r|/V; ≠ paused / fake leverage.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("QsarcFade", "QsarcWith", "QsarcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Relative-effective-spread×signed-return lag-1 crosscorr window.
QSARC_WIN = 24
QS_WIN = 24
QS_LAG = 0
QS_LAG = 0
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
            "quote_slope_abs_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def quote_slope_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = QSARC_WIN,
    qs_win: int = QS_WIN,
    qs_lag: int = QS_LAG,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of quote-slope intensity and abs mid |r|.

    QS intensity = rolling mean λ=((H−L)/mid)/log1p(V) (QS_WIN=24, QS_LAG=0).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ QSRC (signed r); ≠ QS climax on λ level; ≠ ES−RS; ≠ Amihud |r|/V.
    """
    if win < 4:
        raise ValueError("qsarc win must be >= 4")
    if qs_win < 4:
        raise ValueError("qs_win must be >= 4")
    if qs_lag < 0:
        raise ValueError("qs_lag must be >= 0")

    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    mid = _mid_series(bars)
    qs = quote_slope_intensity(bars, win=qs_win, lag=qs_lag)
    n = len(mid)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(n):
        if i == 0:
            aabs[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        aabs[i] = abs(rr) if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + qs_win + qs_lag + 1
    for i in range(warm, n):
        sw = qs[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_a = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            mu_s += pv
            mu_a += float(aabs[i - win + j])
        mu_s /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_s = 0.0
        den_a = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            aa = pv - mu_s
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


def is_qsarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_qsarc_fade(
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
        if not is_qsarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_qsarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def qsarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "QsarcWith":
        return d
    if mode == "QsarcFade":
        return -d
    return -d


def assert_quote_slope_abs_return_crosscorr_htf_geometry() -> None:

    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_qsarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if qsarc_side(1, "QsarcFade") != -1 or qsarc_side(1, "QsarcWith") != 1:
        raise RuntimeError("sides")
    if not is_qsarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 400
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Thin-book pulses with |mid moves| → QS co-moves with |r|
    bars_hi = np.zeros(n, dtype=dtype)
    mid = float(base)
    for i in range(n):
        thin = (i % 20) < 6
        sign = 1.0 if (i // 20) % 2 == 0 else -1.0
        step = (0.55 if thin else 0.02) * sign
        mid = mid + step
        half = 0.80 if thin else 0.05
        vol = 8.0 if thin else 5000.0
        bars_hi["time"][i] = i
        bars_hi["open"][i] = mid
        bars_hi["high"][i] = mid + half
        bars_hi["low"][i] = mid - half
        bars_hi["close"][i] = mid + half * 0.6 * sign
        bars_hi["tick_volume"][i] = vol
    rho_hi, _ = quote_slope_abs_return_crosscorr_series(
        bars_hi, win=QSARC_WIN, qs_win=QS_WIN, qs_lag=QS_LAG
    )
    warm = QSARC_WIN + QS_WIN + QS_LAG + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.015:
        raise RuntimeError("hi |rho|")
    bars_flat = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 1000.0
    rho_flat, _ = quote_slope_abs_return_crosscorr_series(
        bars_flat, win=QSARC_WIN, qs_win=QS_WIN, qs_lag=QS_LAG
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.quote_slope_return_crosscorr_htf_strats_v1 import (
        quote_slope_return_crosscorr_series,
    )
    from a6research.espread_rspread_abs_return_crosscorr_htf_strats_v1 import (
        espread_rspread_abs_return_crosscorr_series,
    )
    from a6research.mrr_abs_return_crosscorr_htf_strats_v1 import (
        mrr_abs_return_crosscorr_series,
    )
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    qsrc, _ = quote_slope_return_crosscorr_series(
        bars_hi, win=24, qs_win=24, qs_lag=0
    )
    esrsarc, _ = espread_rspread_abs_return_crosscorr_series(
        bars_hi, win=24, er_win=24, er_tau=1
    )
    mrarc, _ = mrr_abs_return_crosscorr_series(bars_hi, win=24, mrr_win=24)
    if np.allclose(ah, np.nan_to_num(qsrc[lo:], nan=0.0)):
        raise RuntimeError("=QSRC")
    if np.allclose(ah, np.nan_to_num(esrsarc[lo:], nan=0.0)):
        raise RuntimeError("=ESRSARC")
    if np.allclose(ah, np.nan_to_num(mrarc[lo:], nan=0.0)):
        raise RuntimeError("=MRARC")
    d = ah - np.nan_to_num(qsrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(qsrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div QSRC")
    qs = quote_slope_intensity(bars_hi, win=QS_WIN, lag=QS_LAG)
    if np.allclose(ah, np.nan_to_num(qs[lo:], nan=0.0)):
        raise RuntimeError("=QS climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")


def strat_quote_slope_abs_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "QsarcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    qsarc_win = int(params.get("qsarc_win", QSARC_WIN))
    qs_win = int(params.get("qs_win", QS_WIN))
    qs_lag = int(params.get("qs_lag", QS_LAG))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or qsarc_win != QSARC_WIN or qs_win != QS_WIN:
        raise ValueError("look/fade_max/qsarc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = quote_slope_abs_return_crosscorr_series(
        bars, win=qsarc_win, qs_win=qs_win, qs_lag=qs_lag
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, qsarc_win + qs_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_qsarc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = qsarc_side(bounce_sign, mode)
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
                reason="QUOTE_SLOPE_ABS_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_quote_slope_abs_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_quote_slope_abs_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"quote_slope_abs_return_crosscorr_htf": strat_quote_slope_abs_return_crosscorr_htf}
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
    "QSARC_WIN",
    "QS_WIN",
    "QS_LAG",
    "assert_quote_slope_abs_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "quote_slope_abs_return_crosscorr_series",
    "bounce_signs",
    "is_qsarc_climax",
    "find_qsarc_fade",
    "qsarc_side",
    "register_quote_slope_abs_return_crosscorr_htf_runners",
    "strat_quote_slope_abs_return_crosscorr_htf",
]
