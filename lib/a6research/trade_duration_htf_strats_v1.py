"""
RESEARCH_ONLY — Thick-edge candidate: trade-duration HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ quote-duration-htf — mean inter-*revision* waiting time
    (mid |Δmid|/mid event gaps; not volume-event gaps).
  - ≠ quote-arrival-rate-htf — pure mid-revision *count* arrival rate
    sum(rev_flag)/W (not mean inter-trade waiting time).
  - ≠ trade-quote-ratio-htf — sum(V)/max(n_rev,ε) *trades/revision mix*.
  - ≠ quote-revision-intensity-htf — conditional mean(|Δmid|/mid | flow-gate)
    *size intensity* of mid revisions.
  - ≠ impact-term-structure-htf — short/long permanent residual *share gap*.
  - ≠ impact-convexity-htf — π-vs-size *nonlinear curvature*.
  - ≠ impact-asymmetry-htf — *buy vs sell* permanent residual share asymmetry.
  - ≠ perm-temp-impact-share-htf — *single-H level* mean permanent residual share.
  - ≠ temp-impact-decay-htf — temporary mid-displacement *half-life*.
  - ≠ kyle-lambda-proxy-htf — permanent-impact *linear* λ=|ΔP|/|Σs|.
  - ≠ resilience-half-life-htf — HL-range *recovery* after thin-book shock.
  - ≠ depth-replenishment-htf — volume/depth *refill* half-life.
  - ≠ quote-slope-htf — depth-proxy *level* λ=((H−L)/mid)/log1p(V).
  - ≠ pin-ekop / espread-rspread / mrr / huang-stoll / glosten-harris /
    hasbrouck-gibbs / holden-edge / ET / PS / amihud / fht / AR / CS / roll /
    vpin / OFI / absorption / VDE / CDD / SVP / RVOL / body-gap / jump.
  - ≠ MEANREV_STAT OU half-life — paused.
  - ≠ QUOTE_TIMING (QRI→TQR→QAR→QD) — paused; this is trade-wait layer.

Mechanism (frozen before any cell result) — mean inter-trade *waiting
time* (Engle–Russell ACD-style duration on volume events; ≠ QD revision wait):
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Trade-event flag:
      trade_flag_t = 1 if V_t ≥ VOL_FLOOR else 0
    (VOL_FLOOR=1.0 a priori — event indicator only; size discarded).
  - Completed waiting time at trade-event bar t: gap = t − prev_trade_index
    (bars since previous volume event). Open waiting time when no trade:
    open_gap = t − last_trade (capped conceptually by window).
  - Rolling mean duration over TD_WIN (a priori = 24):
      TD_i = mean(completed gaps ending in [i−W+1 … i])
      if no completed gap in window → open_gap_i (waiting so far).
    Warm → NaN. No mid revision (≠ QD/QAR/QRI); not sum(V)/n_rev (≠ TQR).
    Long TD = sparse trades / quiet tape.
  - Direction d = sign(sum signed_volume over same window among trade bars)
    (s = V·(2·CLV−1); ≠ QD mid-Δm direction).
  - Climax when TD[j] ≥ CLIMAX_MULT · mean(TD[j−LOOK+1 … j]) and TD[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0) — long-wait climax.
  - Fade: within FADE_MAX, TD[i] ≤ FADE_FRAC · climax_TD
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TdFade → −d; TdWith → +d; TdBoth → Fade preferred.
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

MODE_NAMES = ("TdFade", "TdWith", "TdBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Mean inter-trade waiting-time window / volume event floor.
TD_WIN = 24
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
            "trade_duration_htf: call bind_wave2_helpers() after bootstrap()"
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


def trade_duration_series(
    bars: np.ndarray,
    win: int = TD_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal mean inter-trade *waiting time* (bars).

    Returns
    -------
    duration : mean completed gap ending in window; else open wait; warm → NaN
    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)
    """
    if win < 4:
        raise ValueError("td win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    trade_flag = np.zeros(n, dtype=np.float64)
    completed_gap = np.full(n, np.nan, dtype=np.float64)
    open_wait = np.full(n, np.nan, dtype=np.float64)

    last_tr = -1
    for t in range(n):
        vt = float(vol[t])
        if np.isfinite(vt) and vt >= float(vol_floor) - EPS:
            trade_flag[t] = 1.0
            if last_tr >= 0:
                completed_gap[t] = float(t - last_tr)
            else:
                completed_gap[t] = float(t) if t > 0 else 1.0
            last_tr = t
            open_wait[t] = 0.0
        else:
            open_wait[t] = float(t - last_tr) if last_tr >= 0 else float(t + 1)

    duration = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        gaps = completed_gap[start : i + 1]
        finite = gaps[np.isfinite(gaps)]
        if len(finite) > 0:
            mu = float(np.mean(finite))
        else:
            ow = float(open_wait[i]) if np.isfinite(open_wait[i]) else float(win)
            mu = max(ow, 1.0)
        if not np.isfinite(mu) or mu < 0.0:
            duration[i] = float(win)
            shock_signs[i] = 0
            continue
        duration[i] = mu
        mask = trade_flag[start : i + 1] > 0.5
        if not np.any(mask):
            shock_signs[i] = 0
            continue
        s_sum = float(np.nansum(signed[start : i + 1][mask]))
        if abs(s_sum) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if s_sum > 0 else -1
    return duration, shock_signs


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


def is_td_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_td_fade(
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
        if not is_td_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_td_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def td_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "TdWith":
        return d
    if mode == "TdFade":
        return -d
    return -d


def assert_trade_duration_htf_geometry() -> None:
    intens = np.array([2.0, 2.0, 2.0, 2.0, 9.0, 2.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_td_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected td fade at j=4 sign=+1 got side={side} j={j}")
    if td_side(1, "TdFade") != -1:
        raise RuntimeError("TdFade must fade long-duration regime")
    if td_side(1, "TdWith") != 1:
        raise RuntimeError("TdWith must follow long-duration regime")
    if td_side(1, "TdBoth") != -1:
        raise RuntimeError("TdBoth prefers fade")
    side2, _ = find_td_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire td fade")
    if not is_td_climax(9.0, 2.0, 2.0):
        raise RuntimeError("td climax gate broken")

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
    # Busy trade path: every bar has volume → short waiting time ≈ 1.
    bars_hi = np.zeros(n, dtype=dtype)
    base = 100.0
    half = 0.05
    for i in range(n):
        m = base + 0.5 * i
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = m + 0.02
        bars_hi["tick_volume"][i] = 100.0

    dur_busy, signs_busy = trade_duration_series(
        bars_hi, win=TD_WIN, vol_floor=VOL_FLOOR
    )
    warm = TD_WIN + 2
    if np.any(np.isfinite(dur_busy[:warm])):
        raise RuntimeError("TD before warm must be NaN")
    busy_m = float(np.nanmean(dur_busy[warm:]))
    if not (np.isfinite(busy_m) and busy_m < 2.5):
        raise RuntimeError(f"busy-trade TD must be ~1 got {busy_m}")

    # Sparse trades: volume only every 8 bars → long waiting ≈ 8.
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        step = i // 8
        m = base + 0.02 * step
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        bars_lo["close"][i] = m + 0.02
        bars_lo["tick_volume"][i] = 8000.0 if (i % 8) == 0 else 0.0
    dur_sparse, _ = trade_duration_series(bars_lo, win=TD_WIN, vol_floor=VOL_FLOOR)
    sparse_m = float(np.nanmean(dur_sparse[warm:]))
    if sparse_m <= busy_m * 2.0:
        raise RuntimeError(
            f"sparse-trade TD must be >> busy got sparse={sparse_m} busy={busy_m}"
        )

    lo = warm
    td_v = np.nan_to_num(dur_busy[lo:], nan=0.0)

    # ≠ QD quote-revision wait. Decouple: every-bar mid revision but sparse volume.
    from a6research.quote_duration_htf_strats_v1 import quote_duration_series

    bars_decouple = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i  # every bar revises mid
        bars_decouple["time"][i] = i
        bars_decouple["open"][i] = m
        bars_decouple["high"][i] = m + half
        bars_decouple["low"][i] = m - half
        bars_decouple["close"][i] = m + 0.02
        bars_decouple["tick_volume"][i] = 500.0 if (i % 7) == 0 else 0.0
    td_d, _ = trade_duration_series(bars_decouple, win=TD_WIN, vol_floor=VOL_FLOOR)
    qd_d, _ = quote_duration_series(bars_decouple, win=24, rev_floor=1e-5)
    td_dv = np.nan_to_num(td_d[lo:], nan=0.0)
    qd_dv = np.nan_to_num(qd_d[lo:], nan=0.0)
    if np.allclose(td_dv, qd_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to QD revision-wait path")
    if float(np.max(np.abs(td_dv - qd_dv))) < 1e-5:
        raise RuntimeError("TD must diverge from QD by >=1e-5 on decoupled synthetic")
    # Ranking: sparse volume → long TD; every-bar revision → short QD
    if not (
        float(np.nanmean(td_d[warm:])) > float(np.nanmean(qd_d[warm:])) * 1.5
    ):
        raise RuntimeError("TD vs QD economic ranking inverted on decoupled path")

    # Uneven volume gaps with *continuous* mid revision (3 vol / 9 quiet).
    # Decouples TD wait from QAR count (QAR≈1 while TD long on quiet stretches).
    bars_uneven = np.zeros(n, dtype=dtype)
    for i in range(n):
        phase = i % 12
        m = base + 0.5 * i  # every bar revises mid → QAR≈1
        vol_i = 900.0 if phase < 3 else 0.0
        bars_uneven["time"][i] = i
        bars_uneven["open"][i] = m
        bars_uneven["high"][i] = m + half
        bars_uneven["low"][i] = m - half
        bars_uneven["close"][i] = m + 0.02
        bars_uneven["tick_volume"][i] = vol_i
    td_u, _ = trade_duration_series(bars_uneven, win=TD_WIN, vol_floor=VOL_FLOOR)
    qd_u, _ = quote_duration_series(bars_uneven, win=24, rev_floor=1e-5)
    td_uv = np.nan_to_num(td_u[lo:], nan=0.0)
    qd_uv = np.nan_to_num(qd_u[lo:], nan=0.0)
    if np.allclose(td_uv, qd_uv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD uneven path must not match QD")
    if float(np.max(np.abs(td_uv - qd_uv))) < 1e-5:
        raise RuntimeError("TD must diverge from QD by >=1e-5 on uneven synthetic")

    # ≠ QAR count arrival rate
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series

    qar_u, _ = quote_arrival_rate_series(bars_uneven, win=24, rev_floor=1e-5)
    qar_uv = np.nan_to_num(qar_u[lo:], nan=0.0)
    if np.allclose(td_uv, qar_uv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to QAR count-rate path")
    if float(np.max(np.abs(td_uv - qar_uv))) < 1e-5:
        raise RuntimeError("TD must diverge from QAR by >=1e-5 on uneven synthetic")
    if not (float(np.nanmean(td_u[warm:])) > float(np.nanmean(qar_u[warm:])) * 1.5):
        raise RuntimeError("uneven: TD wait must exceed QAR≈1 count rate")

    # ≠ TQR trades/revision mix (busy path: TQR≈V/rev large; TD≈1)
    from a6research.trade_quote_ratio_htf_strats_v1 import trade_quote_ratio_series

    tqr, _ = trade_quote_ratio_series(bars_hi, win=24, rev_floor=1e-5)
    tqr_v = np.nan_to_num(tqr[lo:], nan=0.0)
    if np.allclose(td_v, tqr_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to TQR mix path")
    if float(np.max(np.abs(td_v - tqr_v))) < 1e-5:
        raise RuntimeError("TD must diverge from TQR by >=1e-5 on synthetic")

    # ≠ QRI |Δmid|/mid intensity
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )

    qri, _ = quote_revision_intensity_series(bars_hi, win=24, flow_mult=1.5)
    qri_v = np.nan_to_num(qri[lo:], nan=0.0)
    if np.allclose(td_v, qri_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to QRI intensity path")
    if float(np.max(np.abs(td_v - qri_v))) < 1e-5:
        raise RuntimeError("TD must diverge from QRI by >=1e-5 on synthetic")

    # ≠ quote-slope level λ
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    qs = quote_slope_intensity(bars_hi, win=24, lag=0)
    qs_v = np.nan_to_num(qs[lo:], nan=0.0)
    if np.allclose(td_v, qs_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to quote-slope QS path")

    # ≠ ITS short/long π gap
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )

    its, _ = impact_term_structure_series(
        bars_hi, win=24, h_short=4, h_long=12, shock_mult=2.0
    )
    its_v = np.nan_to_num(its[lo:], nan=0.0)
    if np.allclose(td_v, its_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to ITS term-structure path")

    # ≠ ICX curvature
    from a6research.impact_convexity_htf_strats_v1 import impact_convexity_series

    icx, _ = impact_convexity_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(td_v, np.nan_to_num(icx[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to ICX curvature path")

    # ≠ IAS
    from a6research.impact_asymmetry_htf_strats_v1 import impact_asymmetry_series

    ias, _ = impact_asymmetry_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(td_v, np.nan_to_num(ias[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to IAS asymmetry path")

    # ≠ PTIS
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )

    ptis, _ = perm_temp_impact_share_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(td_v, np.nan_to_num(ptis[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to PTIS level-share path")

    # ≠ TID HL
    from a6research.temp_impact_decay_htf_strats_v1 import temp_impact_decay_series

    tid, _ = temp_impact_decay_series(bars_hi, win=24, tid_max=12, shock_mult=2.0)
    if np.allclose(td_v, np.nan_to_num(tid[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to TID HL path")

    # ≠ depth-replenishment
    from a6research.depth_replenishment_htf_strats_v1 import depth_replenishment_series

    dr, _ = depth_replenishment_series(bars_hi, win=24, dr_max=12)
    if np.allclose(td_v, np.nan_to_num(dr[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to depth-replenishment DR path")

    # ≠ resilience RHL
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )

    rhl, _ = resilience_half_life_series(bars_hi, win=24, rhl_max=12, look=24)
    if np.allclose(td_v, np.nan_to_num(rhl[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to resilience RHL path")

    # ≠ Kyle |ΔP|/|Σs|
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )

    s, _v = signed_volume_series(bars_hi)
    dp_w = window_price_delta(bars_hi, win=12)
    sum_s = window_sum_signed(s, win=12)
    kyle = kyle_lambda_series(dp_w, sum_s)
    if np.allclose(td_v, np.nan_to_num(kyle[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to Kyle λ path")

    # ≠ Amihud |r|/V
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(td_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to Amihud ILLIQ path")

    # ≠ OFI signed imbalance ratio
    from a6research.order_flow_imbalance_htf_strats_v1 import rolling_ofi_ratio

    s_ofi, v_ofi = signed_volume_series(bars_hi)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=24)
    if np.allclose(td_v, np.nan_to_num(ofi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TD path must not be identical to OFI path")

    # silence unused
    _ = signs_busy


def strat_trade_duration_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "TdFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    td_win = int(params.get("td_win", TD_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or td_win != TD_WIN:
        raise ValueError("look/fade_max/td_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = trade_duration_series(
        bars,
        win=td_win,
        vol_floor=vol_floor,
    )
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, td_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_td_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = td_side(bounce_sign, mode)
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
                reason="TRADE_DURATION_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_trade_duration_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_trade_duration_htf_runners requires w2 or prior bind"
        )
    runners = {"trade_duration_htf": strat_trade_duration_htf}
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
    "TD_WIN",
    "VOL_FLOOR",
    "assert_trade_duration_htf_geometry",
    "bind_wave2_helpers",
    "trade_duration_series",
    "bounce_signs",
    "is_td_climax",
    "find_td_fade",
    "td_side",
    "register_trade_duration_htf_runners",
    "strat_trade_duration_htf",
]
