"""
RESEARCH_ONLY — Thick-edge candidate: espread-rspread HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ mrr-htf — Madhavan–Richardson–Roomans (1997) unexpected-q |λ|.
  - ≠ huang-stoll-htf — HS (1997) three-way φ/θ/IH; S=2(|φ|+|θ|+|IH|).
  - ≠ glosten-harris-htf — GH (1988) two-component OLS on continuous s + Δq (λ,ψ).
  - ≠ hasbrouck-gibbs-htf — Hasbrouck (2009) Gibbs latent q∈{±1} MCMC → E[|c|].
  - ≠ holden-edge-htf — Holden (2009) EDGE two-moment GMM c² blend → S.
  - ≠ effective-tick-htf — Holden (2009) Effective Tick price-clustering F1–F8 → S.
  - ≠ pastor-stambaugh-liquidity-htf — PS (2003) γ from r_{t+1}~θ+φr+γ·sign(r)·V.
  - ≠ amihud-illiquidity-htf — Amihud (2002) unsigned |r|/V ILLIQ average.
  - ≠ fht-zero-return-spread-htf — FHT (2017) zero-return z×σ latent S.
  - ≠ abdi-ranaldo-spread-htf — Abdi–Ranaldo (2017) mid-range vs close S.
  - ≠ corwin-schultz-spread-htf — Corwin–Schultz (2012) two-bar HL α → S.
  - ≠ roll-effective-spread-htf — Roll (1984) serial-cov ONLY S=2√max(−γ₁,0).
  - ≠ vpin-toxicity-proxy-htf — equal-VOLUME-bucket τ=|Σs|/ΣV climax→fade.
  - ≠ kyle-lambda-proxy-htf — λ=|ΔP|/|Σs| price-impact climax (needs |Σs|).
  - ≠ absorption-delta-htf — same-bar |s| effort AND compressed range dual gate.
  - ≠ volume-delta-exhaustion-htf — |signed-vol| CLIMAX then FADE (mag on s).
  - ≠ order-flow-imbalance-htf — rolling FIXED-BAR-WINDOW |OFI| LEVEL extreme.
  - ≠ cum-delta-divergence-htf — price HH/LL vs cum_delta path divergence.
  - ≠ signed-volume-persistence-htf — same-sign RUN LENGTH ≥RUN_MIN.
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL intensity (V/meanV).
  - ≠ volume-imbalance-htf — body-gap FILL FADE (no signed vol).
  - ≠ jump/skew/kurtosis / MEANREV_STAT / CROSS_RESIDUAL_ISO / fake leverage

Mechanism (frozen before any cell result) — Effective vs Realized spread (ES−RS):
  Adverse-selection / permanent-impact component = ES − RS (≠ MRR λ; ≠ HS; ≠ GH):
  - M_t = (H_t + L_t) / 2  (quote mid proxy; FX-safe).
  - P_t = C_t  (trade-price proxy).
  - s_t = V·(2·CLV−1); q_t = sign(s_t) with last non-zero carry (|s|≈0).
  - Horizon ER_TAU=1 (a priori; one HTF bar ahead for realized mid).
  - At bar i (≥ ER_TAU): attribute completed trade at k=i−τ:
      ES_k = 2 · q_k · (P_k − M_k)
      RS_k = 2 · q_k · (P_k − M_i)          # known only at i (causal)
      Δ_k  = ES_k − RS_k = 2 · q_k · (M_i − M_k)
      raw_i = |Δ_k|  (adverse-selection magnitude; price units)
  - ER_WIN=24 causal rolling mean of raw (finite ≥1; index < ER_WIN+ER_TAU → NaN).
    Intensity Λ_i = mean(raw) on window ending at i (≠ Roll COV_WIN=12; ≠ MRR OLS |λ|).
  - Direction d = sign(Δclose) at climax bar.
  - Climax when Λ[j] ≥ CLIMAX_MULT · mean(Λ[j−LOOK+1 … j]) and Λ[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, Λ[i] ≤ FADE_FRAC · climax_Λ
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - ErFade → −d; ErWith → +d; ErBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.amihud_illiquidity_htf_strats_v1 import one_bar_delta
from a6research.glosten_harris_htf_strats_v1 import trade_direction_from_signed
from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("ErFade", "ErWith", "ErBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# ES−RS rolling mean window (≠ MRR OLS WIN=24 identity; ≠ Roll COV_WIN=12).
ER_WIN = 24
ER_TAU = 1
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
            "espread_rspread_htf: call bind_wave2_helpers() after bootstrap()"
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


def mid_series(bars: np.ndarray) -> np.ndarray:
    """Quote mid proxy M=(H+L)/2."""
    return 0.5 * (bars["high"].astype(np.float64) + bars["low"].astype(np.float64))


def es_rs_raw_abs(
    bars: np.ndarray, tau: int = ER_TAU
) -> np.ndarray:
    """
    Causal |ES−RS| attributed at bar i when RS of trade k=i−τ becomes known.
    Index < tau → NaN. Invalid → 0.
    """
    if tau < 1:
        raise ValueError("es-rs tau must be >= 1")
    n = len(bars)
    out = np.full(n, np.nan, dtype=np.float64)
    if n <= tau:
        return out
    mid = mid_series(bars)
    close = bars["close"].astype(np.float64)
    signed, _vol = signed_volume_series(bars)
    q = trade_direction_from_signed(signed)
    for i in range(tau, n):
        k = i - tau
        mk = float(mid[k])
        mi = float(mid[i])
        pk = float(close[k])
        qk = float(q[k])
        if not (np.isfinite(mk) and np.isfinite(mi) and np.isfinite(pk) and np.isfinite(qk)):
            out[i] = 0.0
            continue
        if abs(qk) <= EPS:
            out[i] = 0.0
            continue
        # ES_k = 2 q (P−M_k); RS_k = 2 q (P−M_i); Δ = ES−RS = 2 q (M_i−M_k)
        delta = 2.0 * qk * (mi - mk)
        mag = abs(float(delta))
        out[i] = float(mag) if mag > EPS else 0.0
    return out


def espread_rspread_intensity(
    bars: np.ndarray, win: int = ER_WIN, tau: int = ER_TAU
) -> np.ndarray:
    """
    Causal rolling mean of |ES−RS| on window ending at i.
    Index < win+tau → NaN; empty finite → 0.
    """
    if win < 4:
        raise ValueError("er win must be >= 4")
    raw = es_rs_raw_abs(bars, tau=tau)
    n = len(raw)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + tau
    for i in range(warm, n):
        j0 = i - win + 1
        sl = raw[j0 : i + 1]
        finite = sl[np.isfinite(sl)]
        if len(finite) < 1:
            out[i] = 0.0
            continue
        m = float(np.mean(finite))
        out[i] = float(m) if np.isfinite(m) and m > EPS else 0.0
    return out


def bounce_signs(dp: np.ndarray) -> np.ndarray:
    """sign(Δclose) for direction at climax bar."""
    out = np.zeros(len(dp), dtype=np.int8)
    for i, v in enumerate(dp):
        if not np.isfinite(v) or abs(float(v)) <= EPS:
            out[i] = 0
        elif float(v) > 0:
            out[i] = 1
        else:
            out[i] = -1
    return out


def is_er_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_er_fade(
    intensity: np.ndarray,
    signs: np.ndarray,
    mean_lam: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search ES−RS climax in [i-fade_max, i) then require Λ[i] ≤ fade_frac·climax_Λ.
    Returns (bounce_sign_at_climax, climax_index) or (0, -1).
    """
    if i < 1 or fade_max < 1:
        return 0, -1
    lo = max(0, i - fade_max)
    best_j = -1
    best_lam = -1.0
    for j in range(lo, i):
        if int(signs[j]) == 0:
            continue
        if not is_er_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_er_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def er_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "ErWith":
        return d
    if mode == "ErFade":
        return -d
    return -d  # ErBoth prefers Fade


