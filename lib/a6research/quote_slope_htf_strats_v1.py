"""
RESEARCH_ONLY — Thick-edge candidate: quote-slope HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ pin-ekop-htf — EKOP PIN from B/S time-block counts αμ/(αμ+2ε).
  - ≠ espread-rspread-htf — ES−RS |ES−RS| adverse-selection mid-horizon.
  - ≠ mrr-htf — Madhavan–Richardson–Roomans (1997) unexpected-q |λ|.
  - ≠ huang-stoll-htf — HS (1997) three-way φ/θ/IH.
  - ≠ glosten-harris-htf — GH (1988) λ/ψ on continuous s + Δq.
  - ≠ hasbrouck-gibbs-htf — Hasbrouck (2009) Gibbs latent q MCMC.
  - ≠ holden-edge-htf — Holden (2009) EDGE two-moment GMM.
  - ≠ effective-tick-htf — Effective Tick clustering F1–F8.
  - ≠ pastor-stambaugh-liquidity-htf — PS (2003) γ.
  - ≠ amihud-illiquidity-htf — Amihud (2002) |r|/V (close-return, not HL-range).
  - ≠ fht-zero-return-spread-htf — FHT (2017) z×σ.
  - ≠ abdi-ranaldo-spread-htf — Abdi–Ranaldo mid-range S.
  - ≠ corwin-schultz-spread-htf — Corwin–Schultz two-bar HL.
  - ≠ roll-effective-spread-htf — Roll serial-cov S.
  - ≠ vpin-toxicity-proxy-htf — equal-VOLUME-bucket τ.
  - ≠ kyle-lambda-proxy-htf — λ=|ΔP|/|Σs|.
  - ≠ order-flow-imbalance-htf — rolling FIXED-BAR |OFI| LEVEL (continuous Σs).
  - ≠ absorption / VDE / CDD / SVP / RVOL / body-gap / jump / MEANREV / ISO

Mechanism (frozen before any cell result) — depth-proxy quote slope /
HL-range vs volume elasticity (≠ Amihud |r|/V; ≠ Kyle |ΔP|/|Σs|):
  - mid_t = (H_t + L_t) / 2
  - rel_rng_t = (H_t − L_t) / mid_t          # relative quote range
  - logv_t = log1p(V_t)                      # volume depth proxy
  - λ_t = rel_rng_t / max(logv_t, ε)         # per-bar quote-slope proxy
  - Window QS_WIN=24; contemporaneous QS_LAG=0 (a priori; ≠ PS lag γ)
  - QS_i = mean(λ) over [i−WIN+1 … i] (finite≥1; warm → NaN)
  - Direction d = sign(Δclose) at climax bar.
  - Climax when QS[j] ≥ CLIMAX_MULT · mean(QS[j−LOOK+1 … j]) and QS[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade: within FADE_MAX, QS[i] ≤ FADE_FRAC · climax_QS
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - QsFade → −d; QsWith → +d; QsBoth → Fade preferred.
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

MODE_NAMES = ("QsFade", "QsWith", "QsBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Quote-slope window / lag (≠ Amihud WIN identity; ≠ Kyle |Σs|; ≠ PIN blocks).
QS_WIN = 24
QS_LAG = 0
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
            "quote_slope_htf: call bind_wave2_helpers() after bootstrap()"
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


def per_bar_quote_slope(bars: np.ndarray) -> np.ndarray:
    """
    Per-bar depth-proxy quote slope:
      λ = ((H−L)/mid) / max(log1p(V), ε)
    """
    h = np.asarray(bars["high"], dtype=np.float64)
    lo = np.asarray(bars["low"], dtype=np.float64)
    vol = _volume_series(bars)
    n = len(h)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        hi = float(h[i])
        li = float(lo[i])
        vi = float(vol[i])
        if not (np.isfinite(hi) and np.isfinite(li) and np.isfinite(vi)):
            continue
        mid = 0.5 * (hi + li)
        if mid <= EPS:
            out[i] = 0.0
            continue
        rel = (hi - li) / mid
        if rel < 0.0 or not np.isfinite(rel):
            out[i] = 0.0
            continue
        logv = float(np.log1p(max(vi, 0.0)))
        if logv <= EPS:
            out[i] = 0.0
            continue
        out[i] = rel / logv
    return out


def quote_slope_intensity(
    bars: np.ndarray, win: int = QS_WIN, lag: int = QS_LAG
) -> np.ndarray:
    """
    Causal rolling mean quote-slope proxy ending at i (optional lag≥0).
    Index < win+lag → NaN; invalid → 0.
    """
    if win < 4:
        raise ValueError("qs win must be >= 4")
    if lag < 0:
        raise ValueError("qs lag must be >= 0")
    lam = per_bar_quote_slope(bars)
    n = len(lam)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + lag
    for i in range(warm, n):
        end = i - lag
        start = end - win + 1
        if start < 0:
            continue
        window = lam[start : end + 1]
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
    out = np.zeros(len(dp), dtype=np.int8)
    for i, v in enumerate(dp):
        if not np.isfinite(v) or abs(float(v)) <= EPS:
            out[i] = 0
        elif float(v) > 0:
            out[i] = 1
        else:
            out[i] = -1
    return out


def is_qs_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_qs_fade(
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
        if not is_qs_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_qs_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def qs_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "QsWith":
        return d
    if mode == "QsFade":
        return -d
    return -d


def assert_quote_slope_htf_geometry() -> None:
    intens = np.array([0.1, 0.1, 0.1, 0.1, 0.5, 0.15], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_qs_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected qs fade at j=4 sign=+1 got side={side} j={j}")
    if qs_side(1, "QsFade") != -1:
        raise RuntimeError("QsFade must fade up-bounce")
    if qs_side(1, "QsWith") != 1:
        raise RuntimeError("QsWith must follow up-bounce")
    if qs_side(1, "QsBoth") != -1:
        raise RuntimeError("QsBoth prefers fade")
    side2, _ = find_qs_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire qs fade")
    if not is_qs_climax(0.5, 0.2, 2.0):
        raise RuntimeError("qs climax gate broken")

    n = 96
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
    # Thick book: tiny range, large volume → low QS
    bars_thick = np.zeros(n, dtype=dtype)
    mid = 100.0
    for i in range(n):
        half = 0.01
        bars_thick["time"][i] = i
        bars_thick["open"][i] = mid
        bars_thick["high"][i] = mid + half
        bars_thick["low"][i] = mid - half
        bars_thick["close"][i] = mid
        bars_thick["tick_volume"][i] = 10_000.0
    qs_thick = quote_slope_intensity(bars_thick, win=QS_WIN, lag=QS_LAG)
    warm = QS_WIN + QS_LAG
    if np.any(np.isfinite(qs_thick[:warm])):
        raise RuntimeError("QS before warm must be NaN")
    thick_m = float(np.nanmean(qs_thick[warm:]))
    if thick_m <= 0.0:
        raise RuntimeError("thick-book QS must be positive")

    # Thin book: wide range, tiny volume → high QS
    bars_thin = np.zeros(n, dtype=dtype)
    for i in range(n):
        half = 1.0
        bars_thin["time"][i] = i
        bars_thin["open"][i] = mid
        bars_thin["high"][i] = mid + half
        bars_thin["low"][i] = mid - half
        bars_thin["close"][i] = mid + 0.2
        bars_thin["tick_volume"][i] = 5.0
    qs_thin = quote_slope_intensity(bars_thin, win=QS_WIN, lag=QS_LAG)
    thin_m = float(np.nanmean(qs_thin[warm:]))
    if thin_m <= thick_m * 5.0:
        raise RuntimeError(
            f"thin-book QS must dominate thick got thin={thin_m} thick={thick_m}"
        )

    # ≠ Amihud |r|/V path (close-return illiquidity)
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    ami = amihud_illiquidity(bars_thin, win=12)
    ami_w = 12
    lo = max(warm, ami_w)
    if np.allclose(
        np.nan_to_num(qs_thin[lo:], nan=0.0),
        np.nan_to_num(ami[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("QS path must not be identical to Amihud ILLIQ path")

    # ≠ Kyle |ΔP|/|Σs|
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series

    s, _v = signed_volume_series(bars_thin)
    dp_w = window_price_delta(bars_thin, win=12)
    sum_s = window_sum_signed(s, win=12)
    kyle = kyle_lambda_series(dp_w, sum_s)
    if np.allclose(
        np.nan_to_num(qs_thin[lo:], nan=0.0),
        np.nan_to_num(kyle[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("QS path must not be identical to Kyle λ path")

    # ≠ PIN B/S counts
    from a6research.pin_ekop_htf_strats_v1 import pin_ekop_intensity

    pin = pin_ekop_intensity(bars_thin, win=24, block=4)
    pin_w = 24
    lo2 = max(warm, pin_w)
    if np.allclose(
        np.nan_to_num(qs_thin[lo2:], nan=0.0),
        np.nan_to_num(pin[lo2:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("QS path must not be identical to PIN path")


def strat_quote_slope_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "QsFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    qs_win = int(params.get("qs_win", QS_WIN))
    qs_lag = int(params.get("qs_lag", QS_LAG))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or qs_win != QS_WIN or qs_lag != QS_LAG:
        raise ValueError("look/fade_max/qs_win/qs_lag invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    intensity = quote_slope_intensity(bars, win=qs_win, lag=qs_lag)
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, qs_win + qs_lag) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_qs_fade(
            intensity, signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = qs_side(bounce_sign, mode)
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
                reason="QUOTE_SLOPE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_quote_slope_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_quote_slope_htf_runners requires w2 or prior bind"
        )
    runners = {"quote_slope_htf": strat_quote_slope_htf}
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
    "QS_WIN",
    "QS_LAG",
    "assert_quote_slope_htf_geometry",
    "bind_wave2_helpers",
    "quote_slope_intensity",
    "per_bar_quote_slope",
    "bounce_signs",
    "is_qs_climax",
    "find_qs_fade",
    "qs_side",
    "register_quote_slope_htf_runners",
    "strat_quote_slope_htf",
]
