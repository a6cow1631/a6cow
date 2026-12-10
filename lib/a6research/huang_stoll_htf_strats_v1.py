"""
RESEARCH_ONLY — Thick-edge candidate: huang-stoll HTF.

Distinct from exhausted / paused / below-target families:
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

Mechanism (frozen before any cell result) — Huang–Stoll (1997) three-way:
  Trade-indicator mid-change regression decomposes implied spread into
  order-processing φ, adverse-selection θ, inventory IH=ρθ (≠ GH λ/ψ on s):
  - r_t = Δclose_t (mid-change proxy; FX-safe).
  - s_t = V·(2·CLV−1); q_t = sign(s_t) with last non-zero carry (|s|≈0).
  - HS_WIN=24 rolling (causal; ≥8 finite rows; a priori):
      (1) η̂ = OLS slope q_t ~ q_{t−1}; ρ̂ = clip(η̂, −0.99, 0.99)
      (2) r_t = α + β1·q_t + β2·q_{t−1} + ε
      (3) if |1−ρ̂| > ε: θ = 2(β1+β2)/(1−ρ̂); φ = −2(β2+ρ̂·β1)/(1−ρ̂);
          IH = ρ̂·θ; else fallback S = 2(|β1|+|β2|)
      (4) S = 2·(|φ| + |θ| + |IH|)  (three-way magnitude; price units)
  - Direction d = sign(Δclose) at climax bar.
  - Climax when S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j]) and S[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, S[i] ≤ FADE_FRAC · climax_S
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - HsFade → −d; HsWith → +d; HsBoth → Fade preferred.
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

MODE_NAMES = ("HsFade", "HsWith", "HsBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# HS regression window (≠ GH on continuous s; ≠ Roll COV_WIN=12; ≠ PS_WIN=20).
HS_WIN = 24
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
            "huang_stoll_htf: call bind_wave2_helpers() after bootstrap()"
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


def _ols_slope_no_intercept(y: np.ndarray, x: np.ndarray) -> float:
    """Slope of y~x through origin on finite pairs; nan if singular."""
    mask = np.isfinite(y) & np.isfinite(x)
    if int(np.count_nonzero(mask)) < 8:
        return float("nan")
    xx = x[mask].astype(np.float64)
    yy = y[mask].astype(np.float64)
    den = float(np.sum(xx * xx))
    if not np.isfinite(den) or abs(den) < 1e-18:
        return float("nan")
    return float(np.sum(xx * yy) / den)


def _ols_hs_beta12(
    r: np.ndarray, q: np.ndarray, q_lag: np.ndarray
) -> Tuple[float, float]:
    """
    OLS (β1, β2) from r = α + β1·q + β2·q_{t−1} + ε.
    Returns (nan, nan) if singular / too few finite rows.
    """
    mask = np.isfinite(r) & np.isfinite(q) & np.isfinite(q_lag)
    if int(np.count_nonzero(mask)) < 8:
        return float("nan"), float("nan")
    yy = r[mask].astype(np.float64)
    q0 = q[mask].astype(np.float64)
    q1 = q_lag[mask].astype(np.float64)
    n = len(yy)
    xtx00 = float(n)
    xtx01 = float(np.sum(q0))
    xtx02 = float(np.sum(q1))
    xtx11 = float(np.sum(q0 * q0))
    xtx12 = float(np.sum(q0 * q1))
    xtx22 = float(np.sum(q1 * q1))
    xty0 = float(np.sum(yy))
    xty1 = float(np.sum(q0 * yy))
    xty2 = float(np.sum(q1 * yy))
    a00, a01, a02 = xtx00, xtx01, xtx02
    a10, a11, a12 = xtx01, xtx11, xtx12
    a20, a21, a22 = xtx02, xtx12, xtx22
    det = (
        a00 * (a11 * a22 - a12 * a21)
        - a01 * (a10 * a22 - a12 * a20)
        + a02 * (a10 * a21 - a11 * a20)
    )
    if not np.isfinite(det) or abs(det) < 1e-18:
        return float("nan"), float("nan")
    det1 = (
        a00 * (xty1 * a22 - a12 * xty2)
        - xty0 * (a10 * a22 - a12 * a20)
        + a02 * (a10 * xty2 - xty1 * a20)
    )
    det2 = (
        a00 * (a11 * xty2 - xty1 * a21)
        - a01 * (a10 * xty2 - xty1 * a20)
        + xty0 * (a10 * a21 - a11 * a20)
    )
    b1 = float(det1 / det)
    b2 = float(det2 / det)
    if not (np.isfinite(b1) and np.isfinite(b2)):
        return float("nan"), float("nan")
    return b1, b2


def _hs_components(b1: float, b2: float, rho: float) -> Tuple[float, float, float, float]:
    """
    Huang–Stoll three-way from β1=(φ+θ)/2, β2=−(φ+ρθ)/2.
    Returns (φ, θ, IH, S) with S=2(|φ|+|θ|+|IH|); fallback if |1−ρ| tiny.
    """
    if not (np.isfinite(b1) and np.isfinite(b2) and np.isfinite(rho)):
        return float("nan"), float("nan"), float("nan"), float("nan")
    one_m = 1.0 - float(rho)
    if abs(one_m) <= RHO_EPS:
        s_fb = 2.0 * (abs(b1) + abs(b2))
        return 0.0, 0.0, 0.0, float(s_fb) if np.isfinite(s_fb) else float("nan")
    theta = 2.0 * (b1 + b2) / one_m
    phi = -2.0 * (b2 + float(rho) * b1) / one_m
    ih = float(rho) * theta
    s_i = 2.0 * (abs(phi) + abs(theta) + abs(ih))
    if not np.isfinite(s_i):
        return float("nan"), float("nan"), float("nan"), float("nan")
    return float(phi), float(theta), float(ih), float(s_i)


def huang_stoll_spread(bars: np.ndarray, win: int = HS_WIN) -> np.ndarray:
    """
    Causal rolling HS S_i = 2·(|φ|+|θ|+|IH|) on window ending at i.
    Index < win → NaN; invalid → 0.
    """
    if win < 8:
        raise ValueError("hs win must be >= 8")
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
        # ρ from AR(1) of q on same window (q_t ~ q_{t−1}, no intercept)
        rho_hat = _ols_slope_no_intercept(qq, ql)
        if not np.isfinite(rho_hat):
            out[i] = 0.0
            continue
        rho = float(np.clip(rho_hat, -0.99, 0.99))
        b1, b2 = _ols_hs_beta12(rr, qq, ql)
        if not (np.isfinite(b1) and np.isfinite(b2)):
            out[i] = 0.0
            continue
        _phi, _th, _ih, s_i = _hs_components(b1, b2, rho)
        if not np.isfinite(s_i) or s_i <= EPS:
            out[i] = 0.0
        else:
            out[i] = float(s_i)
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


def is_hs_climax(s_i: float, mean_s_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(s_i) and np.isfinite(mean_s_i)):
        return False
    if s_i <= EPS or mean_s_i <= EPS:
        return False
    return float(s_i) >= float(climax_mult) * float(mean_s_i)


def find_hs_fade(
    spread: np.ndarray,
    signs: np.ndarray,
    mean_s: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search HS S climax in [i-fade_max, i) then require S[i] ≤ fade_frac·climax_S.
    Returns (bounce_sign_at_climax, climax_index) or (0, -1).
    """
    if i < 1 or fade_max < 1:
        return 0, -1
    lo = max(0, i - fade_max)
    best_j = -1
    best_s = -1.0
    for j in range(lo, i):
        if int(signs[j]) == 0:
            continue
        if not is_hs_climax(float(spread[j]), float(mean_s[j]), climax_mult):
            continue
        sj = float(spread[j])
        if sj > best_s:
            best_s = sj
            best_j = j
    if best_j < 0 or best_s <= EPS:
        return 0, -1
    if not np.isfinite(spread[i]) or float(spread[i]) > float(fade_frac) * best_s:
        return 0, -1
    if is_hs_climax(float(spread[i]), float(mean_s[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def hs_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "HsWith":
        return d
    if mode == "HsFade":
        return -d
    return -d  # HsBoth prefers Fade


def assert_huang_stoll_htf_geometry() -> None:
    # Handcrafted S path: climax then fade
    spread = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_s = rolling_mean_mag(spread, look=4)
    side, j = find_hs_fade(
        spread, signs, mean_s, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected hs fade at j=4 sign=+1 got side={side} j={j}")
    if hs_side(1, "HsFade") != -1:
        raise RuntimeError("HsFade must fade up-bounce")
    if hs_side(1, "HsWith") != 1:
        raise RuntimeError("HsWith must follow up-bounce")
    if hs_side(1, "HsBoth") != -1:
        raise RuntimeError("HsBoth prefers fade")
    side2, _ = find_hs_fade(
        spread, signs, mean_s, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire hs fade")
    if not is_hs_climax(5.0, 2.0, 2.0):
        raise RuntimeError("hs climax gate broken")

    # Unit: known φ,θ,ρ recovery → β1,β2 → components
    phi_t, theta_t, rho_t = 0.02, 0.03, 0.25
    b1_t = 0.5 * (phi_t + theta_t)
    b2_t = -0.5 * (phi_t + rho_t * theta_t)
    phi_h, th_h, ih_h, s_h = _hs_components(b1_t, b2_t, rho_t)
    if abs(phi_h - phi_t) > 1e-9 or abs(th_h - theta_t) > 1e-9:
        raise RuntimeError(f"HS component recovery failed phi={phi_h} th={th_h}")
    if abs(ih_h - rho_t * theta_t) > 1e-9:
        raise RuntimeError(f"HS IH recovery failed ih={ih_h}")
    if abs(s_h - 2.0 * (abs(phi_t) + abs(theta_t) + abs(rho_t * theta_t))) > 1e-9:
        raise RuntimeError(f"HS S recovery failed s={s_h}")

    # OLS β recovery on constructed q path
    T = 64
    q_reg = np.array([1.0 if (i % 2 == 0) else -1.0 for i in range(T)], dtype=np.float64)
    q_lag_reg = np.roll(q_reg, 1)
    q_lag_reg[0] = -1.0
    r_reg = 0.0 + b1_t * q_reg + b2_t * q_lag_reg
    b1_hat, b2_hat = _ols_hs_beta12(r_reg, q_reg, q_lag_reg)
    if abs(b1_hat - b1_t) > 1e-9 or abs(b2_hat - b2_t) > 1e-9:
        raise RuntimeError(f"OLS HS recovery failed b1={b1_hat} b2={b2_hat}")

    # Synthetic bars: persistent trade signs → finite positive S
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
    rng = np.random.default_rng(29)
    mid = 100.0
    q = 1.0
    for i in range(n):
        vol = float(80.0 + rng.uniform(0.0, 40.0))
        # mild AR(1) on trade direction + adverse/order-processing impact
        if rng.random() < 0.35:
            q = -q
        innov = 0.015 * q + 0.008 * (-q) + float(rng.normal(0.0, 0.004))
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
    s = huang_stoll_spread(bars, win=HS_WIN)
    finite = s[np.isfinite(s)]
    if len(finite) < 10:
        raise RuntimeError("HS must produce finite S on sign-impact synthetic")
    if float(np.nanmax(finite)) <= EPS:
        raise RuntimeError("sign-impact synthetic must yield positive HS S")
    warm = HS_WIN
    if np.any(np.isfinite(s[:warm])):
        raise RuntimeError("HS before warm must be NaN (causal)")

    # Explicit ≠ GH: GH uses continuous s + Δq; HS uses q,q_lag + ρ three-way
    # On the same synthetic, both finite is OK; estimators / S paths differ.
    from a6research.glosten_harris_htf_strats_v1 import glosten_harris_spread

    s_gh = glosten_harris_spread(bars, win=HS_WIN)
    if np.allclose(
        np.nan_to_num(s[warm:], nan=0.0),
        np.nan_to_num(s_gh[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("HS S path must not be identical to GH S path")


def strat_huang_stoll_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "HsFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    hs_win = int(params.get("hs_win", HS_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or hs_win != HS_WIN:
        raise ValueError("look/fade_max/hs_win invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    spread = huang_stoll_spread(bars, win=hs_win)
    spread_fill = np.nan_to_num(spread, nan=0.0)
    mean_s = rolling_mean_mag(spread_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, hs_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_hs_fade(
            spread, signs, mean_s, e, fade_max, climax_mult, fade_frac
        )
        side = hs_side(bounce_sign, mode)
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
                reason="HUANG_STOLL_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_huang_stoll_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_huang_stoll_htf_runners requires w2 or prior bind"
        )
    runners = {"huang_stoll_htf": strat_huang_stoll_htf}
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
    "HS_WIN",
    "assert_huang_stoll_htf_geometry",
    "bind_wave2_helpers",
    "huang_stoll_spread",
    "bounce_signs",
    "is_hs_climax",
    "find_hs_fade",
    "hs_side",
    "register_huang_stoll_htf_runners",
    "strat_huang_stoll_htf",
]
