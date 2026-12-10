"""
RESEARCH_ONLY — Thick-edge candidate: large-trade-count-share HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ large-trade-share-htf — *volume* share sum(V|large)/sum(V)
    (here = *count* share n(large)/n(trades); geometric: one mega + many tiny
    → LTS≈1, LTCS≈1/n).
  - ≠ signed-large-trade-share-htf — *signed* volume net share ∈[-1,1].
  - ≠ trade-size-htf — conditional *mean* V | trade-event bars.
  - ≠ trade-duration-htf — mean inter-trade *waiting time*.
  - ≠ quote-duration / quote-arrival-rate / trade-quote-ratio /
    quote-revision-intensity.
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN / OFI /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE /
    SIGNED_LARGE_TRADE_SHARE — exhausted; this is large-trade *count share*.

Mechanism (frozen before any cell result) — large-trade *count share*:
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Trade-event flag:
      trade_flag_t = 1 if V_t ≥ VOL_FLOOR else 0
    (VOL_FLOOR=1.0 a priori).
  - Rolling mean size μ_i over LTCS_WIN (a priori = 24) on trade-event bars.
  - Large flag: V_t ≥ LARGE_K · μ_i (LARGE_K=1.5 a priori; frozen).
  - Count share:
      LTCS_i = n(large in W) / n(trade-event in W)
      if no trade-event → NaN.
    Warm → NaN. Ratio in [0,1]; ≠ LTS volume share; ≠ SLTS signed; ≠ TS mean.
  - Direction d = sign(sum signed_volume over same window among trade bars)
    (s = V·(2·CLV−1)).
  - Climax when LTCS[j] ≥ CLIMAX_MULT · mean(LTCS[j−LOOK+1 … j]) and LTCS[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0) — large-count-share climax.
  - Fade: within FADE_MAX, LTCS[i] ≤ FADE_FRAC · climax_LTCS
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - LtcsFade → −d; LtcsWith → +d; LtcsBoth → Fade preferred.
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

MODE_NAMES = ("LtcsFade", "LtcsWith", "LtcsBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Large-trade-count-share window / volume event floor / large threshold vs mean size.
LTCS_WIN = 24
VOL_FLOOR = 1.0
LARGE_K = 1.5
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
            "large_trade_count_share_htf: call bind_wave2_helpers() after bootstrap()"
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


def large_trade_count_share_series(
    bars: np.ndarray,
    win: int = LTCS_WIN,
    vol_floor: float = VOL_FLOOR,
    large_k: float = LARGE_K,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal large-trade *count share*.

    LTCS = n(V ≥ large_k · mean_size) / n(trade-event) on trade-event bars in W.

    Returns
    -------
    share : ratio in [0,1]; warm / empty → NaN
    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)
    """
    if win < 4:
        raise ValueError("ltcs win must be >= 4")
    if large_k <= 1.0 + EPS:
        raise ValueError("large_k must be > 1 (else share collapses to 0/1)")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    trade_flag = (vol >= float(vol_floor) - EPS).astype(np.float64)

    share = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        mask = trade_flag[start : i + 1] > 0.5
        if not np.any(mask):
            share[i] = np.nan
            shock_signs[i] = 0
            continue
        vv = vol[start : i + 1][mask]
        n_trades = int(np.sum(mask))
        if n_trades < 1:
            share[i] = np.nan
            shock_signs[i] = 0
            continue
        mu = float(np.mean(vv))
        if not np.isfinite(mu) or mu <= EPS:
            share[i] = np.nan
            shock_signs[i] = 0
            continue
        thr = float(large_k) * mu
        large_mask = vv >= thr - EPS
        n_large = int(np.sum(large_mask)) if np.any(large_mask) else 0
        share[i] = float(n_large) / float(n_trades)
        s_sum = float(np.nansum(signed[start : i + 1][mask]))
        if abs(s_sum) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if s_sum > 0 else -1
    return share, shock_signs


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


