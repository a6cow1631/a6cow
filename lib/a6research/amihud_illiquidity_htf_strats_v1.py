"""
RESEARCH_ONLY — Thick-edge candidate: amihud-illiquidity HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ fht-zero-return-spread-htf — FHT (2017) zero-return z×σ latent S (no volume).
  - ≠ abdi-ranaldo-spread-htf — Abdi–Ranaldo (2017) mid-range vs close S.
  - ≠ corwin-schultz-spread-htf — Corwin–Schultz (2012) two-bar HL α → S.
  - ≠ roll-effective-spread-htf — Roll (1984) serial-cov S=2√max(−γ₁,0).
  - ≠ vpin-toxicity-proxy-htf — equal-VOLUME-bucket τ=|Σs|/ΣV climax→fade.
  - ≠ kyle-lambda-proxy-htf — λ=|ΔP|/|Σs| price-impact climax (needs |Σs|).
  - ≠ absorption-delta-htf — same-bar |s| effort AND compressed range dual gate.
  - ≠ volume-delta-exhaustion-htf — |signed-vol| CLIMAX then FADE (mag on s).
  - ≠ order-flow-imbalance-htf — rolling FIXED-BAR-WINDOW |OFI| LEVEL extreme.
  - ≠ cum-delta-divergence-htf — price HH/LL vs cum_delta path divergence.
  - ≠ signed-volume-persistence-htf — same-sign RUN LENGTH ≥RUN_MIN.
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL intensity (V/meanV; no |r|).
  - ≠ volume-imbalance-htf — body-gap FILL FADE (no signed vol).
  - ≠ jump/skew/kurtosis / MEANREV_STAT / CROSS_RESIDUAL_ISO / fake leverage

Mechanism (frozen before any cell result) — Amihud (2002) illiquidity:
  - Per bar t: r_t = ln(C_t / C_{t−1}); V_t = unsigned tick_volume (FX-safe).
  - illiq_t = |r_t| / max(V_t, eps); non-finite or V≈0 → 0.
  - ILLIQ_i = mean(illiq[i−W+1 … i]) over AMIHUD_WIN=12 (Amihud-style average;
    ≠ Kyle IMPACT_WIN on |ΔP|/|Σs|; ≠ FHT_WIN on zero-return z×σ).
  - Direction d = sign(Δclose) at climax bar (measure itself unsigned).
  - Climax when ILLIQ[j] ≥ CLIMAX_MULT · mean(ILLIQ[j−LOOK+1 … j]) and ILLIQ[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, ILLIQ[i] ≤ FADE_FRAC · climax_ILLIQ
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - AmihudFade → −d; AmihudWith → +d; AmihudBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
  - ≠ Kyle: denominator is UNSIGNED V, not |Σs|; numerator is |r|, not window |ΔP|.
  - ≠ FHT: uses volume; no zero-return frequency / Φ⁻¹.
  - ≠ VPIN: not volume-clock buckets / toxicity τ.
  - ≠ RVOL: climax on |r|/V, not V/mean(V).
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.order_flow_imbalance_htf_strats_v1 import volume_series
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("AmihudFade", "AmihudWith", "AmihudBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Rolling Amihud average window (≠ FHT_WIN zero-return; ≠ Kyle IMPACT_WIN; tag W=12).
AMIHUD_WIN = 12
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
            "amihud_illiquidity_htf: call bind_wave2_helpers() after bootstrap()"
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


def one_bar_delta(bars: np.ndarray) -> np.ndarray:
    """Δclose_t = close[t] − close[t−1]; NaN at t=0. Direction only (not in ILLIQ)."""
    close = bars["close"].astype(np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(close[i])
        b = float(close[i - 1])
        if np.isfinite(a) and np.isfinite(b):
            out[i] = a - b
    return out


def log_returns(bars: np.ndarray) -> np.ndarray:
    """r_t = ln(C_t / C_{t−1}); NaN at t=0 or non-positive prices."""
    close = bars["close"].astype(np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(close[i])
        b = float(close[i - 1])
        if not (np.isfinite(a) and np.isfinite(b) and a > 0.0 and b > 0.0):
            continue
        out[i] = float(np.log(a / b))
    return out


def per_bar_illiq(bars: np.ndarray) -> np.ndarray:
    """
    Per-bar Amihud illiq_t = |r_t| / max(V_t, eps).
    Unsigned return over unsigned volume. ≠ Kyle |ΔP|/|Σs|.
    """
    r = log_returns(bars)
    vol = volume_series(bars)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        ri = float(r[i])
        vi = float(vol[i])
        if not (np.isfinite(ri) and np.isfinite(vi)):
            continue
        if vi <= EPS:
            out[i] = 0.0
            continue
        out[i] = abs(ri) / vi
    return out


def amihud_illiquidity(bars: np.ndarray, win: int = AMIHUD_WIN) -> np.ndarray:
    """
    Amihud (2002) rolling average ILLIQ_i = mean(|r|/V) over win bars.
    Index < win stays NaN; empty/invalid windows → 0.
    """
    if win < 1:
        raise ValueError("amihud win must be >= 1")
    illiq = per_bar_illiq(bars)
    n = len(illiq)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(win - 1, n):
        window = illiq[i - win + 1 : i + 1]
        finite = window[np.isfinite(window)]
        if len(finite) == 0:
            out[i] = 0.0
            continue
        m = float(np.mean(finite))
        if not np.isfinite(m) or m < 0.0:
            out[i] = 0.0
        else:
            out[i] = m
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


def is_amihud_climax(illiq_i: float, mean_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(illiq_i) and np.isfinite(mean_i)):
        return False
    if illiq_i <= EPS or mean_i <= EPS:
        return False
    return float(illiq_i) >= float(climax_mult) * float(mean_i)


def find_amihud_fade(
    illiq: np.ndarray,
    signs: np.ndarray,
    mean_illiq: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search ILLIQ climax in [i-fade_max, i) then require ILLIQ[i] ≤ fade_frac·climax.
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
        if not is_amihud_climax(float(illiq[j]), float(mean_illiq[j]), climax_mult):
            continue
        sj = float(illiq[j])
        if sj > best_s:
            best_s = sj
            best_j = j
    if best_j < 0 or best_s <= EPS:
        return 0, -1
    if not np.isfinite(illiq[i]) or float(illiq[i]) > float(fade_frac) * best_s:
        return 0, -1
    if is_amihud_climax(float(illiq[i]), float(mean_illiq[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def amihud_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "AmihudWith":
        return d
    if mode == "AmihudFade":
        return -d
    return -d  # AmihudBoth prefers Fade


def assert_amihud_illiquidity_htf_geometry() -> None:
    # Handcrafted ILLIQ path: climax then fade
    illiq = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_i = rolling_mean_mag(illiq, look=4)
    side, j = find_amihud_fade(
        illiq, signs, mean_i, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected amihud fade at j=4 sign=+1 got side={side} j={j}")
    if amihud_side(1, "AmihudFade") != -1:
        raise RuntimeError("AmihudFade must fade up-bounce")
    if amihud_side(1, "AmihudWith") != 1:
        raise RuntimeError("AmihudWith must follow up-bounce")
    if amihud_side(1, "AmihudBoth") != -1:
        raise RuntimeError("AmihudBoth prefers fade")
    side2, _ = find_amihud_fade(
        illiq, signs, mean_i, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire amihud fade")
    if not is_amihud_climax(5.0, 2.0, 2.0):
        raise RuntimeError("amihud climax gate broken")
    # Synthetic: large |r| on thin volume → high ILLIQ
    n = 40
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
    px = 100.0
    rng = np.random.default_rng(11)
    for i in range(n):
        bars["time"][i] = i
        shock = 0.05 if i == 25 else float(rng.normal(0.0, 0.002))
        px = px * float(np.exp(shock))
        bars["open"][i] = px
        bars["high"][i] = px * 1.001
        bars["low"][i] = px * 0.999
        bars["close"][i] = px
        bars["tick_volume"][i] = 5.0 if i == 25 else 200.0
    s = amihud_illiquidity(bars, win=12)
    if not np.any(np.isfinite(s) & (s > 0)):
        raise RuntimeError("Amihud ILLIQ must be positive on synthetic")
    # Spike bar must dominate nearby average when included
    if not (np.isfinite(s[25]) and float(s[25]) > float(s[20])):
        raise RuntimeError("thin-volume large |r| must lift Amihud ILLIQ")
    # Literal |r|/V
    pb = per_bar_illiq(bars)
    if not (np.isfinite(pb[25]) and float(pb[25]) > float(pb[24])):
        raise RuntimeError("per-bar illiq must spike on thin volume")
    # Zero volume → 0
    bars2 = bars.copy()
    bars2["tick_volume"][:] = 0.0
    pb2 = per_bar_illiq(bars2)
    finite = pb2[np.isfinite(pb2)]
    if len(finite) and float(np.max(np.abs(finite))) > 1e-15:
        raise RuntimeError("zero volume must yield zero illiq")


def strat_amihud_illiquidity_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "AmihudFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    amihud_win = int(params.get("amihud_win", AMIHUD_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or amihud_win != AMIHUD_WIN:
        raise ValueError("look/fade_max/amihud_win invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    illiq = amihud_illiquidity(bars, win=amihud_win)
    illiq_fill = np.nan_to_num(illiq, nan=0.0)
    mean_i = rolling_mean_mag(illiq_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, amihud_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_amihud_fade(
            illiq, signs, mean_i, e, fade_max, climax_mult, fade_frac
        )
        side = amihud_side(bounce_sign, mode)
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
                reason="AMIHUD_ILLIQUIDITY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_amihud_illiquidity_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_amihud_illiquidity_htf_runners requires w2 or prior bind"
        )
    runners = {"amihud_illiquidity_htf": strat_amihud_illiquidity_htf}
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
    "AMIHUD_WIN",
    "assert_amihud_illiquidity_htf_geometry",
    "bind_wave2_helpers",
    "one_bar_delta",
    "log_returns",
    "per_bar_illiq",
    "amihud_illiquidity",
    "bounce_signs",
    "is_amihud_climax",
    "find_amihud_fade",
    "amihud_side",
    "register_amihud_illiquidity_htf_runners",
    "strat_amihud_illiquidity_htf",
]
