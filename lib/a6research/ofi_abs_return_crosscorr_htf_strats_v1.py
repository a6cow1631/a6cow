"""
RESEARCH_ONLY — Thick-edge candidate: ofi-abs-return-crosscorr HTF.

OFI=Σs/ΣV × |r| lag-1 crosscorr climax→fade.
≠ OFIRC OFI×r; ≠ KLRC λ×r; ≠ QRSRC/ESRC/RSRC;
≠ Kyle intensity; ≠ OFI climax; ≠ Amihud; ≠ Roll;
≠ TSRC/SVRC/TSARC/SVARC; ≠ paused / fake leverage.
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

MODE_NAMES = ("OfiarcFade", "OfiarcWith", "OfiarcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Relative-effective-spread×signed-return lag-1 crosscorr window.
OFIARC_WIN = 24
OFI_LOOK = 12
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
            "ofi_abs_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def ofi_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = OFIARC_WIN,
    ofi_look: int = OFI_LOOK,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of rolling OFI=Σs/ΣV and abs mid |r|.

    OFI_LOOK L: ofi[i]=sum(s[i−L+1…i])/sum(V[i−L+1…i]).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ OFIRC (signed r); ≠ OFI climax on |ofi|; ≠ Kyle λ; ≠ SVARC.
    """
    if win < 4:
        raise ValueError("ofiarc win must be >= 4")
    if ofi_look < 4:
        raise ValueError("ofi_look must be >= 4")

    mid = _mid_series(bars)
    signed, vol = signed_volume_series(bars)
    s = np.nan_to_num(signed.astype(np.float64), nan=0.0)
    v = np.nan_to_num(vol.astype(np.float64), nan=0.0)
    n = len(mid)
    ofi = np.zeros(n, dtype=np.float64)
    aabs = np.zeros(n, dtype=np.float64)
    csum_s = np.cumsum(s)
    csum_v = np.cumsum(v)
    for i in range(n):
        if i + 1 >= ofi_look:
            j0 = i - ofi_look + 1
            sum_s = float(csum_s[i] - (csum_s[j0 - 1] if j0 > 0 else 0.0))
            sum_v = float(csum_v[i] - (csum_v[j0 - 1] if j0 > 0 else 0.0))
            if sum_v > EPS:
                ofi[i] = sum_s / sum_v
            else:
                ofi[i] = 0.0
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
    warm = win + ofi_look + 1
    for i in range(warm, n):
        sw = ofi[i - win + 1 : i + 1]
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


def is_ofiarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_ofiarc_fade(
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
        if not is_ofiarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_ofiarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def ofiarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "OfiarcWith":
        return d
    if mode == "OfiarcFade":
        return -d
    return -d


def assert_ofi_abs_return_crosscorr_htf_geometry() -> None:

    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_ofiarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if ofiarc_side(1, "OfiarcFade") != -1 or ofiarc_side(1, "OfiarcWith") != 1:
        raise RuntimeError("sides")
    if not is_ofiarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 240
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.05
    # Buy-pressure (high OFI) with LARGE DOWN mid moves → |r| high, signed r negative
    # → OFIARC (OFI×|r|) strong; OFIRC (OFI×r) opposite / weaker
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base) + 40.0
    for i in range(n):
        buy = (i // 8) % 2 == 0
        step = -0.65 if buy else 0.05  # buy → down; sell → tiny up
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9 if buy else level - half * 0.9
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = ofi_abs_return_crosscorr_series(
        bars_hi, win=OFIARC_WIN, ofi_look=OFI_LOOK
    )
    warm = OFIARC_WIN + OFI_LOOK + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.015:
        raise RuntimeError("hi |rho|")
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = ofi_abs_return_crosscorr_series(
        bars_flat, win=OFIARC_WIN, ofi_look=OFI_LOOK
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.ofi_return_crosscorr_htf_strats_v1 import (
        ofi_return_crosscorr_series,
    )
    from a6research.kyle_lambda_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_return_crosscorr_series,
    )
    from a6research.signed_volume_abs_return_crosscorr_htf_strats_v1 import (
        signed_volume_abs_return_crosscorr_series,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import rolling_ofi_ratio
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    ofirc, _ = ofi_return_crosscorr_series(bars_hi, win=24, ofi_look=12)
    kl, _ = kyle_lambda_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    svarc, _ = signed_volume_abs_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(ofirc[lo:], nan=0.0)):
        raise RuntimeError("=OFIRC")
    if np.allclose(ah, np.nan_to_num(kl[lo:], nan=0.0)):
        raise RuntimeError("=KLRC")
    if np.allclose(ah, np.nan_to_num(svarc[lo:], nan=0.0)):
        raise RuntimeError("=SVARC")
    d = ah - np.nan_to_num(ofirc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(ofirc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div OFIRC")
    signed, vol = signed_volume_series(bars_hi)
    raw_ofi = rolling_ofi_ratio(signed, vol, OFI_LOOK)
    if np.allclose(ah, np.nan_to_num(raw_ofi[lo:], nan=0.0)):
        raise RuntimeError("=OFI climax level")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")


def strat_ofi_abs_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "OfiarcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    ofiarc_win = int(params.get("ofiarc_win", OFIARC_WIN))
    ofi_look = int(params.get("ofi_look", OFI_LOOK))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or ofiarc_win != OFIARC_WIN or ofi_look != OFI_LOOK:
        raise ValueError("look/fade_max/ofiarc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = ofi_abs_return_crosscorr_series(
        bars, win=ofiarc_win, ofi_look=ofi_look
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, ofiarc_win + ofi_look) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_ofiarc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = ofiarc_side(bounce_sign, mode)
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
                reason="OFI_ABS_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_ofi_abs_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_ofi_abs_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"ofi_abs_return_crosscorr_htf": strat_ofi_abs_return_crosscorr_htf}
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
    "OFIARC_WIN",
    "OFI_LOOK",
        "assert_ofi_abs_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "ofi_abs_return_crosscorr_series",
    "bounce_signs",
    "is_ofiarc_climax",
    "find_ofiarc_fade",
    "ofiarc_side",
    "register_ofi_abs_return_crosscorr_htf_runners",
    "strat_ofi_abs_return_crosscorr_htf",
]
