"""
RESEARCH_ONLY — Thick-edge candidate: impact-convexity HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ impact-asymmetry-htf — *buy vs sell* permanent residual share asymmetry.
  - ≠ perm-temp-impact-share-htf — *level* mean permanent residual share (PTIS).
  - ≠ temp-impact-decay-htf — temporary mid-displacement *half-life* (time).
  - ≠ kyle-lambda-proxy-htf — permanent-impact *linear* λ=|ΔP|/|Σs|.
  - ≠ resilience-half-life-htf — HL-range *recovery* after thin-book shock.
  - ≠ depth-replenishment-htf — volume/depth *refill* half-life after thin shock.
  - ≠ quote-slope-htf — depth-proxy level λ=((H−L)/mid)/log1p(V).
  - ≠ pin-ekop / espread-rspread / mrr / huang-stoll / glosten-harris /
    hasbrouck-gibbs / holden-edge / ET / PS / amihud / fht / AR / CS / roll /
    vpin / OFI / absorption / VDE / CDD / SVP / RVOL / body-gap / jump.
  - ≠ MEANREV_STAT OU half-life — paused.

Mechanism (frozen before any cell result) — permanent residual *share vs
shock-size nonlinear curvature* after signed-volume shocks (≠ IAS; ≠ PTIS
level; ≠ Kyle linear λ):
  - mid_t = (high+low)/2.
  - s_t = V · (2·CLV − 1) signed volume (CLV order-flow proxy).
  - Signed shock at j: |s_j| ≥ SHOCK_MULT · mean(|s|[j−ICX_WIN+1 … j])
    and mean > 0 (SHOCK_MULT=2.0; ICX_WIN=24 a priori).
  - Immediate mid displacement: m0=mid[j−1]; δ=mid[j]−m0; require |δ|>ε
    and sign(δ)==sign(s_j) (impact aligned with signed flow).
  - Permanent residual share at horizon H=PERM_H:
      π(j) = clip((mid[j+H] − m0) / δ, 0, 2)
    Completes at end_i=j+H (PERM_H H1=12 / H4=6); store size z_j=|s_j|.
  - Within rolling window ending at i (≥4 completed (π,z) pairs; both
    size halves non-empty after median split on z):
      κ = mean(π | z ≥ med(z)) − mean(π | z < med(z))
      (= nonparametric π-vs-size curvature / convexity; 0 if share flat in size)
      intensity = |κ|.
    Prefer OLS β2 of π≈β0+β1x+β2x² (x=z/mean z) when design rank≥3;
    else keep median-split κ (HTF often only two effective size masses).
  - Climax when |κ|[j] ≥ CLIMAX_MULT · mean(|κ|[j−LOOK+1 … j]) and |κ|[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0). Direction d = sign(κ)
    (+ = larger shocks stickier permanent share = convex).
  - Fade: within FADE_MAX, |κ|[i] ≤ FADE_FRAC · climax_|κ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - IcxFade → −d; IcxWith → +d; IcxBoth → Fade preferred.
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

MODE_NAMES = ("IcxFade", "IcxWith", "IcxBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Permanent residual share vs shock-size curvature window / fixed horizon.
ICX_WIN = 24
PERM_H_H1 = 12
PERM_H_H4 = 6
SHOCK_MULT = 2.0
PI_CLIP_HI = 2.0
MIN_FIT_N = 4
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
            "impact_convexity_htf: call bind_wave2_helpers() after bootstrap()"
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


def _quadratic_beta2(xs: np.ndarray, ys: np.ndarray) -> Optional[float]:
    """OLS β2 for y = β0 + β1 x + β2 x². None if singular / degenerate."""
    n = int(len(xs))
    if n < MIN_FIT_N:
        return None
    x = np.asarray(xs, dtype=np.float64)
    y = np.asarray(ys, dtype=np.float64)
    if not (np.all(np.isfinite(x)) and np.all(np.isfinite(y))):
        return None
    if float(np.std(x)) <= EPS:
        return None
    if len(np.unique(np.round(x, 12))) < 3:
        return None
    x2 = x * x
    ones = np.ones(n, dtype=np.float64)
    A = np.column_stack((ones, x, x2))
    try:
        coef, _resid, rank, _s = np.linalg.lstsq(A, y, rcond=None)
    except np.linalg.LinAlgError:
        return None
    if int(rank) < 3:
        return None
    b2 = float(coef[2])
    return b2 if np.isfinite(b2) else None


def _median_split_kappa(zs: np.ndarray, pis: np.ndarray) -> float:
    """Nonparametric π-vs-size curvature: mean(π|large) − mean(π|small)."""
    if len(zs) < MIN_FIT_N:
        return 0.0
    med = float(np.median(zs))
    hi = pis[zs >= med - EPS]
    lo = pis[zs < med - EPS]
    # If all equal med, split by strict > / < using a tiny jitter tie-break
    if len(lo) == 0 or len(hi) == 0:
        order = np.argsort(zs, kind="mergesort")
        half = len(order) // 2
        if half < 1 or len(order) - half < 1:
            return 0.0
        lo = pis[order[:half]]
        hi = pis[order[half:]]
    if len(lo) == 0 or len(hi) == 0:
        return 0.0
    mu_hi = float(np.mean(hi))
    mu_lo = float(np.mean(lo))
    if not (np.isfinite(mu_hi) and np.isfinite(mu_lo)):
        return 0.0
    return mu_hi - mu_lo


def impact_convexity_kappa(zs: np.ndarray, pis: np.ndarray) -> float:
    """Signed π-vs-size curvature κ (OLS β2 if identifiable else median-split)."""
    if len(zs) < MIN_FIT_N:
        return 0.0
    z_arr = np.asarray(zs, dtype=np.float64)
    y_arr = np.asarray(pis, dtype=np.float64)
    z_mean = float(np.mean(z_arr))
    if z_mean <= EPS:
        return 0.0
    x_arr = z_arr / z_mean
    b2 = _quadratic_beta2(x_arr, y_arr)
    if b2 is not None:
        return float(b2)
    return float(_median_split_kappa(z_arr, y_arr))


def impact_convexity_series(
    bars: np.ndarray,
    win: int = ICX_WIN,
    perm_h: int = PERM_H_H1,
    shock_mult: float = SHOCK_MULT,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal |κ| curvature of π vs shock size + signed direction.

    Returns
    -------
    intensity : |κ| rolling; warm → NaN
    shock_signs : sign(κ) at i (0 if none / zero curvature)
    """
    if win < 4:
        raise ValueError("icx win must be >= 4")
    if perm_h < 1:
        raise ValueError("perm_h must be >= 1")

    mid = _mid_series(bars)
    signed, _vol = signed_volume_series(bars)
    n = len(mid)
    pi_at = np.full(n, np.nan, dtype=np.float64)
    size_at = np.full(n, np.nan, dtype=np.float64)

    abs_s = np.abs(np.nan_to_num(signed, nan=0.0))
    mean_abs_s = rolling_mean_mag(abs_s, win)

    warm_shock = win + 1
    for j in range(warm_shock, n - perm_h):
        sj = float(signed[j])
        mas = float(mean_abs_s[j])
        if not (np.isfinite(sj) and np.isfinite(mas)):
            continue
        if mas <= EPS or abs(sj) < shock_mult * mas - EPS:
            continue
        m0 = float(mid[j - 1])
        mj = float(mid[j])
        if not (np.isfinite(m0) and np.isfinite(mj)):
            continue
        delta = mj - m0
        if abs(delta) <= EPS:
            continue
        if (delta > 0 and sj <= 0) or (delta < 0 and sj >= 0):
            continue
        end_i = j + perm_h
        if end_i >= n:
            continue
        m_end = float(mid[end_i])
        if not np.isfinite(m_end):
            continue
        residual = m_end - m0
        pi = residual / delta
        if not np.isfinite(pi):
            continue
        pi = float(max(0.0, min(PI_CLIP_HI, pi)))
        z = abs(sj)
        # Keep highest permanent share if multiple shocks end same bar
        prev = pi_at[end_i]
        if (not np.isfinite(prev)) or float(pi) >= float(prev):
            pi_at[end_i] = float(pi)
            size_at[end_i] = float(z)

    intensity = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + perm_h
    for i in range(warm, n):
        start = i - win + 1
        pis: List[float] = []
        zs: List[float] = []
        for t in range(start, i + 1):
            if not (np.isfinite(pi_at[t]) and np.isfinite(size_at[t])):
                continue
            if float(size_at[t]) <= EPS:
                continue
            pis.append(float(pi_at[t]))
            zs.append(float(size_at[t]))
        if len(pis) < MIN_FIT_N:
            intensity[i] = 0.0
            shock_signs[i] = 0
            continue
        kappa = impact_convexity_kappa(
            np.asarray(zs, dtype=np.float64),
            np.asarray(pis, dtype=np.float64),
        )
        mag = abs(kappa)
        intensity[i] = mag if np.isfinite(mag) else 0.0
        if mag <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if kappa > 0 else -1
    return intensity, shock_signs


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


