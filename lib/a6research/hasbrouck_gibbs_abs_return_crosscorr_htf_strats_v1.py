"""
RESEARCH_ONLY — Thick-edge candidate: hasbrouck-gibbs-abs-return-crosscorr HTF.

Hasbrouck (2009) Gibbs posterior mean latent q × |r| lag-1 crosscorr climax→fade.
≠ HGRC (q×r); ≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC;
≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ Hasbrouck climax (S=2E[|c|] level); ≠ Roll; ≠ Amihud;
≠ paused / fake leverage.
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

MODE_NAMES = ("HgarcFade", "HgarcWith", "HgarcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Relative-effective-spread×signed-return lag-1 crosscorr window.
HGARC_WIN = 24
GIBBS_WIN = 24
N_SWEEPS = 24
BURN = 8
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
            "hasbrouck_gibbs_abs_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def hasbrouck_gibbs_latent_q_end(
    r_win: np.ndarray,
    seed: int,
    n_sweeps: int = N_SWEEPS,
    burn: int = BURN,
) -> float:
    """
    Hasbrouck-style Gibbs posterior mean of terminal latent q_T ∈ {±1}.
    Model r_t = c*(q_t - q_{t-1}) + u_t. Returns E[q_T] after burn ∈ [-1,1].
    ≠ half-spread |c|; ≠ Roll closed-form.
    """
    from a6research.hasbrouck_gibbs_htf_strats_v1 import (
        _uniform01,
        _normal01,
        _igamma_draw,
    )

    r = np.asarray(r_win, dtype=np.float64)
    T = int(len(r))
    if T < 8:
        return 0.0
    q = np.empty(T, dtype=np.float64)
    state = int(seed) & 0xFFFFFFFF
    if state == 0:
        state = 1
    for i in range(T):
        u, state = _uniform01(state)
        q[i] = 1.0 if u >= 0.5 else -1.0

    sx = 0.0
    sy = 0.0
    sxy = 0.0
    n_pairs = 0
    for t in range(1, T):
        a = float(r[t])
        b = float(r[t - 1])
        if not (np.isfinite(a) and np.isfinite(b)):
            continue
        sx += a
        sy += b
        sxy += a * b
        n_pairs += 1
    c = 0.0
    if n_pairs >= 4:
        mx = sx / n_pairs
        my = sy / n_pairs
        g1 = sxy / n_pairs - mx * my
        if g1 < 0:
            c = float(np.sqrt(max(-g1, 0.0)))
    var_r = 0.0
    n_fin = 0
    for t in range(T):
        a = float(r[t])
        if np.isfinite(a):
            var_r += a * a
            n_fin += 1
    sig2 = max(var_r / max(n_fin, 1), EPS)
    if c <= EPS:
        c = float(np.sqrt(sig2) * 0.25)

    q_sum = 0.0
    n_keep = 0
    sweeps = max(int(n_sweeps), burn + 2)
    burn_n = max(int(burn), 0)

    for sw in range(sweeps):
        inv_2s = 0.5 / max(sig2, EPS)
        for t in range(T):
            sse_p = 0.0
            sse_m = 0.0
            if t >= 1 and np.isfinite(r[t]):
                qm = q[t - 1]
                e_p = float(r[t]) - c * (1.0 - qm)
                e_m = float(r[t]) - c * (-1.0 - qm)
                sse_p += e_p * e_p
                sse_m += e_m * e_m
            if t + 1 < T and np.isfinite(r[t + 1]):
                qp = q[t + 1]
                e_p = float(r[t + 1]) - c * (qp - 1.0)
                e_m = float(r[t + 1]) - c * (qp - (-1.0))
                sse_p += e_p * e_p
                sse_m += e_m * e_m
            diff = inv_2s * (sse_m - sse_p)
            if diff >= 40:
                p_plus = 1.0
            elif diff <= -40:
                p_plus = 0.0
            else:
                p_plus = 1.0 / (1.0 + np.exp(-diff))
            u, state = _uniform01(state)
            q[t] = 1.0 if u < p_plus else -1.0

        s_rdq = 0.0
        s_dq2 = 0.0
        for t in range(1, T):
            if not np.isfinite(r[t]):
                continue
            dq = q[t] - q[t - 1]
            s_rdq += float(r[t]) * dq
            s_dq2 += dq * dq
        if s_dq2 > EPS:
            c_hat = s_rdq / s_dq2
            se = np.sqrt(max(sig2, EPS) / s_dq2)
            z, state = _normal01(state)
            c = float(c_hat + se * z)

        sse = 0.0
        n_e = 0
        for t in range(1, T):
            if not np.isfinite(r[t]):
                continue
            e = float(r[t]) - c * (q[t] - q[t - 1])
            sse += e * e
            n_e += 1
        alpha = 1e-3 + 0.5 * n_e
        beta = 1e-3 + 0.5 * sse
        sig2, state = _igamma_draw(alpha, beta, state)
        sig2 = max(sig2, EPS)

        if sw >= burn_n:
            q_sum += float(q[T - 1])
            n_keep += 1

    if n_keep <= 0:
        return 0.0
    return float(q_sum / n_keep)


def hasbrouck_gibbs_latent_q_series(
    bars: np.ndarray, win: int = GIBBS_WIN
) -> np.ndarray:
    """
    Causal rolling E[q_T | window] from Hasbrouck Gibbs on one-bar returns.
    Index < win → NaN; invalid → 0. ≠ Hasbrouck S=2E[|c|].
    """
    if win < 8:
        raise ValueError("gibbs win must be >= 8")
    from a6research.amihud_illiquidity_htf_strats_v1 import one_bar_delta

    r = one_bar_delta(bars)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(win, n):
        j0 = i - win + 1
        chunk = []
        for j in range(j0, i + 1):
            v = float(r[j])
            if np.isfinite(v):
                chunk.append(v)
        if len(chunk) < max(win // 2, 8):
            out[i] = 0.0
            continue
        q_hat = hasbrouck_gibbs_latent_q_end(
            np.asarray(chunk, dtype=np.float64),
            seed=(i * 2654435761) & 0xFFFFFFFF,
        )
        out[i] = float(q_hat) if np.isfinite(q_hat) else 0.0
    return out


def hasbrouck_gibbs_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = HGARC_WIN,
    gibbs_win: int = GIBBS_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Gibbs latent E[q] and abs mid |r|.

    E[q_T] from Hasbrouck Gibbs (GIBBS_WIN a priori 24).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ HGRC (signed r); ≠ Hasbrouck climax on S level; ≠ GH |λ|; ≠ PIN.
    """
    if win < 4:
        raise ValueError("hgarc win must be >= 4")
    if gibbs_win < 8:
        raise ValueError("gibbs_win must be >= 8")

    mid = _mid_series(bars)
    qhat = hasbrouck_gibbs_latent_q_series(bars, win=gibbs_win)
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
    warm = win + gibbs_win + 1
    for i in range(warm, n):
        sw = qhat[i - win + 1 : i + 1]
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


