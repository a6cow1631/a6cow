"""
RESEARCH_ONLY — Thick-edge candidate: glosten-harris HTF.

Distinct from exhausted / paused / below-target families:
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

Mechanism (frozen before any cell result) — Glosten–Harris (1988):
  Same-bar signed-volume regression decomposes Δp into permanent adverse-
  selection λ and temporary impact ψ (≠ Kyle ratio; ≠ PS lagged γ; ≠ Gibbs q):
  - r_t = Δclose_t (price change; FX-safe).
  - s_t = V·(2·CLV−1) signed-volume order-flow proxy.
  - q_t = sign(s_t) with last non-zero carry when s≈0 (trade-direction proxy).
  - Δq_t = q_t − q_{t−1}.
  - GH_WIN=24 rolling OLS (causal; ≥8 finite rows; a priori):
      r_t = α + λ · s_t + ψ · Δq_t + ε
  - S = 2 · (|λ| · mean(|s|) + |ψ|)  (total GH impact proxy in price units;
    permanent adverse-selection scale + temporary component).
  - Direction d = sign(Δclose) at climax bar.
  - Climax when S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j]) and S[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, S[i] ≤ FADE_FRAC · climax_S
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - GhFade → −d; GhWith → +d; GhBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.amihud_illiquidity_htf_strats_v1 import one_bar_delta
from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("GhFade", "GhWith", "GhBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# GH regression window (≠ Roll COV_WIN=12; ≠ PS_WIN=20; ≠ Kyle IMPACT_WIN=4).
GH_WIN = 24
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
            "glosten_harris_htf: call bind_wave2_helpers() after bootstrap()"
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


def trade_direction_from_signed(signed: np.ndarray) -> np.ndarray:
    """q_t = sign(s_t); carry last non-zero when |s|≈0 (≠ latent Gibbs q)."""
    n = len(signed)
    q = np.zeros(n, dtype=np.float64)
    last = 1.0
    for i in range(n):
        s = float(signed[i])
        if not np.isfinite(s) or abs(s) <= EPS:
            q[i] = last
            continue
        last = 1.0 if s > 0.0 else -1.0
        q[i] = last
    return q


def _ols_gh_lambda_psi(
    r: np.ndarray, s: np.ndarray, dq: np.ndarray
) -> Tuple[float, float]:
    """
    OLS (λ, ψ) from r = α + λ·s + ψ·Δq + ε.
    Returns (nan, nan) if singular / too few finite rows.
    """
    mask = np.isfinite(r) & np.isfinite(s) & np.isfinite(dq)
    if int(np.count_nonzero(mask)) < 8:
        return float("nan"), float("nan")
    yy = r[mask].astype(np.float64)
    ss = s[mask].astype(np.float64)
    dd = dq[mask].astype(np.float64)
    n = len(yy)
    # Design: [1, s, Δq]
    xtx00 = float(n)
    xtx01 = float(np.sum(ss))
    xtx02 = float(np.sum(dd))
    xtx11 = float(np.sum(ss * ss))
    xtx12 = float(np.sum(ss * dd))
    xtx22 = float(np.sum(dd * dd))
    xty0 = float(np.sum(yy))
    xty1 = float(np.sum(ss * yy))
    xty2 = float(np.sum(dd * yy))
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
    # λ = β1 (replace col1 with xty)
    det1 = (
        a00 * (xty1 * a22 - a12 * xty2)
        - xty0 * (a10 * a22 - a12 * a20)
        + a02 * (a10 * xty2 - xty1 * a20)
    )
    # ψ = β2 (replace col2 with xty)
    det2 = (
        a00 * (a11 * xty2 - xty1 * a21)
        - a01 * (a10 * xty2 - xty1 * a20)
        + xty0 * (a10 * a21 - a11 * a20)
    )
    lam = float(det1 / det)
    psi = float(det2 / det)
    if not (np.isfinite(lam) and np.isfinite(psi)):
        return float("nan"), float("nan")
    return lam, psi


def glosten_harris_spread(bars: np.ndarray, win: int = GH_WIN) -> np.ndarray:
    """
    Causal rolling GH S_i = 2 · (|λ|·mean(|s|) + |ψ|) on window ending at i.
    Index < win → NaN; invalid → 0.
    """
    if win < 8:
        raise ValueError("gh win must be >= 8")
    r = one_bar_delta(bars)
    signed, _vol = signed_volume_series(bars)
    q = trade_direction_from_signed(signed)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    dq = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        dq[i] = float(q[i]) - float(q[i - 1])
    for i in range(win, n):
        j0 = i - win + 1
        # need Δq from j0..i → q at j0-1 exists when j0>=1
        if j0 < 1:
            out[i] = 0.0
            continue
        rr = r[j0 : i + 1]
        ss = signed[j0 : i + 1]
        dd = dq[j0 : i + 1]
        lam, psi = _ols_gh_lambda_psi(rr, ss, dd)
        if not (np.isfinite(lam) and np.isfinite(psi)):
            out[i] = 0.0
            continue
        abs_s = np.abs(ss[np.isfinite(ss)])
        mean_abs_s = float(np.mean(abs_s)) if len(abs_s) else 0.0
        s_i = 2.0 * (abs(lam) * mean_abs_s + abs(psi))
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


def is_gh_climax(s_i: float, mean_s_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(s_i) and np.isfinite(mean_s_i)):
        return False
    if s_i <= EPS or mean_s_i <= EPS:
        return False
    return float(s_i) >= float(climax_mult) * float(mean_s_i)


def find_gh_fade(
    spread: np.ndarray,
    signs: np.ndarray,
    mean_s: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search GH S climax in [i-fade_max, i) then require S[i] ≤ fade_frac·climax_S.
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
        if not is_gh_climax(float(spread[j]), float(mean_s[j]), climax_mult):
            continue
        sj = float(spread[j])
        if sj > best_s:
            best_s = sj
            best_j = j
    if best_j < 0 or best_s <= EPS:
        return 0, -1
    if not np.isfinite(spread[i]) or float(spread[i]) > float(fade_frac) * best_s:
        return 0, -1
    if is_gh_climax(float(spread[i]), float(mean_s[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def gh_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "GhWith":
        return d
    if mode == "GhFade":
        return -d
    return -d  # GhBoth prefers Fade


def assert_glosten_harris_htf_geometry() -> None:
    # Handcrafted S path: climax then fade
    spread = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_s = rolling_mean_mag(spread, look=4)
    side, j = find_gh_fade(
        spread, signs, mean_s, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected gh fade at j=4 sign=+1 got side={side} j={j}")
    if gh_side(1, "GhFade") != -1:
        raise RuntimeError("GhFade must fade up-bounce")
    if gh_side(1, "GhWith") != 1:
        raise RuntimeError("GhWith must follow up-bounce")
    if gh_side(1, "GhBoth") != -1:
        raise RuntimeError("GhBoth prefers fade")
    side2, _ = find_gh_fade(
        spread, signs, mean_s, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire gh fade")
    if not is_gh_climax(5.0, 2.0, 2.0):
        raise RuntimeError("gh climax gate broken")

    # Synthetic: signed-volume permanent impact + temporary Δq bounce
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
    rng = np.random.default_rng(23)
    mid = 100.0
    q = 1.0
    for i in range(n):
        vol = float(80.0 + rng.uniform(0.0, 40.0))
        # alternate direction often → temporary ψ from Δq; mild permanent λ via s
        if i % 3 == 0:
            q = -q
        s_frac = q * 0.7
        innov = 0.02 * q + 0.0004 * (s_frac * vol) + float(rng.normal(0.0, 0.005))
        mid = mid + innov
        # Place close in bar so CLV recovers s_frac ≈ q*0.7
        half = 0.05
        low = mid - half
        high = mid + half
        # close = low + clv*range; clv = (s_frac+1)/2
        clv = 0.5 * (s_frac + 1.0)
        close = low + clv * (high - low)
        bars["time"][i] = i
        bars["open"][i] = mid
        bars["high"][i] = high
        bars["low"][i] = low
        bars["close"][i] = close
        bars["tick_volume"][i] = vol
    s = glosten_harris_spread(bars, win=GH_WIN)
    finite = s[np.isfinite(s)]
    if len(finite) < 10:
        raise RuntimeError("GH must produce finite S on impact synthetic")
    if float(np.nanmax(finite)) <= EPS:
        raise RuntimeError("impact synthetic must yield positive GH S")
    warm = GH_WIN
    if np.any(np.isfinite(s[:warm])):
        raise RuntimeError("GH before warm must be NaN (causal)")

    # Explicit ≠ Kyle ratio: Kyle uses |ΔP|/|Σs|; GH is dual OLS (λ,ψ)
    # On a flat path with tiny noise, both may be small but estimators differ.
    bars2 = bars.copy()
    px = 100.0
    for i in range(n):
        px = px + float(rng.normal(0.0, 0.01))
        bars2["close"][i] = px
        bars2["open"][i] = px
        bars2["high"][i] = px + 0.02
        bars2["low"][i] = px - 0.02
        bars2["tick_volume"][i] = 100.0
    s2 = glosten_harris_spread(bars2, win=GH_WIN)
    if not np.any(np.isfinite(s2)):
        raise RuntimeError("noisy RW must still yield finite GH path")

    # Unit OLS: known λ,ψ recovery on constructed regressors
    T = 48
    s_reg = np.linspace(-50.0, 50.0, T)
    dq_reg = np.array([2.0 if (i % 2 == 0) else -2.0 for i in range(T)], dtype=np.float64)
    lam_true, psi_true = 0.001, 0.04
    r_reg = 0.0 + lam_true * s_reg + psi_true * dq_reg
    lam_hat, psi_hat = _ols_gh_lambda_psi(r_reg, s_reg, dq_reg)
    if abs(lam_hat - lam_true) > 1e-9 or abs(psi_hat - psi_true) > 1e-9:
        raise RuntimeError(
            f"OLS GH recovery failed lam={lam_hat} psi={psi_hat}"
        )


def strat_glosten_harris_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "GhFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    gh_win = int(params.get("gh_win", GH_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or gh_win != GH_WIN:
        raise ValueError("look/fade_max/gh_win invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    spread = glosten_harris_spread(bars, win=gh_win)
    spread_fill = np.nan_to_num(spread, nan=0.0)
    mean_s = rolling_mean_mag(spread_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, gh_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_gh_fade(
            spread, signs, mean_s, e, fade_max, climax_mult, fade_frac
        )
        side = gh_side(bounce_sign, mode)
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
                reason="GLOSTEN_HARRIS_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_glosten_harris_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_glosten_harris_htf_runners requires w2 or prior bind"
        )
    runners = {"glosten_harris_htf": strat_glosten_harris_htf}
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
    "GH_WIN",
    "assert_glosten_harris_htf_geometry",
    "bind_wave2_helpers",
    "glosten_harris_spread",
    "bounce_signs",
    "is_gh_climax",
    "find_gh_fade",
    "gh_side",
    "register_glosten_harris_htf_runners",
    "strat_glosten_harris_htf",
]
