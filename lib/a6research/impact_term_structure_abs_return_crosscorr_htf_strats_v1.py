"""
RESEARCH_ONLY — Thick-edge candidate: impact-term-structure-abs-return-crosscorr HTF.

Impact term-structure |τ|=|mean(π_S−π_L)| (ITS) × abs mid |r| lag-1 crosscorr climax→fade.
≠ ITSRC (ITS×r); ≠ ITS climax; ≠ ICX climax; ≠ ICXARC/ICXRC; ≠ IASARC/IASRC;
≠ PTISARC/PTISRC; ≠ TIDARC/TIDRC; ≠ DRARC/DRRC; ≠ RHARC/RHRC; ≠ QSARC/QSRC;
≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC;
≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC;
≠ Amihud; ≠ Kyle permanent λ; ≠ paused / fake leverage.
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

MODE_NAMES = ("ItsarcFade", "ItsarcWith", "ItsarcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# ITS×abs-return lag-1 crosscorr window (a priori).
ITSARC_WIN = 24
ITS_WIN = 24
H_SHORT_H1 = 4
H_LONG_H1 = 12
H_SHORT_H4 = 2
H_LONG_H4 = 6
SHOCK_MULT = 2.0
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
            "impact_term_structure_abs_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def impact_term_structure_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ITSARC_WIN,
    its_win: int = ITS_WIN,
    h_short: int = H_SHORT_H1,
    h_long: int = H_LONG_H1,
    shock_mult: float = SHOCK_MULT,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of ITS intensity and abs mid |r|.

    ITS = |mean(π_S − π_L)| short/long permanent residual share gap after
    signed-volume shocks (ITS_WIN=24; H1 Hs=4/Hl=12; H4 Hs=2/Hl=6 a priori).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ ITSRC (signed r); ≠ ITS climax on intensity level; ≠ ICX; ≠ Amihud.
    """
    if win < 4:
        raise ValueError("itsarc win must be >= 4")
    if its_win < 4:
        raise ValueError("its_win must be >= 4")
    if h_short < 1 or h_long <= h_short:
        raise ValueError("need 1 <= h_short < h_long")

    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )

    mid = _mid_series(bars)
    its, _ = impact_term_structure_series(
        bars,
        win=its_win,
        h_short=h_short,
        h_long=h_long,
        shock_mult=shock_mult,
    )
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
    warm = win + its_win + h_long + 1
    for i in range(warm, n):
        sw = its[i - win + 1 : i + 1]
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


