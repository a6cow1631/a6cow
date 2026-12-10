"""
RESEARCH_ONLY — Thick-edge candidate: trade-size HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-duration-htf — mean inter-trade *waiting time* (gaps; size discarded).
  - ≠ quote-duration-htf — mean inter-*revision* waiting time.
  - ≠ quote-arrival-rate-htf — pure mid-revision *count* arrival rate.
  - ≠ trade-quote-ratio-htf — sum(V)/max(n_rev,ε) *trades/revision mix*
    (denominator = revisions; here denominator = trade-event count only).
  - ≠ quote-revision-intensity-htf — conditional mean(|Δmid|/mid | flow-gate).
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN / OFI /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION — paused; this is trade-*size* layer.

Mechanism (frozen before any cell result) — conditional mean trade *size*
(mean V | trade-event bars; ≠ TD wait; ≠ TQR mix):
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Trade-event flag:
      trade_flag_t = 1 if V_t ≥ VOL_FLOOR else 0
    (VOL_FLOOR=1.0 a priori — event gate; size *kept* on event bars).
  - Rolling conditional mean size over TS_WIN (a priori = 24):
      TS_i = mean(V_t for t in [i−W+1 … i] with trade_flag_t=1)
      if no trade-event in window → NaN (no size climax).
    Warm → NaN. No mid revision (≠ QD/QAR/QRI); not sum(V)/n_rev (≠ TQR);
    not mean gap (≠ TD). Large TS = fat prints / blocky tape.
  - Direction d = sign(sum signed_volume over same window among trade bars)
    (s = V·(2·CLV−1)).
  - Climax when TS[j] ≥ CLIMAX_MULT · mean(TS[j−LOOK+1 … j]) and TS[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0) — large-size climax.
  - Fade: within FADE_MAX, TS[i] ≤ FADE_FRAC · climax_TS
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TsFade → −d; TsWith → +d; TsBoth → Fade preferred.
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

MODE_NAMES = ("TsFade", "TsWith", "TsBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Conditional mean trade-size window / volume event floor.
TS_WIN = 24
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
            "trade_size_htf: call bind_wave2_helpers() after bootstrap()"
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


def trade_size_series(
    bars: np.ndarray,
    win: int = TS_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal conditional mean trade *size* (mean V | trade-event bars).

    Returns
    -------
    size : mean V on trade-event bars in window; warm / empty → NaN
    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)
    """
    if win < 4:
        raise ValueError("ts win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    trade_flag = (vol >= float(vol_floor) - EPS).astype(np.float64)

    size = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        mask = trade_flag[start : i + 1] > 0.5
        if not np.any(mask):
            size[i] = np.nan
            shock_signs[i] = 0
            continue
        vv = vol[start : i + 1][mask]
        mu = float(np.mean(vv))
        if not np.isfinite(mu) or mu < 0.0:
            size[i] = np.nan
            shock_signs[i] = 0
            continue
        size[i] = mu
        s_sum = float(np.nansum(signed[start : i + 1][mask]))
        if abs(s_sum) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if s_sum > 0 else -1
    return size, shock_signs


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


def is_ts_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_ts_fade(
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
        if not is_ts_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_ts_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def ts_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "TsWith":
        return d
    if mode == "TsFade":
        return -d
    return -d


def assert_trade_size_htf_geometry() -> None:
    intens = np.array([2.0, 2.0, 2.0, 2.0, 9.0, 2.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_ts_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected ts fade at j=4 sign=+1 got side={side} j={j}")
    if ts_side(1, "TsFade") != -1:
        raise RuntimeError("TsFade must fade large-size regime")
    if ts_side(1, "TsWith") != 1:
        raise RuntimeError("TsWith must follow large-size regime")
    if ts_side(1, "TsBoth") != -1:
        raise RuntimeError("TsBoth prefers fade")
    side2, _ = find_ts_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire ts fade")
    if not is_ts_climax(9.0, 2.0, 2.0):
        raise RuntimeError("ts climax gate broken")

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
    # Uniform small prints → TS ≈ 100.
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

    sz_small, signs_small = trade_size_series(
        bars_small, win=TS_WIN, vol_floor=VOL_FLOOR
    )
    warm = TS_WIN + 2
    if np.any(np.isfinite(sz_small[:warm])):
        raise RuntimeError("TS before warm must be NaN")
    small_m = float(np.nanmean(sz_small[warm:]))
    if not (np.isfinite(small_m) and abs(small_m - 100.0) < 1.0):
        raise RuntimeError(f"uniform-small TS must be ~100 got {small_m}")

    # Fat prints: volume 8000 every bar → TS ≈ 8000.
    bars_fat = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_fat["time"][i] = i
        bars_fat["open"][i] = m
        bars_fat["high"][i] = m + half
        bars_fat["low"][i] = m - half
        bars_fat["close"][i] = m + 0.02
        bars_fat["tick_volume"][i] = 8000.0
    sz_fat, _ = trade_size_series(bars_fat, win=TS_WIN, vol_floor=VOL_FLOOR)
    fat_m = float(np.nanmean(sz_fat[warm:]))
    if fat_m <= small_m * 2.0:
        raise RuntimeError(
            f"fat-print TS must be >> small got fat={fat_m} small={small_m}"
        )

    lo = warm
    ts_v = np.nan_to_num(sz_small[lo:], nan=0.0)

    # ≠ TD waiting time. Decouple: every bar trades (TD≈1) but size varies
    # (alternating 50 / 5000 → TS≈2525 while TD≈1).
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series

    bars_decouple = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_decouple["time"][i] = i
        bars_decouple["open"][i] = m
        bars_decouple["high"][i] = m + half
        bars_decouple["low"][i] = m - half
        bars_decouple["close"][i] = m + 0.02
        bars_decouple["tick_volume"][i] = 50.0 if (i % 2) == 0 else 5000.0
    ts_d, _ = trade_size_series(bars_decouple, win=TS_WIN, vol_floor=VOL_FLOOR)
    td_d, _ = trade_duration_series(bars_decouple, win=24, vol_floor=VOL_FLOOR)
    ts_dv = np.nan_to_num(ts_d[lo:], nan=0.0)
    td_dv = np.nan_to_num(td_d[lo:], nan=0.0)
    if np.allclose(ts_dv, td_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to TD wait path")
    if float(np.max(np.abs(ts_dv - td_dv))) < 1e-5:
        raise RuntimeError("TS must diverge from TD by >=1e-5 on decoupled synthetic")
    # Ranking: alternating sizes → TS≫1; every-bar trade → TD≈1
    if not (
        float(np.nanmean(ts_d[warm:])) > float(np.nanmean(td_d[warm:])) * 10.0
    ):
        raise RuntimeError("TS vs TD economic ranking inverted on decoupled path")

    # Sparse large vs dense small: same mean wait-ish pattern but size differs.
    # Dense small every bar V=100; sparse fat every 8 bars V=8000.
    # TD_sparse≈8, TD_dense≈1; TS_sparse≈8000, TS_dense≈100 — paths diverge.
    bars_sparse = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * (i // 8)
        bars_sparse["time"][i] = i
        bars_sparse["open"][i] = m
        bars_sparse["high"][i] = m + half
        bars_sparse["low"][i] = m - half
        bars_sparse["close"][i] = m + 0.02
        bars_sparse["tick_volume"][i] = 8000.0 if (i % 8) == 0 else 0.0
    ts_s, _ = trade_size_series(bars_sparse, win=TS_WIN, vol_floor=VOL_FLOOR)
    td_s, _ = trade_duration_series(bars_sparse, win=24, vol_floor=VOL_FLOOR)
    ts_sv = np.nan_to_num(ts_s[lo:], nan=0.0)
    td_sv = np.nan_to_num(td_s[lo:], nan=0.0)
    if np.allclose(ts_sv, td_sv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS sparse path must not match TD")
    if float(np.max(np.abs(ts_sv - td_sv))) < 1e-5:
        raise RuntimeError("TS must diverge from TD by >=1e-5 on sparse synthetic")

    # ≠ QD quote-revision wait
    from a6research.quote_duration_htf_strats_v1 import quote_duration_series

    qd_d, _ = quote_duration_series(bars_decouple, win=24, rev_floor=1e-5)
    qd_dv = np.nan_to_num(qd_d[lo:], nan=0.0)
    if np.allclose(ts_dv, qd_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to QD revision-wait path")
    if float(np.max(np.abs(ts_dv - qd_dv))) < 1e-5:
        raise RuntimeError("TS must diverge from QD by >=1e-5 on decoupled synthetic")

    # ≠ QAR count arrival rate
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series

    qar_d, _ = quote_arrival_rate_series(bars_decouple, win=24, rev_floor=1e-5)
    qar_dv = np.nan_to_num(qar_d[lo:], nan=0.0)
    if np.allclose(ts_dv, qar_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to QAR count-rate path")
    if float(np.max(np.abs(ts_dv - qar_dv))) < 1e-5:
        raise RuntimeError("TS must diverge from QAR by >=1e-5 on decoupled synthetic")

    # ≠ TQR trades/revision mix (busy uniform: TQR≈V/rev; TS≈V — but vary V)
    from a6research.trade_quote_ratio_htf_strats_v1 import trade_quote_ratio_series

    # Path: every bar revises mid; volume alternates 100/900 → TQR tracks sum(V)/n_rev
    # while TS tracks conditional mean V on trade bars (≈500). Paths differ in shape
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
    ts_m, _ = trade_size_series(bars_mix, win=TS_WIN, vol_floor=VOL_FLOOR)
    tqr, _ = trade_quote_ratio_series(bars_mix, win=24, rev_floor=1e-5)
    ts_mv = np.nan_to_num(ts_m[lo:], nan=0.0)
    tqr_v = np.nan_to_num(tqr[lo:], nan=0.0)
    if np.allclose(ts_mv, tqr_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to TQR mix path")
    if float(np.max(np.abs(ts_mv - tqr_v))) < 1e-5:
        raise RuntimeError("TS must diverge from TQR by >=1e-5 on synthetic")

    # ≠ QRI |Δmid|/mid intensity
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )

    qri, _ = quote_revision_intensity_series(bars_small, win=24, flow_mult=1.5)
    qri_v = np.nan_to_num(qri[lo:], nan=0.0)
    if np.allclose(ts_v, qri_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to QRI intensity path")
    if float(np.max(np.abs(ts_v - qri_v))) < 1e-5:
        raise RuntimeError("TS must diverge from QRI by >=1e-5 on synthetic")

    # ≠ quote-slope level λ
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    qs = quote_slope_intensity(bars_small, win=24, lag=0)
    qs_v = np.nan_to_num(qs[lo:], nan=0.0)
    if np.allclose(ts_v, qs_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to quote-slope QS path")

    # ≠ ITS short/long π gap
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )

    its, _ = impact_term_structure_series(
        bars_small, win=24, h_short=4, h_long=12, shock_mult=2.0
    )
    its_v = np.nan_to_num(its[lo:], nan=0.0)
    if np.allclose(ts_v, its_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to ITS term-structure path")

    # ≠ ICX curvature
    from a6research.impact_convexity_htf_strats_v1 import impact_convexity_series

    icx, _ = impact_convexity_series(bars_small, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(ts_v, np.nan_to_num(icx[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to ICX curvature path")

    # ≠ IAS
    from a6research.impact_asymmetry_htf_strats_v1 import impact_asymmetry_series

    ias, _ = impact_asymmetry_series(bars_small, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(ts_v, np.nan_to_num(ias[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to IAS asymmetry path")

    # ≠ PTIS
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )

    ptis, _ = perm_temp_impact_share_series(bars_small, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(ts_v, np.nan_to_num(ptis[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to PTIS level-share path")

    # ≠ TID HL
    from a6research.temp_impact_decay_htf_strats_v1 import temp_impact_decay_series

    tid, _ = temp_impact_decay_series(bars_small, win=24, tid_max=12, shock_mult=2.0)
    if np.allclose(ts_v, np.nan_to_num(tid[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to TID HL path")

    # ≠ depth-replenishment
    from a6research.depth_replenishment_htf_strats_v1 import depth_replenishment_series

    dr, _ = depth_replenishment_series(bars_small, win=24, dr_max=12)
    if np.allclose(ts_v, np.nan_to_num(dr[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to depth-replenishment DR path")

    # ≠ resilience RHL
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )

    rhl, _ = resilience_half_life_series(bars_small, win=24, rhl_max=12, look=24)
    if np.allclose(ts_v, np.nan_to_num(rhl[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to resilience RHL path")

    # ≠ Kyle |ΔP|/|Σs|
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )

    s, _v = signed_volume_series(bars_small)
    dp_w = window_price_delta(bars_small, win=12)
    sum_s = window_sum_signed(s, win=12)
    kyle = kyle_lambda_series(dp_w, sum_s)
    if np.allclose(ts_v, np.nan_to_num(kyle[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to Kyle λ path")

    # ≠ Amihud |r|/V
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    ami = amihud_illiquidity(bars_small, win=12)
    if np.allclose(ts_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to Amihud ILLIQ path")

    # ≠ OFI signed imbalance ratio
    from a6research.order_flow_imbalance_htf_strats_v1 import rolling_ofi_ratio

    s_ofi, v_ofi = signed_volume_series(bars_small)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=24)
    if np.allclose(ts_v, np.nan_to_num(ofi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TS path must not be identical to OFI path")

    # silence unused
    _ = signs_small


def strat_trade_size_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "TsFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    ts_win = int(params.get("ts_win", TS_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or ts_win != TS_WIN:
        raise ValueError("look/fade_max/ts_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = trade_size_series(
        bars,
        win=ts_win,
        vol_floor=vol_floor,
    )
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, ts_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_ts_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = ts_side(bounce_sign, mode)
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
                reason="TRADE_SIZE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_trade_size_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_trade_size_htf_runners requires w2 or prior bind"
        )
    runners = {"trade_size_htf": strat_trade_size_htf}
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
    "TS_WIN",
    "VOL_FLOOR",
    "assert_trade_size_htf_geometry",
    "bind_wave2_helpers",
    "trade_size_series",
    "bounce_signs",
    "is_ts_climax",
    "find_ts_fade",
    "ts_side",
    "register_trade_size_htf_runners",
    "strat_trade_size_htf",
]
