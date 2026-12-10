"""
RESEARCH_ONLY — Thick-edge candidate: unsigned-volume-autocorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-volume-autocorr-htf — lag-1 *autocorr of signed volume s*
    (here = lag-1 *autocorr of unsigned volume V*; sign-blind).
  - ≠ trade-sign-autocorr-htf — lag-1 autocorr of sign(s).
  - ≠ signed-trade-arrival-intensity / signed-volume-arrival-intensity —
    rate / throughput means (here = *autocorr*).
  - ≠ volume-arrival-intensity-htf — *unsigned* throughput sum(V)/W
    (here = lag-1 autocorr of V, not mean rate).
  - ≠ trade-arrival-intensity — unsigned count rate.
  - ≠ signed-volume-persistence — same-sign run length.
  - ≠ relative-volume-thrust — single-bar V / prior LOOK mean.
  - ≠ OFI / size-moments / LTS family / trade-duration / quote-timing /
    impact-share / Kyle / VPIN / paused / fake leverage / MEANREV_STAT /
    HIGHER_MOMENT_JUMP.
  - ≠ QUOTE_TIMING … TRADE_SIGN_AUTOCORR / SIGNED_VOLUME_AUTOCORR —
    exhausted; this is *unsigned-volume lag-1 autocorr*.

Mechanism (frozen before any cell result) — lag-1 autocorr of V
(≠ UVAC signed; ≠ TSA sign; ≠ VAI sum(V)/W; ≠ RVOL; ≠ return autocorr):
  - Per-bar unsigned volume V (FX-safe via tick_volume).
  - Rolling *centered* lag-1 sample autocorr over UVAC_WIN (a priori = 24):
      μ = mean(V); ρ = mean((V−μ)(V_lag−μ)) / mean((V−μ)²)
    Warm → NaN. Bounded ≈[−1,1]. Centered required because V≥0 makes
    uncentered C1/C0 always ≥0 (≠ UVAC which uses uncentered on signed s);
    ≠ VAI mean(V); ≠ RVOL single-bar thrust.
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    and |ρ|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - UvacFade → −d; UvacWith → +d; UvacBoth → Fade preferred.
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

MODE_NAMES = ("UvacFade", "UvacWith", "UvacBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Unsigned-volume lag-1 autocorr window / volume event floor.
UVAC_WIN = 24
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
            "unsigned_volume_autocorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def unsigned_volume_autocorr_series(
    bars: np.ndarray,
    win: int = UVAC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 sample autocorr of unsigned volume V.

    Returns
    -------
    rho : lag-1 autocorr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("uvac win must be >= 4")

    vol = _volume_series(bars)
    n = len(vol)
    # vol_floor retained for API parity; UVAC uses all bars' V
    # (zeros contribute 0). Sign-blind (≠ SVAC).
    _ = float(vol_floor)

    v = np.asarray(vol, dtype=np.float64)
    v = np.nan_to_num(v, nan=0.0)
    v = np.maximum(v, 0.0)

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        window = v[i - win + 1 : i + 1]
        # Centered lag-1 sample autocorr of unsigned volume
        # (uncentered C1/C0 is always ≥0 for V≥0 — useless for fade sign).
        mu = 0.0
        for k in range(len(window)):
            mu += float(window[k])
        mu /= float(len(window))
        num = 0.0
        den = 0.0
        n_pairs = 0
        for k in range(1, len(window)):
            a = float(window[k]) - mu
            b = float(window[k - 1]) - mu
            num += a * b
            den += a * a
            n_pairs += 1
        if n_pairs < 1 or den <= EPS:
            r = 0.0
        else:
            r = float(num / den)
            if not np.isfinite(r):
                r = 0.0
            if r > 1.0:
                r = 1.0
            elif r < -1.0:
                r = -1.0
        rho[i] = r
        if abs(r) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if r > 0 else -1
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


def is_uvac_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_uvac_fade(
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
        if not is_uvac_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_uvac_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def uvac_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "UvacWith":
        return d
    if mode == "UvacFade":
        return -d
    return -d


def assert_unsigned_volume_autocorr_htf_geometry() -> None:
    # Autocorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_uvac_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected uvac fade at j=4 sign=+1 got side={side} j={j}")
    if uvac_side(1, "UvacFade") != -1:
        raise RuntimeError("UvacFade must fade high unsigned-volume-autocorr regime")
    if uvac_side(1, "UvacWith") != 1:
        raise RuntimeError("UvacWith must follow high unsigned-volume-autocorr regime")
    if uvac_side(1, "UvacBoth") != -1:
        raise RuntimeError("UvacBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_uvac_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg uvac fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_uvac_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+uvac climax must fire")
    if not is_uvac_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-uvac climax must fire on |rho|")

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

    # Persistent high-volume blocks → strongly +ρ (unsigned volume persistence).
    bars_hi = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m - 0.01
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = m + half * 0.9  # sign irrelevant for UVAC
        # long high-V runs of 8, then low-V runs of 8 → within W still high |ρ| of V
        block = (i // 8) % 2
        bars_hi["tick_volume"][i] = 2000.0 if block == 0 else 200.0

    rho_hi, _ = unsigned_volume_autocorr_series(
        bars_hi, win=UVAC_WIN, vol_floor=VOL_FLOOR
    )
    warm = UVAC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("UVAC before warm must be NaN")
    hi_m = float(np.nanmean(rho_hi[warm:]))
    if not (np.isfinite(hi_m) and hi_m > 0.3):
        raise RuntimeError(f"persistent unsigned-vol UVAC must be + got {hi_m}")

    # Strict alternating high/low volume → strongly negative ρ.
    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_alt["time"][i] = i
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        bars_alt["close"][i] = m + half * 0.9
        bars_alt["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 50.0
    rho_alt, _ = unsigned_volume_autocorr_series(
        bars_alt, win=UVAC_WIN, vol_floor=VOL_FLOOR
    )
    alt_m = float(np.nanmean(rho_alt[warm:]))
    if not (np.isfinite(alt_m) and alt_m < -0.3):
        raise RuntimeError(f"alternating unsigned-vol UVAC must be - got {alt_m}")

    # Sparse / mostly zero → low |ρ| relative to persistent.
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        bars_lo["close"][i] = m
        if (i % 7) == 0:
            bars_lo["tick_volume"][i] = 800.0
        else:
            bars_lo["tick_volume"][i] = 0.0
    rho_lo, _ = unsigned_volume_autocorr_series(
        bars_lo, win=UVAC_WIN, vol_floor=VOL_FLOOR
    )
    lo_m = float(np.nanmean(np.abs(rho_lo[warm:])))
    if lo_m >= abs(hi_m) * 0.95 and lo_m >= 0.85:
        raise RuntimeError(
            f"sparse UVAC |rho| must not match persistent got lo={lo_m} hi={hi_m}"
        )

    lo = warm
    uvac_v = np.nan_to_num(rho_hi[lo:], nan=0.0)
    uvac_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    uvac_lo_v = np.nan_to_num(rho_lo[lo:], nan=0.0)

    # ≠ SVAC: alternating signs with constant V — SVAC≈−1, UVAC≈+1
    from a6research.signed_volume_autocorr_htf_strats_v1 import (
        signed_volume_autocorr_series,
    )

    bars_sign = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_sign["time"][i] = i
        bars_sign["open"][i] = m
        bars_sign["high"][i] = m + half
        bars_sign["low"][i] = m - half
        bars_sign["close"][i] = m + (half * 0.9 if (i % 2) == 0 else -half * 0.9)
        bars_sign["tick_volume"][i] = 1000.0
    uvac_sign, _ = unsigned_volume_autocorr_series(
        bars_sign, win=UVAC_WIN, vol_floor=VOL_FLOOR
    )
    svac_sign, _ = signed_volume_autocorr_series(
        bars_sign, win=24, vol_floor=VOL_FLOOR
    )
    uvac_sign_v = np.nan_to_num(uvac_sign[lo:], nan=0.0)
    svac_sign_v = np.nan_to_num(svac_sign[lo:], nan=0.0)
    if np.allclose(uvac_sign_v, svac_sign_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC path must not equal SVAC on alternating-sign constant-V")
    # Constant V → centered UVAC ≈ 0 (no volume variance); SVAC ≈ −1 on sign flips
    if float(np.nanmean(np.abs(uvac_sign[lo:]))) > 0.15:
        raise RuntimeError("UVAC on constant-V must be near 0")
    if float(np.nanmean(svac_sign[lo:])) >= -0.2:
        raise RuntimeError("SVAC on alternating signs must be strongly -")
    if float(np.max(np.abs(uvac_sign_v - svac_sign_v))) < 0.5:
        raise RuntimeError("UVAC must diverge strongly from SVAC on sign-flip path")

    # ≠ TSA
    from a6research.trade_sign_autocorr_htf_strats_v1 import (
        trade_sign_autocorr_series,
    )

    tsa_sign, _ = trade_sign_autocorr_series(bars_sign, win=24, vol_floor=VOL_FLOOR)
    tsa_sign_v = np.nan_to_num(tsa_sign[lo:], nan=0.0)
    if np.allclose(uvac_sign_v, tsa_sign_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC path must not equal TSA path")

    # ≠ VAI unsigned throughput
    from a6research.volume_arrival_intensity_htf_strats_v1 import (
        volume_arrival_intensity_series,
    )

    vai_hi, _ = volume_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    vai_hi_v = np.nan_to_num(vai_hi[lo:], nan=0.0)
    if np.allclose(uvac_v, vai_hi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC path must not equal VAI path")
    if float(np.max(np.abs(vai_hi_v))) < 50.0:
        raise RuntimeError("VAI on block path must be large volume-scale")
    if float(np.max(np.abs(uvac_v - vai_hi_v))) < 50.0:
        raise RuntimeError("UVAC must diverge from VAI by volume scale")

    # ≠ RVOL≈1 proxy
    rvol_proxy = np.ones(len(uvac_alt_v), dtype=np.float64)
    if np.allclose(uvac_alt_v, rvol_proxy, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC must not equal RVOL≈1 proxy")

    # ≠ SVAI / STAI / TAI / OFI on alt path
    from a6research.signed_volume_arrival_intensity_htf_strats_v1 import (
        signed_volume_arrival_intensity_series,
    )
    from a6research.signed_trade_arrival_intensity_htf_strats_v1 import (
        signed_trade_arrival_intensity_series,
    )
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import (
        rolling_ofi_ratio,
        signed_volume_series as _sv,
    )

    for name, fn in (
        ("SVAI", signed_volume_arrival_intensity_series),
        ("STAI", signed_trade_arrival_intensity_series),
        ("TAI", trade_arrival_intensity_series),
    ):
        other, _ = fn(bars_alt, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(uvac_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"UVAC path must not equal {name} path")

    s_a, v_a = _sv(bars_alt)
    ofi_a = rolling_ofi_ratio(s_a, v_a, win=24)
    if np.allclose(uvac_alt_v, np.nan_to_num(ofi_a[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC path must not equal OFI path")

    if float(np.max(np.abs(uvac_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("UVAC must stay in [-1,1]")

    # ≠ return autocorr
    mid = 0.5 * (bars_alt["high"] + bars_alt["low"])
    rets = np.zeros(n, dtype=np.float64)
    rets[1:] = np.diff(mid) / np.maximum(mid[:-1], 1e-12)
    ret_rho = np.full(n, np.nan, dtype=np.float64)
    for i in range(warm, n):
        w = rets[i - UVAC_WIN + 1 : i + 1]
        mu = float(np.mean(w))
        num = 0.0
        den = 0.0
        for k in range(1, len(w)):
            num += (w[k] - mu) * (w[k - 1] - mu)
        for k in range(len(w)):
            den += (w[k] - mu) ** 2
        ret_rho[i] = 0.0 if den <= 1e-18 else num / den
    ret_v = np.nan_to_num(ret_rho[lo:], nan=0.0)
    if np.allclose(uvac_alt_v, ret_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC must not equal price-return autocorr path")


def strat_unsigned_volume_autocorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "UvacFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    uvac_win = int(params.get("uvac_win", UVAC_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or uvac_win != UVAC_WIN:
        raise ValueError("look/fade_max/uvac_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = unsigned_volume_autocorr_series(
        bars,
        win=uvac_win,
        vol_floor=vol_floor,
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, uvac_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_uvac_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = uvac_side(bounce_sign, mode)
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
                reason="UNSIGNED_VOLUME_AUTOCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_unsigned_volume_autocorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_unsigned_volume_autocorr_htf_runners requires w2 or prior bind"
        )
    runners = {"unsigned_volume_autocorr_htf": strat_unsigned_volume_autocorr_htf}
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
    "UVAC_WIN",
    "VOL_FLOOR",
    "assert_unsigned_volume_autocorr_htf_geometry",
    "bind_wave2_helpers",
    "unsigned_volume_autocorr_series",
    "bounce_signs",
    "is_uvac_climax",
    "find_uvac_fade",
    "uvac_side",
    "register_unsigned_volume_autocorr_htf_runners",
    "strat_unsigned_volume_autocorr_htf",
]
