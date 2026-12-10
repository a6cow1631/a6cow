"""
RESEARCH_ONLY — Thick-edge candidate: trade-size-skew HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-size-dispersion-htf — CV = std(V|event)/mean(V|event)
    (here = |skew(V|event)|; alternating thin/fat → CV high、|skew|≈0).
  - ≠ trade-size-htf — conditional *mean* V | trade-event bars.
  - ≠ large-trade-share / signed-large-trade-share /
    large-trade-count-share / signed-large-trade-count-share —
    large-print *share* family (thresholded share ≠ skew).
  - ≠ trade-duration-htf — mean inter-trade *waiting time*.
  - ≠ quote-duration / quote-arrival-rate / trade-quote-ratio /
    quote-revision-intensity.
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN / OFI /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT / HIGHER_MOMENT_JUMP — paused (those = *return* moments;
    this = trade-*size* distribution skew).
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY /
    TRADE_SIZE_DISPERSION — exhausted; this is trade-size *skew* layer.

Mechanism (frozen before any cell result) — trade-size absolute skewness:
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Trade-event flag:
      trade_flag_t = 1 if V_t ≥ VOL_FLOOR else 0
    (VOL_FLOOR=1.0 a priori).
  - Rolling |skew| over TSS_WIN (a priori = 24) on trade-event bars:
      g1 = m3 / s^3; m3=mean((V−μ)^3); s=std(V, ddof=0); TSS_i = |g1|
      need ≥3 events and s>EPS; else NaN. Warm → NaN.
    High |skew| = asymmetric size mix (rare fat or rare thin);
    ≠ TSS |skew| (symmetric two-point → CV high、|skew|≈0);
    ≠ TS level mean; ≠ LTS/SLTS/LTCS/SLTCS thresholded share; ≠ TD wait.
  - Direction d = sign(sum signed_volume over same window among trade bars)
    (s = V·(2·CLV−1)).
  - Climax when TSS[j] ≥ CLIMAX_MULT · mean(TSS[j−LOOK+1 … j]) and TSS[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0) — high-|skew| climax.
  - Fade: within FADE_MAX, TSS[i] ≤ FADE_FRAC · climax_TSS
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TssFade → −d; TssWith → +d; TssBoth → Fade preferred.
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

MODE_NAMES = ("TssFade", "TssWith", "TssBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Trade-size absolute skewness window / volume event floor.
TSS_WIN = 24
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
            "trade_size_skew_htf: call bind_wave2_helpers() after bootstrap()"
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


def _volume_series(bars: np.ndarray) -> np.ndarray:
    if "tick_volume" in bars.dtype.names:
        v = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        v = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        raise ValueError("bars missing tick_volume/real_volume")
    return np.nan_to_num(v, nan=0.0)


def trade_size_skew_series(
    bars: np.ndarray,
    win: int = TSS_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal trade-size *absolute skewness* |g1| = |m3 / s^3| of V|event.

    Returns
    -------
    skew_abs : |Fisher skewness| on trade-event bars in window; warm / <3 → NaN
    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)
    """
    if win < 4:
        raise ValueError("tss win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    trade_flag = (vol >= float(vol_floor) - EPS).astype(np.float64)

    skew_abs = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        mask = trade_flag[start : i + 1] > 0.5
        n_ev = int(np.sum(mask))
        if n_ev < 3:
            skew_abs[i] = np.nan
            shock_signs[i] = 0
            continue
        vv = vol[start : i + 1][mask]
        mu = float(np.mean(vv))
        if not np.isfinite(mu):
            skew_abs[i] = np.nan
            shock_signs[i] = 0
            continue
        centered = vv - mu
        m2 = float(np.mean(centered * centered))
        if not np.isfinite(m2):
            skew_abs[i] = np.nan
            shock_signs[i] = 0
            continue
        # Degenerate (uniform sizes) → |skew| = 0 by definition (≠ NaN).
        if m2 <= EPS:
            skew_abs[i] = 0.0
        else:
            m3 = float(np.mean(centered * centered * centered))
            if not np.isfinite(m3):
                skew_abs[i] = np.nan
                shock_signs[i] = 0
                continue
            s = float(np.sqrt(m2))
            g1 = m3 / (s * s * s)
            if not np.isfinite(g1):
                skew_abs[i] = np.nan
                shock_signs[i] = 0
                continue
            skew_abs[i] = abs(g1)
        s_sum = float(np.nansum(signed[start : i + 1][mask]))
        if abs(s_sum) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if s_sum > 0 else -1
    return skew_abs, shock_signs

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


def is_tss_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_tss_fade(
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
        if not is_tss_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_tss_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def tss_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "TssWith":
        return d
    if mode == "TssFade":
        return -d
    return -d


def assert_trade_size_skew_htf_geometry() -> None:
    intens = np.array([2.0, 2.0, 2.0, 2.0, 9.0, 2.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_tss_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected tss fade at j=4 sign=+1 got side={side} j={j}")
    if tss_side(1, "TssFade") != -1:
        raise RuntimeError("TssFade must fade high-|skew| regime")
    if tss_side(1, "TssWith") != 1:
        raise RuntimeError("TssWith must follow high-|skew| regime")
    if tss_side(1, "TssBoth") != -1:
        raise RuntimeError("TssBoth prefers fade")
    side2, _ = find_tss_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire tss fade")
    if not is_tss_climax(9.0, 2.0, 2.0):
        raise RuntimeError("tss climax gate broken")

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
    # Uniform small prints → TSS |skew| ≈ 0.
    bars_small = np.zeros(n, dtype=dtype)
    base = 100.0
    half = 0.05
    for i in range(n):
        m = base + 0.5 * i
        bars_small["time"][i] = i
        bars_small["open"][i] = m
        bars_small["high"][i] = m + half
        bars_small["low"][i] = m - half
        bars_small["close"][i] = m + 0.02
        bars_small["tick_volume"][i] = 100.0

    sk_small, signs_small = trade_size_skew_series(
        bars_small, win=TSS_WIN, vol_floor=VOL_FLOOR
    )
    warm = TSS_WIN + 2
    if np.any(np.isfinite(sk_small[:warm])):
        raise RuntimeError("TSS before warm must be NaN")
    small_m = float(np.nanmean(sk_small[warm:]))
    if not (np.isfinite(small_m) and small_m < 1e-9):
        raise RuntimeError(f"uniform-small TSS |skew| must be ~0 got {small_m}")

    # Fat *uniform* prints: volume 8000 every bar → |skew| still ≈ 0 (≠ TS level).
    bars_fat = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_fat["time"][i] = i
        bars_fat["open"][i] = m
        bars_fat["high"][i] = m + half
        bars_fat["low"][i] = m - half
        bars_fat["close"][i] = m + 0.02
        bars_fat["tick_volume"][i] = 8000.0
    sk_fat, _ = trade_size_skew_series(bars_fat, win=TSS_WIN, vol_floor=VOL_FLOOR)
    fat_m = float(np.nanmean(sk_fat[warm:]))
    if not (np.isfinite(fat_m) and fat_m < 1e-9):
        raise RuntimeError(
            f"fat-uniform TSS |skew| must stay ~0 (≠ TS level) got {fat_m}"
        )

    # Alternating thin/fat → |skew|≈0 (symmetric two-point) but TSD CV high.
    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_alt["time"][i] = i
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        bars_alt["close"][i] = m + 0.02
        bars_alt["tick_volume"][i] = 50.0 if (i % 2) == 0 else 5000.0
    sk_alt, _ = trade_size_skew_series(bars_alt, win=TSS_WIN, vol_floor=VOL_FLOOR)
    alt_m = float(np.nanmean(sk_alt[warm:]))
    if not (np.isfinite(alt_m) and alt_m < 0.15):
        raise RuntimeError(
            f"alternating sizes must yield near-zero TSS |skew| got {alt_m}"
        )

    # Right-skew: mostly thin with rare fat → high |skew| (climax fuel).
    bars_rskew = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_rskew["time"][i] = i
        bars_rskew["open"][i] = m
        bars_rskew["high"][i] = m + half
        bars_rskew["low"][i] = m - half
        bars_rskew["close"][i] = m + 0.02
        bars_rskew["tick_volume"][i] = 5000.0 if (i % 8) == 0 else 50.0
    sk_rs, _ = trade_size_skew_series(bars_rskew, win=TSS_WIN, vol_floor=VOL_FLOOR)
    rs_m = float(np.nanmean(sk_rs[warm:]))
    if not (np.isfinite(rs_m) and rs_m > 1.0):
        raise RuntimeError(f"right-skew sizes must yield high TSS |skew| got {rs_m}")

    # ≠ TSD CV: alternating path — CV high、|skew|≈0.
    from a6research.trade_size_dispersion_htf_strats_v1 import (
        trade_size_dispersion_series as _tsd_series,
    )

    tsd_alt, _ = _tsd_series(bars_alt, win=24, vol_floor=VOL_FLOOR)
    tsd_am = float(np.nanmean(tsd_alt[warm:]))
    if not (np.isfinite(tsd_am) and tsd_am > 0.5):
        raise RuntimeError(f"TSD CV on alternating must stay high got {tsd_am}")
    if abs(tsd_am - alt_m) < 0.3:
        raise RuntimeError(
            f"TSS |skew| must not collapse to TSD CV got skew={alt_m} cv={tsd_am}"
        )
    if np.allclose(
        np.nan_to_num(sk_alt[warm:], nan=0.0),
        np.nan_to_num(tsd_alt[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSS path must not be identical to TSD CV path")

    # ≠ TS mean: right-skew path — TS≈ level, |skew| scale-free.
    from a6research.trade_size_htf_strats_v1 import trade_size_series as _ts_series

    ts_rs, _ = _ts_series(bars_rskew, win=24, vol_floor=VOL_FLOOR)
    ts_rm = float(np.nanmean(ts_rs[warm:]))
    if abs(ts_rm - rs_m) < 1.0:
        raise RuntimeError(
            f"TSS |skew| must not collapse to TS mean got skew={rs_m} ts={ts_rm}"
        )
    if np.allclose(
        np.nan_to_num(sk_rs[warm:], nan=0.0),
        np.nan_to_num(ts_rs[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSS path must not be identical to TS mean path")

    lo = warm
    ts_v = np.nan_to_num(sk_small[lo:], nan=0.0)

    # ≠ TD waiting time. Reuse right-skew path (high |skew|; TD≈1).
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series

    bars_decouple = bars_rskew
    ts_d = sk_rs
    td_d, _ = trade_duration_series(bars_decouple, win=24, vol_floor=VOL_FLOOR)
    ts_dv = np.nan_to_num(ts_d[lo:], nan=0.0)
    td_dv = np.nan_to_num(td_d[lo:], nan=0.0)
    if np.allclose(ts_dv, td_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to TD wait path")
    if float(np.max(np.abs(ts_dv - td_dv))) < 1e-5:
        raise RuntimeError("TSS must diverge from TD by >=1e-5 on decoupled synthetic")

    # Sparse large vs dense small: same mean wait-ish pattern but size differs.
    # Dense small every bar V=100; sparse fat every 8 bars V=8000.
    # TD_sparse≈8, TD_dense≈1; TSS_sparse≈8000, TSS_dense≈100 — paths diverge.
    bars_sparse = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * (i // 8)
        bars_sparse["time"][i] = i
        bars_sparse["open"][i] = m
        bars_sparse["high"][i] = m + half
        bars_sparse["low"][i] = m - half
        bars_sparse["close"][i] = m + 0.02
        bars_sparse["tick_volume"][i] = 8000.0 if (i % 8) == 0 else 0.0
    sk_s, _ = trade_size_skew_series(bars_sparse, win=TSS_WIN, vol_floor=VOL_FLOOR)
    td_s, _ = trade_duration_series(bars_sparse, win=24, vol_floor=VOL_FLOOR)
    ts_sv = np.nan_to_num(sk_s[lo:], nan=0.0)
    td_sv = np.nan_to_num(td_s[lo:], nan=0.0)
    if np.allclose(ts_sv, td_sv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS sparse path must not match TD")
    if float(np.max(np.abs(ts_sv - td_sv))) < 1e-5:
        raise RuntimeError("TSS must diverge from TD by >=1e-5 on sparse synthetic")

    # ≠ QD quote-revision wait
    from a6research.quote_duration_htf_strats_v1 import quote_duration_series

    qd_d, _ = quote_duration_series(bars_decouple, win=24, rev_floor=1e-5)
    qd_dv = np.nan_to_num(qd_d[lo:], nan=0.0)
    if np.allclose(ts_dv, qd_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to QD revision-wait path")
    if float(np.max(np.abs(ts_dv - qd_dv))) < 1e-5:
        raise RuntimeError("TSS must diverge from QD by >=1e-5 on decoupled synthetic")

    # ≠ QAR count arrival rate
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series

    qar_d, _ = quote_arrival_rate_series(bars_decouple, win=24, rev_floor=1e-5)
    qar_dv = np.nan_to_num(qar_d[lo:], nan=0.0)
    if np.allclose(ts_dv, qar_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to QAR count-rate path")
    if float(np.max(np.abs(ts_dv - qar_dv))) < 1e-5:
        raise RuntimeError("TSS must diverge from QAR by >=1e-5 on decoupled synthetic")

    # ≠ TQR trades/revision mix (busy uniform: TQR≈V/rev; TSS=CV — but vary V)
    from a6research.trade_quote_ratio_htf_strats_v1 import trade_quote_ratio_series

    # Path: every bar revises mid; volume alternates 100/900 → TQR tracks sum(V)/n_rev
    # while TSS tracks CV of V on trade bars. Paths differ in shape
    # when some bars have V=0 (not trade events) — use sparse mid + volume bursts.
    bars_mix = np.zeros(n, dtype=dtype)
    for i in range(n):
        phase = i % 10
        m = base + (0.5 * i if phase != 5 else 0.0)  # skip one mid revision
        vol_i = 200.0 if phase < 4 else (5000.0 if phase == 4 else 0.0)
        bars_mix["time"][i] = i
        bars_mix["open"][i] = m if phase != 5 else bars_mix["open"][max(i - 1, 0)]
        bars_mix["high"][i] = bars_mix["open"][i] + half
        bars_mix["low"][i] = bars_mix["open"][i] - half
        bars_mix["close"][i] = bars_mix["open"][i] + 0.02
        bars_mix["tick_volume"][i] = vol_i
    sk_m, _ = trade_size_skew_series(bars_mix, win=TSS_WIN, vol_floor=VOL_FLOOR)
    tqr, _ = trade_quote_ratio_series(bars_mix, win=24, rev_floor=1e-5)
    ts_mv = np.nan_to_num(sk_m[lo:], nan=0.0)
    tqr_v = np.nan_to_num(tqr[lo:], nan=0.0)
    if np.allclose(ts_mv, tqr_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to TQR mix path")
    if float(np.max(np.abs(ts_mv - tqr_v))) < 1e-5:
        raise RuntimeError("TSS must diverge from TQR by >=1e-5 on synthetic")

    # Remaining ≠ checks use alternating high-CV path (uniform CV≈0 collides with
    # other near-zero series and is not a discriminative probe).
    probe = ts_dv
    probe_bars = bars_decouple

    # ≠ QRI |Δmid|/mid intensity
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )

    qri, _ = quote_revision_intensity_series(probe_bars, win=24, flow_mult=1.5)
    qri_v = np.nan_to_num(qri[lo:], nan=0.0)
    if np.allclose(probe, qri_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to QRI intensity path")
    if float(np.max(np.abs(probe - qri_v))) < 1e-5:
        raise RuntimeError("TSS must diverge from QRI by >=1e-5 on synthetic")

    # ≠ quote-slope level λ
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    qs = quote_slope_intensity(probe_bars, win=24, lag=0)
    qs_v = np.nan_to_num(qs[lo:], nan=0.0)
    if np.allclose(probe, qs_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to quote-slope QS path")

    # ≠ ITS short/long π gap
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )

    its, _ = impact_term_structure_series(
        probe_bars, win=24, h_short=4, h_long=12, shock_mult=2.0
    )
    its_v = np.nan_to_num(its[lo:], nan=0.0)
    if np.allclose(probe, its_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to ITS term-structure path")

    # ≠ ICX curvature
    from a6research.impact_convexity_htf_strats_v1 import impact_convexity_series

    icx, _ = impact_convexity_series(probe_bars, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(probe, np.nan_to_num(icx[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to ICX curvature path")

    # ≠ IAS
    from a6research.impact_asymmetry_htf_strats_v1 import impact_asymmetry_series

    ias, _ = impact_asymmetry_series(probe_bars, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(probe, np.nan_to_num(ias[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to IAS asymmetry path")

    # ≠ PTIS
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )

    ptis, _ = perm_temp_impact_share_series(
        probe_bars, win=24, perm_h=12, shock_mult=2.0
    )
    if np.allclose(probe, np.nan_to_num(ptis[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to PTIS level-share path")

    # ≠ TID HL
    from a6research.temp_impact_decay_htf_strats_v1 import temp_impact_decay_series

    tid, _ = temp_impact_decay_series(probe_bars, win=24, tid_max=12, shock_mult=2.0)
    if np.allclose(probe, np.nan_to_num(tid[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to TID HL path")

    # ≠ depth-replenishment
    from a6research.depth_replenishment_htf_strats_v1 import depth_replenishment_series

    dr, _ = depth_replenishment_series(probe_bars, win=24, dr_max=12)
    if np.allclose(probe, np.nan_to_num(dr[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to depth-replenishment DR path")

    # ≠ resilience RHL
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )

    rhl, _ = resilience_half_life_series(probe_bars, win=24, rhl_max=12, look=24)
    if np.allclose(probe, np.nan_to_num(rhl[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to resilience RHL path")

    # ≠ Kyle |ΔP|/|Σs|
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )

    s, _v = signed_volume_series(probe_bars)
    dp_w = window_price_delta(probe_bars, win=12)
    sum_s = window_sum_signed(s, win=12)
    kyle = kyle_lambda_series(dp_w, sum_s)
    if np.allclose(probe, np.nan_to_num(kyle[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to Kyle λ path")

    # ≠ Amihud |r|/V
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    ami = amihud_illiquidity(probe_bars, win=12)
    if np.allclose(probe, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to Amihud ILLIQ path")

    # ≠ OFI signed imbalance ratio
    from a6research.order_flow_imbalance_htf_strats_v1 import rolling_ofi_ratio

    s_ofi, v_ofi = signed_volume_series(probe_bars)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=24)
    if np.allclose(probe, np.nan_to_num(ofi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to OFI path")



    # ≠ LTS large-trade volume share (thresholded share ≠ |skew|)
    from a6research.large_trade_share_htf_strats_v1 import large_trade_share_series

    lts_a, _ = large_trade_share_series(bars_rskew, win=24, vol_floor=VOL_FLOOR, large_k=1.5)
    if np.allclose(
        np.nan_to_num(sk_rs[lo:], nan=0.0),
        np.nan_to_num(lts_a[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSS path must not be identical to LTS share path")

    # ≠ SLTCS signed count net share
    from a6research.signed_large_trade_count_share_htf_strats_v1 import (
        signed_large_trade_count_share_series,
    )

    sltcs_a, _ = signed_large_trade_count_share_series(
        bars_rskew, win=24, vol_floor=VOL_FLOOR, large_k=1.5
    )
    if np.allclose(
        np.nan_to_num(sk_rs[lo:], nan=0.0),
        np.nan_to_num(sltcs_a[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSS path must not be identical to SLTCS count-share path")

    # ≠ TSD again on right-skew path (both elevated but not identical)
    tsd_rs, _ = _tsd_series(bars_rskew, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(
        np.nan_to_num(sk_rs[lo:], nan=0.0),
        np.nan_to_num(tsd_rs[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSS path must not be identical to TSD CV on right-skew")

    # silence unused
    _ = signs_small


def strat_trade_size_skew_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "TssFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    tss_win = int(params.get("tss_win", TSS_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or tss_win != TSS_WIN:
        raise ValueError("look/fade_max/tss_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = trade_size_skew_series(
        bars,
        win=tss_win,
        vol_floor=vol_floor,
    )
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, tss_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_tss_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = tss_side(bounce_sign, mode)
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
                reason="TRADE_SIZE_SKEW_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_trade_size_skew_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_trade_size_skew_htf_runners requires w2 or prior bind"
        )
    runners = {"trade_size_skew_htf": strat_trade_size_skew_htf}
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
    "TSS_WIN",
    "VOL_FLOOR",
    "assert_trade_size_skew_htf_geometry",
    "bind_wave2_helpers",
    "trade_size_skew_series",
    "bounce_signs",
    "is_tss_climax",
    "find_tss_fade",
    "tss_side",
    "register_trade_size_skew_htf_runners",
    "strat_trade_size_skew_htf",
]
