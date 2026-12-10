"""
RESEARCH_ONLY — Thick-edge candidate: signed-quote-revision-abs-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-quote-revision-return-crosscorr — δ × *signed r*
    (here = δ=sign(Δmid) × *|r|*; volatility-link).
  - ≠ quote-arrival-abs-return-crosscorr — κ × |r| (flag, not sign).
  - ≠ quote-revision-intensity-abs-return — ι × |r| (size, not sign).
  - ≠ QARC/QAARC/QRIRC; ≠ QAR/QRI; ≠ TARC/TAARC; ≠ paused / fake leverage.
  - Ban reopening κ/ι × r/|r| and SQARC δ×r isomorphic cells.

Mechanism (frozen before any cell result) — lag-1 cross-corr of δ and |r|:
  - mid_t = (high+low)/2; Δm_t = mid_t − mid_{t−1}.
  - δ_t = sign(Δm_t) if |Δm_t|/max(mid_{t−1},ε) ≥ REV_FLOOR else 0.
  - Per-bar abs mid return |r|[i] = |(mid[i]−mid[i−1]) / mid[i−1]|.
  - Rolling centered lag-1 cross-corr over SQARC_WIN (a priori = 24):
      ρ = mean((δ[k]−μ_δ)(|r|[k−1]−μ_|r|))
          / sqrt(mean((δ−μ_δ)²)·mean((|r|−μ_|r|)²))
    Warm → NaN. Soft-clamp ≈[−1,1].
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j]).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|.
  - SqarcFade → −d; SqarcWith → +d; SqarcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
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

MODE_NAMES = ("SqarcFade", "SqarcWith", "SqarcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Signed-mid-revision×abs-return lag-1 crosscorr window / revision event floor.
SQARC_WIN = 24
REV_FLOOR = 1e-5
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
            "signed_quote_revision_abs_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def signed_quote_revision_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = SQARC_WIN,
    rev_floor: float = REV_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of signed mid-revision δ=sign(Δmid) and abs |r|.

    δ[i] = sign(Δmid[i]) if |Δmid|/mid ≥ rev_floor else 0.

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("sqarc win must be >= 4")

    mid = _mid_series(bars)
    n = len(mid)
    delta = np.zeros(n, dtype=np.float64)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
            delta[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        aabs[i] = abs(rr) if np.isfinite(rr) else 0.0
        dm = m1 - m0
        rel = abs(dm) / max(abs(m0), EPS)
        if not np.isfinite(rel) or rel < float(rev_floor) - EPS:
            delta[i] = 0.0
        elif abs(dm) <= EPS:
            delta[i] = 0.0
        else:
            delta[i] = 1.0 if dm > 0 else -1.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        dw = delta[i - win + 1 : i + 1]
        mu_d = 0.0
        mu_a = 0.0
        for j in range(win):
            mu_d += float(dw[j])
            mu_a += float(aabs[i - win + j])
        mu_d /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_d = 0.0
        den_a = 0.0
        for j in range(win):
            aa = float(dw[j]) - mu_d
            bb = float(aabs[i - win + j]) - mu_a
            num += aa * bb
            den_d += aa * aa
            den_a += bb * bb
        den = (den_d * den_a) ** 0.5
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


def is_sqarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_sqarc_fade(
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
        if not is_sqarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_sqarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def sqarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "SqarcWith":
        return d
    if mode == "SqarcFade":
        return -d
    return -d


def assert_signed_quote_revision_abs_return_crosscorr_htf_geometry() -> None:
    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_sqarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected sqarc fade at j=4 sign=+1 got side={side} j={j}")
    if sqarc_side(1, "SqarcFade") != -1:
        raise RuntimeError(
            "SqarcFade must fade high signed-quote-revision-abs-return-crosscorr regime"
        )
    if sqarc_side(1, "SqarcWith") != 1:
        raise RuntimeError(
            "SqarcWith must follow high signed-quote-revision-abs-return-crosscorr regime"
        )
    if sqarc_side(1, "SqarcBoth") != -1:
        raise RuntimeError("SqarcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_sqarc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg sqarc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_sqarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+sqarc climax must fire")
    if not is_sqarc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-sqarc climax must fire on |rho|")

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

    # Asymmetric: large ups / tiny downs → δ positively tracks |r|
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        step = 0.8 if (i % 2) == 0 else -0.05
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9
        bars_hi["tick_volume"][i] = 100.0

    rho_hi, _ = signed_quote_revision_abs_return_crosscorr_series(
        bars_hi, win=SQARC_WIN, rev_floor=REV_FLOOR
    )
    warm = SQARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("SQARC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.05):
        raise RuntimeError(f"SQARC hi |rho| must be >0.05 got {hi_abs}")

    # Block signed revisions (runs of + then −)
    bars_alt = np.zeros(n, dtype=dtype)
    level_alt = float(base)
    for i in range(n):
        step = 0.4 if (i % 8) < 4 else -0.4
        level_alt = level_alt + step
        bars_alt["time"][i] = i
        bars_alt["open"][i] = level_alt
        bars_alt["high"][i] = level_alt + half
        bars_alt["low"][i] = level_alt - half
        bars_alt["close"][i] = level_alt + half * 0.9
        bars_alt["tick_volume"][i] = 100.0

    rho_alt, _ = signed_quote_revision_abs_return_crosscorr_series(
        bars_alt, win=SQARC_WIN, rev_floor=REV_FLOOR
    )
    lo = warm
    sqarc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(sqarc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("SQARC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.02):
        raise RuntimeError(f"SQARC structured |rho| must be >0.02 got {alt_m}")

    from a6research.signed_quote_revision_return_crosscorr_htf_strats_v1 import (
        signed_quote_revision_return_crosscorr_series,
    )
    from a6research.quote_arrival_abs_return_crosscorr_htf_strats_v1 import (
        quote_arrival_abs_return_crosscorr_series,
    )
    from a6research.quote_arrival_return_crosscorr_htf_strats_v1 import (
        quote_arrival_return_crosscorr_series,
    )
    from a6research.quote_revision_intensity_abs_return_crosscorr_htf_strats_v1 import (
        quote_revision_intensity_abs_return_crosscorr_series,
    )
    from a6research.trade_sign_abs_return_crosscorr_htf_strats_v1 import (
        trade_sign_abs_return_crosscorr_series,
    )

    # ≠ SQRC: fixed |r| alternating sign → SQRC high, SQARC≈0 (centered |r| flat)
    bars_fix = np.zeros(n, dtype=dtype)
    level_fix = float(base)
    for i in range(n):
        step = 0.005 * level_fix if (i % 2) == 0 else -0.005 * level_fix
        level_fix = level_fix + step
        bars_fix["time"][i] = i
        bars_fix["open"][i] = level_fix
        bars_fix["high"][i] = level_fix + half
        bars_fix["low"][i] = level_fix - half
        bars_fix["close"][i] = level_fix + half * 0.9
        bars_fix["tick_volume"][i] = 100.0

    sqarc_fix, _ = signed_quote_revision_abs_return_crosscorr_series(
        bars_fix, win=SQARC_WIN, rev_floor=REV_FLOOR
    )
    sqrc_fix, _ = signed_quote_revision_return_crosscorr_series(
        bars_fix, win=24, rev_floor=REV_FLOOR
    )
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    af = np.nan_to_num(sqarc_fix[lo:], nan=0.0)
    tf = np.nan_to_num(sqrc_fix[lo:], nan=0.0)
    if float(np.nanmean(np.abs(sqrc_fix[lo:]))) < 0.05:
        raise RuntimeError("SQRC on fixed-|r| path must have structure")
    if float(np.nanmean(np.abs(sqarc_fix[lo:]))) > 0.08:
        raise RuntimeError("SQARC on fixed-|r| path must be near-zero")
    if np.allclose(af, tf, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SQARC path must not equal SQRC on fixed-|r| path")
    if float(np.max(np.abs(af - tf))) < 0.1:
        raise RuntimeError("SQARC must diverge from SQRC when |r| vs signed-r differ")

    # ≠ QAARC / QARC / QRIARC / TSARC
    qaarc_hi, _ = quote_arrival_abs_return_crosscorr_series(
        bars_hi, win=24, rev_floor=REV_FLOOR
    )
    qarc_hi, _ = quote_arrival_return_crosscorr_series(bars_hi, win=24, rev_floor=REV_FLOOR)
    qriarc_hi, _ = quote_revision_intensity_abs_return_crosscorr_series(
        bars_hi, win=24, flow_mult=1.5
    )
    tsarc_hi, _ = trade_sign_abs_return_crosscorr_series(bars_hi, win=24, vol_floor=1.0)
    for name, ser in (
        ("QAARC", qaarc_hi),
        ("QARC", qarc_hi),
        ("QRIARC", qriarc_hi),
        ("TSARC", tsarc_hi),
    ):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(ah, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SQARC path must not equal {name} path")

    from a6research.unsigned_volume_autocorr_htf_strats_v1 import (
        unsigned_volume_autocorr_series,
    )
    from a6research.signed_volume_autocorr_htf_strats_v1 import (
        signed_volume_autocorr_series,
    )
    from a6research.trade_sign_autocorr_htf_strats_v1 import trade_sign_autocorr_series
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    for name, fn in (
        ("UVAC", unsigned_volume_autocorr_series),
        ("SVAC", signed_volume_autocorr_series),
        ("TSA", trade_sign_autocorr_series),
    ):
        other, _ = fn(bars_alt, win=24, vol_floor=1.0)
        if np.allclose(sqarc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SQARC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(sqarc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SQARC path must not equal Amihud path")


def strat_signed_quote_revision_abs_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "SqarcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    sqarc_win = int(params.get("sqarc_win", SQARC_WIN))
    rev_floor = float(params.get("rev_floor", REV_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or sqarc_win != SQARC_WIN:
        raise ValueError("look/fade_max/sqarc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = signed_quote_revision_abs_return_crosscorr_series(
        bars,
        win=sqarc_win,
        rev_floor=rev_floor,
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, sqarc_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_sqarc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = sqarc_side(bounce_sign, mode)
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
                reason="SIGNED_QUOTE_REVISION_ABS_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_signed_quote_revision_abs_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_signed_quote_revision_abs_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"signed_quote_revision_abs_return_crosscorr_htf": strat_signed_quote_revision_abs_return_crosscorr_htf}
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
    "SQARC_WIN",
    "REV_FLOOR",
    "assert_signed_quote_revision_abs_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "signed_quote_revision_abs_return_crosscorr_series",
    "bounce_signs",
    "is_sqarc_climax",
    "find_sqarc_fade",
    "sqarc_side",
    "register_signed_quote_revision_abs_return_crosscorr_htf_runners",
    "strat_signed_quote_revision_abs_return_crosscorr_htf",
]
