"""
RESEARCH_ONLY — Thick-edge candidate: resilience-half-life HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ quote-slope-htf — depth-proxy level λ=((H−L)/mid)/log1p(V) (水平 λ).
  - ≠ pin-ekop-htf — EKOP PIN from B/S time-block counts.
  - ≠ espread-rspread-htf — ES−RS adverse-selection mid-horizon.
  - ≠ mrr-htf — Madhavan–Richardson–Roomans unexpected-q |λ|.
  - ≠ huang-stoll / glosten-harris / hasbrouck-gibbs / holden-edge / ET / PS.
  - ≠ amihud-illiquidity-htf — Amihud |r|/V.
  - ≠ fht / abdi-ranaldo / corwin-schultz / roll / vpin / kyle.
  - ≠ OFI / absorption / VDE / CDD / SVP / RVOL / body-gap / jump.
  - ≠ MEANREV_STAT half-life-zscore (OU price HL) — paused; this family is
    HL-range *recovery* half-life after thin-book shock (liquidity resilience).

Mechanism (frozen before any cell result) — thin-book shock → HL-range
recovery half-life (resilience; ≠ quote-slope level λ):
  - mid_t = (H_t + L_t) / 2
  - rel_rng_t = (H_t − L_t) / mid_t
  - vol_t = real_volume if present else tick_volume
  - Thin-book at j: vol_j ≤ THIN_FRAC · mean(vol[j−VOL_WIN+1 … j])
    (THIN_FRAC=0.50; VOL_WIN=RHL_WIN=24 a priori).
  - Shock at j: thin AND rel_rng_j ≥ SHOCK_MULT · mean(rel_rng[j−LOOK+1 … j])
    and rel_rng_j > 0 (SHOCK_MULT=CLIMAX_MULT=2.0 a priori).
  - After shock j with peak R*=rel_rng_j and baseline R0=mean(rel_rng before):
    half_level = R0 + 0.5·(R* − R0)
    HL(j) = min{k∈[1…RHL_MAX]: rel_rng_{j+k} ≤ half_level} else RHL_MAX+1
    (RHL_MAX H1=12 / H4=6 a priori).
  - Intensity RHL_i = mean(completed HL ending in [i−RHL_WIN+1 … i])
    (finite≥1; warm → NaN). Long HL = slow resilience = illiquid.
  - Direction d = sign(Δclose) at shock bar that completed into fade window.
  - Climax when RHL[j] ≥ CLIMAX_MULT · mean(RHL[j−LOOK+1 … j]) and RHL[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, RHL[i] ≤ FADE_FRAC · climax_RHL
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - RhlFade → −d; RhlWith → +d; RhlBoth → Fade preferred.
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

MODE_NAMES = ("RhlFade", "RhlWith", "RhlBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Resilience HL window / max search (≠ quote-slope QS_WIN level-λ; ≠ OU HL).
RHL_WIN = 24
RHL_MAX_H1 = 12
RHL_MAX_H4 = 6
THIN_FRAC = 0.50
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
            "resilience_half_life_htf: call bind_wave2_helpers() after bootstrap()"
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


def _volume_series(bars: np.ndarray) -> np.ndarray:
    if "real_volume" in bars.dtype.names:
        rv = np.asarray(bars["real_volume"], dtype=np.float64)
        if np.nanmax(rv) > EPS:
            return rv
    return np.asarray(bars["tick_volume"], dtype=np.float64)


def per_bar_rel_range(bars: np.ndarray) -> np.ndarray:
    """Relative HL-range: (H−L)/mid."""
    h = np.asarray(bars["high"], dtype=np.float64)
    lo = np.asarray(bars["low"], dtype=np.float64)
    n = len(h)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        hi = float(h[i])
        li = float(lo[i])
        if not (np.isfinite(hi) and np.isfinite(li)):
            continue
        mid = 0.5 * (hi + li)
        if mid <= EPS:
            out[i] = 0.0
            continue
        rel = (hi - li) / mid
        if rel < 0.0 or not np.isfinite(rel):
            out[i] = 0.0
        else:
            out[i] = rel
    return out


def resilience_half_life_series(
    bars: np.ndarray,
    win: int = RHL_WIN,
    rhl_max: int = RHL_MAX_H1,
    look: int = LOOK_H1,
    thin_frac: float = THIN_FRAC,
    shock_mult: float = CLIMAX_MULT,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal resilience half-life intensity + shock-direction signs.

    Returns
    -------
    intensity : rolling mean of completed HL (bars) ending at i; warm → NaN
    shock_signs : sign(Δclose) at the shock bar whose HL completed most recently
                  into the window ending at i (0 if none)
    """
    if win < 4:
        raise ValueError("rhl win must be >= 4")
    if rhl_max < 1:
        raise ValueError("rhl_max must be >= 1")
    if look < 4:
        raise ValueError("look must be >= 4")

    rel = per_bar_rel_range(bars)
    vol = _volume_series(bars)
    dp = one_bar_delta(bars)
    n = len(rel)
    # Per-shock completed HL placed at recovery bar index
    hl_at = np.full(n, np.nan, dtype=np.float64)
    sign_at = np.zeros(n, dtype=np.int8)

    vol_mean = rolling_mean_mag(np.nan_to_num(vol, nan=0.0), win)
    rng_mean = rolling_mean_mag(np.nan_to_num(rel, nan=0.0), look)

    warm_shock = max(win, look) + 1
    for j in range(warm_shock, n - 1):
        vj = float(vol[j])
        rj = float(rel[j])
        vm = float(vol_mean[j])
        rm = float(rng_mean[j])
        if not (np.isfinite(vj) and np.isfinite(rj) and np.isfinite(vm) and np.isfinite(rm)):
            continue
        if vm <= EPS or rm <= EPS or rj <= EPS:
            continue
        if vj > thin_frac * vm:
            continue  # not thin-book
        if rj < shock_mult * rm:
            continue  # not range shock
        # Thin-book HL-range shock at j
        r0 = rm
        half_level = r0 + 0.5 * (rj - r0)
        hl = rhl_max + 1
        for k in range(1, rhl_max + 1):
            ii = j + k
            if ii >= n:
                break
            ri = float(rel[ii])
            if np.isfinite(ri) and ri <= half_level + EPS:
                hl = float(k)
                break
        end_i = j + int(min(hl, rhl_max))
        if end_i >= n:
            end_i = n - 1
        # Keep longest HL if multiple shocks end same bar (slow resilience dominates)
        prev = hl_at[end_i]
        if (not np.isfinite(prev)) or float(hl) >= float(prev):
            hl_at[end_i] = float(hl)
            sj = float(dp[j])
            if np.isfinite(sj) and abs(sj) > EPS:
                sign_at[end_i] = 1 if sj > 0 else -1
            else:
                sign_at[end_i] = 0

    intensity = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + rhl_max
    for i in range(warm, n):
        start = i - win + 1
        window = hl_at[start : i + 1]
        finite = window[np.isfinite(window)]
        if len(finite) == 0:
            intensity[i] = 0.0
            shock_signs[i] = 0
            continue
        m = float(np.mean(finite))
        intensity[i] = m if np.isfinite(m) and m > 0.0 else 0.0
        # Most recent shock sign in window
        s = 0
        for t in range(i, start - 1, -1):
            if int(sign_at[t]) != 0 and np.isfinite(hl_at[t]):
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