def is_hgarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_hgarc_fade(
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
        if not is_hgarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_hgarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def hgarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "HgarcWith":
        return d
    if mode == "HgarcFade":
        return -d
    return -d


def assert_hasbrouck_gibbs_abs_return_crosscorr_htf_geometry() -> None:

    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_hgarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if hgarc_side(1, "HgarcFade") != -1 or hgarc_side(1, "HgarcWith") != 1:
        raise RuntimeError("sides")
    if not is_hgarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 280
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.05
    # Alternating buy/sell blocks with large |mid moves| → latent q tracks |r| intensity
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        buy = (i // 16) % 2 == 0
        step = 0.45 if buy else -0.45
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.95 if buy else level - half * 0.95
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = hasbrouck_gibbs_abs_return_crosscorr_series(
        bars_hi, win=HGARC_WIN, gibbs_win=GIBBS_WIN
    )
    warm = HGARC_WIN + GIBBS_WIN + 1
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
    rho_flat, _ = hasbrouck_gibbs_abs_return_crosscorr_series(
        bars_flat, win=HGARC_WIN, gibbs_win=GIBBS_WIN
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.hasbrouck_gibbs_return_crosscorr_htf_strats_v1 import (
        hasbrouck_gibbs_return_crosscorr_series,
    )
    from a6research.glosten_harris_abs_return_crosscorr_htf_strats_v1 import (
        glosten_harris_abs_return_crosscorr_series,
    )
    from a6research.glosten_harris_return_crosscorr_htf_strats_v1 import (
        glosten_harris_return_crosscorr_series,
    )
    from a6research.pin_abs_return_crosscorr_htf_strats_v1 import (
        pin_abs_return_crosscorr_series,
    )
    from a6research.hasbrouck_gibbs_htf_strats_v1 import hasbrouck_gibbs_spread
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    hgrc, _ = hasbrouck_gibbs_return_crosscorr_series(bars_hi, win=24, gibbs_win=24)
    gharc, _ = glosten_harris_abs_return_crosscorr_series(bars_hi, win=24, gh_win=24)
    ghrc, _ = glosten_harris_return_crosscorr_series(bars_hi, win=24, gh_win=24)
    pinarc, _ = pin_abs_return_crosscorr_series(bars_hi, win=24, pin_win=24, pin_block=4)
    if np.allclose(ah, np.nan_to_num(hgrc[lo:], nan=0.0)):
        raise RuntimeError("=HGRC")
    if np.allclose(ah, np.nan_to_num(gharc[lo:], nan=0.0)):
        raise RuntimeError("=GHARC")
    if np.allclose(ah, np.nan_to_num(ghrc[lo:], nan=0.0)):
        raise RuntimeError("=GHRC")
    if np.allclose(ah, np.nan_to_num(pinarc[lo:], nan=0.0)):
        raise RuntimeError("=PINARC")
    d = ah - np.nan_to_num(hgrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(hgrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div HGRC")
    hg_s = hasbrouck_gibbs_spread(bars_hi, win=GIBBS_WIN)
    if np.allclose(ah, np.nan_to_num(hg_s[lo:], nan=0.0)):
        raise RuntimeError("=Hasbrouck climax S")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")


def strat_hasbrouck_gibbs_abs_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "HgarcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    hgarc_win = int(params.get("hgarc_win", HGARC_WIN))
    gibbs_win = int(params.get("gibbs_win", GIBBS_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or hgarc_win != HGARC_WIN or gibbs_win != GIBBS_WIN:
        raise ValueError("look/fade_max/hgarc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = hasbrouck_gibbs_abs_return_crosscorr_series(
        bars, win=hgarc_win, gibbs_win=gibbs_win
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, hgarc_win + gibbs_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_hgarc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = hgarc_side(bounce_sign, mode)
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
                reason="HASBROUCK_GIBBS_ABS_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_hasbrouck_gibbs_abs_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_hasbrouck_gibbs_abs_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"hasbrouck_gibbs_abs_return_crosscorr_htf": strat_hasbrouck_gibbs_abs_return_crosscorr_htf}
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
    "HGARC_WIN",
    "GIBBS_WIN",
    "N_SWEEPS",
    "BURN",
    "assert_hasbrouck_gibbs_abs_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "hasbrouck_gibbs_latent_q_end",
    "hasbrouck_gibbs_latent_q_series",
    "hasbrouck_gibbs_abs_return_crosscorr_series",
    "bounce_signs",
    "is_hgarc_climax",
    "find_hgarc_fade",
    "hgarc_side",
    "register_hasbrouck_gibbs_abs_return_crosscorr_htf_runners",
    "strat_hasbrouck_gibbs_abs_return_crosscorr_htf",
]
