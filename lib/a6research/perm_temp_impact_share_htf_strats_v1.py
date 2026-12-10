"""
RESEARCH_ONLY — Thick-edge candidate: perm-temp-impact-share HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ temp-impact-decay-htf — temporary mid-displacement *half-life* (time).
  - ≠ kyle-lambda-proxy-htf — permanent-impact *coefficient* λ=|ΔP|/|Σs|.
  - ≠ resilience-half-life-htf — HL-range *recovery* after thin-book shock.
  - ≠ depth-replenishment-htf — volume/depth *refill* half-life after thin shock.
  - ≠ quote-slope-htf — depth-proxy level λ=((H−L)/mid)/log1p(V).
  - ≠ pin-ekop / espread-rspread / mrr / huang-stoll / glosten-harris /
    hasbrouck-gibbs / holden-edge / ET / PS / amihud / fht / AR / CS / roll /
    vpin / OFI / absorption / VDE / CDD / SVP / RVOL / body-gap / jump.
  - ≠ MEANREV_STAT OU half-life — paused.

Mechanism (frozen before any cell result) — signed-volume shock → permanent
residual *share* of immediate mid move after fixed horizon (≠ TID HL; ≠ Kyle λ):
  - mid_t = (high+low)/2.
  - s_t = V · (2·CLV − 1) signed volume (CLV order-flow proxy).
  - Signed shock at j: |s_j| ≥ SHOCK_MULT · mean(|s|[j−PTIS_WIN+1 … j])
    and mean > 0 (SHOCK_MULT=2.0; PTIS_WIN=24 a priori).
  - Immediate mid displacement: m0=mid[j−1]; δ=mid[j]−m0; require |δ|>ε
    and sign(δ)==sign(s_j) (impact aligned with signed flow).
  - Permanent residual share at horizon H=PERM_H:
      π(j) = (mid[j+H] − m0) / δ
    clipped to [0, 2] (0=full temp fade; 1=fully permanent; >1=continuation).
    Completes at end_i=j+H (PERM_H H1=12 / H4=6).
  - Intensity PTIS_i = mean(completed π ending in [i−PTIS_WIN+1 … i])
    (finite≥0; warm → NaN). High PTIS = sticky permanent share (informed).
  - Direction d = sign(s) at the shock that completed into the fade window.
  - Climax when PTIS[j] ≥ CLIMAX_MULT · mean(PTIS[j−LOOK+1 … j]) and PTIS[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, PTIS[i] ≤ FADE_FRAC · climax_PTIS
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - PtsFade → −d; PtsWith → +d; PtsBoth → Fade preferred.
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

MODE_NAMES = ("PtsFade", "PtsWith", "PtsBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Permanent residual share window / fixed horizon (≠ TID HL; ≠ Kyle λ).
PTIS_WIN = 24
PERM_H_H1 = 12
PERM_H_H4 = 6
SHOCK_MULT = 2.0
PI_CLIP_HI = 2.0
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
            "perm_temp_impact_share_htf: call bind_wave2_helpers() after bootstrap()"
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


def perm_temp_impact_share_series(
    bars: np.ndarray,
    win: int = PTIS_WIN,
    perm_h: int = PERM_H_H1,
    shock_mult: float = SHOCK_MULT,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal permanent residual share intensity + shock-direction signs.

    Returns
    -------
    intensity : rolling mean of completed π ending at i; warm → NaN
    shock_signs : sign(s) at the signed shock whose π completed most recently
                  into the window ending at i (0 if none)
    """
    if win < 4:
        raise ValueError("ptis win must be >= 4")
    if perm_h < 1:
        raise ValueError("perm_h must be >= 1")

    mid = _mid_series(bars)
    signed, _vol = signed_volume_series(bars)
    n = len(mid)
    pi_at = np.full(n, np.nan, dtype=np.float64)
    sign_at = np.zeros(n, dtype=np.int8)

    abs_s = np.abs(np.nan_to_num(signed, nan=0.0))
    mean_abs_s = rolling_mean_mag(abs_s, win)

    warm_shock = win + 1
    for j in range(warm_shock, n - perm_h):
        sj = float(signed[j])
        mas = float(mean_abs_s[j])
        if not (np.isfinite(sj) and np.isfinite(mas)):
            continue
        if mas <= EPS or abs(sj) < shock_mult * mas - EPS:
            continue  # not a signed-volume shock
        m0 = float(mid[j - 1])
        mj = float(mid[j])
        if not (np.isfinite(m0) and np.isfinite(mj)):
            continue
        delta = mj - m0
        if abs(delta) <= EPS:
            continue
        # Require impact aligned with signed flow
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
        # Clip share: 0=full temp fade; 1=fully permanent; >1=continuation
        if not np.isfinite(pi):
            continue
        pi = float(max(0.0, min(PI_CLIP_HI, pi)))
        # Keep highest permanent share if multiple shocks end same bar
        prev = pi_at[end_i]
        if (not np.isfinite(prev)) or float(pi) >= float(prev):
            pi_at[end_i] = float(pi)
            sign_at[end_i] = 1 if sj > 0 else -1

    intensity = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + perm_h
    for i in range(warm, n):
        start = i - win + 1
        window = pi_at[start : i + 1]
        finite = window[np.isfinite(window)]
        if len(finite) == 0:
            intensity[i] = 0.0
            shock_signs[i] = 0
            continue
        m = float(np.mean(finite))
        intensity[i] = m if np.isfinite(m) and m >= 0.0 else 0.0
        s = 0
        for t in range(i, start - 1, -1):
            if int(sign_at[t]) != 0 and np.isfinite(pi_at[t]):
                s = int(sign_at[t])
                break
        shock_signs[i] = s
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


