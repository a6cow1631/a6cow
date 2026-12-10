"""
RESEARCH_ONLY — Thick-edge candidate: roll-effective-spread HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ vpin-toxicity-proxy-htf — equal-VOLUME-bucket τ=|Σs|/ΣV climax→fade.
  - ≠ kyle-lambda-proxy-htf — λ=|ΔP|/|Σs| price-impact climax (needs |Σs|).
  - ≠ amihud |r|/V — UNSIGNED return / UNSIGNED volume illiquidity.
  - ≠ absorption-delta-htf — same-bar |s| effort AND compressed range dual gate.
  - ≠ volume-delta-exhaustion-htf — |signed-vol| CLIMAX then FADE (mag on s).
  - ≠ order-flow-imbalance-htf — rolling FIXED-BAR-WINDOW |OFI| LEVEL extreme.
  - ≠ cum-delta-divergence-htf — price HH/LL vs cum_delta path divergence.
  - ≠ signed-volume-persistence-htf — same-sign RUN LENGTH ≥RUN_MIN.
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL intensity.
  - ≠ volume-imbalance-htf — body-gap FILL FADE (no signed vol).
  - ≠ jump/skew/kurtosis / MEANREV_STAT / CROSS_RESIDUAL_ISO / fake leverage

Mechanism (frozen before any cell result) — Roll (1984) serial-cov spread:
  - Δp_t = close[t] − close[t−1].
  - COV_WIN=12: γ₁[i] = Cov(Δp_j, Δp_{j−1}) over j∈[i−COV_WIN+1 … i]
    (need ≥COV_WIN lag-1 pairs; a priori; ≠ Kyle IMPACT_WIN=4).
  - Effective spread S_i = 2·√max(−γ₁[i], 0); γ₁≥0 → S=0 (undefined Roll).
  - Direction d = sign(Δp) at climax bar (bid-ask bounce / last tick; ≠ VPIN sign(Σs)).
  - Climax when S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j]) and S[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, S[i] ≤ FADE_FRAC · climax_S
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - RollFade → −d; RollWith → +d; RollBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
  - ≠ Kyle: no |Σs| in measure; pure price serial covariance.
  - ≠ VPIN: no volume buckets / toxicity τ.
  - ≠ amihud: no /V; climax on Roll S not |r|/V.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("RollFade", "RollWith", "RollBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
COV_WIN = 12  # lag-1 pairs in rolling cov; ≠ Kyle IMPACT_WIN=4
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
            "roll_effective_spread_htf: call bind_wave2_helpers() after bootstrap()"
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
    """Δp_t = close[t] − close[t−1]; NaN at t=0."""
    close = bars["close"].astype(np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(close[i])
        b = float(close[i - 1])
        if np.isfinite(a) and np.isfinite(b):
            out[i] = a - b
    return out


def roll_serial_cov(dp: np.ndarray, cov_win: int) -> np.ndarray:
    """
    Rolling lag-1 covariance of price changes over cov_win pairs ending at i.
    γ₁[i] = Cov(Δp_j, Δp_{j−1}) for j = i−cov_win+1 … i (inclusive), requiring
    finite Δp at j and j−1. Returns NaN until warm.
    """
    n = len(dp)
    out = np.full(n, np.nan, dtype=np.float64)
    w = max(int(cov_win), 2)
    for i in range(n):
        # Need pairs (dp[j], dp[j-1]) for j in [i-w+1, i]
        j0 = i - w + 1
        if j0 < 1:
            continue
        xs: List[float] = []
        ys: List[float] = []
        for j in range(j0, i + 1):
            x = float(dp[j])
            y = float(dp[j - 1])
            if np.isfinite(x) and np.isfinite(y):
                xs.append(x)
                ys.append(y)
        m = len(xs)
        if m < max(w // 2, 4):
            continue
        mx = sum(xs) / m
        my = sum(ys) / m
        cov = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / m
        out[i] = float(cov)
    return out


def roll_effective_spread(gamma1: np.ndarray) -> np.ndarray:
    """S = 2·√max(−γ₁, 0); γ₁≥0 or non-finite → 0 / NaN→NaN preserved as 0 for climax mag."""
    n = len(gamma1)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        g = float(gamma1[i])
        if not np.isfinite(g):
            continue
        if g >= 0.0:
            out[i] = 0.0
        else:
            out[i] = 2.0 * float(np.sqrt(-g))
    return out


def bounce_signs(dp: np.ndarray) -> np.ndarray:
    """sign(Δp) for Roll bounce direction at bar."""
    out = np.zeros(len(dp), dtype=np.int8)
    for i, v in enumerate(dp):
        if not np.isfinite(v) or abs(float(v)) <= EPS:
            out[i] = 0
        elif float(v) > 0:
            out[i] = 1
        else:
            out[i] = -1
    return out


def is_roll_climax(s_i: float, mean_s_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(s_i) and np.isfinite(mean_s_i)):
        return False
    if s_i <= EPS or mean_s_i <= EPS:
        return False
    return float(s_i) >= float(climax_mult) * float(mean_s_i)


def find_roll_fade(
    spread: np.ndarray,
    signs: np.ndarray,
    mean_s: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search S climax in [i-fade_max, i) then require S[i] ≤ fade_frac·climax_S.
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
        if not is_roll_climax(float(spread[j]), float(mean_s[j]), climax_mult):
            continue
        sj = float(spread[j])
        if sj > best_s:
            best_s = sj
            best_j = j
    if best_j < 0 or best_s <= EPS:
        return 0, -1
    if not np.isfinite(spread[i]) or float(spread[i]) > float(fade_frac) * best_s:
        return 0, -1
    if is_roll_climax(float(spread[i]), float(mean_s[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def roll_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "RollWith":
        return d
    if mode == "RollFade":
        return -d
    return -d  # RollBoth prefers Fade


def assert_roll_effective_spread_htf_geometry() -> None:
    # Handcrafted S path: climax then fade
    spread = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_s = rolling_mean_mag(spread, look=4)
    side, j = find_roll_fade(
        spread, signs, mean_s, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected roll fade at j=4 sign=+1 got side={side} j={j}")
    if roll_side(1, "RollFade") != -1:
        raise RuntimeError("RollFade must fade up-bounce")
    if roll_side(1, "RollWith") != 1:
        raise RuntimeError("RollWith must follow up-bounce")
    if roll_side(1, "RollBoth") != -1:
        raise RuntimeError("RollBoth prefers fade")
    side2, _ = find_roll_fade(
        spread, signs, mean_s, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire roll fade")
    if not is_roll_climax(5.0, 2.0, 2.0):
        raise RuntimeError("roll climax gate broken")
    # Literal Roll S = 2√(−γ) when γ<0
    g = np.array([np.nan, -4.0, 1.0], dtype=np.float64)
    s = roll_effective_spread(g)
    if not np.isfinite(s[1]) or abs(s[1] - 4.0) > 1e-9:
        raise RuntimeError("roll S must be 2√(−γ) for γ=-4 → 4")
    if abs(float(s[2])) > 1e-12:
        raise RuntimeError("γ≥0 must yield S=0")
    # Serial cov on alternating bounce → negative γ
    # +1,-1,+1,-1,… → lag-1 products mostly −1
    dp_alt = np.array(
        [np.nan, 1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0, -1.0],
        dtype=np.float64,
    )
    g2 = roll_serial_cov(dp_alt, cov_win=8)
    if not np.isfinite(g2[-1]) or g2[-1] >= 0:
        raise RuntimeError(f"alternating Δp must yield negative Roll cov got {g2[-1]}")
    s2 = roll_effective_spread(g2)
    if not (np.isfinite(s2[-1]) and s2[-1] > 0):
        raise RuntimeError("Roll S must be positive on bounce series")


def strat_roll_effective_spread_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "RollFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    cov_win = int(params.get("cov_win", COV_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or cov_win < 4:
        raise ValueError("look/fade_max/cov_win invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    gamma1 = roll_serial_cov(dp, cov_win)
    spread = roll_effective_spread(gamma1)
    spread_fill = np.nan_to_num(spread, nan=0.0)
    mean_s = rolling_mean_mag(spread_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, cov_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_roll_fade(
            spread, signs, mean_s, e, fade_max, climax_mult, fade_frac
        )
        side = roll_side(bounce_sign, mode)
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
                reason="ROLL_EFFECTIVE_SPREAD_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_roll_effective_spread_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_roll_effective_spread_htf_runners requires w2 or prior bind"
        )
    runners = {"roll_effective_spread_htf": strat_roll_effective_spread_htf}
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
    "COV_WIN",
    "assert_roll_effective_spread_htf_geometry",
    "bind_wave2_helpers",
    "one_bar_delta",
    "roll_serial_cov",
    "roll_effective_spread",
    "bounce_signs",
    "is_roll_climax",
    "find_roll_fade",
    "roll_side",
    "register_roll_effective_spread_htf_runners",
    "strat_roll_effective_spread_htf",
]
