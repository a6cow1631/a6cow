"""
RESEARCH_ONLY — Thick-edge candidate: temp-impact-decay HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ kyle-lambda-proxy-htf — permanent-impact coefficient λ=|ΔP|/|Σs|.
  - ≠ resilience-half-life-htf — HL-range *recovery* after thin-book shock.
  - ≠ depth-replenishment-htf — volume/depth *refill* half-life after thin shock.
  - ≠ quote-slope-htf — depth-proxy level λ=((H−L)/mid)/log1p(V).
  - ≠ pin-ekop / espread-rspread / mrr / huang-stoll / glosten-harris /
    hasbrouck-gibbs / holden-edge / ET / PS / amihud / fht / AR / CS / roll /
    vpin / OFI / absorption / VDE / CDD / SVP / RVOL / body-gap / jump.
  - ≠ MEANREV_STAT OU half-life — paused.

Mechanism (frozen before any cell result) — signed-volume shock → temporary
mid displacement half-life (≠ Kyle permanent λ; ≠ RHL range-HL; ≠ DR volume HL):
  - mid_t = (high+low)/2.
  - s_t = V · (2·CLV − 1) signed volume (CLV order-flow proxy).
  - Signed shock at j: |s_j| ≥ SHOCK_MULT · mean(|s|[j−TID_WIN+1 … j])
    and mean > 0 (SHOCK_MULT=2.0; TID_WIN=24 a priori).
  - Immediate mid displacement: m0=mid[j−1]; δ=mid[j]−m0; require |δ|>ε
    and sign(δ)==sign(s_j) (impact aligned with signed flow).
  - Temporary-impact HL: HL_tid(j)=min{k∈[1…TID_MAX]: |mid[j+k]−m0| ≤ 0.5·|δ|}
    else TID_MAX+1 (TID_MAX H1=12 / H4=6). Long HL = sticky temp impact.
  - Intensity TID_i = mean(completed HL_tid ending in [i−TID_WIN+1 … i])
    (finite≥1; warm → NaN).
  - Direction d = sign(s) at the shock that completed into the fade window.
  - Climax when TID[j] ≥ CLIMAX_MULT · mean(TID[j−LOOK+1 … j]) and TID[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, TID[i] ≤ FADE_FRAC · climax_TID
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TidFade → −d; TidWith → +d; TidBoth → Fade preferred.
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

MODE_NAMES = ("TidFade", "TidWith", "TidBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Temp mid-displacement HL window / max search (≠ Kyle λ; ≠ RHL; ≠ DR).
TID_WIN = 24
TID_MAX_H1 = 12
TID_MAX_H4 = 6
SHOCK_MULT = 2.0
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
            "temp_impact_decay_htf: call bind_wave2_helpers() after bootstrap()"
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


def temp_impact_decay_series(
    bars: np.ndarray,
    win: int = TID_WIN,
    tid_max: int = TID_MAX_H1,
    shock_mult: float = SHOCK_MULT,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal temporary mid-displacement half-life intensity + shock-direction signs.

    Returns
    -------
    intensity : rolling mean of completed temp-impact HL ending at i; warm → NaN
    shock_signs : sign(s) at the signed shock whose HL completed most recently
                  into the window ending at i (0 if none)
    """
    if win < 4:
        raise ValueError("tid win must be >= 4")
    if tid_max < 1:
        raise ValueError("tid_max must be >= 1")

    mid = _mid_series(bars)
    signed, _vol = signed_volume_series(bars)
    n = len(mid)
    hl_at = np.full(n, np.nan, dtype=np.float64)
    sign_at = np.zeros(n, dtype=np.int8)

    abs_s = np.abs(np.nan_to_num(signed, nan=0.0))
    mean_abs_s = rolling_mean_mag(abs_s, win)

    warm_shock = win + 1
    for j in range(warm_shock, n - 1):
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
        # Require impact aligned with signed flow (temp impact of aggressive flow)
        if (delta > 0 and sj <= 0) or (delta < 0 and sj >= 0):
            continue
        half_abs = 0.5 * abs(delta)
        hl = tid_max + 1
        for k in range(1, tid_max + 1):
            ii = j + k
            if ii >= n:
                break
            mi = float(mid[ii])
            if not np.isfinite(mi):
                continue
            if abs(mi - m0) <= half_abs + EPS:
                hl = float(k)
                break
        end_i = j + int(min(hl, tid_max))
        if end_i >= n:
            end_i = n - 1
        # Keep longest HL if multiple shocks end same bar (sticky temp impact)
        prev = hl_at[end_i]
        if (not np.isfinite(prev)) or float(hl) >= float(prev):
            hl_at[end_i] = float(hl)
            sign_at[end_i] = 1 if sj > 0 else -1

    intensity = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + tid_max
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