def is_itsarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_itsarc_fade(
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
        if not is_itsarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_itsarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def itsarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "ItsarcWith":
        return d
    if mode == "ItsarcFade":
        return -d
    return -d


def assert_impact_term_structure_abs_return_crosscorr_htf_geometry() -> None:

    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_itsarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if itsarc_side(1, "ItsarcFade") != -1 or itsarc_side(1, "ItsarcWith") != 1:
        raise RuntimeError("sides")
    if not is_itsarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Steep-TS blocks (high |τ|) + larger |mid moves| co-move with |r|.
    # Flat-TS blocks (low |τ|, tiny |r|). ≠ ITSRC/ICXARC/ICXRC/ITS climax/Amihud.
    bars_hi = np.zeros(n, dtype=dtype)
    mids = np.full(n, base, dtype=np.float64)
    vols = np.full(n, 1000.0, dtype=np.float64)
    closes = np.full(n, base, dtype=np.float64)
    shocks = []
    for block in range(0, n, 80):
        steep = ((block // 80) % 2) == 0
        j = block + 36
        count = 0
        spacing = H_LONG_H1 + 3
        while j + H_LONG_H1 + 2 < min(block + 80, n) and count < (4 if steep else 1):
            shocks.append((j, True if steep else False, 4.0 if steep else 2.0, block, steep))
            count += 1
            j += spacing
    shock_set = {sj for sj, _, _, _, _ in shocks}
    for j0, up, vmult, block, steep in shocks:
        amp = 1.0 if up else -1.0
        loc = base + (0.12 * (block // 80) if steep else 0.02 * (block // 80))
        for k in range(1, H_LONG_H1 + 1):
            i = j0 + k
            if i >= n or i in shock_set:
                continue
            if steep:
                if k <= H_SHORT_H1:
                    mids[i] = loc + amp
                else:
                    frac = (k - H_SHORT_H1) / float(H_LONG_H1 - H_SHORT_H1)
                    mids[i] = loc + amp * (1.0 - frac)
            else:
                mids[i] = loc + amp * (1.0 - k / float(H_LONG_H1))
            closes[i] = mids[i]
        end_i = j0 + H_LONG_H1
        if end_i < n and end_i not in shock_set:
            mids[end_i] = loc
            closes[end_i] = loc
        if j0 - 1 >= 0 and (j0 - 1) not in shock_set:
            mids[j0 - 1] = loc
            closes[j0 - 1] = loc
            vols[j0 - 1] = 1000.0
        mids[j0] = loc + amp
        vols[j0] = 1000.0 * float(vmult)
        closes[j0] = mids[j0] + (0.05 if up else -0.05)
    for i in range(n):
        steep = ((i // 80) % 2) == 0
        if steep and i not in shock_set:
            mids[i] = mids[i] + 0.002 * (i % 80)
            closes[i] = mids[i]
    half = 0.10
    for i in range(n):
        bars_hi["time"][i] = i
        bars_hi["open"][i] = mids[i]
        bars_hi["high"][i] = mids[i] + half
        bars_hi["low"][i] = mids[i] - half
        bars_hi["close"][i] = closes[i]
        bars_hi["tick_volume"][i] = vols[i]
        bars_hi["real_volume"][i] = vols[i]
    rho_hi, _ = impact_term_structure_abs_return_crosscorr_series(
        bars_hi, win=ITSARC_WIN, its_win=ITS_WIN, h_short=H_SHORT_H1, h_long=H_LONG_H1
    )
    warm = ITSARC_WIN + ITS_WIN + H_LONG_H1 + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.010:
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
        bars_flat["real_volume"][i] = 1000.0
    rho_flat, _ = impact_term_structure_abs_return_crosscorr_series(
        bars_flat, win=ITSARC_WIN, its_win=ITS_WIN, h_short=H_SHORT_H1, h_long=H_LONG_H1
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.impact_term_structure_return_crosscorr_htf_strats_v1 import (
        impact_term_structure_return_crosscorr_series,
    )
    from a6research.impact_convexity_abs_return_crosscorr_htf_strats_v1 import (
        impact_convexity_abs_return_crosscorr_series,
    )
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    itsrc, _ = impact_term_structure_return_crosscorr_series(
        bars_hi, win=24, its_win=24, h_short=4, h_long=12
    )
    icxarc, _ = impact_convexity_abs_return_crosscorr_series(
        bars_hi, win=24, icx_win=24, perm_h=12
    )
    if np.allclose(ah, np.nan_to_num(itsrc[lo:], nan=0.0)):
        raise RuntimeError("=ITSRC")
    if np.allclose(ah, np.nan_to_num(icxarc[lo:], nan=0.0)):
        raise RuntimeError("=ICXARC")
    d = ah - np.nan_to_num(itsrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(itsrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div ITSRC")
    its, _ = impact_term_structure_series(
        bars_hi, win=ITS_WIN, h_short=H_SHORT_H1, h_long=H_LONG_H1
    )
    if np.allclose(ah, np.nan_to_num(its[lo:], nan=0.0)):
        raise RuntimeError("=ITS climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")


def strat_impact_term_structure_abs_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "ItsarcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    itsarc_win = int(params.get("itsarc_win", ITSARC_WIN))
    its_win = int(params.get("its_win", ITS_WIN))
    h_short = int(params.get("h_short", H_SHORT_H1))
    h_long = int(params.get("h_long", H_LONG_H1))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or itsarc_win != ITSARC_WIN or its_win != ITS_WIN:
        raise ValueError("frozen knobs")
    if (h_short, h_long) not in ((H_SHORT_H1, H_LONG_H1), (H_SHORT_H4, H_LONG_H4)):
        raise ValueError("h_short/h_long invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = impact_term_structure_abs_return_crosscorr_series(
        bars, win=itsarc_win, its_win=its_win, h_short=h_short, h_long=h_long, shock_mult=SHOCK_MULT
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, itsarc_win + its_win + h_long) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_itsarc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = itsarc_side(bounce_sign, mode)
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
                reason="IMPACT_TERM_STRUCTURE_ABS_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_impact_term_structure_abs_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_impact_term_structure_abs_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"impact_term_structure_abs_return_crosscorr_htf": strat_impact_term_structure_abs_return_crosscorr_htf}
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
    "ITSARC_WIN",
    "ITS_WIN",
    "H_SHORT_H1",
    "H_LONG_H1",
    "H_SHORT_H4",
    "H_LONG_H4",
    "SHOCK_MULT",
    "assert_impact_term_structure_abs_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "impact_term_structure_abs_return_crosscorr_series",
    "bounce_signs",
    "is_itsarc_climax",
    "find_itsarc_fade",
    "itsarc_side",
    "register_impact_term_structure_abs_return_crosscorr_htf_runners",
    "strat_impact_term_structure_abs_return_crosscorr_htf",
]