def is_ptis_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_ptis_fade(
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
        if not is_ptis_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_ptis_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def ptis_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "PtsWith":
        return d
    if mode == "PtsFade":
        return -d
    return -d


def assert_perm_temp_impact_share_htf_geometry() -> None:
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_ptis_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected ptis fade at j=4 sign=+1 got side={side} j={j}")
    if ptis_side(1, "PtsFade") != -1:
        raise RuntimeError("PtsFade must fade up-shock")
    if ptis_side(1, "PtsWith") != 1:
        raise RuntimeError("PtsWith must follow up-shock")
    if ptis_side(1, "PtsBoth") != -1:
        raise RuntimeError("PtsBoth prefers fade")
    side2, _ = find_ptis_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire ptis fade")
    if not is_ptis_climax(0.9, 0.2, 2.0):
        raise RuntimeError("ptis climax gate broken")

    n = 120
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
    # Synthetic: temp-full fade (π→0) vs permanent sticky (π→1).
    # Keep HL-range / volume refill roughly constant so path ≠ RHL / DR.
    bars = np.zeros(n, dtype=dtype)
    base = 100.0
    for i in range(n):
        mid = base
        half = 0.10
        vol = 1000.0
        close = base
        # Temp-full fade around i=40: buy shock, mid jumps then fully reverts by H=12
        if i == 40:
            mid = base + 1.0
            vol = 5000.0
            close = mid + 0.05  # CLV high → positive signed vol
        elif 41 <= i <= 51:
            # linear fade to m0 by i=52 (=40+12)
            frac = (i - 40) / 12.0
            mid = base + 1.0 * (1.0 - frac)
            close = mid
        elif i == 52:
            mid = base  # residual≈0 → π≈0
            close = mid
        # Permanent sticky around i=70: sell shock, mid stays displaced through H
        if i == 70:
            mid = base - 1.0
            vol = 5000.0
            close = mid - 0.05  # CLV low → negative signed vol
        elif 71 <= i <= 85:
            mid = base - 1.0  # residual≈δ → π≈1
            close = mid
            vol = 1000.0
        bars["time"][i] = i
        bars["open"][i] = mid
        bars["high"][i] = mid + half
        bars["low"][i] = mid - half
        bars["close"][i] = close
        bars["tick_volume"][i] = vol

    intens, ssigns = perm_temp_impact_share_series(
        bars, win=PTIS_WIN, perm_h=PERM_H_H1, shock_mult=SHOCK_MULT
    )
    warm = PTIS_WIN + PERM_H_H1
    if np.any(np.isfinite(intens[:warm])):
        raise RuntimeError("PTIS before warm must be NaN")
    # Completions land at j+H: temp at 52, permanent at 82
    temp_region = intens[52:62]
    perm_region = intens[82:95]
    temp_m = float(np.nanmean(temp_region))
    perm_m = float(np.nanmean(perm_region))
    if not (np.isfinite(perm_m) and perm_m > 0):
        raise RuntimeError(f"permanent share must be positive got {perm_m}")
    if np.isfinite(temp_m) and temp_m > 0 and perm_m <= temp_m + 0.05:
        raise RuntimeError(
            f"permanent share must exceed temp-fade got perm={perm_m} temp={temp_m}"
        )

    # ≠ temp-impact-decay HL path
    from a6research.temp_impact_decay_htf_strats_v1 import (
        temp_impact_decay_series,
    )

    tid, _ = temp_impact_decay_series(bars, win=24, tid_max=12, shock_mult=2.0)
    lo = warm
    if np.allclose(
        np.nan_to_num(intens[lo:], nan=0.0),
        np.nan_to_num(tid[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("PTIS path must not be identical to TID HL path")

    # ≠ depth-replenishment volume refill path
    from a6research.depth_replenishment_htf_strats_v1 import (
        depth_replenishment_series,
    )

    dr, _ = depth_replenishment_series(bars, win=24, dr_max=12)
    if np.allclose(
        np.nan_to_num(intens[lo:], nan=0.0),
        np.nan_to_num(dr[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("PTIS path must not be identical to depth-replenishment DR path")

    # ≠ resilience HL-range recovery path
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )

    rhl, _ = resilience_half_life_series(bars, win=24, rhl_max=12, look=24)
    if np.allclose(
        np.nan_to_num(intens[lo:], nan=0.0),
        np.nan_to_num(rhl[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("PTIS path must not be identical to resilience RHL path")

    # ≠ quote-slope level λ path
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    qs = quote_slope_intensity(bars, win=24, lag=0)
    if np.allclose(
        np.nan_to_num(intens[lo:], nan=0.0),
        np.nan_to_num(qs[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("PTIS path must not be identical to quote-slope QS path")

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
        np.nan_to_num(intens[lo:], nan=0.0),
        np.nan_to_num(kyle[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("PTIS path must not be identical to Kyle λ path")

    # ≠ Amihud |r|/V
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    ami = amihud_illiquidity(bars, win=12)
    if np.allclose(
        np.nan_to_num(intens[lo:], nan=0.0),
        np.nan_to_num(ami[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("PTIS path must not be identical to Amihud ILLIQ path")


def strat_perm_temp_impact_share_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "PtsFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    ptis_win = int(params.get("ptis_win", PTIS_WIN))
    perm_h = int(params.get("perm_h", PERM_H_H1))
    shock_mult = float(params.get("shock_mult", SHOCK_MULT))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or ptis_win != PTIS_WIN or perm_h < 1:
        raise ValueError("look/fade_max/ptis_win/perm_h invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = perm_temp_impact_share_series(
        bars,
        win=ptis_win,
        perm_h=perm_h,
        shock_mult=shock_mult,
    )
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, ptis_win + perm_h) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_ptis_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = ptis_side(bounce_sign, mode)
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
                reason="PERM_TEMP_IMPACT_SHARE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_perm_temp_impact_share_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_perm_temp_impact_share_htf_runners requires w2 or prior bind"
        )
    runners = {"perm_temp_impact_share_htf": strat_perm_temp_impact_share_htf}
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
    "PTIS_WIN",
    "PERM_H_H1",
    "PERM_H_H4",
    "SHOCK_MULT",
    "assert_perm_temp_impact_share_htf_geometry",
    "bind_wave2_helpers",
    "perm_temp_impact_share_series",
    "bounce_signs",
    "is_ptis_climax",
    "find_ptis_fade",
    "ptis_side",
    "register_perm_temp_impact_share_htf_runners",
    "strat_perm_temp_impact_share_htf",
]