def is_rhl_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_rhl_fade(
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
        if not is_rhl_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_rhl_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def rhl_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "RhlWith":
        return d
    if mode == "RhlFade":
        return -d
    return -d


def assert_resilience_half_life_htf_geometry() -> None:
    intens = np.array([2.0, 2.0, 2.0, 2.0, 8.0, 2.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_rhl_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected rhl fade at j=4 sign=+1 got side={side} j={j}")
    if rhl_side(1, "RhlFade") != -1:
        raise RuntimeError("RhlFade must fade up-shock")
    if rhl_side(1, "RhlWith") != 1:
        raise RuntimeError("RhlWith must follow up-shock")
    if rhl_side(1, "RhlBoth") != -1:
        raise RuntimeError("RhlBoth prefers fade")
    side2, _ = find_rhl_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire rhl fade")
    if not is_rhl_climax(8.0, 2.0, 2.0):
        raise RuntimeError("rhl climax gate broken")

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
    mid = 100.0
    # Baseline: moderate range + volume; inject thin-book wide-range shocks
    # that recover quickly → short HL; then slow-recover shocks → long HL.
    bars = np.zeros(n, dtype=dtype)
    for i in range(n):
        half = 0.05
        vol = 1000.0
        close = mid
        # Fast-recovery thin shocks around i=40
        if i == 40:
            half = 1.0
            vol = 50.0
            close = mid + 0.5
        elif 41 <= i <= 42:
            half = 0.08  # recovers within 2 bars
            vol = 800.0
        # Slow-recovery thin shocks around i=70
        if i == 70:
            half = 1.2
            vol = 40.0
            close = mid - 0.5
        elif 71 <= i <= 80:
            # stays elevated → HL hits RHL_MAX+1
            half = 0.9
            vol = 200.0
        bars["time"][i] = i
        bars["open"][i] = mid
        bars["high"][i] = mid + half
        bars["low"][i] = mid - half
        bars["close"][i] = close
        bars["tick_volume"][i] = vol

    intens, ssigns = resilience_half_life_series(
        bars, win=RHL_WIN, rhl_max=RHL_MAX_H1, look=LOOK_H1
    )
    warm = RHL_WIN + RHL_MAX_H1
    if np.any(np.isfinite(intens[:warm])):
        raise RuntimeError("RHL before warm must be NaN")
    # After slow-shock window, mean HL should exceed fast-shock region
    fast_region = intens[55:65]
    slow_region = intens[85:95]
    fast_m = float(np.nanmean(fast_region))
    slow_m = float(np.nanmean(slow_region))
    if not (np.isfinite(slow_m) and slow_m > 0):
        raise RuntimeError(f"slow resilience HL must be positive got {slow_m}")
    if np.isfinite(fast_m) and fast_m > 0 and slow_m <= fast_m:
        raise RuntimeError(
            f"slow-recovery HL must exceed fast got slow={slow_m} fast={fast_m}"
        )

    # ≠ quote-slope level λ path
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    qs = quote_slope_intensity(bars, win=24, lag=0)
    lo = warm
    if np.allclose(
        np.nan_to_num(intens[lo:], nan=0.0),
        np.nan_to_num(qs[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("RHL path must not be identical to quote-slope QS path")

    # ≠ Amihud |r|/V
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    ami = amihud_illiquidity(bars, win=12)
    if np.allclose(
        np.nan_to_num(intens[lo:], nan=0.0),
        np.nan_to_num(ami[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("RHL path must not be identical to Amihud ILLIQ path")

    # ≠ Kyle |ΔP|/|Σs|
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series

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
        raise RuntimeError("RHL path must not be identical to Kyle λ path")


def strat_resilience_half_life_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "RhlFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    rhl_win = int(params.get("rhl_win", RHL_WIN))
    rhl_max = int(params.get("rhl_max", RHL_MAX_H1))
    thin_frac = float(params.get("thin_frac", THIN_FRAC))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or rhl_win != RHL_WIN or rhl_max < 1:
        raise ValueError("look/fade_max/rhl_win/rhl_max invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = resilience_half_life_series(
        bars,
        win=rhl_win,
        rhl_max=rhl_max,
        look=look,
        thin_frac=thin_frac,
        shock_mult=climax_mult,
    )
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, rhl_win + rhl_max) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_rhl_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = rhl_side(bounce_sign, mode)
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
                reason="RESILIENCE_HALF_LIFE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_resilience_half_life_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_resilience_half_life_htf_runners requires w2 or prior bind"
        )
    runners = {"resilience_half_life_htf": strat_resilience_half_life_htf}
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
    "RHL_WIN",
    "RHL_MAX_H1",
    "RHL_MAX_H4",
    "THIN_FRAC",
    "assert_resilience_half_life_htf_geometry",
    "bind_wave2_helpers",
    "resilience_half_life_series",
    "per_bar_rel_range",
    "bounce_signs",
    "is_rhl_climax",
    "find_rhl_fade",
    "rhl_side",
    "register_resilience_half_life_htf_runners",
    "strat_resilience_half_life_htf",
]
