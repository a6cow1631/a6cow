"""
RESEARCH_ONLY — Thick-edge candidate: mrr HTF.

Distinct from exhausted / paused / below-target families:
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

Mechanism (frozen before any cell result) — Madhavan–Richardson–Roomans (1997):
  Unexpected-trade information asymmetry: permanent impact λ of unanticipated q
  (≠ HS three-way φ/θ/IH; ≠ GH λ/ψ on continuous s):
  - r_t = Δclose_t (mid-change proxy; FX-safe).
  - s_t = V·(2·CLV−1); q_t = sign(s_t) with last non-zero carry (|s|≈0).
  - MRR_WIN=24 rolling (causal; ≥8 finite rows; a priori):
      (1) ρ̂ = OLS slope q_t ~ q_{t−1}; ρ̂ = clip(ρ̂, −0.99, 0.99)
      (2) r_t = α + β1·q_t + β2·q_{t−1} + ε
          (equiv. Δp = (λ+φ)q_t − (λρ+φ)q_{t−1} + ε)
      (3) if |1−ρ̂| > ε: λ = (β1+β2)/(1−ρ̂); φ = β1 − λ
          else fallback λ = β1 + β2  (ρ≈1 degenerate)
      (4) Λ = |λ|  (unexpected-trade permanent-impact intensity; price units)
  - Direction d = sign(Δclose) at climax bar.
  - Climax when Λ[j] ≥ CLIMAX_MULT · mean(Λ[j−LOOK+1 … j]) and Λ[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, Λ[i] ≤ FADE_FRAC · climax_Λ
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - MrrFade → −d; MrrWith → +d; MrrBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.amihud_illiquidity_htf_strats_v1 import one_bar_delta
from a6research.glosten_harris_htf_strats_v1 import trade_direction_from_signed
from a6research.huang_stoll_htf_strats_v1 import _ols_hs_beta12, _ols_slope_no_intercept
from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("MrrFade", "MrrWith", "MrrBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# MRR regression window (≠ HS three-way S; ≠ GH continuous s; ≠ Roll COV_WIN=12).
MRR_WIN = 24
EPS = 1e-12
RHO_EPS = 1e-3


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
            "mrr_htf: call bind_wave2_helpers() after bootstrap()"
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


def _mrr_lambda_phi(b1: float, b2: float, rho: float) -> Tuple[float, float]:
    """
    MRR identification from β1=λ+φ, β2=−(λρ+φ).
    Returns (λ, φ); fallback when |1−ρ| tiny: λ=β1+β2, φ=β1−λ.
    """
    if not (np.isfinite(b1) and np.isfinite(b2) and np.isfinite(rho)):
        return float("nan"), float("nan")
    one_m = 1.0 - float(rho)
    if abs(one_m) <= RHO_EPS:
        lam = float(b1 + b2)
        phi = float(b1 - lam)
        return lam, phi
    lam = float((b1 + b2) / one_m)
    phi = float(b1 - lam)
    if not (np.isfinite(lam) and np.isfinite(phi)):
        return float("nan"), float("nan")
    return lam, phi


def mrr_lambda_intensity(bars: np.ndarray, win: int = MRR_WIN) -> np.ndarray:
    """
    Causal rolling MRR Λ_i = |λ| on window ending at i.
    Index < win → NaN; invalid → 0.
    """
    if win < 8:
        raise ValueError("mrr win must be >= 8")
    r = one_bar_delta(bars)
    signed, _vol = signed_volume_series(bars)
    q = trade_direction_from_signed(signed)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    q_lag = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        q_lag[i] = float(q[i - 1])
    for i in range(win, n):
        j0 = i - win + 1
        if j0 < 1:
            out[i] = 0.0
            continue
        rr = r[j0 : i + 1]
        qq = q[j0 : i + 1]
        ql = q_lag[j0 : i + 1]
        rho_hat = _ols_slope_no_intercept(qq, ql)
        if not np.isfinite(rho_hat):
            out[i] = 0.0
            continue
        rho = float(np.clip(rho_hat, -0.99, 0.99))
        b1, b2 = _ols_hs_beta12(rr, qq, ql)
        if not (np.isfinite(b1) and np.isfinite(b2)):
            out[i] = 0.0
            continue
        lam, _phi = _mrr_lambda_phi(b1, b2, rho)
        if not np.isfinite(lam):
            out[i] = 0.0
            continue
        intens = abs(float(lam))
        out[i] = float(intens) if intens > EPS else 0.0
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


def is_mrr_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_mrr_fade(
    intensity: np.ndarray,
    signs: np.ndarray,
    mean_lam: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search MRR |λ| climax in [i-fade_max, i) then require Λ[i] ≤ fade_frac·climax_Λ.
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
        if not is_mrr_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_mrr_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def mrr_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "MrrWith":
        return d
    if mode == "MrrFade":
        return -d
    return -d  # MrrBoth prefers Fade


def assert_mrr_htf_geometry() -> None:
    # Handcrafted |λ| path: climax then fade
    intens = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_mrr_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected mrr fade at j=4 sign=+1 got side={side} j={j}")
    if mrr_side(1, "MrrFade") != -1:
        raise RuntimeError("MrrFade must fade up-bounce")
    if mrr_side(1, "MrrWith") != 1:
        raise RuntimeError("MrrWith must follow up-bounce")
    if mrr_side(1, "MrrBoth") != -1:
        raise RuntimeError("MrrBoth prefers fade")
    side2, _ = find_mrr_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire mrr fade")
    if not is_mrr_climax(5.0, 2.0, 2.0):
        raise RuntimeError("mrr climax gate broken")

    # Unit: known λ,φ,ρ → β1,β2 → recovery
    lam_t, phi_t, rho_t = 0.04, 0.01, 0.30
    b1_t = lam_t + phi_t
    b2_t = -(lam_t * rho_t + phi_t)
    lam_h, phi_h = _mrr_lambda_phi(b1_t, b2_t, rho_t)
    if abs(lam_h - lam_t) > 1e-9 or abs(phi_h - phi_t) > 1e-9:
        raise RuntimeError(f"MRR λ/φ recovery failed lam={lam_h} phi={phi_h}")

    # OLS β recovery on constructed q path
    T = 64
    q_reg = np.array([1.0 if (i % 2 == 0) else -1.0 for i in range(T)], dtype=np.float64)
    q_lag_reg = np.roll(q_reg, 1)
    q_lag_reg[0] = -1.0
    r_reg = 0.0 + b1_t * q_reg + b2_t * q_lag_reg
    b1_hat, b2_hat = _ols_hs_beta12(r_reg, q_reg, q_lag_reg)
    if abs(b1_hat - b1_t) > 1e-9 or abs(b2_hat - b2_t) > 1e-9:
        raise RuntimeError(f"OLS MRR recovery failed b1={b1_hat} b2={b2_hat}")
    lam2, phi2 = _mrr_lambda_phi(b1_hat, b2_hat, rho_t)
    if abs(lam2 - lam_t) > 1e-9 or abs(phi2 - phi_t) > 1e-9:
        raise RuntimeError(f"MRR post-OLS recovery failed lam={lam2} phi={phi2}")

    # Synthetic bars: unexpected-trade impact → finite positive |λ|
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
    bars = np.zeros(n, dtype=dtype)
    rng = np.random.default_rng(41)
    mid = 100.0
    q = 1.0
    rho_syn = 0.35
    for i in range(n):
        vol = float(80.0 + rng.uniform(0.0, 40.0))
        # AR(1)-ish trade direction + unexpected impact λ·(q−ρ q_lag) + temp φ
        q_prev = q
        if rng.random() < 0.40:
            q = -q
        u = q - rho_syn * q_prev
        innov = 0.025 * u + 0.006 * (q - q_prev) + float(rng.normal(0.0, 0.003))
        mid = mid + innov
        half = 0.05
        low = mid - half
        high = mid + half
        clv = 0.5 * (q + 1.0)
        close = low + clv * (high - low)
        bars["time"][i] = i
        bars["open"][i] = mid
        bars["high"][i] = high
        bars["low"][i] = low
        bars["close"][i] = close
        bars["tick_volume"][i] = vol
    lam_series = mrr_lambda_intensity(bars, win=MRR_WIN)
    finite = lam_series[np.isfinite(lam_series)]
    if len(finite) < 10:
        raise RuntimeError("MRR must produce finite |λ| on unexpected-impact synthetic")
    if float(np.nanmax(finite)) <= EPS:
        raise RuntimeError("unexpected-impact synthetic must yield positive MRR |λ|")
    warm = MRR_WIN
    if np.any(np.isfinite(lam_series[:warm])):
        raise RuntimeError("MRR before warm must be NaN (causal)")

    # Explicit ≠ HS: HS uses three-way S; MRR uses |λ| — paths must differ
    from a6research.huang_stoll_htf_strats_v1 import huang_stoll_spread

    s_hs = huang_stoll_spread(bars, win=MRR_WIN)
    if np.allclose(
        np.nan_to_num(lam_series[warm:], nan=0.0),
        np.nan_to_num(s_hs[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("MRR |λ| path must not be identical to HS S path")

    # Explicit ≠ GH
    from a6research.glosten_harris_htf_strats_v1 import glosten_harris_spread

    s_gh = glosten_harris_spread(bars, win=MRR_WIN)
    if np.allclose(
        np.nan_to_num(lam_series[warm:], nan=0.0),
        np.nan_to_num(s_gh[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("MRR |λ| path must not be identical to GH S path")


def strat_mrr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "MrrFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    mrr_win = int(params.get("mrr_win", MRR_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or mrr_win != MRR_WIN:
        raise ValueError("look/fade_max/mrr_win invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    intensity = mrr_lambda_intensity(bars, win=mrr_win)
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, mrr_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_mrr_fade(
            intensity, signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = mrr_side(bounce_sign, mode)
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
                reason="MRR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_mrr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_mrr_htf_runners requires w2 or prior bind"
        )
    runners = {"mrr_htf": strat_mrr_htf}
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
    "MRR_WIN",
    "assert_mrr_htf_geometry",
    "bind_wave2_helpers",
    "mrr_lambda_intensity",
    "bounce_signs",
    "is_mrr_climax",
    "find_mrr_fade",
    "mrr_side",
    "register_mrr_htf_runners",
    "strat_mrr_htf",
]
