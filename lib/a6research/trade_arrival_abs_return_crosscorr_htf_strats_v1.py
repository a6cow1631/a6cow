"""
RESEARCH_ONLY — Thick-edge candidate: trade-arrival-abs-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-arrival-return-crosscorr-htf — lag-1 cross-corr of λ × *signed r*
    (here = λ × *|r|*; count-event × absolute move).
  - ≠ unsigned-volume-abs-return-crosscorr — V × |r| (magnitude, not flag).
  - ≠ trade-arrival-intensity — climax on mean arrival level (not |ρ| of λ×|r|).
  - ≠ UVRC/SVRC/TSRC/SVARC/TSARC; ≠ UVAC/SVAC/TSA; ≠ Amihud/Kyle/OFI/RVOL.

Mechanism (frozen before any cell result) — lag-1 cross-corr of λ and |r|:
  - Per-bar trade-arrival flag λ = 1{V ≥ VOL_FLOOR} (FX-safe via tick_volume).
  - Per-bar abs mid return |r|[i] = |(mid[i]−mid[i−1]) / mid[i−1]|.
  - Rolling centered lag-1 cross-corr over TAARC_WIN (a priori = 24):
      ρ = mean((λ[k]−μ_λ)(|r|[k−1]−μ_|r|))
          / sqrt(mean((λ−μ_λ)²)·mean((|r|−μ_|r|)²))
    Warm → NaN. Soft-clamp ≈[−1,1]. Uses arrival *count flag* × abs return
    (≠ TAARC λ×signed-r; ≠ UVARC V×|r|; ≠ TAI mean intensity).
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TaarcFade → −d; TaarcWith → +d; TaarcBoth → Fade preferred.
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

MODE_NAMES = ("TaarcFade", "TaarcWith", "TaarcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Trade-arrival-flag×abs-return lag-1 crosscorr window / volume event floor.
TAARC_WIN = 24
VOL_FLOOR = 1.0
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
            "trade_arrival_abs_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def trade_arrival_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = TAARC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of trade-arrival flag λ and abs mid returns |r|.

    λ[i] = 1 if V[i] ≥ vol_floor else 0 (count-event, not volume magnitude).

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("taarc win must be >= 4")

    vol = _volume_series(bars)
    n = len(vol)
    lam = (np.nan_to_num(np.asarray(vol, dtype=np.float64), nan=0.0) >= float(vol_floor) - EPS).astype(
        np.float64
    )
    mid = _mid_series(bars)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
        else:
            rr = (m1 - m0) / m0
            aabs[i] = abs(rr) if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        lw = lam[i - win + 1 : i + 1]
        mu_l = 0.0
        mu_a = 0.0
        for j in range(win):
            mu_l += float(lw[j])
            mu_a += float(aabs[i - win + j])
        mu_l /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_l = 0.0
        den_a = 0.0
        for j in range(win):
            aa = float(lw[j]) - mu_l
            bb = float(aabs[i - win + j]) - mu_a
            num += aa * bb
            den_l += aa * aa
            den_a += bb * bb
        den = (den_l * den_a) ** 0.5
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


def is_taarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_taarc_fade(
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
        if not is_taarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_taarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def taarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "TaarcWith":
        return d
    if mode == "TaarcFade":
        return -d
    return -d


def assert_trade_arrival_abs_return_crosscorr_htf_geometry() -> None:
    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_taarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected taarc fade at j=4 sign=+1 got side={side} j={j}")
    if taarc_side(1, "TaarcFade") != -1:
        raise RuntimeError("TaarcFade must fade high trade-arrival-abs-return-crosscorr regime")
    if taarc_side(1, "TaarcWith") != 1:
        raise RuntimeError("TaarcWith must follow high trade-arrival-abs-return-crosscorr regime")
    if taarc_side(1, "TaarcBoth") != -1:
        raise RuntimeError("TaarcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_taarc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg taarc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_taarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+taarc climax must fire")
    if not is_taarc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-taarc climax must fire on |rho|")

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

    # λ=1 on large |move| bars; sign flips on a different period → |r|≠signed-r link
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        mag = 1.0 if (i % 2) == 0 else 0.05
        sgn = 1 if (i % 4) < 2 else -1
        step = sgn * mag
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9
        bars_hi["tick_volume"][i] = 100.0 if mag > 0.5 else 0.0

    rho_hi, _ = trade_arrival_abs_return_crosscorr_series(
        bars_hi, win=TAARC_WIN, vol_floor=VOL_FLOOR
    )
    warm = TAARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("TAARC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.05):
        raise RuntimeError(f"TAARC hi |rho| must be >0.05 got {hi_abs}")

    # Sparse large-move arrivals
    bars_alt = np.zeros(n, dtype=dtype)
    level_alt = float(base)
    for i in range(n):
        mag = 0.8 if (i % 3) == 0 else 0.05
        sgn = 1 if (i % 2) == 0 else -1
        step = sgn * mag
        level_alt = level_alt + step
        bars_alt["time"][i] = i
        bars_alt["open"][i] = level_alt
        bars_alt["high"][i] = level_alt + half
        bars_alt["low"][i] = level_alt - half
        bars_alt["close"][i] = level_alt + half * 0.9
        bars_alt["tick_volume"][i] = 100.0 if mag > 0.5 else 0.0

    rho_alt, _ = trade_arrival_abs_return_crosscorr_series(
        bars_alt, win=TAARC_WIN, vol_floor=VOL_FLOOR
    )
    lo = warm
    taarc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(taarc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("TAARC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.05):
        raise RuntimeError(f"TAARC structured |rho| must be >0.05 got {alt_m}")

    from a6research.trade_arrival_return_crosscorr_htf_strats_v1 import (
        trade_arrival_return_crosscorr_series,
    )
    from a6research.unsigned_volume_abs_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_abs_return_crosscorr_series,
    )
    from a6research.unsigned_volume_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_return_crosscorr_series,
    )
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )
    from a6research.trade_sign_abs_return_crosscorr_htf_strats_v1 import (
        trade_sign_abs_return_crosscorr_series,
    )
    from a6research.signed_volume_abs_return_crosscorr_htf_strats_v1 import (
        signed_volume_abs_return_crosscorr_series,
    )

    # ≠ TARC: λ tracks |r| while signed r alternates → TAARC≫0, TARC weak
    taarc_hi, _ = trade_arrival_abs_return_crosscorr_series(
        bars_hi, win=TAARC_WIN, vol_floor=VOL_FLOOR
    )
    tarc_hi, _ = trade_arrival_return_crosscorr_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    ah = np.nan_to_num(taarc_hi[lo:], nan=0.0)
    th = np.nan_to_num(tarc_hi[lo:], nan=0.0)
    if np.allclose(ah, th, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAARC path must not equal TARC on |r|-link path")
    if float(np.max(np.abs(ah - th))) < 0.1:
        raise RuntimeError("TAARC must diverge from TARC when |r| vs signed-r differ")
    if float(np.nanmean(np.abs(taarc_hi[lo:]))) < 0.05:
        raise RuntimeError("TAARC on |r|-link path must have nonzero |rho|")

    # ≠ UVARC: always-present path (λ flat, V magnitude tracks |r|)
    bars_mag = np.zeros(n, dtype=dtype)
    level_m = float(base)
    for i in range(n):
        mag = 1.0 if (i % 2) == 0 else 0.05
        sgn = 1 if (i % 4) < 2 else -1
        step = sgn * mag
        level_m = level_m + step
        bars_mag["time"][i] = i
        bars_mag["open"][i] = level_m
        bars_mag["high"][i] = level_m + half
        bars_mag["low"][i] = level_m - half
        bars_mag["close"][i] = level_m + half * 0.9
        bars_mag["tick_volume"][i] = 5000.0 if mag > 0.5 else 100.0  # all ≥ floor

    taarc_mag, _ = trade_arrival_abs_return_crosscorr_series(
        bars_mag, win=TAARC_WIN, vol_floor=VOL_FLOOR
    )
    uvarc_mag, _ = unsigned_volume_abs_return_crosscorr_series(
        bars_mag, win=24, vol_floor=VOL_FLOOR
    )
    if float(np.nanmean(np.abs(uvarc_mag[lo:]))) < 0.05:
        raise RuntimeError("UVARC on mag path must have structure")
    if float(np.nanmean(np.abs(taarc_mag[lo:]))) > 0.05:
        raise RuntimeError("TAARC on always-present path must be near-zero (λ flat)")
    tm = np.nan_to_num(taarc_mag[lo:], nan=0.0)
    um = np.nan_to_num(uvarc_mag[lo:], nan=0.0)
    if np.allclose(tm, um, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAARC path must not equal UVARC on magnitude-only path")

    # ≠ TAI / UVRC on bars_hi; ≠ TSARC/SVARC on CLV-poison (sell when λ=1)
    tai_hi, _ = trade_arrival_intensity_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    uvrc_hi, _ = unsigned_volume_return_crosscorr_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    for name, ser in (("TAI", tai_hi), ("UVRC", uvrc_hi)):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(ah, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TAARC path must not equal {name} path")

    bars_peer = np.zeros(n, dtype=dtype)
    level_p = float(base)
    for i in range(n):
        mag = 1.0 if (i % 2) == 0 else 0.05
        sgn = 1 if (i % 4) < 2 else -1
        step = sgn * mag
        level_p = level_p + step
        bars_peer["time"][i] = i
        bars_peer["open"][i] = level_p
        bars_peer["high"][i] = level_p + half
        bars_peer["low"][i] = level_p - half
        if mag > 0.5:
            bars_peer["close"][i] = level_p - half * 0.9  # sell on arrival
            bars_peer["tick_volume"][i] = 100.0
        else:
            bars_peer["close"][i] = level_p + half * 0.9
            bars_peer["tick_volume"][i] = 0.0
    taarc_p, _ = trade_arrival_abs_return_crosscorr_series(
        bars_peer, win=TAARC_WIN, vol_floor=VOL_FLOOR
    )
    tsarc_p, _ = trade_sign_abs_return_crosscorr_series(
        bars_peer, win=24, vol_floor=VOL_FLOOR
    )
    svarc_p, _ = signed_volume_abs_return_crosscorr_series(
        bars_peer, win=24, vol_floor=VOL_FLOOR
    )
    ap = np.nan_to_num(taarc_p[lo:], nan=0.0)
    if float(np.nanmean(np.abs(taarc_p[lo:]))) < 0.05:
        raise RuntimeError("TAARC on peer-poison path must have nonzero |rho|")
    for name, ser in (("TSARC", tsarc_p), ("SVARC", svarc_p)):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(ap, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TAARC path must not equal {name} path")
        if float(np.max(np.abs(ap - other))) < 0.05:
            raise RuntimeError(f"TAARC must diverge from {name} on peer-poison path")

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
        other, _ = fn(bars_alt, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(taarc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TAARC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(taarc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAARC path must not equal Amihud path")


def strat_trade_arrival_abs_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "TaarcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    taarc_win = int(params.get("taarc_win", TAARC_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or taarc_win != TAARC_WIN:
        raise ValueError("look/fade_max/taarc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = trade_arrival_abs_return_crosscorr_series(
        bars,
        win=taarc_win,
        vol_floor=vol_floor,
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, taarc_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_taarc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = taarc_side(bounce_sign, mode)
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
                reason="TRADE_ARRIVAL_ABS_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_trade_arrival_abs_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_trade_arrival_abs_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"trade_arrival_abs_return_crosscorr_htf": strat_trade_arrival_abs_return_crosscorr_htf}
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
    "TAARC_WIN",
    "VOL_FLOOR",
    "assert_trade_arrival_abs_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "trade_arrival_abs_return_crosscorr_series",
    "bounce_signs",
    "is_taarc_climax",
    "find_taarc_fade",
    "taarc_side",
    "register_trade_arrival_abs_return_crosscorr_htf_runners",
    "strat_trade_arrival_abs_return_crosscorr_htf",
]
