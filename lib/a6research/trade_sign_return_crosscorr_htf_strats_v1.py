"""
RESEARCH_ONLY — Thick-edge candidate: trade-sign-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-volume-return-crosscorr-htf — lag-1 cross-corr of *signed
    volume s* × r (here = *sign(s)* × r; size-blind).
  - ≠ unsigned/signed-volume-autocorr / trade-sign-autocorr — autocorr line.
  - ≠ return-autocorr-fade — autocorr of returns alone.
  - ≠ STAI/SVAI/VAI/TAI / OFI / Kyle / Amihud / RVOL / SVP /
    size-moments / LTS / quote-timing / impact-share / paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of σ and r:
  - Per-bar signed volume s = V·(2·CLV−1); trade sign σ = sign(s) ∈ {−1,0,+1}.
  - Per-bar mid return r[i] = (mid[i]−mid[i−1]) / mid[i−1] (r[0]=0).
  - Rolling centered lag-1 cross-corr over TSRC_WIN (a priori = 24):
      ρ = mean((σ[k]−μ_σ)(r[k−1]−μ_r))
          / sqrt(mean((σ−μ_σ)²)·mean((r−μ_r)²))
    Warm → NaN. Soft-clamp ≈[−1,1]. Ignores size (≠ TSRC); ≠ TSA autocorr
    of σ; ≠ return autocorr alone; ≠ Kyle; ≠ Amihud.
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    and |ρ|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TsrcFade → −d; TsrcWith → +d; TsrcBoth → Fade preferred.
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

MODE_NAMES = ("TsrcFade", "TsrcWith", "TsrcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Trade-sign×return lag-1 crosscorr window / volume event floor.
TSRC_WIN = 24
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
            "trade_sign_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def trade_sign_return_crosscorr_series(
    bars: np.ndarray,
    win: int = TSRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of trade sign σ=sign(s) and mid returns r.

    Size-blind (≠ SVRC which uses signed volume magnitudes).

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("tsrc win must be >= 4")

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
        sw = sig[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(r[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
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


def is_tsrc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_tsrc_fade(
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
        if not is_tsrc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_tsrc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def tsrc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "TsrcWith":
        return d
    if mode == "TsrcFade":
        return -d
    return -d


def assert_trade_sign_return_crosscorr_htf_geometry() -> None:
    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_tsrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected tsrc fade at j=4 sign=+1 got side={side} j={j}")
    if tsrc_side(1, "TsrcFade") != -1:
        raise RuntimeError("TsrcFade must fade high trade-sign-return-crosscorr regime")
    if tsrc_side(1, "TsrcWith") != 1:
        raise RuntimeError("TsrcWith must follow high trade-sign-return-crosscorr regime")
    if tsrc_side(1, "TsrcBoth") != -1:
        raise RuntimeError("TsrcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_tsrc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg tsrc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_tsrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+tsrc climax must fire")
    if not is_tsrc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-tsrc climax must fire on |rho|")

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

    # Path A: signs align with lagged return, equal size → both TSRC/SVRC high +
    bars_eq = np.zeros(n, dtype=dtype)
    for i in range(n):
        step = 0.3 if (i % 2) == 0 else -0.3
        m = base + 0.01 * i + step
        bars_eq["time"][i] = i
        bars_eq["open"][i] = m
        bars_eq["high"][i] = m + half
        bars_eq["low"][i] = m - half
        prior_up = (i == 0) or ((i - 1) % 2 == 0)
        bars_eq["close"][i] = m + (half * 0.9 if prior_up else -half * 0.9)
        bars_eq["tick_volume"][i] = 1000.0

    rho_eq, _ = trade_sign_return_crosscorr_series(
        bars_eq, win=TSRC_WIN, vol_floor=VOL_FLOOR
    )
    warm = TSRC_WIN + 2
    if np.any(np.isfinite(rho_eq[:warm])):
        raise RuntimeError("TSRC before warm must be NaN")
    eq_m = float(np.nanmean(rho_eq[warm:]))
    if not (np.isfinite(eq_m) and eq_m > 0.5):
        raise RuntimeError(f"TSRC equal-size aligned must be strongly + got {eq_m}")

    # Path B: majority of signs still align (TSRC +), but HUGE volume on the
    # rare opposing-sign bars so SVRC is dragged toward 0/− while TSRC stays +.
    bars_mix = np.zeros(n, dtype=dtype)
    for i in range(n):
        step = 0.3 if (i % 2) == 0 else -0.3
        m = base + 0.01 * i + step
        bars_mix["time"][i] = i
        bars_mix["open"][i] = m
        bars_mix["high"][i] = m + half
        bars_mix["low"][i] = m - half
        prior_up = (i == 0) or ((i - 1) % 2 == 0)
        # every 5th bar: flip sign vs lagged return + huge size
        if (i % 5) == 0:
            bars_mix["close"][i] = m + (-half * 0.9 if prior_up else half * 0.9)
            bars_mix["tick_volume"][i] = 20000.0
        else:
            bars_mix["close"][i] = m + (half * 0.9 if prior_up else -half * 0.9)
            bars_mix["tick_volume"][i] = 50.0

    rho_mix, _ = trade_sign_return_crosscorr_series(
        bars_mix, win=TSRC_WIN, vol_floor=VOL_FLOOR
    )
    lo = warm
    tsrc_mix_v = np.nan_to_num(rho_mix[lo:], nan=0.0)
    if float(np.max(np.abs(tsrc_mix_v))) > 1.0 + 1e-6:
        raise RuntimeError("TSRC must stay in [-1,1]")
    tsrc_mix_m = float(np.nanmean(rho_mix[lo:]))
    if not (np.isfinite(tsrc_mix_m) and tsrc_mix_m > 0.2):
        raise RuntimeError(f"TSRC on mix path must stay + got {tsrc_mix_m}")

    # ≠ SVRC on size-poisoned path
    from a6research.signed_volume_return_crosscorr_htf_strats_v1 import (
        signed_volume_return_crosscorr_series,
    )

    svrc_mix, _ = signed_volume_return_crosscorr_series(
        bars_mix, win=24, vol_floor=VOL_FLOOR
    )
    svrc_mix_v = np.nan_to_num(svrc_mix[lo:], nan=0.0)
    if np.allclose(tsrc_mix_v, svrc_mix_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSRC path must not equal SVRC on size-poisoned")
    if float(np.max(np.abs(tsrc_mix_v - svrc_mix_v))) < 0.15:
        raise RuntimeError("TSRC must diverge from SVRC when size weights poison")
    # Keep alias for downstream ≠ checks
    bars_alt = bars_mix
    tsrc_alt_v = tsrc_mix_v
    alt_m = float(np.nanmean(np.abs(rho_mix[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.05):
        raise RuntimeError(f"TSRC mix |rho| must be >0 got {alt_m}")

    # ≠ TSA / UVAC / SVAC
    from a6research.trade_sign_autocorr_htf_strats_v1 import trade_sign_autocorr_series
    from a6research.unsigned_volume_autocorr_htf_strats_v1 import (
        unsigned_volume_autocorr_series,
    )
    from a6research.signed_volume_autocorr_htf_strats_v1 import (
        signed_volume_autocorr_series,
    )

    for name, fn in (
        ("TSA", trade_sign_autocorr_series),
        ("UVAC", unsigned_volume_autocorr_series),
        ("SVAC", signed_volume_autocorr_series),
    ):
        other, _ = fn(bars_alt, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(tsrc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TSRC path must not equal {name} path")

    # ≠ return autocorr
    mid = 0.5 * (bars_alt["high"] + bars_alt["low"])
    rets = np.zeros(n, dtype=np.float64)
    rets[1:] = np.diff(mid) / np.maximum(mid[:-1], 1e-12)
    ret_rho = np.full(n, np.nan, dtype=np.float64)
    for i in range(warm, n):
        w = rets[i - TSRC_WIN + 1 : i + 1]
        mu = float(np.mean(w))
        num = 0.0
        den = 0.0
        for k in range(1, len(w)):
            num += (w[k] - mu) * (w[k - 1] - mu)
        for k in range(len(w)):
            den += (w[k] - mu) ** 2
        ret_rho[i] = 0.0 if den <= 1e-18 else num / den
    if np.allclose(tsrc_alt_v, np.nan_to_num(ret_rho[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSRC must not equal return-autocorr path")


def strat_trade_sign_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "TsrcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    tsrc_win = int(params.get("tsrc_win", TSRC_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or tsrc_win != TSRC_WIN:
        raise ValueError("look/fade_max/tsrc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = trade_sign_return_crosscorr_series(
        bars,
        win=tsrc_win,
        vol_floor=vol_floor,
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, tsrc_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_tsrc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = tsrc_side(bounce_sign, mode)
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
                reason="TRADE_SIGN_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_trade_sign_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_trade_sign_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"trade_sign_return_crosscorr_htf": strat_trade_sign_return_crosscorr_htf}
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
    "TSRC_WIN",
    "VOL_FLOOR",
    "assert_trade_sign_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "trade_sign_return_crosscorr_series",
    "bounce_signs",
    "is_tsrc_climax",
    "find_tsrc_fade",
    "tsrc_side",
    "register_trade_sign_return_crosscorr_htf_runners",
    "strat_trade_sign_return_crosscorr_htf",
]
