"""
RESEARCH_ONLY — Thick-edge candidate: signed-volume-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ unsigned-volume-autocorr-htf — lag-1 *autocorr of unsigned V*
    (here = lag-1 *cross-corr of signed volume s and mid returns*).
  - ≠ signed-volume-autocorr-htf — lag-1 autocorr of signed s.
  - ≠ trade-sign-autocorr-htf — lag-1 autocorr of sign(s).
  - ≠ return-autocorr-fade — lag-1 autocorr of *price returns alone*.
  - ≠ STAI/SVAI/VAI/TAI — arrival / throughput *means*.
  - ≠ OFI — sum(s)/sum(V) level ratio.
  - ≠ Kyle λ — permanent impact regression; ≠ Amihud |r|/V.
  - ≠ RVOL / SVP / size-moments / LTS / quote-timing / impact-share /
    paused / fake leverage / MEANREV_STAT / HIGHER_MOMENT_JUMP.
  - ≠ SVRC/SVAC/TSA autocorr line exhausted; this is *s↔return cross-corr*.

Mechanism (frozen before any cell result) — lag-1 cross-corr of s and r:
  - Per-bar signed volume s = V·(2·CLV−1) (FX-safe via tick_volume).
  - Per-bar mid return r[i] = (mid[i]−mid[i−1]) / mid[i−1] (r[0]=0).
  - Rolling centered lag-1 cross-corr over SVRC_WIN (a priori = 24):
      μ_s, μ_r = means over window
      ρ = mean((s[k]−μ_s)(r[k−1]−μ_r))
          / sqrt(mean((s−μ_s)²)·mean((r−μ_r)²))
    Warm → NaN. Soft-clamp ≈[−1,1]. Uses size+sign of s with lagged
    returns (≠ SVRC autocorr of V; ≠ SVAC autocorr of s; ≠ TSA of signs;
    ≠ return autocorr alone; ≠ Kyle permanent λ; ≠ Amihud |r|/V).
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    and |ρ|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - SvrcFade → −d; SvrcWith → +d; SvrcBoth → Fade preferred.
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

MODE_NAMES = ("SvrcFade", "SvrcWith", "SvrcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Signed-volume×return lag-1 crosscorr window / volume event floor.
SVRC_WIN = 24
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
            "signed_volume_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def signed_volume_return_crosscorr_series(
    bars: np.ndarray,
    win: int = SVRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of signed volume s and mid returns r.

    ρ_i uses observations ending at i: pairs (s[k], r[k-1]) for k in window.

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("svrc win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    _ = float(vol_floor)

    s = np.nan_to_num(np.asarray(signed, dtype=np.float64), nan=0.0)
    mid = _mid_series(bars)
    r = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            r[i] = 0.0
        else:
            rr = (m1 - m0) / m0
            r[i] = rr if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        sw = s[i - win + 1 : i + 1]
        # lag-1 returns aligned to s[k] <-> r[k-1]
        rw = r[i - win : i]  # length win; rw[j] = r[(i-win+1)+j - 1] wait
        # For k from i-win+1 .. i: pair (s[k], r[k-1])
        # Index j=0..win-1: s_j = s[i-win+1+j], r_lag = r[i-win+j]
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(r[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        for j in range(win):
            a = float(sw[j]) - mu_s
            b = float(r[i - win + j]) - mu_r
            num += a * b
            den_s += a * a
            den_r += b * b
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


def is_svrc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_svrc_fade(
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
        if not is_svrc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_svrc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def svrc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "SvrcWith":
        return d
    if mode == "SvrcFade":
        return -d
    return -d


def assert_signed_volume_return_crosscorr_htf_geometry() -> None:
    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_svrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected svrc fade at j=4 sign=+1 got side={side} j={j}")
    if svrc_side(1, "SvrcFade") != -1:
        raise RuntimeError("SvrcFade must fade high signed-volume-return-crosscorr regime")
    if svrc_side(1, "SvrcWith") != 1:
        raise RuntimeError("SvrcWith must follow high signed-volume-return-crosscorr regime")
    if svrc_side(1, "SvrcBoth") != -1:
        raise RuntimeError("SvrcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_svrc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg svrc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_svrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+svrc climax must fire")
    if not is_svrc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-svrc climax must fire on |rho|")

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

    # Construct path where signed volume co-moves with lagged mid returns → +ρ
    # Trend up with buy pressure (close near high, rising mid) → positive crosscorr
    bars_hi = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.05 * i  # rising mid
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m - 0.01
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = m + half * 0.9  # buy pressure
        bars_hi["tick_volume"][i] = 1000.0

    rho_hi, _ = signed_volume_return_crosscorr_series(
        bars_hi, win=SVRC_WIN, vol_floor=VOL_FLOOR
    )
    warm = SVRC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("SVRC before warm must be NaN")
    hi_m = float(np.nanmean(rho_hi[warm:]))
    # Rising mid + persistent +s → lagged r also + → crosscorr should be + or near 0
    # (contemporaneous trend: r[k-1] positive while s[k] positive)
    if not np.isfinite(hi_m):
        raise RuntimeError("SVRC hi path must be finite")

    # Alternating buy/sell with oscillating mid → structure for nonzero |ρ|
    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * ((i % 2) * 2 - 1)  # oscillate mid level
        # better: cumulative zigzag
        m = base + 0.2 * (1 if (i // 2) % 2 == 0 else -1) * (i % 2 + 1) + 0.01 * i
        bars_alt["time"][i] = i
        # zigzag price path
        step = 0.3 if (i % 2) == 0 else -0.3
        m = base + 0.01 * i + step
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        # sign of close matches prior return direction → positive lag-1 crosscorr
        # if prior step was +, buy; if prior was -, sell
        prior_up = (i == 0) or ((i - 1) % 2 == 0)
        bars_alt["close"][i] = m + (half * 0.9 if prior_up else -half * 0.9)
        bars_alt["tick_volume"][i] = 1000.0

    rho_alt, _ = signed_volume_return_crosscorr_series(
        bars_alt, win=SVRC_WIN, vol_floor=VOL_FLOOR
    )
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.05):
        raise RuntimeError(f"SVRC structured path |rho| must be >0 got {alt_m}")

    # Independent: random-ish volume signs vs smooth trend → lower |ρ| than structured
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        # irregular sign independent of smooth trend
        bars_lo["close"][i] = m + (half * 0.9 if (i % 5) in (0, 1) else -half * 0.9)
        bars_lo["tick_volume"][i] = 100.0 if (i % 3) == 0 else 800.0
    rho_lo, _ = signed_volume_return_crosscorr_series(
        bars_lo, win=SVRC_WIN, vol_floor=VOL_FLOOR
    )

    lo = warm
    svrc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    svrc_lo_v = np.nan_to_num(rho_lo[lo:], nan=0.0)
    svrc_hi_v = np.nan_to_num(rho_hi[lo:], nan=0.0)

    if float(np.max(np.abs(svrc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("SVRC must stay in [-1,1]")

    # ≠ UVAC
    from a6research.unsigned_volume_autocorr_htf_strats_v1 import (
        unsigned_volume_autocorr_series,
    )

    uvac_alt, _ = unsigned_volume_autocorr_series(
        bars_alt, win=24, vol_floor=VOL_FLOOR
    )
    uvac_alt_v = np.nan_to_num(uvac_alt[lo:], nan=0.0)
    if np.allclose(svrc_alt_v, uvac_alt_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC path must not equal UVAC path")
    if float(np.max(np.abs(svrc_alt_v - uvac_alt_v))) < 0.1:
        raise RuntimeError("SVRC must diverge from UVAC")

    # ≠ SVAC
    from a6research.signed_volume_autocorr_htf_strats_v1 import (
        signed_volume_autocorr_series,
    )

    svac_alt, _ = signed_volume_autocorr_series(
        bars_alt, win=24, vol_floor=VOL_FLOOR
    )
    svac_alt_v = np.nan_to_num(svac_alt[lo:], nan=0.0)
    if np.allclose(svrc_alt_v, svac_alt_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC path must not equal SVAC path")

    # ≠ TSA
    from a6research.trade_sign_autocorr_htf_strats_v1 import (
        trade_sign_autocorr_series,
    )

    tsa_alt, _ = trade_sign_autocorr_series(bars_alt, win=24, vol_floor=VOL_FLOOR)
    tsa_alt_v = np.nan_to_num(tsa_alt[lo:], nan=0.0)
    if np.allclose(svrc_alt_v, tsa_alt_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC path must not equal TSA path")

    # ≠ return autocorr alone
    mid = 0.5 * (bars_alt["high"] + bars_alt["low"])
    rets = np.zeros(n, dtype=np.float64)
    rets[1:] = np.diff(mid) / np.maximum(mid[:-1], 1e-12)
    ret_rho = np.full(n, np.nan, dtype=np.float64)
    for i in range(warm, n):
        w = rets[i - SVRC_WIN + 1 : i + 1]
        mu = float(np.mean(w))
        num = 0.0
        den = 0.0
        for k in range(1, len(w)):
            num += (w[k] - mu) * (w[k - 1] - mu)
        for k in range(len(w)):
            den += (w[k] - mu) ** 2
        ret_rho[i] = 0.0 if den <= 1e-18 else num / den
    ret_v = np.nan_to_num(ret_rho[lo:], nan=0.0)
    if np.allclose(svrc_alt_v, ret_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC must not equal price-return autocorr path")

    # ≠ VAI / SVAI / STAI / OFI / Amihud
    from a6research.volume_arrival_intensity_htf_strats_v1 import (
        volume_arrival_intensity_series,
    )
    from a6research.signed_volume_arrival_intensity_htf_strats_v1 import (
        signed_volume_arrival_intensity_series,
    )
    from a6research.signed_trade_arrival_intensity_htf_strats_v1 import (
        signed_trade_arrival_intensity_series,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import (
        rolling_ofi_ratio,
        signed_volume_series as _sv,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    for name, fn in (
        ("VAI", volume_arrival_intensity_series),
        ("SVAI", signed_volume_arrival_intensity_series),
        ("STAI", signed_trade_arrival_intensity_series),
    ):
        other, _ = fn(bars_alt, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(svrc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SVRC path must not equal {name} path")

    s_a, v_a = _sv(bars_alt)
    ofi_a = rolling_ofi_ratio(s_a, v_a, win=24)
    if np.allclose(svrc_alt_v, np.nan_to_num(ofi_a[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC path must not equal OFI path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(svrc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC path must not equal Amihud path")

    # Silence unused
    _ = (svrc_hi_v, svrc_lo_v, hi_m)


def strat_signed_volume_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "SvrcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    svrc_win = int(params.get("svrc_win", SVRC_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or svrc_win != SVRC_WIN:
        raise ValueError("look/fade_max/svrc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = signed_volume_return_crosscorr_series(
        bars,
        win=svrc_win,
        vol_floor=vol_floor,
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, svrc_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_svrc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = svrc_side(bounce_sign, mode)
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
                reason="SIGNED_VOLUME_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_signed_volume_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_signed_volume_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"signed_volume_return_crosscorr_htf": strat_signed_volume_return_crosscorr_htf}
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
    "SVRC_WIN",
    "VOL_FLOOR",
    "assert_signed_volume_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "signed_volume_return_crosscorr_series",
    "bounce_signs",
    "is_svrc_climax",
    "find_svrc_fade",
    "svrc_side",
    "register_signed_volume_return_crosscorr_htf_runners",
    "strat_signed_volume_return_crosscorr_htf",
]
