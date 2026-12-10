"""
RESEARCH_ONLY — Thick-edge candidate: realized-spread-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ realized-spread-return-crosscorr — relative *effective* S=2|C−M|/M × r.
  - ≠ espread-rspread-htf — |ES−RS| *intensity* climax→fade (not crosscorr).
  - ≠ SQARC/SQRC; ≠ QAARC/QARC/QRIARC/QRIRC; ≠ QAR/QRI; ≠ TARC/TAARC.
  - ≠ roll-effective-spread-htf — Roll serial-cov S only.
  - ≠ amihud-illiquidity-htf — |r|/V ILLIQ average.
  - Ban reopening κ/ι/δ × r/|r| quote cells; ≠ paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of RS and r:
  - mid M_t = (high+low)/2; close P_t = C_t.
  - s_t = V·(2·CLV−1); q_t = sign(s_t) with last non-zero carry.
  - Horizon RS_TAU=1 (a priori): at bar i (≥τ) attribute trade k=i−τ:
      RS_rel[i] = 2·q_k·(P_k − M_i) / max(|M_k|,ε)
    (relative realized spread; known only when M_i arrives; ≠ ESRC |C−M|;
     ≠ |ES−RS| intensity).
  - Signed mid return r_t = (M_t − M_{t−1}) / M_{t−1}.
  - Rolling centered lag-1 cross-corr over RSRC_WIN (a priori = 24):
      ρ = mean((RS[k]−μ_RS)(r[k−1]−μ_r))
          / sqrt(mean((RS−μ_RS)²)·mean((r−μ_r)²))
    Warm → NaN (warm = win+tau+1). Soft-clamp ≈[−1,1].
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j]).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|.
  - RsrcFade → −d; RsrcWith → +d; RsrcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.glosten_harris_htf_strats_v1 import trade_direction_from_signed
from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("RsrcFade", "RsrcWith", "RsrcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Relative-realized-spread×signed-return lag-1 crosscorr window / horizon.
RSRC_WIN = 24
RS_TAU = 1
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
            "realized_spread_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def realized_spread_return_crosscorr_series(
    bars: np.ndarray,
    win: int = RSRC_WIN,
    tau: int = RS_TAU,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of relative realized spread RS and signed r.

    At bar i (≥τ), trade k=i−τ:
      RS_rel[i] = 2·q_k·(P_k − M_i) / max(|M_k|,ε)
    r[i] = (M[i] − M[i−1]) / M[i−1]

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("rsrc win must be >= 4")
    if tau < 1:
        raise ValueError("rsrc tau must be >= 1")

    mid = _mid_series(bars)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(mid)
    signed, _vol = signed_volume_series(bars)
    q = trade_direction_from_signed(signed)

    rs = np.zeros(n, dtype=np.float64)
    ret = np.zeros(n, dtype=np.float64)
    for i in range(n):
        if i >= tau:
            k = i - tau
            mk = float(mid[k])
            mi = float(mid[i])
            pk = float(close[k])
            qk = float(q[k])
            if (
                np.isfinite(mk)
                and np.isfinite(mi)
                and np.isfinite(pk)
                and np.isfinite(qk)
                and abs(mk) > EPS
                and abs(qk) > EPS
            ):
                val = 2.0 * qk * (pk - mi) / abs(mk)
                rs[i] = float(val) if np.isfinite(val) else 0.0
            else:
                rs[i] = 0.0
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
    warm = win + tau + 1
    for i in range(warm, n):
        sw = rs[i - win + 1 : i + 1]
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
            if rr > 1.0:
                rr = 1.0
            elif rr < -1.0:
                rr = -1.0
        rho[i] = rr
        if abs(rr) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if rr > 0 else -1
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


def is_rsrc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_rsrc_fade(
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
        if not is_rsrc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_rsrc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def rsrc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "RsrcWith":
        return d
    if mode == "RsrcFade":
        return -d
    return -d


def assert_realized_spread_return_crosscorr_htf_geometry() -> None:

    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_rsrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected rsrc fade at j=4 sign=+1 got side={side} j={j}")
    if rsrc_side(1, "RsrcFade") != -1:
        raise RuntimeError(
            "RsrcFade must fade high realized-spread-return-crosscorr regime"
        )
    if rsrc_side(1, "RsrcWith") != 1:
        raise RuntimeError(
            "RsrcWith must follow high realized-spread-return-crosscorr regime"
        )
    if rsrc_side(1, "RsrcBoth") != -1:
        raise RuntimeError("RsrcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_rsrc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg rsrc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_rsrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+rsrc climax must fire")
    if not is_rsrc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-rsrc climax must fire on |rho|")

    n = 200
    dtype = np.dtype(
        [
            ("time", "i8"),
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("spread", "f8"),
            ("real_volume", "f8"),
        ]
    )
    base = 100.0
    half = 0.05

    # Structured: directional mid moves + close biased with trade side → RS structure
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        step = 0.5 if (i % 2) == 0 else -0.08
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        hw = half * 4.0
        bars_hi["high"][i] = level + hw
        bars_hi["low"][i] = level - hw
        # Close near high on up steps → positive CLV / signed volume proxy
        bars_hi["close"][i] = level + hw * 0.9 if step > 0 else level - hw * 0.9
        bars_hi["tick_volume"][i] = 100.0

    rho_hi, _ = realized_spread_return_crosscorr_series(
        bars_hi, win=RSRC_WIN, tau=RS_TAU
    )
    warm = RSRC_WIN + RS_TAU + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("RSRC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.02):
        raise RuntimeError(f"RSRC hi |rho| must be >0.02 got {hi_abs}")

    # Flat mid → RS≈0 (M_i≈M_k) and r≈0 → rho≈0
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base + half * (0.5 if (i % 2) == 0 else -0.5)
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = realized_spread_return_crosscorr_series(
        bars_flat, win=RSRC_WIN, tau=RS_TAU
    )
    lo = warm
    flat_v = np.nan_to_num(rho_flat[lo:], nan=0.0)
    if float(np.max(np.abs(flat_v))) > 1.0 + 1e-6:
        raise RuntimeError("RSRC must stay in [-1,1]")
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("RSRC on flat-mid path must be weak")

    from a6research.effective_spread_return_crosscorr_htf_strats_v1 import (
        effective_spread_return_crosscorr_series,
    )
    from a6research.signed_quote_revision_abs_return_crosscorr_htf_strats_v1 import (
        signed_quote_revision_abs_return_crosscorr_series,
    )
    from a6research.espread_rspread_htf_strats_v1 import espread_rspread_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity
    from a6research.roll_effective_spread_htf_strats_v1 import (
        one_bar_delta,
        roll_effective_spread,
        roll_serial_cov,
    )

    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)

    # ≠ ESRC on same bars
    esrc_hi, _ = effective_spread_return_crosscorr_series(bars_hi, win=24)
    other_e = np.nan_to_num(esrc_hi[lo:], nan=0.0)
    if np.allclose(ah, other_e, rtol=1e-6, atol=1e-9):
        raise RuntimeError("RSRC path must not equal ESRC path")
    if float(np.max(np.abs(ah - other_e))) < 0.05:
        raise RuntimeError("RSRC must diverge from ESRC")

    # ≠ SQARC
    sqarc_hi, _ = signed_quote_revision_abs_return_crosscorr_series(
        bars_hi, win=24, rev_floor=1e-5
    )
    other_s = np.nan_to_num(sqarc_hi[lo:], nan=0.0)
    if np.allclose(ah, other_s, rtol=1e-6, atol=1e-9):
        raise RuntimeError("RSRC path must not equal SQARC path")

    # ≠ ES−RS intensity
    ers = espread_rspread_intensity(bars_hi, win=24, tau=1)
    ers_v = np.nan_to_num(ers[lo:], nan=0.0)
    if np.allclose(ah, ers_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("RSRC path must not equal ES-RS intensity path")

    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("RSRC path must not equal Amihud path")

    dp2 = one_bar_delta(bars_hi)
    g = roll_serial_cov(dp2, cov_win=12)
    roll_s = roll_effective_spread(g)
    if np.allclose(ah, np.nan_to_num(roll_s[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("RSRC path must not equal Roll path")


def strat_realized_spread_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "RsrcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    rsrc_win = int(params.get("rsrc_win", RSRC_WIN))
    rs_tau = int(params.get("rs_tau", RS_TAU))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or rsrc_win != RSRC_WIN or rs_tau != RS_TAU:
        raise ValueError("look/fade_max/rsrc_win/rs_tau invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = realized_spread_return_crosscorr_series(
        bars, win=rsrc_win, tau=rs_tau
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, rsrc_win + rs_tau) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_rsrc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = rsrc_side(bounce_sign, mode)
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
                reason="REALIZED_SPREAD_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_realized_spread_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_realized_spread_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"realized_spread_return_crosscorr_htf": strat_realized_spread_return_crosscorr_htf}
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
    "RSRC_WIN",
    "RS_TAU",
        "assert_realized_spread_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "realized_spread_return_crosscorr_series",
    "bounce_signs",
    "is_rsrc_climax",
    "find_rsrc_fade",
    "rsrc_side",
    "register_realized_spread_return_crosscorr_htf_runners",
    "strat_realized_spread_return_crosscorr_htf",
]
