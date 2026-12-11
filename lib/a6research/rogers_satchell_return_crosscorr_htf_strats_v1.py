"""
RESEARCH_ONLY — Thick-edge candidate: rogers-satchell-return-crosscorr HTF.

Rogers–Satchell (1991) intraday vol σ̂=√max(ln(H/C)ln(H/O)+ln(L/C)ln(L/O), 0)
× signed mid r lag-1 crosscorr climax→fade.
Token ROSATRC / Rosat* — ≠ realized-spread RSRC / Rsrc*.
≠ YZRC/YZARC (YZ has overnight + OC mix); ≠ GKRC/GKARC (GK OC/HL mix);
≠ Parkinson≅QRSRC; ≠ QRSRC ((H−L)/M); ≠ ESRC/RSRC(realized)/ESRSARC/ESRSRC;
≠ HERC/HEARC; ≠ HGRC/HGARC; ≠ CSRC/CSARC; ≠ ROLRC/ROLARC; ≠ FHTRC/FHTARC;
≠ Amihud/PS/CS/AR/FHT/EDGE/ET; ≠ KLRC/KLARC; ≠ LTS×{r,|r|};
≠ TSD/TSS/TSK; ≠ paused / fake leverage.
"""
from __future__ import annotations

import math

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("RosatFade", "RosatWith", "RosatBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Relative-effective-spread×signed-return lag-1 crosscorr window.
ROSATRC_WIN = 24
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
            "rogers_satchell_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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





def rogers_satchell_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ROSATRC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Rogers–Satchell intraday vol σ and signed mid r.

    Per-bar σ² = ln(H/C)ln(H/O)+ln(L/C)ln(L/O); σ=sqrt(max(σ²,0)).
    No overnight term (≠ YZ). r[i]=(M[i]−M[i−1])/M[i−1].
    Crosscorr window = win (a priori 24).
    ≠ YZRC/YZARC; ≠ GKRC/GKARC; ≠ QRSRC/Parkinson; ≠ RSRC(realized-spread).
    """
    if win < 4:
        raise ValueError("rosatrc win must be >= 4")
    mid = _mid_series(bars)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    opn = np.asarray(bars["open"], dtype=np.float64)
    cls = np.asarray(bars["close"], dtype=np.float64)
    n = len(mid)
    sig = np.zeros(n, dtype=np.float64)
    ret = np.zeros(n, dtype=np.float64)
    for i in range(n):
        hi = float(high[i])
        lo = float(low[i])
        o = float(opn[i])
        c = float(cls[i])
        ok = (
            np.isfinite(hi)
            and np.isfinite(lo)
            and np.isfinite(o)
            and np.isfinite(c)
            and hi > 0.0
            and lo > 0.0
            and o > 0.0
            and c > 0.0
            and hi >= lo
        )
        if not ok:
            sig[i] = 0.0
        else:
            if hi >= max(o, c) and lo <= min(o, c):
                rs = math.log(hi / c) * math.log(hi / o) + math.log(lo / c) * math.log(lo / o)
                if not np.isfinite(rs):
                    rs = 0.0
            else:
                rs = 0.0
            sig[i] = math.sqrt(rs) if rs > 0.0 else 0.0
        if i == 0:
            ret[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            ret[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        ret[i] = float(rr) if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        sw = sig[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(ret[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            aa = float(sw[j]) - mu_s
            bb = float(ret[i - win + j]) - mu_r
            num += aa * bb
            den_s += aa * aa
            den_r += bb * bb
        den = (den_s * den_r) ** 0.5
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


def is_rosatrc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_rosatrc_fade(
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
        if not is_rosatrc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_rosatrc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def rosatrc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "RosatWith":
        return d
    if mode == "RosatFade":
        return -d
    return -d


def assert_rogers_satchell_return_crosscorr_htf_geometry() -> None:

    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_rosatrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if rosatrc_side(1, "RosatFade") != -1 or rosatrc_side(1, "RosatWith") != 1:
        raise RuntimeError("sides")
    if not is_rosatrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 280
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.08
    # Path: fixed intraday wick geometry (⇒ RS nearly regime-stable) but alternate
    # large overnight gaps — YZ must move via o² while RS stays flat-ish → ≠ YZRC.
    bars_gap = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        signed = 1.0 if (i % 2) == 0 else -1.0
        level = max(40.0, level + 0.2 * signed)
        o = level
        c = level + 0.03 * signed
        # Fixed wick envelope around body → RS moderate & stable.
        hi = max(o, c) + 2.0
        lo_px = min(o, c) - 2.0
        if i > 0 and ((i // 12) % 2) == 0:
            gap = 5.0 if (i % 2) == 0 else -5.0
            o = float(bars_gap["close"][i - 1]) + gap
            c = o + 0.03 * signed
            hi = max(o, c) + 2.0
            lo_px = min(o, c) - 2.0
            level = float(c)
        bars_gap["time"][i] = i
        bars_gap["open"][i] = o
        bars_gap["high"][i] = hi
        bars_gap["low"][i] = max(1.0, lo_px)
        bars_gap["close"][i] = c
        bars_gap["tick_volume"][i] = 100.0
    rho_gap, _ = rogers_satchell_return_crosscorr_series(bars_gap, win=ROSATRC_WIN)
    warm = ROSATRC_WIN + 2
    if np.any(np.isfinite(rho_gap[:warm])):
        raise RuntimeError("warm")
    # Path where RS moves vs GK: full-span body (RS≈0, GK>0) coupled to +drift;
    # mid doji (RS>0) coupled to −drift → σ×r diverges from GK/YZ/QRSRC.
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        body = ((i // 24) % 2) == 0
        step = 1.4 if body else -1.4
        level = max(40.0, level + step)
        hi = level + 3.0
        lo_px = max(1.0, level - 3.0)
        if body:
            o = lo_px + 0.02
            c = hi - 0.02
        else:
            o = level
            c = level - 0.02
        bars_hi["time"][i] = i
        bars_hi["open"][i] = o
        bars_hi["high"][i] = hi
        bars_hi["low"][i] = lo_px
        bars_hi["close"][i] = c
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = rogers_satchell_return_crosscorr_series(bars_hi, win=ROSATRC_WIN)
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.008:
        raise RuntimeError("hi |rho|")
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = rogers_satchell_return_crosscorr_series(bars_flat, win=ROSATRC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.yang_zhang_return_crosscorr_htf_strats_v1 import (
        yang_zhang_return_crosscorr_series,
        _yz_k,
    )
    from a6research.garman_klass_return_crosscorr_htf_strats_v1 import (
        garman_klass_return_crosscorr_series,
        _GK_OC_COEF,
    )
    from a6research.quoted_relative_spread_return_crosscorr_htf_strats_v1 import (
        quoted_relative_spread_return_crosscorr_series,
    )
    from a6research.realized_spread_return_crosscorr_htf_strats_v1 import (
        realized_spread_return_crosscorr_series,
    )
    import math as _m
    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    # Intensity CV: under overnight-gap path, YZ must dominate RS.
    rs_int = np.zeros(n, dtype=np.float64)
    yz_int = np.zeros(n, dtype=np.float64)
    k = _yz_k(24)
    for i in range(n):
        hi = float(bars_gap["high"][i])
        lo_v = float(bars_gap["low"][i])
        o = float(bars_gap["open"][i])
        c = float(bars_gap["close"][i])
        if hi > lo_v > 0 and o > 0 and c > 0:
            rs = _m.log(hi / c) * _m.log(hi / o) + _m.log(lo_v / c) * _m.log(lo_v / o)
            rs_int[i] = _m.sqrt(rs) if rs > 0 else 0.0
            if i == 0:
                o2 = 0.0
            else:
                cprev = float(bars_gap["close"][i - 1])
                lo_n = _m.log(o / cprev) if cprev > 0 else 0.0
                o2 = lo_n * lo_n
            lc = _m.log(c / o)
            v = o2 + k * (lc * lc) + (1.0 - k) * rs
            yz_int[i] = _m.sqrt(v) if v > 0 else 0.0
    yz_cv = float(np.std(yz_int[1:]) / max(float(np.mean(yz_int[1:])), 1e-12))
    rs_cv = float(np.std(rs_int[1:]) / max(float(np.mean(rs_int[1:])), 1e-12))
    if yz_cv < 0.12 or yz_cv < 2.0 * rs_cv:
        raise RuntimeError("YZ must move vs RS under overnight-gap path")
    yzrc, _ = yang_zhang_return_crosscorr_series(bars_gap, win=24)
    if float(np.max(np.abs(np.nan_to_num(rho_gap[lo:], nan=0.0) - np.nan_to_num(yzrc[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div YZRC rho")
    # Under full-body/doji path, RS must diverge from GK / QRSRC / realized-spread.
    gkrc, _ = garman_klass_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(gkrc[lo:], nan=0.0)))) < 0.08:
        raise RuntimeError("div GKRC rho")
    qrsrc, _ = quoted_relative_spread_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(qrsrc[lo:], nan=0.0)))) < 0.08:
        raise RuntimeError("div QRSRC rho")
    rsrc, _ = realized_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(rsrc[lo:], nan=0.0)):
        raise RuntimeError("=RSRC(realized)")
    yzrc_hi, _ = yang_zhang_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(yzrc_hi[lo:], nan=0.0)))) < 0.08:
        raise RuntimeError("div YZRC rho (body path)")
    # RS intensity must swing: full-span body ⇒ RS≈0; doji ⇒ RS>0.
    rs_hi = np.zeros(n, dtype=np.float64)
    for i in range(n):
        hi = float(bars_hi["high"][i])
        lo_v = float(bars_hi["low"][i])
        o = float(bars_hi["open"][i])
        c = float(bars_hi["close"][i])
        if hi > lo_v > 0 and o > 0 and c > 0:
            rs = _m.log(hi / c) * _m.log(hi / o) + _m.log(lo_v / c) * _m.log(lo_v / o)
            rs_hi[i] = _m.sqrt(rs) if rs > 0 else 0.0
    rs_hi_cv = float(np.std(rs_hi) / max(float(np.mean(rs_hi)), 1e-12))
    if rs_hi_cv < 0.40:
        raise RuntimeError("RS must swing under body/doji path")


def strat_rogers_satchell_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "RosatFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    rosatrc_win = int(params.get("rosatrc_win", ROSATRC_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or rosatrc_win != ROSATRC_WIN:
        raise ValueError("look/fade_max/rosatrc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = rogers_satchell_return_crosscorr_series(
        bars, win=rosatrc_win
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, rosatrc_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_rosatrc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = rosatrc_side(bounce_sign, mode)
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
                reason="ROGERS_SATCHELL_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_rogers_satchell_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_rogers_satchell_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"rogers_satchell_return_crosscorr_htf": strat_rogers_satchell_return_crosscorr_htf}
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
    "ROSATRC_WIN",
    "assert_rogers_satchell_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "rogers_satchell_return_crosscorr_series",
    "bounce_signs",
    "is_rosatrc_climax",
    "find_rosatrc_fade",
    "rosatrc_side",
    "register_rogers_satchell_return_crosscorr_htf_runners",
    "strat_rogers_satchell_return_crosscorr_htf",
]
