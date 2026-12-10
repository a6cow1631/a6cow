"""
RESEARCH_ONLY — Thick-edge candidate: trade-sign-abs-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-volume-abs-return-crosscorr-htf — lag-1 cross-corr of *signed s* × |r|
    (here = *sign(s)* × |r|; size-blind).
  - ≠ unsigned-volume-abs-return-crosscorr-htf — *unsigned V* × |r|.
  - ≠ trade-sign-return-crosscorr-htf — σ × *signed* r (not |r|).
  - ≠ signed-volume-return-crosscorr-htf — s × signed r.
  - ≠ UVAC/SVAC/TSA autocorr; ≠ return-autocorr alone.
  - ≠ Amihud |r|/V; ≠ Kyle / OFI / STAI/SVAI/VAI/TAI / RVOL / paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of σ and |r|:
  - Per-bar signed volume s = V·(2·CLV−1); trade sign σ = sign(s) ∈ {−1,0,+1}.
  - Per-bar mid return r; abs-return a = |r|.
  - Rolling centered lag-1 cross-corr over TSARC_WIN (a priori = 24):
      ρ = mean((σ[k]−μ_σ)(a[k−1]−μ_a))
          / sqrt(mean((σ−μ_σ)²)·mean((a−μ_a)²))
    Warm → NaN. Soft-clamp ≈[−1,1]. Size-blind (≠ TSARC s×|r|; ≠ UVARC V×|r|;
    ≠ TSRC σ×signed-r; ≠ Amihud |r|/V).
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    and |ρ|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TsarcFade → −d; TsarcWith → +d; TsarcBoth → Fade preferred.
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

MODE_NAMES = ("TsarcFade", "TsarcWith", "TsarcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Trade-sign×|return| lag-1 crosscorr window / volume event floor.
TSARC_WIN = 24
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
            "trade_sign_abs_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def trade_sign_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = TSARC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of trade sign σ=sign(s) and abs mid returns |r|.

    Size-blind (≠ SVARC which uses signed volume magnitudes; ≠ UVARC unsigned V).

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("tsarc win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    _ = float(vol_floor)

    sig = np.zeros(n, dtype=np.float64)
    for i in range(n):
        sv = float(signed[i]) if np.isfinite(signed[i]) else 0.0
        if abs(sv) <= EPS:
            sig[i] = 0.0
        elif sv > 0:
            sig[i] = 1.0
        else:
            sig[i] = -1.0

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


def is_tsarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_tsarc_fade(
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
        if not is_tsarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_tsarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def tsarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "TsarcWith":
        return d
    if mode == "TsarcFade":
        return -d
    return -d


def assert_trade_sign_abs_return_crosscorr_htf_geometry() -> None:
    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_tsarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected tsarc fade at j=4 sign=+1 got side={side} j={j}")
    if tsarc_side(1, "TsarcFade") != -1:
        raise RuntimeError("TsarcFade must fade high trade-sign-abs-return-crosscorr regime")
    if tsarc_side(1, "TsarcWith") != 1:
        raise RuntimeError("TsarcWith must follow high trade-sign-abs-return-crosscorr regime")
    if tsarc_side(1, "TsarcBoth") != -1:
        raise RuntimeError("TsarcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_tsarc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg tsarc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_tsarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+tsarc climax must fire")
    if not is_tsarc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-tsarc climax must fire on |rho|")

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

    # σ tracks lagged |r|: buy after large |r|, sell after small — size constant
    bars_hi = np.zeros(n, dtype=dtype)
    for i in range(n):
        mag = 0.8 if (i % 4) < 2 else 0.05
        sgn = 1 if (i % 2) == 0 else -1
        m = base + 0.01 * i + sgn * mag
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        prev_large = (i >= 1) and (((i - 1) % 4) < 2)
        if prev_large:
            bars_hi["close"][i] = m + half * 0.9
        else:
            bars_hi["close"][i] = m - half * 0.9
        bars_hi["tick_volume"][i] = 1000.0  # size-blind: constant V

    rho_hi, _ = trade_sign_abs_return_crosscorr_series(
        bars_hi, win=TSARC_WIN, vol_floor=VOL_FLOOR
    )
    warm = TSARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("TSARC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.05):
        raise RuntimeError(f"TSARC hi |rho| must be >0.05 got {hi_abs}")

    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        step = 0.5 if (i % 3) == 0 else 0.02
        m = base + 0.02 * i + step * (1 if (i % 2) == 0 else -1)
        bars_alt["time"][i] = i
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        bars_alt["close"][i] = m + (half * 0.9 if (i % 2) == 0 else -half * 0.9)
        bars_alt["tick_volume"][i] = 1000.0

    rho_alt, _ = trade_sign_abs_return_crosscorr_series(
        bars_alt, win=TSARC_WIN, vol_floor=VOL_FLOOR
    )
    lo = warm
    tsarc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(tsarc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("TSARC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.02):
        raise RuntimeError(f"TSARC structured |rho| must be >0 got {alt_m}")

    # ≠ SVARC / UVARC / TSRC / SVRC: size-poison — V varies with |r| but σ flips independently
    bars_sz = np.zeros(n, dtype=dtype)
    for i in range(n):
        mag = 0.8 if (i % 4) < 2 else 0.05
        sgn = 1 if (i % 2) == 0 else -1
        m = base + 0.01 * i + sgn * mag
        bars_sz["time"][i] = i
        bars_sz["open"][i] = m
        bars_sz["high"][i] = m + half
        bars_sz["low"][i] = m - half
        prev_large = (i >= 1) and (((i - 1) % 4) < 2)
        # σ flips every bar (sign-blind of |r|); V high after large |r|
        if (i % 2) == 0:
            bars_sz["close"][i] = m + half * 0.9
        else:
            bars_sz["close"][i] = m - half * 0.9
        bars_sz["tick_volume"][i] = 5000.0 if prev_large else 100.0

    from a6research.signed_volume_abs_return_crosscorr_htf_strats_v1 import (
        signed_volume_abs_return_crosscorr_series,
    )
    from a6research.unsigned_volume_abs_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_abs_return_crosscorr_series,
    )
    from a6research.trade_sign_return_crosscorr_htf_strats_v1 import (
        trade_sign_return_crosscorr_series,
    )
    from a6research.signed_volume_return_crosscorr_htf_strats_v1 import (
        signed_volume_return_crosscorr_series,
    )

    tsarc_sz, _ = trade_sign_abs_return_crosscorr_series(
        bars_sz, win=TSARC_WIN, vol_floor=VOL_FLOOR
    )
    svarc_sz, _ = signed_volume_abs_return_crosscorr_series(
        bars_sz, win=24, vol_floor=VOL_FLOOR
    )
    uvarc_sz, _ = unsigned_volume_abs_return_crosscorr_series(
        bars_sz, win=24, vol_floor=VOL_FLOOR
    )
    tsrc_sz, _ = trade_sign_return_crosscorr_series(
        bars_sz, win=24, vol_floor=VOL_FLOOR
    )
    svrc_sz, _ = signed_volume_return_crosscorr_series(
        bars_sz, win=24, vol_floor=VOL_FLOOR
    )
    ta = np.nan_to_num(tsarc_sz[lo:], nan=0.0)
    sa = np.nan_to_num(svarc_sz[lo:], nan=0.0)
    ua = np.nan_to_num(uvarc_sz[lo:], nan=0.0)
    tc = np.nan_to_num(tsrc_sz[lo:], nan=0.0)
    sb = np.nan_to_num(svrc_sz[lo:], nan=0.0)
    if np.allclose(ta, sa, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSARC path must not equal SVARC on size-poison path")
    if float(np.max(np.abs(ta - sa))) < 0.05:
        raise RuntimeError("TSARC must diverge from SVARC when size vs sign disagree")
    if np.allclose(ta, ua, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSARC path must not equal UVARC path")
    if np.allclose(ta, tc, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSARC path must not equal TSRC (signed-r) path")
    if np.allclose(ta, sb, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSARC path must not equal SVRC path")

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
        if np.allclose(tsarc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TSARC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(tsarc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSARC path must not equal Amihud path")


def strat_trade_sign_abs_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "TsarcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    tsarc_win = int(params.get("tsarc_win", TSARC_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or tsarc_win != TSARC_WIN:
        raise ValueError("look/fade_max/tsarc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = trade_sign_abs_return_crosscorr_series(
        bars,
        win=tsarc_win,
        vol_floor=vol_floor,
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, tsarc_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_tsarc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = tsarc_side(bounce_sign, mode)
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
                reason="TRADE_SIGN_ABS_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_trade_sign_abs_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_trade_sign_abs_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"trade_sign_abs_return_crosscorr_htf": strat_trade_sign_abs_return_crosscorr_htf}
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
    "TSARC_WIN",
    "VOL_FLOOR",
    "assert_trade_sign_abs_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "trade_sign_abs_return_crosscorr_series",
    "bounce_signs",
    "is_tsarc_climax",
    "find_tsarc_fade",
    "tsarc_side",
    "register_trade_sign_abs_return_crosscorr_htf_runners",
    "strat_trade_sign_abs_return_crosscorr_htf",
]
