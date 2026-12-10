"""
RESEARCH_ONLY — Thick-edge candidate: trade-sign-autocorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-trade-arrival-intensity-htf — *signed count* rate
    sum(sign(s))/W (here = lag-1 *autocorr* of sign(s); climax on |ρ|).
  - ≠ signed-volume-arrival-intensity-htf — *signed volume* throughput
    sum(s)/W.
  - ≠ volume-arrival-intensity-htf — *unsigned* throughput sum(V)/W.
  - ≠ trade-arrival-intensity-htf — pure *unsigned count* arrival rate
    sum(trade_flag)/W.
  - ≠ trade-size-kurtosis / skew / dispersion / mean — size-moment family.
  - ≠ large-trade-share / signed-large-trade-share /
    large-trade-count-share / signed-large-trade-count-share.
  - ≠ trade-duration-htf — mean inter-trade waiting time.
  - ≠ quote-arrival-rate / quote-duration / trade-quote-ratio /
    quote-revision-intensity — quote-timing family (paused).
  - ≠ relative-volume-thrust — single-bar V / prior LOOK mean.
  - ≠ OFI — signed imbalance *ratio* sum(s)/sum(V).
  - ≠ return-autocorr-fade — lag-1 autocorr of *price returns*
    (here = lag-1 autocorr of *trade signs*).
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT / HIGHER_MOMENT_JUMP — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY /
    TRADE_SIZE_DISPERSION / TRADE_SIZE_SKEW / TRADE_SIZE_KURTOSIS /
    TRADE_ARRIVAL_INTENSITY / VOLUME_ARRIVAL_INTENSITY /
    SIGNED_VOLUME_ARRIVAL_INTENSITY / SIGNED_TRADE_ARRIVAL_INTENSITY —
    exhausted; this is *trade-sign lag-1 autocorr* layer.

Mechanism (frozen before any cell result) — lag-1 autocorr of sign(s)
(≠ TSA signed count rate; ≠ SVAI; ≠ VAI; ≠ TAI; ≠ OFI; ≠ return autocorr):
  - Per-bar signed volume s = V·(2·CLV−1) (FX-safe via tick_volume).
  - Per-bar trade sign σ = sign(s) ∈ {−1, 0, +1} (0 if |s|≈0 / no event).
  - Rolling uncentered lag-1 autocorr (Lillo–Farmer) over TSA_WIN
    (a priori = 24) observations ending at i (W−1 lag pairs):
      ρ = mean(σ[k]·σ[k−1]) / mean(σ[k]²)
    Warm → NaN. Bounded ≈[−1,1]. Constant-sign → +1 (≠ centered den=0).
    Ignores size (≠ signed-volume autocorr); ≠ STAI mean(σ);
    ≠ OFI volume-weighted ratio; no size moments.
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    and |ρ|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TsaFade → −d; TsaWith → +d; TsaBoth → Fade preferred.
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

MODE_NAMES = ("TsaFade", "TsaWith", "TsaBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Trade-sign lag-1 autocorr window / volume event floor.
TSA_WIN = 24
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
            "trade_sign_autocorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def trade_sign_autocorr_series(
    bars: np.ndarray,
    win: int = TSA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 sample autocorr of trade signs σ=sign(s).

    Returns
    -------
    rho : lag-1 autocorr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("tsa win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    # vol_floor retained for API parity; TSA uses all bars' signs
    # (zeros / |s|≈0 → σ=0). Ignores size (≠ signed-volume autocorr).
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

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    # Need W observations for W-1 lag pairs; warm = win + 2
    warm = win + 2
    for i in range(warm, n):
        window = sig[i - win + 1 : i + 1]
        # Uncentered lag-1 autocorr (Lillo–Farmer style):
        # C = mean(σ_t σ_{t-1}) / mean(σ_t²)
        # Handles constant-sign windows (ρ→+1) where centered autocorr
        # would have den=0. Bounded ≈[-1,1].
        num = 0.0
        den = 0.0
        n_pairs = 0
        for k in range(1, len(window)):
            a = float(window[k])
            b = float(window[k - 1])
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


def is_tsa_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_tsa_fade(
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
        if not is_tsa_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_tsa_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def tsa_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "TsaWith":
        return d
    if mode == "TsaFade":
        return -d
    return -d


def assert_trade_sign_autocorr_htf_geometry() -> None:
    # Autocorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_tsa_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected tsa fade at j=4 sign=+1 got side={side} j={j}")
    if tsa_side(1, "TsaFade") != -1:
        raise RuntimeError("TsaFade must fade high trade-sign-autocorr regime")
    if tsa_side(1, "TsaWith") != 1:
        raise RuntimeError("TsaWith must follow high trade-sign-autocorr regime")
    if tsa_side(1, "TsaBoth") != -1:
        raise RuntimeError("TsaBoth prefers fade")
    # Negative climax also fires.
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_tsa_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg tsa fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_tsa_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+tsa climax must fire")
    if not is_tsa_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-tsa climax must fire on |rho|")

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

    # Persistent same-sign runs → high +ρ (sign persistence).
    bars_hi = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m - 0.01
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        # long + runs of 8 bars, then short - runs of 8 → within W=24 still high |ρ|
        block = (i // 8) % 2
        bars_hi["close"][i] = m + (half * 0.9 if block == 0 else -half * 0.9)
        bars_hi["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 200.0

    rho_hi, signs_hi = trade_sign_autocorr_series(
        bars_hi, win=TSA_WIN, vol_floor=VOL_FLOOR
    )
    warm = TSA_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("TSA before warm must be NaN")
    hi_m = float(np.nanmean(rho_hi[warm:]))
    if not (np.isfinite(hi_m) and hi_m > 0.3):
        raise RuntimeError(f"persistent-sign TSA must be strongly + got {hi_m}")

    # Strict alternating signs → strongly negative ρ.
    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_alt["time"][i] = i
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        bars_alt["close"][i] = m + (half * 0.9 if (i % 2) == 0 else -half * 0.9)
        bars_alt["tick_volume"][i] = 1000.0
    rho_alt, _ = trade_sign_autocorr_series(
        bars_alt, win=TSA_WIN, vol_floor=VOL_FLOOR
    )
    alt_m = float(np.nanmean(rho_alt[warm:]))
    if not (np.isfinite(alt_m) and alt_m < -0.5):
        raise RuntimeError(f"alternating-sign TSA must be strongly - got {alt_m}")

    # Random-ish sparse / cancel → low |ρ| relative to persistent.
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        # irregular pattern: mostly zero volume, occasional opposite pairs
        if (i % 7) == 0:
            bars_lo["close"][i] = m + half * 0.9
            bars_lo["tick_volume"][i] = 800.0
        elif (i % 7) == 1:
            bars_lo["close"][i] = m - half * 0.9
            bars_lo["tick_volume"][i] = 800.0
        else:
            bars_lo["close"][i] = m
            bars_lo["tick_volume"][i] = 0.0
    rho_lo, _ = trade_sign_autocorr_series(
        bars_lo, win=TSA_WIN, vol_floor=VOL_FLOOR
    )
    lo_m = float(np.nanmean(np.abs(rho_lo[warm:])))
    if lo_m >= abs(hi_m) * 0.95 and lo_m >= 0.85:
        raise RuntimeError(
            f"sparse TSA |rho| must not match persistent got lo={lo_m} hi={hi_m}"
        )

    lo = warm
    tsa_v = np.nan_to_num(rho_hi[lo:], nan=0.0)
    tsa_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    tsa_lo_v = np.nan_to_num(rho_lo[lo:], nan=0.0)

    # ≠ STAI signed count rate: persistent buy (all +) → STAI≈+1, TSA≈+1 may
    # coincide; use alternating path where STAI≈0 but TSA≈−1.
    from a6research.signed_trade_arrival_intensity_htf_strats_v1 import (
        signed_trade_arrival_intensity_series,
    )

    stai_alt, _ = signed_trade_arrival_intensity_series(
        bars_alt, win=24, vol_floor=VOL_FLOOR
    )
    stai_alt_v = np.nan_to_num(stai_alt[lo:], nan=0.0)
    if np.allclose(tsa_alt_v, stai_alt_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSA alt path must not equal STAI path")
    if float(np.nanmean(np.abs(stai_alt[lo:]))) > 0.25:
        raise RuntimeError("STAI on alternating signs must be near 0")
    if float(np.max(np.abs(tsa_alt_v - stai_alt_v))) < 0.4:
        raise RuntimeError("TSA must diverge from STAI on alternating signs")

    # All-+ buy: STAI≈+1; TSA≈+1 — still distinct mechanism (mean vs autocorr)
    # Force diverge via size-asymmetric mix for OFI/SVAI; for STAI use alt above.
    bars_buy = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_buy["time"][i] = i
        bars_buy["open"][i] = m - 0.01
        bars_buy["high"][i] = m + half
        bars_buy["low"][i] = m - half
        bars_buy["close"][i] = m + half * 0.9
        bars_buy["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 200.0
    rho_buy, _ = trade_sign_autocorr_series(
        bars_buy, win=TSA_WIN, vol_floor=VOL_FLOOR
    )
    stai_buy, _ = signed_trade_arrival_intensity_series(
        bars_buy, win=24, vol_floor=VOL_FLOOR
    )
    # On all-+, both near +1; require TSA stays in [-1,1] and ≠ SVAI scale
    if float(np.nanmean(rho_buy[lo:])) <= 0.5:
        raise RuntimeError("all-+ buy TSA must be strongly persistent")
    if float(np.max(np.abs(np.nan_to_num(rho_buy[lo:], nan=0.0)))) > 1.0 + 1e-6:
        raise RuntimeError("TSA must stay in [-1,1]")

    # ≠ SVAI signed volume
    from a6research.signed_volume_arrival_intensity_htf_strats_v1 import (
        signed_volume_arrival_intensity_series,
    )

    svai_hi, _ = signed_volume_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    svai_hi_v = np.nan_to_num(svai_hi[lo:], nan=0.0)
    if np.allclose(tsa_v, svai_hi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSA path must not be identical to SVAI path")
    if float(np.max(np.abs(svai_hi_v))) < 50.0:
        raise RuntimeError("SVAI on size-varying path must be large volume-scale")
    if float(np.max(np.abs(tsa_v - svai_hi_v))) < 50.0:
        raise RuntimeError("TSA must diverge from SVAI by volume scale")

    # ≠ VAI unsigned
    from a6research.volume_arrival_intensity_htf_strats_v1 import (
        volume_arrival_intensity_series,
    )

    vai_lo, _ = volume_arrival_intensity_series(
        bars_lo, win=24, vol_floor=VOL_FLOOR
    )
    vai_lo_v = np.nan_to_num(vai_lo[lo:], nan=0.0)
    if np.allclose(tsa_lo_v, vai_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSA path must not equal VAI unsigned path")

    # ≠ TAI unsigned count
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )

    tai_alt, _ = trade_arrival_intensity_series(
        bars_alt, win=24, vol_floor=VOL_FLOOR
    )
    tai_alt_v = np.nan_to_num(tai_alt[lo:], nan=0.0)
    if np.allclose(tsa_alt_v, tai_alt_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSA alt path must not equal TAI path")
    if float(np.nanmean(tai_alt[lo:])) <= 0.5:
        raise RuntimeError("TAI on alt path must stay positive count rate")

    # ≠ OFI ratio
    from a6research.order_flow_imbalance_htf_strats_v1 import (
        rolling_ofi_ratio,
        signed_volume_series as _sv,
    )

    bars_mix = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_mix["time"][i] = i
        bars_mix["open"][i] = m
        bars_mix["high"][i] = m + half
        bars_mix["low"][i] = m - half
        if (i % 2) == 0:
            bars_mix["close"][i] = m + half * 0.9
            bars_mix["tick_volume"][i] = 10.0
        else:
            bars_mix["close"][i] = m - half * 0.9
            bars_mix["tick_volume"][i] = 5000.0
    tsa_mix, _ = trade_sign_autocorr_series(
        bars_mix, win=TSA_WIN, vol_floor=VOL_FLOOR
    )
    s_m, v_m = _sv(bars_mix)
    ofi_mix = rolling_ofi_ratio(s_m, v_m, win=24)
    tsa_mix_v = np.nan_to_num(tsa_mix[lo:], nan=0.0)
    ofi_mix_v = np.nan_to_num(ofi_mix[lo:], nan=0.0)
    if np.allclose(tsa_mix_v, ofi_mix_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSA path must not be identical to OFI ratio path")
    if float(np.max(np.abs(tsa_mix_v - ofi_mix_v))) < 0.05:
        raise RuntimeError("TSA must diverge from OFI on size-asymmetric signs")

    # ≠ TS / TSK / TSS / TSD
    from a6research.trade_size_htf_strats_v1 import trade_size_series
    from a6research.trade_size_kurtosis_htf_strats_v1 import trade_size_kurtosis_series
    from a6research.trade_size_skew_htf_strats_v1 import trade_size_skew_series
    from a6research.trade_size_dispersion_htf_strats_v1 import (
        trade_size_dispersion_series,
    )

    for name, fn in (
        ("TS", trade_size_series),
        ("TSK", trade_size_kurtosis_series),
        ("TSS", trade_size_skew_series),
        ("TSD", trade_size_dispersion_series),
    ):
        other, _ = fn(bars_hi, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(tsa_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TSA path must not be identical to {name} path")

    # ≠ SLTCS / SLTS
    from a6research.signed_large_trade_count_share_htf_strats_v1 import (
        signed_large_trade_count_share_series,
    )
    from a6research.signed_large_trade_share_htf_strats_v1 import (
        signed_large_trade_share_series,
    )

    sltcs, _ = signed_large_trade_count_share_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    if np.allclose(tsa_v, np.nan_to_num(sltcs[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSA path must not be identical to SLTCS share path")
    slts, _ = signed_large_trade_share_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(tsa_v, np.nan_to_num(slts[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSA path must not be identical to SLTS share path")

    # ≠ QAR / TD / TQR / QRI / QS / ITS / ICX / IAS / PTIS / TID / DR / RHL / Kyle / Amihud
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series
    from a6research.trade_quote_ratio_htf_strats_v1 import trade_quote_ratio_series
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )
    from a6research.impact_convexity_htf_strats_v1 import impact_convexity_series
    from a6research.impact_asymmetry_htf_strats_v1 import impact_asymmetry_series
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )
    from a6research.temp_impact_decay_htf_strats_v1 import temp_impact_decay_series
    from a6research.depth_replenishment_htf_strats_v1 import depth_replenishment_series
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    checks = [
        ("QAR", quote_arrival_rate_series(bars_alt, win=24, rev_floor=1e-5)[0]),
        ("TD", trade_duration_series(bars_lo, win=24, vol_floor=VOL_FLOOR)[0]),
        ("TQR", trade_quote_ratio_series(bars_alt, win=24, rev_floor=1e-5)[0]),
        ("QRI", quote_revision_intensity_series(bars_alt, win=24, flow_mult=1.5)[0]),
        ("QS", quote_slope_intensity(bars_alt, win=24, lag=0)),
        ("ITS", impact_term_structure_series(
            bars_alt, win=24, h_short=4, h_long=12, shock_mult=2.0
        )[0]),
        ("ICX", impact_convexity_series(bars_alt, win=24, perm_h=12, shock_mult=2.0)[0]),
        ("IAS", impact_asymmetry_series(bars_alt, win=24, perm_h=12, shock_mult=2.0)[0]),
        ("PTIS", perm_temp_impact_share_series(
            bars_alt, win=24, perm_h=12, shock_mult=2.0
        )[0]),
        ("TID", temp_impact_decay_series(
            bars_alt, win=24, tid_max=12, shock_mult=2.0
        )[0]),
        ("DR", depth_replenishment_series(bars_alt, win=24, dr_max=12)[0]),
        ("RHL", resilience_half_life_series(bars_alt, win=24, rhl_max=12, look=24)[0]),
        ("Amihud", amihud_illiquidity(bars_alt, win=12)),
    ]
    s, _v = _sv(bars_alt)
    dp_w = window_price_delta(bars_alt, win=12)
    sum_s = window_sum_signed(s, win=12)
    checks.append(("Kyle", kyle_lambda_series(dp_w, sum_s)))
    for name, series in checks:
        other = np.nan_to_num(series[lo:] if len(series) == n else series, nan=0.0)
        if len(other) != len(tsa_alt_v):
            other = np.nan_to_num(series[lo:lo + len(tsa_alt_v)], nan=0.0)
        if np.allclose(tsa_alt_v, other[: len(tsa_alt_v)], rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TSA path must not be identical to {name} path")

    # RVOL≈1 proxy must not equal TSA alt (≈ −1)
    rvol_proxy = np.ones(len(tsa_alt_v), dtype=np.float64)
    if np.allclose(tsa_alt_v, rvol_proxy, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSA sign autocorr must not equal RVOL≈1 proxy")

    # ≠ return autocorr of mid returns (price), on alternating OHLC signs
    mid = 0.5 * (bars_alt["high"] + bars_alt["low"])
    rets = np.zeros(n, dtype=np.float64)
    rets[1:] = np.diff(mid) / np.maximum(mid[:-1], 1e-12)
    ret_rho = np.full(n, np.nan, dtype=np.float64)
    for i in range(warm, n):
        w = rets[i - TSA_WIN + 1 : i + 1]
        # uncentered for apples-to-apples with TSA
        num = 0.0
        den = 0.0
        for k in range(1, len(w)):
            num += float(w[k]) * float(w[k - 1])
            den += float(w[k]) * float(w[k])
        ret_rho[i] = 0.0 if den <= 1e-18 else num / den
    ret_v = np.nan_to_num(ret_rho[lo:], nan=0.0)
    if np.allclose(tsa_alt_v, ret_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSA must not equal price-return autocorr path")


def strat_trade_sign_autocorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "TsaFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    tsa_win = int(params.get("tsa_win", TSA_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or tsa_win != TSA_WIN:
        raise ValueError("look/fade_max/tsa_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = trade_sign_autocorr_series(
        bars,
        win=tsa_win,
        vol_floor=vol_floor,
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, tsa_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_tsa_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = tsa_side(bounce_sign, mode)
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
                reason="TRADE_SIGN_AUTOCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_trade_sign_autocorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_trade_sign_autocorr_htf_runners requires w2 or prior bind"
        )
    runners = {"trade_sign_autocorr_htf": strat_trade_sign_autocorr_htf}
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
    "TSA_WIN",
    "VOL_FLOOR",
    "assert_trade_sign_autocorr_htf_geometry",
    "bind_wave2_helpers",
    "trade_sign_autocorr_series",
    "bounce_signs",
    "is_tsa_climax",
    "find_tsa_fade",
    "tsa_side",
    "register_trade_sign_autocorr_htf_runners",
    "strat_trade_sign_autocorr_htf",
]