def assert_espread_rspread_htf_geometry() -> None:
    # Handcrafted |ES−RS| path: climax then fade
    intens = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_er_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected er fade at j=4 sign=+1 got side={side} j={j}")
    if er_side(1, "ErFade") != -1:
        raise RuntimeError("ErFade must fade up-bounce")
    if er_side(1, "ErWith") != 1:
        raise RuntimeError("ErWith must follow up-bounce")
    if er_side(1, "ErBoth") != -1:
        raise RuntimeError("ErBoth prefers fade")
    side2, _ = find_er_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire er fade")
    if not is_er_climax(5.0, 2.0, 2.0):
        raise RuntimeError("er climax gate broken")

    # Unit: known mid move + q → |ES−RS| = |2 q (M_i − M_k)|
    n = 80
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
    bars = np.zeros(n, dtype=dtype)
    mid0 = 100.0
    for i in range(n):
        # Deterministic adverse mid drift after buy (q=+1 via CLV near high)
        mid = mid0 + 0.02 * i
        half = 0.10
        low = mid - half
        high = mid + half
        close = high - 0.01  # near high → buy
        bars["time"][i] = i
        bars["open"][i] = mid
        bars["high"][i] = high
        bars["low"][i] = low
        bars["close"][i] = close
        bars["tick_volume"][i] = 100.0
    raw = es_rs_raw_abs(bars, tau=ER_TAU)
    # For tau=1: Δ = 2*(+1)*(M_i − M_{i-1}) = 2*0.02 = 0.04
    expected = 2.0 * 0.02
    warm_raw = ER_TAU
    got = float(raw[warm_raw + 5])
    if abs(got - expected) > 1e-9:
        raise RuntimeError(f"ES−RS raw |Δ| expected {expected} got {got}")

    intens_s = espread_rspread_intensity(bars, win=ER_WIN, tau=ER_TAU)
    warm = ER_WIN + ER_TAU
    if np.any(np.isfinite(intens_s[:warm])):
        raise RuntimeError("ES−RS before warm must be NaN (causal)")
    finite = intens_s[np.isfinite(intens_s)]
    if len(finite) < 10:
        raise RuntimeError("ES−RS must produce finite intensity on drifting mid")
    if abs(float(np.nanmean(finite)) - expected) > 1e-9:
        raise RuntimeError(
            f"ES−RS mean intensity expected {expected} got {float(np.nanmean(finite))}"
        )

    # Explicit ≠ MRR |λ|
    from a6research.mrr_htf_strats_v1 import mrr_lambda_intensity

    lam_mrr = mrr_lambda_intensity(bars, win=ER_WIN)
    if np.allclose(
        np.nan_to_num(intens_s[warm:], nan=0.0),
        np.nan_to_num(lam_mrr[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("ES−RS path must not be identical to MRR |λ| path")

    # Explicit ≠ HS
    from a6research.huang_stoll_htf_strats_v1 import huang_stoll_spread

    s_hs = huang_stoll_spread(bars, win=ER_WIN)
    if np.allclose(
        np.nan_to_num(intens_s[warm:], nan=0.0),
        np.nan_to_num(s_hs[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("ES−RS path must not be identical to HS S path")

    # Explicit ≠ Roll serial-cov path shape on this monotone mid (Roll γ1≈0 → S≈0)
    from a6research.roll_effective_spread_htf_strats_v1 import (
        one_bar_delta as roll_one_bar_delta,
        roll_effective_spread,
        roll_serial_cov,
    )

    dp_roll = roll_one_bar_delta(bars)
    g1 = roll_serial_cov(dp_roll, cov_win=12)
    s_roll = roll_effective_spread(g1)
    if np.allclose(
        np.nan_to_num(intens_s[warm:], nan=0.0),
        np.nan_to_num(s_roll[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("ES−RS path must not be identical to Roll S path")


def strat_espread_rspread_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "ErFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    er_win = int(params.get("er_win", ER_WIN))
    er_tau = int(params.get("er_tau", ER_TAU))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or er_win != ER_WIN or er_tau != ER_TAU:
        raise ValueError("look/fade_max/er_win/er_tau invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    intensity = espread_rspread_intensity(bars, win=er_win, tau=er_tau)
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, er_win + er_tau) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_er_fade(
            intensity, signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = er_side(bounce_sign, mode)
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
                reason="ESPREAD_RSPREAD_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_espread_rspread_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_espread_rspread_htf_runners requires w2 or prior bind"
        )
    runners = {"espread_rspread_htf": strat_espread_rspread_htf}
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
    "ER_WIN",
    "ER_TAU",
    "assert_espread_rspread_htf_geometry",
    "bind_wave2_helpers",
    "es_rs_raw_abs",
    "espread_rspread_intensity",
    "bounce_signs",
    "is_er_climax",
    "find_er_fade",
    "er_side",
    "register_espread_rspread_htf_runners",
    "strat_espread_rspread_htf",
]
