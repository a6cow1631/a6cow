"""
RESEARCH_ONLY — Thick-edge candidate: signed-trade-arrival-intensity HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-volume-arrival-intensity-htf — *signed volume* throughput
    sum(s)/W (here = *signed count* rate sum(sign(s))/W; climax on |STAI|).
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
  - ≠ OFI — signed imbalance *ratio* sum(s)/sum(V) (bounded [-1,1]);
    here = signed *count* rate sum(sign(s))/W (also bounded ≈[-1,1]
    but denominator is W clocks, not sum(V); ignores size).
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT / HIGHER_MOMENT_JUMP — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY /
    TRADE_SIZE_DISPERSION / TRADE_SIZE_SKEW / TRADE_SIZE_KURTOSIS /
    TRADE_ARRIVAL_INTENSITY / VOLUME_ARRIVAL_INTENSITY /
    SIGNED_VOLUME_ARRIVAL_INTENSITY — exhausted;
    this is *signed count* arrival intensity layer.

Mechanism (frozen before any cell result) — signed *count* arrival rate
(≠ STAI signed volume; ≠ VAI unsigned; ≠ TAI unsigned count; ≠ OFI ratio):
  - Per-bar signed volume s = V·(2·CLV−1) (FX-safe via tick_volume).
  - Per-bar trade sign σ = sign(s) ∈ {−1, 0, +1} (0 if |s|≈0 / no event).
  - Rolling signed count over STAI_WIN (a priori = 24):
      STAI_i = sum(σ[i−W+1 … i]) / W
    = signed trade-count per bar (clock-normalized). Warm → NaN.
    Includes all bars in denominator (zeros contribute 0 to sum);
    *ignores size* (≠ STAI sum(s)/W); ≠ TAI unsigned count;
    ≠ OFI ratio sum(s)/sum(V); no size moments; no large-share filter.
  - Direction d = sign(STAI) at climax (0 if |STAI|≈0).
  - Climax when |STAI|[j] ≥ CLIMAX_MULT · mean(|STAI|[j−LOOK+1 … j])
    and |STAI|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |STAI|[i] ≤ FADE_FRAC · |climax_STAI|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - StaiFade → −d; StaiWith → +d; StaiBoth → Fade preferred.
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

MODE_NAMES = ("StaiFade", "StaiWith", "StaiBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Signed trade-count arrival-rate window / volume event floor.
STAI_WIN = 24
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
            "signed_trade_arrival_intensity_htf: call bind_wave2_helpers() after bootstrap()"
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


def signed_trade_arrival_intensity_series(
    bars: np.ndarray,
    win: int = STAI_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal *signed* trade *count* arrival rate.

    Returns
    -------
    rate : sum(sign(s)) / W rolling; warm → NaN
    shock_signs : sign(rate) at i (0 if |rate|≈0)
    """
    if win < 4:
        raise ValueError("stai win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    # vol_floor retained for API parity; STAI sums sign(s) over all bars
    # (zeros / |s|≈0 contribute 0). Ignores size (≠ SVAI).
    _ = float(vol_floor)

    rate = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        window = signed[start : i + 1]
        # sign(s) ∈ {-1, 0, +1}; |s|≈0 → 0
        sig = np.zeros(len(window), dtype=np.float64)
        for k, sv in enumerate(window):
            if not np.isfinite(sv) or abs(float(sv)) <= EPS:
                sig[k] = 0.0
            elif float(sv) > 0:
                sig[k] = 1.0
            else:
                sig[k] = -1.0
        mu = float(np.nansum(sig)) / float(win)
        if not np.isfinite(mu):
            rate[i] = 0.0
            shock_signs[i] = 0
            continue
        rate[i] = mu
        if abs(mu) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if mu > 0 else -1
    return rate, shock_signs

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


def is_stai_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |STAI| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_stai_fade(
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
        if not is_stai_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_stai_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def stai_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "StaiWith":
        return d
    if mode == "StaiFade":
        return -d
    return -d


def assert_signed_trade_arrival_intensity_htf_geometry() -> None:
    # Signed count intensity toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_stai_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected stai fade at j=4 sign=+1 got side={side} j={j}")
    if stai_side(1, "StaiFade") != -1:
        raise RuntimeError("StaiFade must fade high signed-count-rate regime")
    if stai_side(1, "StaiWith") != 1:
        raise RuntimeError("StaiWith must follow high signed-count-rate regime")
    if stai_side(1, "StaiBoth") != -1:
        raise RuntimeError("StaiBoth prefers fade")
    # Negative climax also fires.
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_stai_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg stai fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_stai_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+stai climax must fire")
    if not is_stai_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-stai climax must fire on |rate|")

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
    # Persistent buy pressure: close near high → σ≈+1; STAI≈+1.
    bars_hi = np.zeros(n, dtype=dtype)
    base = 100.0
    half = 0.05
    for i in range(n):
        m = base + 0.02 * i
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m - 0.01
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = m + half * 0.9  # near high → +signed
        # Vary size: STAI ignores size so rate stays ~+1; SVAI would scale.
        bars_hi["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 200.0

    rate_hi, signs_hi = signed_trade_arrival_intensity_series(
        bars_hi, win=STAI_WIN, vol_floor=VOL_FLOOR
    )
    warm = STAI_WIN + 2
    if np.any(np.isfinite(rate_hi[:warm])):
        raise RuntimeError("STAI before warm must be NaN")
    hi_m = float(np.nanmean(rate_hi[warm:]))
    if not (np.isfinite(hi_m) and hi_m > 0.7):
        raise RuntimeError(f"buy-pressure STAI must be near +1 got {hi_m}")
    if float(np.nanmean(signs_hi[warm:].astype(np.float64))) < 0.5:
        raise RuntimeError("buy-pressure shock_signs must be mostly +1")

    # Persistent sell pressure: close near low → σ≈−1; STAI≈−1.
    bars_sell = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_sell["time"][i] = i
        bars_sell["open"][i] = m + 0.01
        bars_sell["high"][i] = m + half
        bars_sell["low"][i] = m - half
        bars_sell["close"][i] = m - half * 0.9
        bars_sell["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 200.0
    rate_sell, signs_sell = signed_trade_arrival_intensity_series(
        bars_sell, win=STAI_WIN, vol_floor=VOL_FLOOR
    )
    sell_m = float(np.nanmean(rate_sell[warm:]))
    if not (np.isfinite(sell_m) and sell_m < -0.7):
        raise RuntimeError(f"sell-pressure STAI must be near -1 got {sell_m}")

    # Sparse / alternating signed → low |STAI|.
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        # alternate close so signs cancel
        bars_lo["close"][i] = m + (half * 0.9 if (i % 2) == 0 else -half * 0.9)
        bars_lo["tick_volume"][i] = 800.0 if (i % 8) == 0 else 0.0
    rate_lo, _ = signed_trade_arrival_intensity_series(
        bars_lo, win=STAI_WIN, vol_floor=VOL_FLOOR
    )
    lo_m = float(np.nanmean(np.abs(rate_lo[warm:])))
    if lo_m >= abs(hi_m) * 0.5:
        raise RuntimeError(
            f"sparse/cancel STAI |rate| must be << buy got lo={lo_m} hi={hi_m}"
        )

    lo = warm
    stai_v = np.nan_to_num(rate_hi[lo:], nan=0.0)
    stai_lo_v = np.nan_to_num(rate_lo[lo:], nan=0.0)

    # ≠ SVAI signed volume: size variation → SVAI varies; STAI stays ~±1.
    from a6research.signed_volume_arrival_intensity_htf_strats_v1 import (
        signed_volume_arrival_intensity_series,
    )

    svai_hi, _ = signed_volume_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    svai_lo, _ = signed_volume_arrival_intensity_series(
        bars_lo, win=24, vol_floor=VOL_FLOOR
    )
    svai_hi_v = np.nan_to_num(svai_hi[lo:], nan=0.0)
    svai_lo_v = np.nan_to_num(svai_lo[lo:], nan=0.0)
    if np.allclose(stai_v, svai_hi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI path must not be identical to SVAI path")
    # Size-robustness: STAI near ±1 while |SVAI| is large volume-scale
    if float(np.max(np.abs(svai_hi_v))) < 50.0:
        raise RuntimeError("SVAI on size-varying buy must be large volume-scale")
    if float(np.max(np.abs(stai_v))) > 1.0 + 1e-6:
        raise RuntimeError("STAI must stay in [-1,1]")
    if float(np.max(np.abs(stai_v - svai_hi_v))) < 50.0:
        raise RuntimeError("STAI must diverge from SVAI by volume scale")

    # ≠ VAI unsigned throughput
    from a6research.volume_arrival_intensity_htf_strats_v1 import (
        volume_arrival_intensity_series,
    )

    vai_hi, _ = volume_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    vai_lo, _ = volume_arrival_intensity_series(
        bars_lo, win=24, vol_floor=VOL_FLOOR
    )
    vai_lo_v = np.nan_to_num(vai_lo[lo:], nan=0.0)
    if float(np.nanmean(vai_lo[lo:])) <= 0.01:
        raise RuntimeError("VAI on cancel path must stay positive throughput")
    if np.allclose(stai_lo_v, vai_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI cancel path must not equal VAI unsigned path")

    # ≠ TAI unsigned count rate: on one-sided buy STAI≈+1 and TAI≈+1 can
    # coincide in magnitude; sell path STAI≈−1 while TAI stays +1.
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )

    tai_sell, _ = trade_arrival_intensity_series(
        bars_sell, win=24, vol_floor=VOL_FLOOR
    )
    stai_sell_v = np.nan_to_num(rate_sell[lo:], nan=0.0)
    tai_sell_v = np.nan_to_num(tai_sell[lo:], nan=0.0)
    if float(np.nanmean(tai_sell[lo:])) <= 0.5:
        raise RuntimeError("TAI on sell path must stay positive count rate")
    if np.allclose(stai_sell_v, tai_sell_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI sell path must not equal TAI (sign differs)")
    if float(np.nanmean(stai_sell_v)) >= -0.5:
        raise RuntimeError("STAI sell path must be strongly negative")
    if float(np.max(np.abs(stai_sell_v - tai_sell_v))) < 1.0:
        raise RuntimeError("STAI must diverge from TAI by >=1 on sell path")

    # ≠ OFI ratio (volume-weighted); STAI is unweighted sign count / W
    from a6research.order_flow_imbalance_htf_strats_v1 import (
        rolling_ofi_ratio,
        signed_volume_series as _sv,
    )

    s_ofi, v_ofi = _sv(bars_hi)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=24)
    ofi_v = np.nan_to_num(ofi[lo:], nan=0.0)
    # On size-varying buy, OFI≈+1 and STAI≈+1 may be close; force diverge via
    # alternating-size-sign cancel path where OFI volume-weights differ.
    bars_mix = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_mix["time"][i] = i
        bars_mix["open"][i] = m
        bars_mix["high"][i] = m + half
        bars_mix["low"][i] = m - half
        # +sign on tiny V, -sign on huge V → OFI strongly negative; STAI near 0
        if (i % 2) == 0:
            bars_mix["close"][i] = m + half * 0.9
            bars_mix["tick_volume"][i] = 10.0
        else:
            bars_mix["close"][i] = m - half * 0.9
            bars_mix["tick_volume"][i] = 5000.0
    stai_mix, _ = signed_trade_arrival_intensity_series(
        bars_mix, win=STAI_WIN, vol_floor=VOL_FLOOR
    )
    s_m, v_m = _sv(bars_mix)
    ofi_mix = rolling_ofi_ratio(s_m, v_m, win=24)
    stai_mix_v = np.nan_to_num(stai_mix[lo:], nan=0.0)
    ofi_mix_v = np.nan_to_num(ofi_mix[lo:], nan=0.0)
    if np.allclose(stai_mix_v, ofi_mix_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI path must not be identical to OFI ratio path")
    if float(np.max(np.abs(stai_mix_v - ofi_mix_v))) < 0.2:
        raise RuntimeError("STAI must diverge from OFI on size-asymmetric signs")
    if float(np.nanmax(np.abs(ofi[lo:]))) > 1.0 + 1e-6:
        raise RuntimeError("OFI must stay in [-1,1]")

    # ≠ TS conditional mean
    from a6research.trade_size_htf_strats_v1 import trade_size_series

    ts_lo, _ = trade_size_series(bars_lo, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(stai_lo_v, np.nan_to_num(ts_lo[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI path must not be identical to TS mean path")

    # ≠ TSK / TSS / TSD
    from a6research.trade_size_kurtosis_htf_strats_v1 import trade_size_kurtosis_series
    from a6research.trade_size_skew_htf_strats_v1 import trade_size_skew_series
    from a6research.trade_size_dispersion_htf_strats_v1 import (
        trade_size_dispersion_series,
    )

    for name, fn in (
        ("TSK", trade_size_kurtosis_series),
        ("TSS", trade_size_skew_series),
        ("TSD", trade_size_dispersion_series),
    ):
        other, _ = fn(bars_hi, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(stai_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"STAI path must not be identical to {name} path")

    # ≠ SLTCS signed large count share (thresholded)
    from a6research.signed_large_trade_count_share_htf_strats_v1 import (
        signed_large_trade_count_share_series,
    )

    sltcs, _ = signed_large_trade_count_share_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    if np.allclose(stai_v, np.nan_to_num(sltcs[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI path must not be identical to SLTCS share path")

    # ≠ SLTS signed large share
    from a6research.signed_large_trade_share_htf_strats_v1 import (
        signed_large_trade_share_series,
    )

    slts, _ = signed_large_trade_share_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(stai_v, np.nan_to_num(slts[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI path must not be identical to SLTS share path")

    # ≠ QAR / TD / TQR / QRI / RVOL-proxy / QS / ITS / ICX / IAS / PTIS / TID / DR / RHL / Kyle / Amihud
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

    # Compare on sell path: STAI≈−1 while QAR/TAI/RVOL-like unsigned rates stay +ve.
    checks = [
        ("QAR", quote_arrival_rate_series(bars_sell, win=24, rev_floor=1e-5)[0]),
        ("TD", trade_duration_series(bars_lo, win=24, vol_floor=VOL_FLOOR)[0]),
        ("TQR", trade_quote_ratio_series(bars_sell, win=24, rev_floor=1e-5)[0]),
        ("QRI", quote_revision_intensity_series(bars_sell, win=24, flow_mult=1.5)[0]),
        ("QS", quote_slope_intensity(bars_sell, win=24, lag=0)),
        ("ITS", impact_term_structure_series(
            bars_sell, win=24, h_short=4, h_long=12, shock_mult=2.0
        )[0]),
        ("ICX", impact_convexity_series(bars_sell, win=24, perm_h=12, shock_mult=2.0)[0]),
        ("IAS", impact_asymmetry_series(bars_sell, win=24, perm_h=12, shock_mult=2.0)[0]),
        ("PTIS", perm_temp_impact_share_series(
            bars_sell, win=24, perm_h=12, shock_mult=2.0
        )[0]),
        ("TID", temp_impact_decay_series(
            bars_sell, win=24, tid_max=12, shock_mult=2.0
        )[0]),
        ("DR", depth_replenishment_series(bars_sell, win=24, dr_max=12)[0]),
        ("RHL", resilience_half_life_series(bars_sell, win=24, rhl_max=12, look=24)[0]),
        ("Amihud", amihud_illiquidity(bars_sell, win=12)),
    ]
    s, _v = _sv(bars_sell)
    dp_w = window_price_delta(bars_sell, win=12)
    sum_s = window_sum_signed(s, win=12)
    checks.append(("Kyle", kyle_lambda_series(dp_w, sum_s)))
    for name, series in checks:
        other = np.nan_to_num(series[lo:] if len(series) == n else series, nan=0.0)
        if len(other) != len(stai_sell_v):
            other = np.nan_to_num(series[lo:lo + len(stai_sell_v)], nan=0.0)
        if np.allclose(stai_sell_v, other[: len(stai_sell_v)], rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"STAI path must not be identical to {name} path")

    # RVOL≈1 proxy must not equal STAI (sell ≈ −1)
    rvol_proxy = np.ones(len(stai_sell_v), dtype=np.float64)
    if np.allclose(stai_sell_v, rvol_proxy, rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI signed count rate must not equal RVOL≈1 proxy")


def strat_signed_trade_arrival_intensity_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "StaiFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    stai_win = int(params.get("stai_win", STAI_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or stai_win != STAI_WIN:
        raise ValueError("look/fade_max/stai_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = signed_trade_arrival_intensity_series(
        bars,
        win=stai_win,
        vol_floor=vol_floor,
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, stai_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_stai_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = stai_side(bounce_sign, mode)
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
                reason="SIGNED_TRADE_ARRIVAL_INTENSITY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_signed_trade_arrival_intensity_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_signed_trade_arrival_intensity_htf_runners requires w2 or prior bind"
        )
    runners = {"signed_trade_arrival_intensity_htf": strat_signed_trade_arrival_intensity_htf}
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
    "STAI_WIN",
    "VOL_FLOOR",
    "assert_signed_trade_arrival_intensity_htf_geometry",
    "bind_wave2_helpers",
    "signed_trade_arrival_intensity_series",
    "bounce_signs",
    "is_stai_climax",
    "find_stai_fade",
    "stai_side",
    "register_signed_trade_arrival_intensity_htf_runners",
    "strat_signed_trade_arrival_intensity_htf",
]
