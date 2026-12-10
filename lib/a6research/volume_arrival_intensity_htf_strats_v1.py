"""
RESEARCH_ONLY — Thick-edge candidate: volume-arrival-intensity HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-arrival-intensity-htf — pure *count* arrival rate
    sum(trade_flag)/W (here = *volume throughput* sum(V)/W).
  - ≠ trade-size-kurtosis / skew / dispersion / mean — size-moment family
    (conditional moments of V|event ≠ absolute throughput rate).
  - ≠ large-trade-share / signed-large-trade-share /
    large-trade-count-share / signed-large-trade-count-share.
  - ≠ trade-duration-htf — mean inter-trade waiting time.
  - ≠ quote-arrival-rate / quote-duration / trade-quote-ratio /
    quote-revision-intensity — quote-timing family (paused).
  - ≠ relative-volume-thrust — single-bar V / prior LOOK mean (RVOL thrust);
    here = rolling sum(V)/W absolute throughput, climax-then-fade.
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN / OFI /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT / HIGHER_MOMENT_JUMP — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY /
    TRADE_SIZE_DISPERSION / TRADE_SIZE_SKEW / TRADE_SIZE_KURTOSIS /
    TRADE_ARRIVAL_INTENSITY — exhausted;
    this is volume *throughput arrival intensity* layer.

Mechanism (frozen before any cell result) — pure volume *throughput*
arrival rate (≠ TAI count rate; ≠ TS conditional mean):
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Rolling throughput over VAI_WIN (a priori = 24):
      VAI_i = sum(V[i−W+1 … i]) / W
    = volume per bar (absolute rate). Warm → NaN.
    Includes zero-volume bars in denominator (≠ TS mean of V|event);
    uses volume magnitude (≠ TAI trade_flag count); no mid revision
    (≠ QAR/QD/QRI); no size moments (≠ TSK/TSS/TSD); no RVOL ratio.
  - Direction d = sign(sum signed_volume over same window among V≥VOL_FLOOR bars)
    (s = V·(2·CLV−1)).
  - Climax when VAI[j] ≥ CLIMAX_MULT · mean(VAI[j−LOOK+1 … j]) and VAI[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0) — high-throughput climax.
  - Fade: within FADE_MAX, VAI[i] ≤ FADE_FRAC · climax_VAI
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - VaiFade → −d; VaiWith → +d; VaiBoth → Fade preferred.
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

MODE_NAMES = ("VaiFade", "VaiWith", "VaiBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Pure volume throughput arrival-rate window / volume event floor.
VAI_WIN = 24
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
            "volume_arrival_intensity_htf: call bind_wave2_helpers() after bootstrap()"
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


def volume_arrival_intensity_series(
    bars: np.ndarray,
    win: int = VAI_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal pure volume *throughput* arrival rate.

    Returns
    -------
    rate : sum(V) / W rolling; warm → NaN
    shock_signs : sign(sum signed volume) among V≥floor bars at i (0 if none)
    """
    if win < 4:
        raise ValueError("vai win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    event_flag = (vol >= float(vol_floor) - EPS).astype(np.float64)

    rate = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        mu = float(np.sum(vol[start : i + 1])) / float(win)
        if not np.isfinite(mu) or mu < 0.0:
            rate[i] = 0.0
            shock_signs[i] = 0
            continue
        rate[i] = mu
        mask = event_flag[start : i + 1] > 0.5
        if not np.any(mask):
            shock_signs[i] = 0
            continue
        s_sum = float(np.nansum(signed[start : i + 1][mask]))
        if abs(s_sum) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if s_sum > 0 else -1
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


def is_vai_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_vai_fade(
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
        if not is_vai_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_vai_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def vai_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "VaiWith":
        return d
    if mode == "VaiFade":
        return -d
    return -d


def assert_volume_arrival_intensity_htf_geometry() -> None:
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_vai_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected vai fade at j=4 sign=+1 got side={side} j={j}")
    if vai_side(1, "VaiFade") != -1:
        raise RuntimeError("VaiFade must fade high volume-throughput regime")
    if vai_side(1, "VaiWith") != 1:
        raise RuntimeError("VaiWith must follow high volume-throughput regime")
    if vai_side(1, "VaiBoth") != -1:
        raise RuntimeError("VaiBoth prefers fade")
    side2, _ = find_vai_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire vai fade")
    if not is_vai_climax(0.9, 0.2, 2.0):
        raise RuntimeError("vai climax gate broken")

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
    # Busy-volume path: every bar trades; volume magnitude varies (TAI saturates ~1).
    bars_hi = np.zeros(n, dtype=dtype)
    base = 100.0
    half = 0.05
    for i in range(n):
        m = base + 0.02 * i
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = m + 0.02 * (1 if (i % 2) == 0 else -1)
        # high absolute throughput; alternating magnitude (TAI still ~1)
        bars_hi["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 1800.0

    rate_hi, signs_hi = volume_arrival_intensity_series(
        bars_hi, win=VAI_WIN, vol_floor=VOL_FLOOR
    )
    warm = VAI_WIN + 2
    if np.any(np.isfinite(rate_hi[:warm])):
        raise RuntimeError("VAI before warm must be NaN")
    hi_m = float(np.nanmean(rate_hi[warm:]))
    # mean ≈ 1900
    if not (np.isfinite(hi_m) and hi_m > 1500.0):
        raise RuntimeError(f"busy-volume VAI must be ~1900 got {hi_m}")

    # Sparse-volume: small spikes every 8 bars → low throughput (~100).
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        bars_lo["close"][i] = m + 0.02
        bars_lo["tick_volume"][i] = 800.0 if (i % 8) == 0 else 0.0
    rate_lo, _ = volume_arrival_intensity_series(
        bars_lo, win=VAI_WIN, vol_floor=VOL_FLOOR
    )
    lo_m = float(np.nanmean(rate_lo[warm:]))
    if lo_m >= hi_m * 0.5:
        raise RuntimeError(
            f"sparse-volume VAI must be << busy got lo={lo_m} hi={hi_m}"
        )

    lo = warm
    vai_v = np.nan_to_num(rate_hi[lo:], nan=0.0)
    vai_lo_v = np.nan_to_num(rate_lo[lo:], nan=0.0)

    # ≠ TAI count rate: busy path TAI≈1 constant; VAI tracks volume magnitude
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )

    tai_hi, _ = trade_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    tai_hi_v = np.nan_to_num(tai_hi[lo:], nan=0.0)
    tai_hm = float(np.nanmean(tai_hi[lo:]))
    if not (np.isfinite(tai_hm) and tai_hm > 0.85):
        raise RuntimeError(f"TAI on busy-volume must be ~1 got {tai_hm}")
    if np.allclose(vai_v, tai_hi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TAI count path")
    if float(np.max(np.abs(vai_v - tai_hi_v))) < 1.0:
        raise RuntimeError("VAI must diverge from TAI by >=1 on synthetic")

    # ≠ TS conditional mean: sparse path TS≈800 (event mean), VAI≈800/8=100
    from a6research.trade_size_htf_strats_v1 import trade_size_series

    ts_lo, _ = trade_size_series(bars_lo, win=24, vol_floor=VOL_FLOOR)
    ts_lo_v = np.nan_to_num(ts_lo[lo:], nan=0.0)
    if np.allclose(vai_lo_v, ts_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TS mean path")
    if float(np.max(np.abs(vai_lo_v - ts_lo_v))) < 1.0:
        raise RuntimeError("VAI must diverge from TS by >=1 on sparse synthetic")

    # ≠ QAR revision count
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series

    qar_lo, _ = quote_arrival_rate_series(bars_lo, win=24, rev_floor=1e-5)
    qar_lo_v = np.nan_to_num(qar_lo[lo:], nan=0.0)
    if np.allclose(vai_lo_v, qar_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to QAR count path")

    # ≠ TD waiting time
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series

    td_lo, _ = trade_duration_series(bars_lo, win=24, vol_floor=VOL_FLOOR)
    td_lo_v = np.nan_to_num(td_lo[lo:], nan=0.0)
    if np.allclose(vai_lo_v, td_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TD wait path")

    # ≠ TSK excess kurtosis
    from a6research.trade_size_kurtosis_htf_strats_v1 import trade_size_kurtosis_series

    tsk_hi, _ = trade_size_kurtosis_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(vai_v, np.nan_to_num(tsk_hi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TSK kurtosis path")

    # ≠ TSS |skew|
    from a6research.trade_size_skew_htf_strats_v1 import trade_size_skew_series

    tss_hi, _ = trade_size_skew_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(vai_v, np.nan_to_num(tss_hi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TSS |skew| path")

    # ≠ TSD CV
    from a6research.trade_size_dispersion_htf_strats_v1 import (
        trade_size_dispersion_series,
    )

    tsd_hi, _ = trade_size_dispersion_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(vai_v, np.nan_to_num(tsd_hi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TSD CV path")

    # ≠ TQR trades/revision mix: flat mid (few revs) + continuous volume
    # → TQR = sum(V)/n_rev ≫ VAI = sum(V)/W
    bars_tqr = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base  # flat mid → almost no revisions
        bars_tqr["time"][i] = i
        bars_tqr["open"][i] = m
        bars_tqr["high"][i] = m + half
        bars_tqr["low"][i] = m - half
        bars_tqr["close"][i] = m
        bars_tqr["tick_volume"][i] = 500.0
    from a6research.trade_quote_ratio_htf_strats_v1 import trade_quote_ratio_series

    vai_tqr, _ = volume_arrival_intensity_series(
        bars_tqr, win=VAI_WIN, vol_floor=VOL_FLOOR
    )
    tqr, _ = trade_quote_ratio_series(bars_tqr, win=24, rev_floor=1e-5)
    vai_tqr_v = np.nan_to_num(vai_tqr[lo:], nan=0.0)
    tqr_v = np.nan_to_num(tqr[lo:], nan=0.0)
    if np.allclose(vai_tqr_v, tqr_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TQR mix path")
    if float(np.max(np.abs(vai_tqr_v - tqr_v))) < 1.0:
        raise RuntimeError("VAI must diverge from TQR by >=1 on flat-mid synthetic")

    # ≠ QRI |Δmid|/mid intensity
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )

    qri, _ = quote_revision_intensity_series(bars_hi, win=24, flow_mult=1.5)
    if np.allclose(vai_v, np.nan_to_num(qri[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to QRI intensity path")

    # ≠ RVOL single-bar / prior mean (relative volume ≠ absolute throughput)
    # Build a flat-volume path where RVOL≈1 but VAI is large absolute.
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_flat["time"][i] = i
        bars_flat["open"][i] = m
        bars_flat["high"][i] = m + half
        bars_flat["low"][i] = m - half
        bars_flat["close"][i] = m
        bars_flat["tick_volume"][i] = 500.0
    vai_flat, _ = volume_arrival_intensity_series(
        bars_flat, win=VAI_WIN, vol_floor=VOL_FLOOR
    )
    vai_flat_v = np.nan_to_num(vai_flat[lo:], nan=0.0)
    # synthetic RVOL proxy = V / mean(prior LOOK) ≈ 1 on flat
    rvol_proxy = np.ones(n - lo, dtype=np.float64)
    if np.allclose(vai_flat_v, rvol_proxy, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI absolute throughput must not equal RVOL≈1 proxy")

    # ≠ quote-slope level λ
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    qs = quote_slope_intensity(bars_hi, win=24, lag=0)
    if np.allclose(vai_v, np.nan_to_num(qs[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to quote-slope QS path")

    # ≠ ITS short/long π gap
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )

    its, _ = impact_term_structure_series(
        bars_hi, win=24, h_short=4, h_long=12, shock_mult=2.0
    )
    if np.allclose(vai_v, np.nan_to_num(its[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to ITS term-structure path")

    # ≠ ICX curvature
    from a6research.impact_convexity_htf_strats_v1 import impact_convexity_series

    icx, _ = impact_convexity_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(vai_v, np.nan_to_num(icx[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to ICX curvature path")

    # ≠ IAS
    from a6research.impact_asymmetry_htf_strats_v1 import impact_asymmetry_series

    ias, _ = impact_asymmetry_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(vai_v, np.nan_to_num(ias[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to IAS asymmetry path")

    # ≠ PTIS
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )

    ptis, _ = perm_temp_impact_share_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(vai_v, np.nan_to_num(ptis[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to PTIS level-share path")

    # ≠ TID HL
    from a6research.temp_impact_decay_htf_strats_v1 import temp_impact_decay_series

    tid, _ = temp_impact_decay_series(bars_hi, win=24, tid_max=12, shock_mult=2.0)
    if np.allclose(vai_v, np.nan_to_num(tid[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TID HL path")

    # ≠ depth-replenishment
    from a6research.depth_replenishment_htf_strats_v1 import depth_replenishment_series

    dr, _ = depth_replenishment_series(bars_hi, win=24, dr_max=12)
    if np.allclose(vai_v, np.nan_to_num(dr[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to depth-replenishment DR path")

    # ≠ resilience RHL
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )

    rhl, _ = resilience_half_life_series(bars_hi, win=24, rhl_max=12, look=24)
    if np.allclose(vai_v, np.nan_to_num(rhl[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to resilience RHL path")

    # ≠ Kyle |ΔP|/|Σs|
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series as _sv

    s, _v = _sv(bars_hi)
    dp_w = window_price_delta(bars_hi, win=12)
    sum_s = window_sum_signed(s, win=12)
    kyle = kyle_lambda_series(dp_w, sum_s)
    if np.allclose(vai_v, np.nan_to_num(kyle[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to Kyle λ path")

    # ≠ Amihud |r|/V
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(vai_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to Amihud ILLIQ path")

    # ≠ OFI signed imbalance ratio
    from a6research.order_flow_imbalance_htf_strats_v1 import rolling_ofi_ratio

    s_ofi, v_ofi = _sv(bars_hi)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=24)
    if np.allclose(vai_v, np.nan_to_num(ofi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to OFI path")


def strat_volume_arrival_intensity_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "VaiFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    vai_win = int(params.get("vai_win", VAI_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or vai_win != VAI_WIN:
        raise ValueError("look/fade_max/vai_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = volume_arrival_intensity_series(
        bars,
        win=vai_win,
        vol_floor=vol_floor,
    )
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, vai_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_vai_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = vai_side(bounce_sign, mode)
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
                reason="VOLUME_ARRIVAL_INTENSITY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_volume_arrival_intensity_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_volume_arrival_intensity_htf_runners requires w2 or prior bind"
        )
    runners = {"volume_arrival_intensity_htf": strat_volume_arrival_intensity_htf}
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
    "VAI_WIN",
    "VOL_FLOOR",
    "assert_volume_arrival_intensity_htf_geometry",
    "bind_wave2_helpers",
    "volume_arrival_intensity_series",
    "bounce_signs",
    "is_vai_climax",
    "find_vai_fade",
    "vai_side",
    "register_volume_arrival_intensity_htf_runners",
    "strat_volume_arrival_intensity_htf",
]