def is_tid_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_tid_fade(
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
        if not is_tid_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_tid_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def tid_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "TidWith":
        return d
    if mode == "TidFade":
        return -d
    return -d


def assert_temp_impact_decay_htf_geometry() -> None:
    intens = np.array([2.0, 2.0, 2.0, 2.0, 8.0, 2.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_tid_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected tid fade at j=4 sign=+1 got side={side} j={j}")
    if tid_side(1, "TidFade") != -1:
        raise RuntimeError("TidFade must fade up-shock")
    if tid_side(1, "TidWith") != 1:
        raise RuntimeError("TidWith must follow up-shock")
    if tid_side(1, "TidBoth") != -1:
        raise RuntimeError("TidBoth prefers fade")
    side2, _ = find_tid_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire tid fade")
    if not is_tid_climax(8.0, 2.0, 2.0):
        raise RuntimeError("tid climax gate broken")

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
    # Synthetic path: signed-volume shocks with fast vs sticky temp mid decay.
    # Keep volume refill / HL-range roughly constant so path ≠ DR / RHL.
    bars = np.zeros(n, dtype=dtype)
    base = 100.0
    for i in range(n):
        mid = base
        half = 0.10
        vol = 1000.0
        close = base
        # Fast temp-impact decay around i=40: signed buy shock, mid jumps then
        # returns halfway within 2 bars.
        if i == 40:
            mid = base + 1.0
            half = 0.10
            vol = 5000.0
            close = mid + 0.05  # CLV high → positive signed vol
        elif i == 41:
            mid = base + 0.7
            close = mid
        elif i == 42:
            mid = base + 0.4  # |disp|<=0.5 → HL≈2
            close = mid
        # Sticky temp-impact around i=70: mid stays displaced → HL→TID_MAX+1
        if i == 70:
            mid = base - 1.0
            vol = 5000.0
            close = mid - 0.05  # CLV low → negative signed vol
        elif 71 <= i <= 85:
            mid = base - 0.9  # stays far from m0=base → slow HL
            close = mid
            vol = 1000.0
        bars["time"][i] = i
        bars["open"][i] = mid
        bars["high"][i] = mid + half
        bars["low"][i] = mid - half
        bars["close"][i] = close
        bars["tick_volume"][i] = vol

    intens, ssigns = temp_impact_decay_series(
        bars, win=TID_WIN, tid_max=TID_MAX_H1, shock_mult=SHOCK_MULT
    )
    warm = TID_WIN + TID_MAX_H1
    if np.any(np.isfinite(intens[:warm])):
        raise RuntimeError("TID before warm must be NaN")
    fast_region = intens[55:65]
    slow_region = intens[85:95]
    fast_m = float(np.nanmean(fast_region))
    slow_m = float(np.nanmean(slow_region))
    if not (np.isfinite(slow_m) and slow_m > 0):
        raise RuntimeError(f"sticky temp-impact HL must be positive got {slow_m}")
    if np.isfinite(fast_m) and fast_m > 0 and slow_m <= fast_m:
        raise RuntimeError(
            f"sticky HL must exceed fast got slow={slow_m} fast={fast_m}"
        )

    # ≠ depth-replenishment volume refill path
    from a6research.depth_replenishment_htf_strats_v1 import (
        depth_replenishment_series,
    )

    dr, _ = depth_replenishment_series(bars, win=24, dr_max=12)
    lo = warm
    if np.allclose(
        np.nan_to_num(intens[lo:], nan=0.0),
        np.nan_to_num(dr[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TID path must not be identical to depth-replenishment DR path")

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
        raise RuntimeError("TID path must not be identical to resilience RHL path")

    # ≠ quote-slope level λ path
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    qs = quote_slope_intensity(bars, win=24, lag=0)
    if np.allclose(
        np.nan_to_num(intens[lo:], nan=0.0),
        np.nan_to_num(qs[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TID path must not be identical to quote-slope QS path")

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
        raise RuntimeError("TID path must not be identical to Kyle λ path")

    # ≠ Amihud |r|/V
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    ami = amihud_illiquidity(bars, win=12)
    if np.allclose(
        np.nan_to_num(intens[lo:], nan=0.0),
        np.nan_to_num(ami[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TID path must not be identical to Amihud ILLIQ path")


def strat_temp_impact_decay_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "TidFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    tid_win = int(params.get("tid_win", TID_WIN))
    tid_max = int(params.get("tid_max", TID_MAX_H1))
    shock_mult = float(params.get("shock_mult", SHOCK_MULT))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or tid_win != TID_WIN or tid_max < 1:
        raise ValueError("look/fade_max/tid_win/tid_max invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = temp_impact_decay_series(
        bars,
        win=tid_win,
        tid_max=tid_max,
        shock_mult=shock_mult,
    )
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, tid_win + tid_max) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_tid_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = tid_side(bounce_sign, mode)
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
                reason="TEMP_IMPACT_DECAY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_temp_impact_decay_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_temp_impact_decay_htf_runners requires w2 or prior bind"
        )
    runners = {"temp_impact_decay_htf": strat_temp_impact_decay_htf}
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
    "TID_WIN",
    "TID_MAX_H1",
    "TID_MAX_H4",
    "SHOCK_MULT",
    "assert_temp_impact_decay_htf_geometry",
    "bind_wave2_helpers",
    "temp_impact_decay_series",
    "bounce_signs",
    "is_tid_climax",
    "find_tid_fade",
    "tid_side",
    "register_temp_impact_decay_htf_runners",
    "strat_temp_impact_decay_htf",
]