def is_ltcs_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_ltcs_fade(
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
        if not is_ltcs_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_ltcs_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def ltcs_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "LtcsWith":
        return d
    if mode == "LtcsFade":
        return -d
    return -d


def assert_large_trade_count_share_htf_geometry() -> None:
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_ltcs_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected ltcs fade at j=4 sign=+1 got side={side} j={j}")
    if ltcs_side(1, "LtcsFade") != -1:
        raise RuntimeError("LtcsFade must fade large-count-share regime")
    if ltcs_side(1, "LtcsWith") != 1:
        raise RuntimeError("LtcsWith must follow large-count-share regime")
    if ltcs_side(1, "LtcsBoth") != -1:
        raise RuntimeError("LtcsBoth prefers fade")
    side2, _ = find_ltcs_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire ltcs fade")
    if not is_ltcs_climax(0.9, 0.2, 2.0):
        raise RuntimeError("ltcs climax gate broken")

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
    # Uniform small prints → mean size=100; thr=150; no large → LTCS≈0.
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

    sh_small, signs_small = large_trade_count_share_series(
        bars_small, win=LTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    warm = LTCS_WIN + 2
    if np.any(np.isfinite(sh_small[:warm])):
        raise RuntimeError("LTCS before warm must be NaN")
    small_m = float(np.nanmean(sh_small[warm:]))
    if not (np.isfinite(small_m) and abs(small_m) < 1e-9):
        raise RuntimeError(f"uniform-small LTCS must be ~0 got {small_m}")

    # One fat print every window half: share spikes above 0.
    bars_mix = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_mix["time"][i] = i
        bars_mix["open"][i] = m
        bars_mix["high"][i] = m + half
        bars_mix["low"][i] = m - half
        bars_mix["close"][i] = m + 0.02
        bars_mix["tick_volume"][i] = 8000.0 if (i % 12) == 0 else 100.0
    sh_mix, _ = large_trade_count_share_series(
        bars_mix, win=LTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    mix_m = float(np.nanmean(sh_mix[warm:]))
    # Count share ≈ 2/24 ≈ 0.083 on 1-fat-per-12; volume share LTS ≫ count share.
    if not (np.isfinite(mix_m) and mix_m > 0.04):
        raise RuntimeError(f"mixed fat/small LTCS must be >0 got {mix_m}")
    if mix_m <= small_m + 0.02:
        raise RuntimeError(
            f"mixed LTCS must exceed uniform-small got mix={mix_m} small={small_m}"
        )

    lo = warm
    ltcs_mix_v = np.nan_to_num(sh_mix[lo:], nan=0.0)

    # ≠ LTS volume share — geometric: one mega + many tiny → LTS≈1, LTCS≈1/n.
    from a6research.large_trade_share_htf_strats_v1 import large_trade_share_series

    lts_mix, _ = large_trade_share_series(
        bars_mix, win=LTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    lts_m = float(np.nanmean(lts_mix[warm:]))
    if not (np.isfinite(lts_m) and lts_m > 0.5):
        raise RuntimeError(f"fat/small LTS volume share must be >>0.5 got {lts_m}")
    if not (mix_m < lts_m - 0.3):
        raise RuntimeError(
            f"LTCS count share must be ≪ LTS volume share on fat/small "
            f"got LTCS={mix_m} LTS={lts_m}"
        )
    lts_mix_v = np.nan_to_num(lts_mix[lo:], nan=0.0)
    if np.allclose(ltcs_mix_v, lts_mix_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("LTCS path must not be identical to LTS volume-share path")
    if float(np.max(np.abs(ltcs_mix_v - lts_mix_v))) < 1e-5:
        raise RuntimeError("LTCS must diverge from LTS by >=1e-5 on fat/small synthetic")

    # ≠ SLTS signed volume net share
    from a6research.signed_large_trade_share_htf_strats_v1 import (
        signed_large_trade_share_series,
    )

    # One-sided fat buys → SLTS signed; LTCS unsigned count (paths differ numerically).
    bars_buy = np.zeros(n, dtype=dtype)
    for i in range(n):
        fat = (i % 12) == 0
        m = base + 0.02 * i
        bars_buy["time"][i] = i
        bars_buy["open"][i] = m
        bars_buy["high"][i] = m + half
        bars_buy["low"][i] = m - half
        bars_buy["close"][i] = m + (0.045 if fat else 0.02)
        bars_buy["tick_volume"][i] = 8000.0 if fat else 100.0
    slts_buy, _ = signed_large_trade_share_series(
        bars_buy, win=LTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    ltcs_buy, _ = large_trade_count_share_series(
        bars_buy, win=LTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    slts_buy_v = np.nan_to_num(slts_buy[lo:], nan=0.0)
    ltcs_buy_v = np.nan_to_num(ltcs_buy[lo:], nan=0.0)
    if np.allclose(ltcs_buy_v, slts_buy_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("LTCS path must not be identical to SLTS signed-vol path")
    if float(np.max(np.abs(ltcs_buy_v - slts_buy_v))) < 1e-5:
        raise RuntimeError("LTCS must diverge from SLTS by >=1e-5 on fat-buy synthetic")
    if float(np.nanmean(ltcs_buy[warm:])) < 0.0 - 1e-12:
        raise RuntimeError("LTCS count share must be ≥0")
    if not (float(np.nanmean(slts_buy[warm:])) > 0.1):
        raise RuntimeError("SLTS on fat-buy must be net-positive for ranking check")

    # ≠ TS conditional mean size. Uniform → LTCS≈0, TS≈100.
    from a6research.trade_size_htf_strats_v1 import trade_size_series

    ts_u, _ = trade_size_series(bars_small, win=24, vol_floor=VOL_FLOOR)
    ts_uv = np.nan_to_num(ts_u[lo:], nan=0.0)
    ltcs_small_v = np.nan_to_num(sh_small[lo:], nan=0.0)
    if np.allclose(ltcs_small_v, ts_uv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("LTCS path must not be identical to TS mean-size path")
    if float(np.max(np.abs(ltcs_small_v - ts_uv))) < 1e-5:
        raise RuntimeError("LTCS must diverge from TS by >=1e-5 on uniform synthetic")
    if not (float(np.nanmean(ts_u[warm:])) > 10.0 and abs(small_m) < 1e-6):
        raise RuntimeError("LTCS vs TS economic ranking inverted on uniform path")

    # Alternating sizes: TS absolute; LTCS in (0,1).
    bars_decouple = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_decouple["time"][i] = i
        bars_decouple["open"][i] = m
        bars_decouple["high"][i] = m + half
        bars_decouple["low"][i] = m - half
        bars_decouple["close"][i] = m + 0.02
        bars_decouple["tick_volume"][i] = 50.0 if (i % 2) == 0 else 5000.0
    ltcs_d, _ = large_trade_count_share_series(
        bars_decouple, win=LTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    ts_d, _ = trade_size_series(bars_decouple, win=24, vol_floor=VOL_FLOOR)
    ltcs_dv = np.nan_to_num(ltcs_d[lo:], nan=0.0)
    ts_dv = np.nan_to_num(ts_d[lo:], nan=0.0)
    if np.allclose(ltcs_dv, ts_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("LTCS path must not be identical to TS on alternating sizes")
    if float(np.max(np.abs(ltcs_dv - ts_dv))) < 1e-5:
        raise RuntimeError("LTCS must diverge from TS by >=1e-5 on alternating synthetic")
    if not (float(np.nanmean(ltcs_d[warm:])) <= 1.0 + 1e-9):
        raise RuntimeError("LTCS share must be ≤1")
    if not (float(np.nanmean(ts_d[warm:])) > 100.0):
        raise RuntimeError("TS mean must stay absolute-scale on alternating")

    # ≠ TD / QD / QAR
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series
    from a6research.quote_duration_htf_strats_v1 import quote_duration_series
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series

    for name, series in (
        ("TD", trade_duration_series(bars_decouple, win=24, vol_floor=VOL_FLOOR)[0]),
        ("QD", quote_duration_series(bars_decouple, win=24, rev_floor=1e-5)[0]),
        ("QAR", quote_arrival_rate_series(bars_decouple, win=24, rev_floor=1e-5)[0]),
    ):
        other = np.nan_to_num(series[lo:], nan=0.0)
        if np.allclose(ltcs_dv, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"LTCS path must not be identical to {name} path")
        if float(np.max(np.abs(ltcs_dv - other))) < 1e-5:
            raise RuntimeError(f"LTCS must diverge from {name} by >=1e-5")

    # ≠ TQR
    from a6research.trade_quote_ratio_htf_strats_v1 import trade_quote_ratio_series

    bars_tqr = np.zeros(n, dtype=dtype)
    for i in range(n):
        phase = i % 10
        m = base + (0.5 * i if phase != 5 else 0.0)
        vol_i = 200.0 if phase < 4 else (5000.0 if phase == 4 else 0.0)
        bars_tqr["time"][i] = i
        bars_tqr["open"][i] = m if phase != 5 else bars_tqr["open"][max(i - 1, 0)]
        bars_tqr["high"][i] = bars_tqr["open"][i] + half
        bars_tqr["low"][i] = bars_tqr["open"][i] - half
        bars_tqr["close"][i] = bars_tqr["open"][i] + 0.02
        bars_tqr["tick_volume"][i] = vol_i
    ltcs_tqr, _ = large_trade_count_share_series(
        bars_tqr, win=LTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    tqr, _ = trade_quote_ratio_series(bars_tqr, win=24, rev_floor=1e-5)
    ltcs_tqr_v = np.nan_to_num(ltcs_tqr[lo:], nan=0.0)
    tqr_v = np.nan_to_num(tqr[lo:], nan=0.0)
    if np.allclose(ltcs_tqr_v, tqr_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("LTCS path must not be identical to TQR mix path")
    if float(np.max(np.abs(ltcs_tqr_v - tqr_v))) < 1e-5:
        raise RuntimeError("LTCS must diverge from TQR by >=1e-5 on synthetic")

    # ≠ QRI / QS / ITS / ICX / IAS / PTIS / TID / DR / RHL / Kyle / Amihud / OFI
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
    from a6research.order_flow_imbalance_htf_strats_v1 import rolling_ofi_ratio

    for name, arr in (
        ("QRI", quote_revision_intensity_series(bars_mix, win=24, flow_mult=1.5)[0]),
        ("QS", quote_slope_intensity(bars_mix, win=24, lag=0)),
        (
            "ITS",
            impact_term_structure_series(
                bars_mix, win=24, h_short=4, h_long=12, shock_mult=2.0
            )[0],
        ),
        ("ICX", impact_convexity_series(bars_mix, win=24, perm_h=12, shock_mult=2.0)[0]),
        ("IAS", impact_asymmetry_series(bars_mix, win=24, perm_h=12, shock_mult=2.0)[0]),
        (
            "PTIS",
            perm_temp_impact_share_series(
                bars_mix, win=24, perm_h=12, shock_mult=2.0
            )[0],
        ),
        ("TID", temp_impact_decay_series(bars_mix, win=24, tid_max=12, shock_mult=2.0)[0]),
        ("DR", depth_replenishment_series(bars_mix, win=24, dr_max=12)[0]),
        ("RHL", resilience_half_life_series(bars_mix, win=24, rhl_max=12, look=24)[0]),
        ("Amihud", amihud_illiquidity(bars_mix, win=12)),
    ):
        other = np.nan_to_num(arr[lo:], nan=0.0)
        if np.allclose(ltcs_mix_v, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"LTCS path must not be identical to {name} path")

    s, _v = signed_volume_series(bars_mix)
    dp_w = window_price_delta(bars_mix, win=12)
    sum_s = window_sum_signed(s, win=12)
    kyle = kyle_lambda_series(dp_w, sum_s)
    if np.allclose(ltcs_mix_v, np.nan_to_num(kyle[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("LTCS path must not be identical to Kyle λ path")

    s_ofi, v_ofi = signed_volume_series(bars_mix)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=24)
    if np.allclose(ltcs_mix_v, np.nan_to_num(ofi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("LTCS path must not be identical to OFI path")

    _ = signs_small


def strat_large_trade_count_share_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "LtcsFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    ltcs_win = int(params.get("ltcs_win", LTCS_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    large_k = float(params.get("large_k", LARGE_K))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or ltcs_win != LTCS_WIN:
        raise ValueError("look/fade_max/ltcs_win invalid")
    if abs(large_k - LARGE_K) > 1e-12:
        raise ValueError("large_k must stay frozen at LARGE_K")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = large_trade_count_share_series(
        bars,
        win=ltcs_win,
        vol_floor=vol_floor,
        large_k=large_k,
    )
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, ltcs_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_ltcs_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = ltcs_side(bounce_sign, mode)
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
                reason="LARGE_TRADE_COUNT_SHARE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_large_trade_count_share_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_large_trade_count_share_htf_runners requires w2 or prior bind"
        )
    runners = {"large_trade_count_share_htf": strat_large_trade_count_share_htf}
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
    "LTCS_WIN",
    "VOL_FLOOR",
    "LARGE_K",
    "assert_large_trade_count_share_htf_geometry",
    "bind_wave2_helpers",
    "large_trade_count_share_series",
    "bounce_signs",
    "is_ltcs_climax",
    "find_ltcs_fade",
    "ltcs_side",
    "register_large_trade_count_share_htf_runners",
    "strat_large_trade_count_share_htf",
]