def is_icx_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_icx_fade(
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
        if not is_icx_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_icx_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def icx_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "IcxWith":
        return d
    if mode == "IcxFade":
        return -d
    return -d


def assert_impact_convexity_htf_geometry() -> None:
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_icx_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected icx fade at j=4 sign=+1 got side={side} j={j}")
    if icx_side(1, "IcxFade") != -1:
        raise RuntimeError("IcxFade must fade convex (+κ) regime")
    if icx_side(1, "IcxWith") != 1:
        raise RuntimeError("IcxWith must follow convex (+κ) regime")
    if icx_side(1, "IcxBoth") != -1:
        raise RuntimeError("IcxBoth prefers fade")
    side2, _ = find_icx_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire icx fade")
    if not is_icx_climax(0.9, 0.2, 2.0):
        raise RuntimeError("icx climax gate broken")

    # Quadratic β2 unit: y = 0.1 + 0.0 x + 0.5 x² → β2≈0.5
    xs = np.array([0.5, 1.0, 1.5, 2.0, 2.5, 3.0], dtype=np.float64)
    ys = 0.1 + 0.5 * (xs ** 2)
    b2 = _quadratic_beta2(xs, ys)
    if b2 is None or abs(float(b2) - 0.5) > 0.05:
        raise RuntimeError(f"quadratic β2 fit broken got {b2}")
    # Median-split κ on binary sizes: large π=1, small π=0 → κ=1
    zs_bin = np.array([1.0, 1.0, 3.0, 3.0, 1.0, 3.0], dtype=np.float64)
    pis_bin = np.array([0.0, 0.0, 1.0, 1.0, 0.0, 1.0], dtype=np.float64)
    k_bin = impact_convexity_kappa(zs_bin, pis_bin)
    if abs(float(k_bin) - 1.0) > 0.05:
        raise RuntimeError(f"median-split κ broken got {k_bin}")

    n = 260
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
    # Dense alternating small-temp vs large-perm shocks → positive π-vs-size
    # curvature with ≥4 completions / ICX_WIN. Reset to base before each shock
    # so π≈0 (small temp) vs π≈1 (large perm). Flat HL-range/vol refill ≠ RHL/DR.
    # Buy/sell balanced ≠ IAS; level mean mixes ≠ ICX |β2|.
    # Spacing 5: completion j+12 never lands on a shock bar.
    bars = np.zeros(n, dtype=dtype)
    base = 100.0
    shocks = []
    j = 36
    toggle = True
    while j + PERM_H_H1 + 2 < n and len(shocks) < 28:
        if toggle:
            shocks.append((j, True, False, 2.2))   # small temp → π≈0
        else:
            shocks.append((j, False, True, 5.5))   # large perm → π≈1
        toggle = not toggle
        j += 5
    shock_set = {sj for sj, _, _, _ in shocks}
    mids = np.full(n, base, dtype=np.float64)
    vols = np.full(n, 1000.0, dtype=np.float64)
    closes = np.full(n, base, dtype=np.float64)
    # Paint paths oldest→newest so later shocks win on overlaps; then
    # force completion bars and shock stamps.
    for j0, up, perm, vmult in shocks:
        amp = 1.0 if up else -1.0
        for k in range(1, PERM_H_H1 + 1):
            i = j0 + k
            if i >= n or i in shock_set:
                continue
            if perm:
                mids[i] = base + amp
                closes[i] = mids[i]
            else:
                mids[i] = base + amp * (1.0 - k / float(PERM_H_H1))
                closes[i] = mids[i]
    for j0, up, perm, vmult in shocks:
        amp = 1.0 if up else -1.0
        end_i = j0 + PERM_H_H1
        if end_i < n and end_i not in shock_set:
            if perm:
                mids[end_i] = base + amp
            else:
                mids[end_i] = base
            closes[end_i] = mids[end_i]
        if j0 - 1 >= 0 and (j0 - 1) not in shock_set:
            mids[j0 - 1] = base
            closes[j0 - 1] = base
            vols[j0 - 1] = 1000.0
        mids[j0] = base + amp
        vols[j0] = 1000.0 * float(vmult)
        closes[j0] = mids[j0] + (0.05 if up else -0.05)

    half = 0.10
    for i in range(n):
        bars["time"][i] = i
        bars["open"][i] = mids[i]
        bars["high"][i] = mids[i] + half
        bars["low"][i] = mids[i] - half
        bars["close"][i] = closes[i]
        bars["tick_volume"][i] = vols[i]

    intens, ssigns = impact_convexity_series(
        bars, win=ICX_WIN, perm_h=PERM_H_H1, shock_mult=SHOCK_MULT
    )
    warm = ICX_WIN + PERM_H_H1
    if np.any(np.isfinite(intens[:warm])):
        raise RuntimeError("ICX before warm must be NaN")
    mid_region = intens[120:200]
    mid_m = float(np.nanmean(mid_region))
    if not (np.isfinite(mid_m) and mid_m > 0.02):
        raise RuntimeError(f"ICX |β2| magnitude must be >0.02 got {mid_m}")
    mid_signs = ssigns[120:200]
    nz = mid_signs[mid_signs != 0]
    if len(nz) == 0 or int(np.sign(np.median(nz.astype(np.float64)))) != 1:
        raise RuntimeError(
            f"ICX sign should be convex (+1); got median={np.median(nz) if len(nz) else 'empty'}"
        )

    # ≠ PTIS level share path
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )

    ptis, _ = perm_temp_impact_share_series(
        bars, win=24, perm_h=12, shock_mult=2.0
    )
    lo = warm
    icx_v = np.nan_to_num(intens[lo:], nan=0.0)
    ptis_v = np.nan_to_num(ptis[lo:], nan=0.0)
    if np.allclose(icx_v, ptis_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("ICX path must not be identical to PTIS level-share path")
    if float(np.max(np.abs(icx_v - ptis_v))) < 0.05:
        raise RuntimeError("ICX must diverge from PTIS level share by >=0.05 on synthetic")

    # ≠ IAS buy/sell asymmetry path
    from a6research.impact_asymmetry_htf_strats_v1 import impact_asymmetry_series

    ias, _ = impact_asymmetry_series(bars, win=24, perm_h=12, shock_mult=2.0)
    ias_v = np.nan_to_num(ias[lo:], nan=0.0)
    if np.allclose(icx_v, ias_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("ICX path must not be identical to IAS asymmetry path")
    if float(np.max(np.abs(icx_v - ias_v))) < 0.05:
        raise RuntimeError("ICX must diverge from IAS by >=0.05 on synthetic")

    # ≠ temp-impact-decay HL path
    from a6research.temp_impact_decay_htf_strats_v1 import (
        temp_impact_decay_series,
    )

    tid, _ = temp_impact_decay_series(bars, win=24, tid_max=12, shock_mult=2.0)
    if np.allclose(
        icx_v,
        np.nan_to_num(tid[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("ICX path must not be identical to TID HL path")

    # ≠ depth-replenishment volume refill path
    from a6research.depth_replenishment_htf_strats_v1 import (
        depth_replenishment_series,
    )

    dr, _ = depth_replenishment_series(bars, win=24, dr_max=12)
    if np.allclose(
        icx_v,
        np.nan_to_num(dr[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("ICX path must not be identical to depth-replenishment DR path")

    # ≠ resilience HL-range recovery path
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )

    rhl, _ = resilience_half_life_series(bars, win=24, rhl_max=12, look=24)
    if np.allclose(
        icx_v,
        np.nan_to_num(rhl[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("ICX path must not be identical to resilience RHL path")

    # ≠ quote-slope level λ path
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    qs = quote_slope_intensity(bars, win=24, lag=0)
    if np.allclose(
        icx_v,
        np.nan_to_num(qs[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("ICX path must not be identical to quote-slope QS path")

    # ≠ Kyle |ΔP|/|Σs|
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )

    s, _v = signed_volume_series(bars)
    dp_w = window_price_delta(bars, win=12)
    sum_s = window_sum_signed(s, win=12)
    kyle = kyle_lambda_series(dp_w, sum_s)
    if np.allclose(
        icx_v,
        np.nan_to_num(kyle[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("ICX path must not be identical to Kyle λ path")

    # ≠ Amihud |r|/V
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    ami = amihud_illiquidity(bars, win=12)
    if np.allclose(
        icx_v,
        np.nan_to_num(ami[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("ICX path must not be identical to Amihud ILLIQ path")


def strat_impact_convexity_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "IcxFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    icx_win = int(params.get("icx_win", ICX_WIN))
    perm_h = int(params.get("perm_h", PERM_H_H1))
    shock_mult = float(params.get("shock_mult", SHOCK_MULT))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or icx_win != ICX_WIN or perm_h < 1:
        raise ValueError("look/fade_max/icx_win/perm_h invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = impact_convexity_series(
        bars,
        win=icx_win,
        perm_h=perm_h,
        shock_mult=shock_mult,
    )
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, icx_win + perm_h) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_icx_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = icx_side(bounce_sign, mode)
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
                reason="IMPACT_CONVEXITY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_impact_convexity_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_impact_convexity_htf_runners requires w2 or prior bind"
        )
    runners = {"impact_convexity_htf": strat_impact_convexity_htf}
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
    "ICX_WIN",
    "PERM_H_H1",
    "PERM_H_H4",
    "SHOCK_MULT",
    "assert_impact_convexity_htf_geometry",
    "bind_wave2_helpers",
    "impact_convexity_series",
    "bounce_signs",
    "is_icx_climax",
    "find_icx_fade",
    "icx_side",
    "register_impact_convexity_htf_runners",
    "strat_impact_convexity_htf",
]
