"""
RESEARCH_ONLY — Thick-edge candidate: close-to-open-abs-return-crosscorr HTF.

Close-to-open (overnight) vol σ=|ln(O_t/C_{t-1})| × abs mid |r| lag-1 crosscorr climax→fade.
≠ CTORC (overnight×signed r); ≠ OTCRC/OTCARC; ≠ CTCRC/CTCARC; ≠ ABD/Parkinson/QRSRC/QRSARC (HL);
≠ MEIRC/MEIARC; ≠ ROSAT/YZ/GK; ≠ RSRC; ≠ paused / fake leverage.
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

MODE_NAMES = ("CtoarcFade", "CtoarcWith", "CtoarcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Relative-effective-spread×signed-return lag-1 crosscorr window.
CTOARC_WIN = 24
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
            "close_to_open_abs_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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





# Close-to-close (2009) coefficients for σ² = a(u²+d²) + b c².
def close_to_open_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = CTOARC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of close-to-open (overnight) vol σ and abs mid |r|.

    Per-bar σ = |ln(O[i]/C[i-1])| (overnight gap). |r|[i]=|(M[i]−M[i−1])/M[i−1]|.
    Crosscorr window = win (a priori 24).
    ≠ CTCRC (close-to-close); ≠ Parkinson/ABD/QRSRC (HL); ≠ RSRC(realized spread).
    """
    if win < 4:
        raise ValueError("ctorc win must be >= 4")
    mid = _mid_series(bars)
    opn = np.asarray(bars["open"], dtype=np.float64)
    cls = np.asarray(bars["close"], dtype=np.float64)
    n = len(mid)
    sig = np.zeros(n, dtype=np.float64)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(n):
        o = float(opn[i])
        if i == 0:
            sig[i] = 0.0
            aabs[i] = 0.0
            continue
        c_prev = float(cls[i - 1])
        if not (np.isfinite(o) and np.isfinite(c_prev)) or o <= 0.0 or c_prev <= 0.0:
            sig[i] = 0.0
        else:
            lr = abs(math.log(o / c_prev))
            sig[i] = float(lr) if np.isfinite(lr) else 0.0
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        aabs[i] = abs(rr) if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        sw = sig[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_a = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_a += float(aabs[i - win + j])
        mu_s /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            aa = float(sw[j]) - mu_s
            bb = float(aabs[i - win + j]) - mu_a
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


def is_ctoarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_ctoarc_fade(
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
        if not is_ctoarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_ctoarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def ctoarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "CtoarcWith":
        return d
    if mode == "CtoarcFade":
        return -d
    return -d


def assert_close_to_open_abs_return_crosscorr_htf_geometry() -> None:
    """Fade helpers + CTOARC ≠ CTORC ≠ OTCRC ≠ CTCRC ≠ HL."""
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_ctoarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if ctoarc_side(1, "CtoarcFade") != -1 or ctoarc_side(1, "CtoarcWith") != 1:
        raise RuntimeError("sides")
    if not is_ctoarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 280
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.08
    # (A) overnight gap then flat open→close: CTO large, OTC≈0
    # (B) large open→close move, continuous close (tiny overnight): OTC large, CTO≈0
    # (C) wide HL flat OC: Parkinson large, CTO≈0
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        block = (i // 16) % 3
        if block == 0:
            # gap then flat bar
            if i > 0:
                level = max(40.0, float(bars_hi["close"][i - 1]) + (2.5 if (i // 16) % 6 == 0 else -2.5))
            o = level
            c = level
            hi = level + 0.04
            lo_px = max(1.0, level - 0.04)
        elif block == 1:
            # strong OTC move, continuous close
            prev_c = float(bars_hi["close"][i - 1]) if i > 0 else level
            o = prev_c
            c = max(40.0, o + (1.6 if (i % 2 == 0) else -1.6))
            hi = max(o, c) + 0.05
            lo_px = max(1.0, min(o, c) - 0.05)
            level = c
        else:
            prev_c = float(bars_hi["close"][i - 1]) if i > 0 else level
            o = prev_c
            c = prev_c
            hi = c + 3.0
            lo_px = max(1.0, c - 3.0)
            level = c
        bars_hi["time"][i] = i
        bars_hi["open"][i] = o
        bars_hi["high"][i] = hi
        bars_hi["low"][i] = lo_px
        bars_hi["close"][i] = c
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = close_to_open_abs_return_crosscorr_series(bars_hi, win=CTOARC_WIN)
    warm = CTOARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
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
    rho_flat, _ = close_to_open_abs_return_crosscorr_series(bars_flat, win=CTOARC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.rogers_satchell_return_crosscorr_htf_strats_v1 import (
        rogers_satchell_return_crosscorr_series,
    )
    from a6research.garman_klass_return_crosscorr_htf_strats_v1 import (
        garman_klass_return_crosscorr_series,
    )
    from a6research.yang_zhang_return_crosscorr_htf_strats_v1 import (
        yang_zhang_return_crosscorr_series,
    )
    from a6research.quoted_relative_spread_return_crosscorr_htf_strats_v1 import (
        quoted_relative_spread_return_crosscorr_series,
    )
    from a6research.realized_spread_return_crosscorr_htf_strats_v1 import (
        realized_spread_return_crosscorr_series,
    )
    from a6research.meilijson_return_crosscorr_htf_strats_v1 import (
        meilijson_return_crosscorr_series,
    )
    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)

    def _div(name: str, other: np.ndarray, thr: float = 0.04) -> None:
        if float(np.max(np.abs(ah - np.nan_to_num(other[lo:], nan=0.0)))) < thr:
            raise RuntimeError(f"div {name}")

    rosatrc, _ = rogers_satchell_return_crosscorr_series(bars_hi, win=24)
    _div("ROSATRC", rosatrc)
    gkrc, _ = garman_klass_return_crosscorr_series(bars_hi, win=24)
    _div("GKRC", gkrc)
    yzrc, _ = yang_zhang_return_crosscorr_series(bars_hi, win=24)
    _div("YZRC", yzrc)
    qrsrc, _ = quoted_relative_spread_return_crosscorr_series(bars_hi, win=24)
    _div("QRSRC", qrsrc)
    meirc, _ = meilijson_return_crosscorr_series(bars_hi, win=24)
    _div("MEIRC", meirc)
    rsrc, _ = realized_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(rsrc[lo:], nan=0.0)):
        raise RuntimeError("=RSRC(realized)")
    from a6research.close_to_close_return_crosscorr_htf_strats_v1 import (
        close_to_close_return_crosscorr_series,
    )
    ctcrc, _ = close_to_close_return_crosscorr_series(bars_hi, win=24)
    cn = np.nan_to_num(ctcrc[lo:], nan=0.0)
    if float(np.max(np.abs(ah - cn))) < 0.08:
        raise RuntimeError("div CTCRC (close-to-close)")
    cto_int = np.zeros(n, dtype=np.float64)
    otc_int = np.zeros(n, dtype=np.float64)
    ctc_int = np.zeros(n, dtype=np.float64)
    park_int = np.zeros(n, dtype=np.float64)
    for i in range(n):
        hi = float(bars_hi["high"][i])
        lo_v = float(bars_hi["low"][i])
        o = float(bars_hi["open"][i])
        c = float(bars_hi["close"][i])
        if o > 0 and c > 0:
            otc_int[i] = abs(math.log(c / o))
        if i > 0:
            c0 = float(bars_hi["close"][i - 1])
            if c0 > 0 and o > 0:
                cto_int[i] = abs(math.log(o / c0))
            if c0 > 0 and c > 0:
                ctc_int[i] = abs(math.log(c / c0))
        if hi > lo_v > 0:
            park_int[i] = math.log(hi / lo_v)
    corr_co = float(np.corrcoef(cto_int[1:], otc_int[1:])[0, 1])
    if not np.isfinite(corr_co) or corr_co > 0.95:
        raise RuntimeError("CTO overnight intensity must not ≅ OTC open-to-close")
    corr_cc = float(np.corrcoef(cto_int[1:], ctc_int[1:])[0, 1])
    if not np.isfinite(corr_cc) or corr_cc > 0.95:
        raise RuntimeError("CTO overnight intensity must not ≅ CTC close-to-close")
    corr_cp = float(np.corrcoef(cto_int[1:], park_int[1:])[0, 1])
    if not np.isfinite(corr_cp) or corr_cp > 0.95:
        raise RuntimeError("CTO overnight intensity must not ≅ Parkinson/ABD ln(H/L)")
    # Diverge rho vs CTORC (signed r) and OTCRC on same bars
    from a6research.close_to_open_return_crosscorr_htf_strats_v1 import (
        close_to_open_return_crosscorr_series as _ctorc_series,
    )
    from a6research.open_to_close_return_crosscorr_htf_strats_v1 import (
        open_to_close_return_crosscorr_series as _otcrc_series,
    )
    ctorc_rho, _ = _ctorc_series(bars_hi, win=24)
    cn2 = np.nan_to_num(ctorc_rho[lo:], nan=0.0)
    if float(np.max(np.abs(ah - cn2))) < 0.08:
        raise RuntimeError("div CTORC (overnight x signed r)")
    otcrc_rho, _ = _otcrc_series(bars_hi, win=24)
    on = np.nan_to_num(otcrc_rho[lo:], nan=0.0)
    if float(np.max(np.abs(ah - on))) < 0.08:
        raise RuntimeError("div OTCRC (open-to-close)")


def strat_close_to_open_abs_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "CtoarcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    ctoarc_win = int(params.get("ctoarc_win", CTOARC_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or ctoarc_win != CTOARC_WIN:
        raise ValueError("look/fade_max/ctoarc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = close_to_open_abs_return_crosscorr_series(
        bars, win=ctoarc_win
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, ctoarc_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_ctoarc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = ctoarc_side(bounce_sign, mode)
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
                reason="CLOSE_TO_OPEN_ABS_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_close_to_open_abs_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_close_to_open_abs_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"close_to_open_abs_return_crosscorr_htf": strat_close_to_open_abs_return_crosscorr_htf}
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
    "CTOARC_WIN",
    "assert_close_to_open_abs_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "close_to_open_abs_return_crosscorr_series",
    "bounce_signs",
    "is_ctoarc_climax",
    "find_ctoarc_fade",
    "ctoarc_side",
    "register_close_to_open_abs_return_crosscorr_htf_runners",
    "strat_close_to_open_abs_return_crosscorr_htf",
]
