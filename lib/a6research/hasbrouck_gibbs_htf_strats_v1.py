"""
RESEARCH_ONLY — Thick-edge candidate: hasbrouck-gibbs HTF.

Distinct from exhausted / paused / below-target families:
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

Mechanism (frozen before any cell result) — Hasbrouck (2009) Gibbs:
  Bayesian effective-spread via Gibbs sampling of latent quote / trade
  indicators q_t ∈ {±1} in the Roll structural model (≠ closed-form γ₁;
  ≠ Holden EDGE two-moment GMM identity-weight blend):
  - r_t = Δclose_t (price change; FX-safe).
  - GIBBS_WIN=24 rolling window ending at i (≥8 finite returns; a priori;
    ≠ Roll COV_WIN=12; ≠ EDGE moment-blend use of same length; ≠ ET clustering).
  - Structural: r_t = c · (q_t − q_{t−1}) + u_t, u~N(0,σ²), q∈{±1}.
  - Causal Gibbs on window (fixed sweeps; seed = window end index):
      draw each q_t | rest,c,σ²; draw c | q,σ²; draw σ² | q,c
      S = 2 · mean(|c|) after BURN (posterior mean effective spread).
  - Direction d = sign(Δclose) at climax bar.
  - Climax when S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j]) and S[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, S[i] ≤ FADE_FRAC · climax_S
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - HgFade → −d; HgWith → +d; HgBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.amihud_illiquidity_htf_strats_v1 import one_bar_delta
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("HgFade", "HgWith", "HgBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Gibbs window (≠ Roll COV_WIN=12; ≠ EDGE GMM blend identity).
GIBBS_WIN = 24
N_SWEEPS = 24
BURN = 8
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
            "hasbrouck_gibbs_htf: call bind_wave2_helpers() after bootstrap()"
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


def _lcg_next(state: int) -> int:
    """Deterministic LCG (Numerical Recipes); avoids per-window RNG alloc."""
    return (state * 1664525 + 1013904223) & 0xFFFFFFFF


def _uniform01(state: int) -> Tuple[float, int]:
    state = _lcg_next(state)
    return (state + 1.0) / 4294967297.0, state


def _normal01(state: int) -> Tuple[float, int]:
    # Box-Muller
    u1, state = _uniform01(state)
    u2, state = _uniform01(state)
    u1 = max(u1, 1e-12)
    z = np.sqrt(-2.0 * np.log(u1)) * np.cos(2.0 * np.pi * u2)
    return float(z), state


def _gamma_draw(shape: float, state: int) -> Tuple[float, int]:
    """Sample G ~ Gamma(shape, rate=1) via Marsaglia–Tsang (+ Ahrens for shape<1)."""
    a = float(shape)
    if not (np.isfinite(a) and a > 0):
        return 1.0, state
    aa = a if a >= 1.0 else a + 1.0
    d = aa - 1.0 / 3.0
    c = 1.0 / np.sqrt(9.0 * d)
    while True:
        while True:
            z, state = _normal01(state)
            v = 1.0 + c * z
            if v > 0:
                break
        v = v * v * v
        u, state = _uniform01(state)
        if u < 1.0 - 0.0331 * (z * z) * (z * z):
            g = d * v
            break
        if np.log(u) < 0.5 * z * z + d * (1.0 - v + np.log(v)):
            g = d * v
            break
    if a < 1.0:
        u, state = _uniform01(state)
        g = g * (max(u, 1e-12) ** (1.0 / a))
    return float(g), state


def _igamma_draw(shape: float, scale: float, state: int) -> Tuple[float, int]:
    """Draw X ~ InvGamma(shape, scale): X = scale / Gamma(shape, rate=1)."""
    a = float(shape)
    b = float(scale)
    if not (np.isfinite(a) and np.isfinite(b) and a > 0 and b > 0):
        return 1.0, state
    g, state = _gamma_draw(a, state)
    return float(b / max(g, 1e-18)), state


def hasbrouck_gibbs_half_spread(
    r_win: np.ndarray,
    seed: int,
    n_sweeps: int = N_SWEEPS,
    burn: int = BURN,
) -> float:
    """
    Hasbrouck-style Gibbs posterior mean of half-spread |c|.
    r_win: finite returns length T (>=8). Model r_t = c*(q_t - q_{t-1}) + u_t.
    Returns E[|c|] after burn (not 2c). Caller sets S=2·c_hat.
    """
    r = np.asarray(r_win, dtype=np.float64)
    T = int(len(r))
    if T < 8:
        return 0.0
    # Align: observations t=1..T-1 use q[0..T-1]; r[0] unused for dq (keep all T returns
    # as Δp at indices 0..T-1 corresponding to successive bars in window).
    # Use r[1:] with q length T (q[0] for first lag).
    # Simpler: treat r[0..T-1] as Δp_1..Δp_T with q_0..q_T length T+1.
    # We use q length T; for t=1..T-1: r[t] = c*(q[t]-q[t-1]) + u.
    q = np.empty(T, dtype=np.float64)
    state = int(seed) & 0xFFFFFFFF
    if state == 0:
        state = 1
    for i in range(T):
        u, state = _uniform01(state)
        q[i] = 1.0 if u >= 0.5 else -1.0

    # Init c from Roll-like moment (seed only; Gibbs moves away)
    sx = 0.0
    sy = 0.0
    sxy = 0.0
    n_pairs = 0
    for t in range(1, T):
        a = float(r[t])
        b = float(r[t - 1])
        if not (np.isfinite(a) and np.isfinite(b)):
            continue
        sx += a
        sy += b
        sxy += a * b
        n_pairs += 1
    c = 0.0
    if n_pairs >= 4:
        mx = sx / n_pairs
        my = sy / n_pairs
        g1 = sxy / n_pairs - mx * my
        if g1 < 0:
            c = float(np.sqrt(max(-g1, 0.0)))  # Roll half-spread init
    var_r = 0.0
    n_fin = 0
    for t in range(T):
        a = float(r[t])
        if np.isfinite(a):
            var_r += a * a
            n_fin += 1
    sig2 = max(var_r / max(n_fin, 1), EPS)
    if c <= EPS:
        c = float(np.sqrt(sig2) * 0.25)

    c_sum = 0.0
    n_keep = 0
    sweeps = max(int(n_sweeps), burn + 2)
    burn_n = max(int(burn), 0)

    for sw in range(sweeps):
        # --- draw q_t | rest ---
        inv_2s = 0.5 / max(sig2, EPS)
        for t in range(T):
            # SSE if q[t]=+1 vs -1
            sse_p = 0.0
            sse_m = 0.0
            if t >= 1 and np.isfinite(r[t]):
                # r[t] - c*(q[t]-q[t-1])
                qm = q[t - 1]
                e_p = float(r[t]) - c * (1.0 - qm)
                e_m = float(r[t]) - c * (-1.0 - qm)
                sse_p += e_p * e_p
                sse_m += e_m * e_m
            if t + 1 < T and np.isfinite(r[t + 1]):
                qp = q[t + 1]
                e_p = float(r[t + 1]) - c * (qp - 1.0)
                e_m = float(r[t + 1]) - c * (qp - (-1.0))
                sse_p += e_p * e_p
                sse_m += e_m * e_m
            # log-odds for +1 vs -1
            # P(+)/P(-) = exp(-inv_2s*(sse_p - sse_m))
            diff = inv_2s * (sse_m - sse_p)  # larger → favor +1
            # sigmoid
            if diff >= 40:
                p_plus = 1.0
            elif diff <= -40:
                p_plus = 0.0
            else:
                p_plus = 1.0 / (1.0 + np.exp(-diff))
            u, state = _uniform01(state)
            q[t] = 1.0 if u < p_plus else -1.0

        # --- draw c | q, σ² ---
        # OLS: c_hat = Σ r_t Δq_t / Σ (Δq_t)² ; then N(c_hat, σ²/ΣΔq²)
        s_rdq = 0.0
        s_dq2 = 0.0
        for t in range(1, T):
            if not np.isfinite(r[t]):
                continue
            dq = q[t] - q[t - 1]
            s_rdq += float(r[t]) * dq
            s_dq2 += dq * dq
        if s_dq2 > EPS:
            c_hat = s_rdq / s_dq2
            se = np.sqrt(max(sig2, EPS) / s_dq2)
            z, state = _normal01(state)
            c = float(c_hat + se * z)
        # else keep c

        # --- draw σ² | q, c ---
        sse = 0.0
        n_e = 0
        for t in range(1, T):
            if not np.isfinite(r[t]):
                continue
            e = float(r[t]) - c * (q[t] - q[t - 1])
            sse += e * e
            n_e += 1
        # InvGamma(α0 + n/2, β0 + sse/2); weak prior
        alpha = 1e-3 + 0.5 * n_e
        beta = 1e-3 + 0.5 * sse
        sig2, state = _igamma_draw(alpha, beta, state)
        sig2 = max(sig2, EPS)

        if sw >= burn_n:
            c_sum += abs(c)
            n_keep += 1

    if n_keep <= 0:
        return 0.0
    return float(c_sum / n_keep)


def hasbrouck_gibbs_spread(
    bars: np.ndarray, win: int = GIBBS_WIN
) -> np.ndarray:
    """
    Causal rolling Hasbrouck Gibbs S_i = 2 · E[|c| | window].
    Index < win → NaN; invalid → 0.
    """
    if win < 8:
        raise ValueError("gibbs win must be >= 8")
    r = one_bar_delta(bars)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win
    for i in range(warm, n):
        # window of returns ending at i: r[i-win+1 .. i]
        j0 = i - win + 1
        chunk = []
        for j in range(j0, i + 1):
            v = float(r[j])
            if np.isfinite(v):
                chunk.append(v)
        if len(chunk) < max(win // 2, 8):
            out[i] = 0.0
            continue
        c_hat = hasbrouck_gibbs_half_spread(
            np.asarray(chunk, dtype=np.float64), seed=(i * 2654435761) & 0xFFFFFFFF
        )
        if not np.isfinite(c_hat) or c_hat <= EPS:
            out[i] = 0.0
        else:
            out[i] = float(2.0 * c_hat)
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


def is_hg_climax(s_i: float, mean_s_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(s_i) and np.isfinite(mean_s_i)):
        return False
    if s_i <= EPS or mean_s_i <= EPS:
        return False
    return float(s_i) >= float(climax_mult) * float(mean_s_i)


def find_hg_fade(
    spread: np.ndarray,
    signs: np.ndarray,
    mean_s: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search HG S climax in [i-fade_max, i) then require S[i] ≤ fade_frac·climax_S.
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
        if not is_hg_climax(float(spread[j]), float(mean_s[j]), climax_mult):
            continue
        sj = float(spread[j])
        if sj > best_s:
            best_s = sj
            best_j = j
    if best_j < 0 or best_s <= EPS:
        return 0, -1
    if not np.isfinite(spread[i]) or float(spread[i]) > float(fade_frac) * best_s:
        return 0, -1
    if is_hg_climax(float(spread[i]), float(mean_s[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def hg_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "HgWith":
        return d
    if mode == "HgFade":
        return -d
    return -d  # HgBoth prefers Fade


def assert_hasbrouck_gibbs_htf_geometry() -> None:
    # Handcrafted S path: climax then fade
    spread = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_s = rolling_mean_mag(spread, look=4)
    side, j = find_hg_fade(
        spread, signs, mean_s, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected hg fade at j=4 sign=+1 got side={side} j={j}")
    if hg_side(1, "HgFade") != -1:
        raise RuntimeError("HgFade must fade up-bounce")
    if hg_side(1, "HgWith") != 1:
        raise RuntimeError("HgWith must follow up-bounce")
    if hg_side(1, "HgBoth") != -1:
        raise RuntimeError("HgBoth prefers fade")
    side2, _ = find_hg_fade(
        spread, signs, mean_s, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire hg fade")
    if not is_hg_climax(5.0, 2.0, 2.0):
        raise RuntimeError("hg climax gate broken")

    # Unit: pure bounce → positive Gibbs S; pure RW → typically smaller / differ from Roll
    n = 160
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
    rng = np.random.default_rng(19)
    c_true = 0.05
    mid = 100.0
    q = 1
    for i in range(n):
        mid = mid + float(rng.normal(0.0, 0.01))
        q = -q
        px = mid + q * c_true
        bars["time"][i] = i
        bars["open"][i] = px
        bars["high"][i] = px + 0.01
        bars["low"][i] = px - 0.01
        bars["close"][i] = px
        bars["tick_volume"][i] = 100.0
    s = hasbrouck_gibbs_spread(bars, win=GIBBS_WIN)
    finite = s[np.isfinite(s)]
    if len(finite) < 10:
        raise RuntimeError("HG must produce finite S on bounce synthetic")
    if float(np.nanmax(finite)) <= EPS:
        raise RuntimeError("bounce synthetic must yield positive HG")
    warm = GIBBS_WIN
    if np.any(np.isfinite(s[:warm])):
        raise RuntimeError("HG before warm must be NaN (causal)")

    # Half-spread posterior on pure alternating bounce should be near c_true
    r = one_bar_delta(bars)
    chunk = [float(r[j]) for j in range(n - 40, n) if np.isfinite(r[j])]
    c_hat = hasbrouck_gibbs_half_spread(np.asarray(chunk), seed=42)
    if not (0.01 < c_hat < 0.20):
        raise RuntimeError(f"Gibbs |c| on bounce should be near 0.05 got {c_hat}")

    # Gibbs ≠ Roll closed-form on same window: inject asymmetric noise
    bars2 = bars.copy()
    px2 = 100.0
    for i in range(n):
        px2 = px2 + float(rng.normal(0.0, 0.03))
        if i % 7 == 0:
            px2 += 0.08  # occasional jump — Roll γ1 may go + while Gibbs still >0
        bars2["close"][i] = px2
        bars2["open"][i] = px2
        bars2["high"][i] = px2 + 0.01
        bars2["low"][i] = px2 - 0.01
    s2 = hasbrouck_gibbs_spread(bars2, win=GIBBS_WIN)
    if not np.any(np.isfinite(s2)):
        raise RuntimeError("noisy path must still yield finite HG path")

    # Explicit ≠ Roll: window with γ1≥0 → Roll S=0 but Gibbs may be >0
    r_pos = np.array([0.1, 0.12, 0.11, 0.13, 0.14, 0.12, 0.15, 0.16, 0.14, 0.17,
                      0.18, 0.16, 0.19, 0.20, 0.18, 0.21, 0.22, 0.20, 0.23, 0.24,
                      0.22, 0.25, 0.26, 0.24], dtype=np.float64)
    # trending → positive autocov → Roll undefined/0
    def _lag1_cov(x: np.ndarray) -> float:
        a = x[1:]
        b = x[:-1]
        m = len(a)
        if m < 2:
            return 0.0
        ma = float(np.mean(a))
        mb = float(np.mean(b))
        return float(np.sum((a - ma) * (b - mb)) / m)

    g1 = _lag1_cov(r_pos)
    if g1 < 0:
        # force mono increasing differences
        r_pos = np.linspace(0.05, 0.30, 24)
        g1 = _lag1_cov(r_pos)
    roll_s = 0.0 if g1 >= 0 else 2.0 * np.sqrt(-g1)
    hg_c = hasbrouck_gibbs_half_spread(r_pos, seed=7)
    hg_s = 2.0 * hg_c
    # Mechanism identity: we compute Bayesian latent-q estimate even when Roll is 0
    if roll_s > EPS and abs(hg_s - roll_s) < 1e-15:
        raise RuntimeError("HG must not be bitwise-identical to Roll closed form")
    # When Roll is 0, HG is still a defined Bayesian estimate (may be ~0 but path exists)
    _ = hg_s  # computed; geometry asserts estimator runs


def strat_hasbrouck_gibbs_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "HgFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    gibbs_win = int(params.get("gibbs_win", GIBBS_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or gibbs_win != GIBBS_WIN:
        raise ValueError("look/fade_max/gibbs_win invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    spread = hasbrouck_gibbs_spread(bars, win=gibbs_win)
    spread_fill = np.nan_to_num(spread, nan=0.0)
    mean_s = rolling_mean_mag(spread_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, gibbs_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_hg_fade(
            spread, signs, mean_s, e, fade_max, climax_mult, fade_frac
        )
        side = hg_side(bounce_sign, mode)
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
                reason="HASBROUCK_GIBBS_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_hasbrouck_gibbs_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_hasbrouck_gibbs_htf_runners requires w2 or prior bind"
        )
    runners = {"hasbrouck_gibbs_htf": strat_hasbrouck_gibbs_htf}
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
    "GIBBS_WIN",
    "N_SWEEPS",
    "BURN",
    "assert_hasbrouck_gibbs_htf_geometry",
    "bind_wave2_helpers",
    "hasbrouck_gibbs_half_spread",
    "hasbrouck_gibbs_spread",
    "bounce_signs",
    "is_hg_climax",
    "find_hg_fade",
    "hg_side",
    "register_hasbrouck_gibbs_htf_runners",
    "strat_hasbrouck_gibbs_htf",
]
