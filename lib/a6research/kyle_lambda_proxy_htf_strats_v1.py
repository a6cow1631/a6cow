"""
RESEARCH_ONLY — Thick-edge candidate: kyle-lambda-proxy HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ absorption-delta-htf — same-bar |s| effort AND compressed range dual gate.
  - ≠ volume-delta-exhaustion-htf — |signed-vol| CLIMAX then FADE (mag on s).
  - ≠ amihud |r|/V — UNSIGNED return / UNSIGNED volume illiquidity.
  - ≠ signed-volume-persistence-htf — same-sign RUN LENGTH ≥RUN_MIN.
  - ≠ order-flow-imbalance-htf — rolling |OFI| LEVEL extreme.
  - ≠ cum-delta-divergence-htf — price HH/LL vs cum_delta path divergence.
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL intensity.
  - ≠ volume-imbalance-htf — body-gap FILL FADE (no signed vol).
  - ≠ jump/skew/kurtosis / MEANREV_STAT / CROSS_RESIDUAL_ISO / fake leverage

Mechanism (frozen before any cell result):
  - Per-bar signed volume s = V·(2·CLV−1).
  - IMPACT_WIN=4: ΔP_i = close[i]−close[i−W]; Σs_i = sum(s[i−W+1…i]); λ_i = |ΔP_i|/max(|Σs_i|,eps).
  - Climax when λ[j] ≥ CLIMAX_MULT · mean(λ[j−LOOK+1 … j]) and λ[j] > 0
    (LOOK locked H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, λ[i] ≤ FADE_FRAC · climax_λ
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - Direction d = sign(ΔP) at climax bar (impact direction; ≠ sign(s) alone).
  - KyleFade → −d; KyleWith → +d; KyleBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
  - ≠ amihud: denominator is |Σs| (signed order-flow sum), not unsigned V.
  - ≠ VDE: climax is on λ=|ΔP|/|Σs|, not on |s| magnitude.
  - ≠ absorption: temporal λ climax→fade, not same-bar effort∧compress.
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

MODE_NAMES = ("KyleFade", "KyleWith", "KyleBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
IMPACT_WIN = 4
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
            "kyle_lambda_proxy_htf: call bind_wave2_helpers() after bootstrap()"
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


def window_price_delta(bars: np.ndarray, win: int) -> np.ndarray:
    """ΔP_i = close[i] − close[i−win] (NaN until warm)."""
    close = bars["close"].astype(np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    if win < 1:
        return out
    for i in range(win, n):
        a = float(close[i])
        b = float(close[i - win])
        if np.isfinite(a) and np.isfinite(b):
            out[i] = a - b
    return out


def window_sum_signed(signed: np.ndarray, win: int) -> np.ndarray:
    """Σs over [i−win+1 … i]."""
    n = len(signed)
    out = np.full(n, np.nan, dtype=np.float64)
    if win < 1:
        return out
    s = np.nan_to_num(signed.astype(np.float64), nan=0.0)
    csum = np.cumsum(s)
    for i in range(n):
        if i + 1 < win:
            continue
        j0 = i - win + 1
        out[i] = float(csum[i] - (csum[j0 - 1] if j0 > 0 else 0.0))
    return out


def kyle_lambda_series(dp: np.ndarray, sum_s: np.ndarray) -> np.ndarray:
    """λ = |ΔP| / |Σs|; NaN when |Σs|≈0 or inputs non-finite."""
    n = len(dp)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        d = float(dp[i])
        s = float(sum_s[i])
        if not (np.isfinite(d) and np.isfinite(s)):
            continue
        as_ = abs(s)
        if as_ <= EPS:
            continue
        out[i] = abs(d) / as_
    return out


def impact_signs(dp: np.ndarray) -> np.ndarray:
    out = np.zeros(len(dp), dtype=np.int8)
    for i, v in enumerate(dp):
        if not np.isfinite(v) or abs(float(v)) <= EPS:
            out[i] = 0
        elif float(v) > 0:
            out[i] = 1
        else:
            out[i] = -1
    return out


def is_lambda_climax(lam_i: float, mean_lam_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam_i)):
        return False
    if lam_i <= EPS or mean_lam_i <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam_i)


def find_kyle_fade(
    lam: np.ndarray,
    signs: np.ndarray,
    mean_lam: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search λ climax in [i-fade_max, i) then require lam[i] ≤ fade_frac·climax_λ.
    Returns (impact_sign_at_climax, climax_index) or (0, -1).
    """
    if i < 1 or fade_max < 1:
        return 0, -1
    lo = max(0, i - fade_max)
    best_j = -1
    best_lam = -1.0
    for j in range(lo, i):
        if int(signs[j]) == 0:
            continue
        if not is_lambda_climax(float(lam[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(lam[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(lam[i]) or float(lam[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_lambda_climax(float(lam[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def kyle_side(impact_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if impact_sign not in (-1, 1):
        return 0
    d = int(impact_sign)
    if mode == "KyleWith":
        return d
    if mode == "KyleFade":
        return -d
    return -d  # KyleBoth prefers Fade


def assert_kyle_lambda_proxy_htf_geometry() -> None:
    # Synthetic λ path: climax then fade (windowed |ΔP|/|Σs| already reduced to arrays)
    lam = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = impact_signs(dp)
    mean_lam = rolling_mean_mag(lam, look=4)
    side, j = find_kyle_fade(
        lam, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected kyle fade at j=4 sign=+1 got side={side} j={j}")
    if kyle_side(1, "KyleFade") != -1:
        raise RuntimeError("KyleFade must fade buy impact")
    if kyle_side(1, "KyleWith") != 1:
        raise RuntimeError("KyleWith must follow buy impact")
    if kyle_side(1, "KyleBoth") != -1:
        raise RuntimeError("KyleBoth prefers fade")
    side2, _ = find_kyle_fade(
        lam, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire kyle fade")
    if not is_lambda_climax(5.0, 2.0, 2.0):
        raise RuntimeError("lambda climax gate broken")
    # |ΔP|/|Σs| literal
    lam2 = kyle_lambda_series(
        np.array([np.nan, 2.0], dtype=np.float64),
        np.array([np.nan, 0.5], dtype=np.float64),
    )
    if not np.isfinite(lam2[1]) or abs(lam2[1] - 4.0) > 1e-9:
        raise RuntimeError("kyle λ must be |ΔP|/|Σs|")
    # Window helpers sanity
    class _B:
        pass
    # signed sum of 4 ones = 4
    ss = window_sum_signed(np.ones(6, dtype=np.float64), win=4)
    if abs(float(ss[3]) - 4.0) > 1e-9:
        raise RuntimeError("window_sum_signed broken")


def strat_kyle_lambda_proxy_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "KyleFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1:
        raise ValueError("look/fade_max invalid")

    atr = _atr(bars, atr_len)
    signed, _vol = signed_volume_series(bars)
    impact_win = int(params.get("impact_win", IMPACT_WIN))
    if impact_win < 1:
        raise ValueError("impact_win invalid")
    dp = window_price_delta(bars, impact_win)
    sum_s = window_sum_signed(signed, impact_win)
    lam = kyle_lambda_series(dp, sum_s)
    lam_fill = np.nan_to_num(lam, nan=0.0)
    mean_lam = rolling_mean_mag(lam_fill, look)
    signs = impact_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, impact_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        impact_sign, _j = find_kyle_fade(
            lam, signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = kyle_side(impact_sign, mode)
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
                reason="KYLE_LAMBDA_PROXY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_kyle_lambda_proxy_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_kyle_lambda_proxy_htf_runners requires w2 or prior bind"
        )
    runners = {"kyle_lambda_proxy_htf": strat_kyle_lambda_proxy_htf}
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
    "IMPACT_WIN",
    "assert_kyle_lambda_proxy_htf_geometry",
    "bind_wave2_helpers",
    "window_price_delta",
    "window_sum_signed",
    "kyle_lambda_series",
    "impact_signs",
    "is_lambda_climax",
    "find_kyle_fade",
    "kyle_side",
    "register_kyle_lambda_proxy_htf_runners",
    "strat_kyle_lambda_proxy_htf",
]
