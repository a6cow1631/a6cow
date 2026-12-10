"""
RESEARCH_ONLY — Thick-edge candidate: effective-spread-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ effective-spread-return-crosscorr — δ × |r| (quote-sign lattice).
  - ≠ signed-quote-revision-return-crosscorr — δ × signed r.
  - ≠ QAARC/QARC/QRIARC/QRIRC; ≠ QAR/QRI; ≠ TARC/TAARC.
  - ≠ espread-rspread-htf — ES−RS *intensity* climax→fade (not crosscorr with r).
  - ≠ roll-effective-spread-htf — Roll (1984) serial-cov S only.
  - ≠ amihud-illiquidity-htf — |r|/V ILLIQ average.
  - ≠ Corwin–Schultz / Abdi–Ranaldo / FHT / EDGE / Effective Tick level S.
  - Ban reopening κ/ι/δ × r/|r| quote isomorphic cells; ≠ paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of S and r:
  - mid M_t = (high+low)/2; close P_t = C_t.
  - Relative effective spread S_t = 2·|P_t − M_t| / max(|M_t|,ε)
    (OHLC effective-spread proxy; ≠ ES−RS; ≠ Roll cov; ≠ Amihud).
  - Signed mid return r_t = (M_t − M_{t−1}) / M_{t−1} (0 if invalid).
  - Rolling centered lag-1 cross-corr over ESRC_WIN (a priori = 24):
      ρ = mean((S[k]−μ_S)(r[k−1]−μ_r))
          / sqrt(mean((S−μ_S)²)·mean((r−μ_r)²))
    Warm → NaN. Soft-clamp ≈[−1,1].
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j]).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|.
  - EsrcFade → −d; EsrcWith → +d; EsrcBoth → Fade preferred.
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

MODE_NAMES = ("EsrcFade", "EsrcWith", "EsrcBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Relative-effective-spread×signed-return lag-1 crosscorr window.
ESRC_WIN = 24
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
            "effective_spread_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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



def _volume_series(bars: np.ndarray) -> np.ndarray:
    if "tick_volume" in bars.dtype.names:
        v = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        v = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        raise ValueError("bars missing tick_volume/real_volume")
    return np.nan_to_num(v, nan=0.0)


def effective_spread_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ESRC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of relative effective spread S and signed r.

    S[i] = 2·|C[i] − M[i]| / max(|M[i]|,ε)
    r[i] = (M[i] − M[i−1]) / M[i−1]

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("esrc win must be >= 4")

    mid = _mid_series(bars)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(mid)
    spread = np.zeros(n, dtype=np.float64)
    ret = np.zeros(n, dtype=np.float64)
    for i in range(n):
        m1 = float(mid[i])
        c1 = float(close[i])
        if not (np.isfinite(m1) and np.isfinite(c1)) or abs(m1) <= EPS:
            spread[i] = 0.0
        else:
            s = 2.0 * abs(c1 - m1) / abs(m1)
            spread[i] = float(s) if np.isfinite(s) else 0.0
        if i == 0:
            ret[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            ret[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        ret[i] = float(rr) if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        sw = spread[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(ret[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            aa = float(sw[j]) - mu_s
            bb = float(ret[i - win + j]) - mu_r
            num += aa * bb
            den_s += aa * aa
            den_r += bb * bb
        den = (den_s * den_r) ** 0.5
        if den <= EPS:
            rr = 0.0
        else:
            rr = float(num / den)
            if not np.isfinite(rr):
                rr = 0.0
            if rr > 1.0:
                rr = 1.0
            elif rr < -1.0:
                rr = -1.0
        rho[i] = rr
        if abs(rr) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if rr > 0 else -1
    return rho, shock_signs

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


def is_esrc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_esrc_fade(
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
        if not is_esrc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_esrc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def esrc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "EsrcWith":
        return d
    if mode == "EsrcFade":
        return -d
    return -d


def assert_effective_spread_return_crosscorr_htf_geometry() -> None:

    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_esrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected esrc fade at j=4 sign=+1 got side={side} j={j}")
    if esrc_side(1, "EsrcFade") != -1:
        raise RuntimeError(
            "EsrcFade must fade high effective-spread-return-crosscorr regime"
        )
    if esrc_side(1, "EsrcWith") != 1:
        raise RuntimeError(
            "EsrcWith must follow high effective-spread-return-crosscorr regime"
        )
    if esrc_side(1, "EsrcBoth") != -1:
        raise RuntimeError("EsrcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_esrc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg esrc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_esrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+esrc climax must fire")
    if not is_esrc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-esrc climax must fire on |rho|")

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
    base = 100.0
    half = 0.05

    # Structured: large relative ES co-moves with same-bar mid moves (then lag-1)
    # Alternate wide-close-off-mid with directional mid steps.
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        step = 0.6 if (i % 2) == 0 else -0.05
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        # Widen HL and park close near high when step large → large S
        hw = half * (8.0 if abs(step) > 0.2 else 1.0)
        bars_hi["high"][i] = level + hw
        bars_hi["low"][i] = level - hw
        bars_hi["close"][i] = level + hw * 0.95 if step > 0 else level - hw * 0.95
        bars_hi["tick_volume"][i] = 100.0

    rho_hi, _ = effective_spread_return_crosscorr_series(bars_hi, win=ESRC_WIN)
    warm = ESRC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("ESRC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.03):
        raise RuntimeError(f"ESRC hi |rho| must be >0.03 got {hi_abs}")

    # Block mid moves with constant relative ES (close≈mid)
    bars_alt = np.zeros(n, dtype=dtype)
    level_alt = float(base)
    for i in range(n):
        step = 0.4 if (i % 8) < 4 else -0.4
        level_alt = level_alt + step
        bars_alt["time"][i] = i
        bars_alt["open"][i] = level_alt
        bars_alt["high"][i] = level_alt + half
        bars_alt["low"][i] = level_alt - half
        bars_alt["close"][i] = level_alt  # S≈0
        bars_alt["tick_volume"][i] = 100.0

    rho_alt, _ = effective_spread_return_crosscorr_series(bars_alt, win=ESRC_WIN)
    lo = warm
    esrc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(esrc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("ESRC must stay in [-1,1]")
    # S≈0 → rho≈0
    if float(np.nanmean(np.abs(rho_alt[warm:]))) > 0.08:
        raise RuntimeError("ESRC on near-zero S path must be near-zero")

    from a6research.signed_quote_revision_abs_return_crosscorr_htf_strats_v1 import (
        signed_quote_revision_abs_return_crosscorr_series,
    )
    from a6research.signed_quote_revision_return_crosscorr_htf_strats_v1 import (
        signed_quote_revision_return_crosscorr_series,
    )
    from a6research.quote_arrival_abs_return_crosscorr_htf_strats_v1 import (
        quote_arrival_abs_return_crosscorr_series,
    )
    from a6research.espread_rspread_htf_strats_v1 import espread_rspread_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity
    from a6research.roll_effective_spread_htf_strats_v1 import (
        one_bar_delta,
        roll_effective_spread,
        roll_serial_cov,
    )

    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)

    # ≠ SQARC / SQRC: on S≈0 path ESRC≈0 while quote-sign×return still structures
    sqarc_alt, _ = signed_quote_revision_abs_return_crosscorr_series(
        bars_alt, win=24, rev_floor=1e-5
    )
    sqrc_alt, _ = signed_quote_revision_return_crosscorr_series(
        bars_alt, win=24, rev_floor=1e-5
    )
    for name, ser in (("SQARC", sqarc_alt), ("SQRC", sqrc_alt)):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(esrc_alt_v, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"ESRC path must not equal {name} path")
        if float(np.max(np.abs(esrc_alt_v - other))) < 0.05:
            raise RuntimeError(f"ESRC must diverge from {name} on S≈0 path")

    # Also ≠ SQARC on high-S path (not identical series)
    sqarc_hi, _ = signed_quote_revision_abs_return_crosscorr_series(
        bars_hi, win=24, rev_floor=1e-5
    )
    other_hi = np.nan_to_num(sqarc_hi[lo:], nan=0.0)
    if np.allclose(ah, other_hi, rtol=1e-6, atol=1e-9):
        raise RuntimeError("ESRC path must not equal SQARC path on hi-S")

    qaarc_hi, _ = quote_arrival_abs_return_crosscorr_series(
        bars_hi, win=24, rev_floor=1e-5
    )
    other_q = np.nan_to_num(qaarc_hi[lo:], nan=0.0)
    if np.allclose(ah, other_q, rtol=1e-6, atol=1e-9):
        raise RuntimeError("ESRC path must not equal QAARC path")

    # ≠ ES−RS intensity (level, not crosscorr)
    ers = espread_rspread_intensity(bars_hi, win=24, tau=1)
    ers_v = np.nan_to_num(ers[lo:], nan=0.0)
    if np.allclose(ah, ers_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("ESRC path must not equal ES-RS intensity path")

    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("ESRC path must not equal Amihud path")

    dp = one_bar_delta(bars_hi)
    g = roll_serial_cov(dp, cov_win=12)
    roll_s = roll_effective_spread(g)
    if np.allclose(ah, np.nan_to_num(roll_s[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("ESRC path must not equal Roll path")

    # Flat mid + varying S → ESRC near-zero (no return co-movement)
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        hw = half * (1.0 + (i % 5))
        bars_flat["high"][i] = base + hw
        bars_flat["low"][i] = base - hw
        bars_flat["close"][i] = base + hw * (0.9 if (i % 2) == 0 else -0.9)
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = effective_spread_return_crosscorr_series(bars_flat, win=ESRC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("ESRC on flat-mid path must be weak")


def strat_effective_spread_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "EsrcFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    esrc_win = int(params.get("esrc_win", ESRC_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or esrc_win != ESRC_WIN:
        raise ValueError("look/fade_max/esrc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = effective_spread_return_crosscorr_series(
        bars, win=esrc_win
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, esrc_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_esrc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = esrc_side(bounce_sign, mode)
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
                reason="EFFECTIVE_SPREAD_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_effective_spread_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_effective_spread_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"effective_spread_return_crosscorr_htf": strat_effective_spread_return_crosscorr_htf}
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
    "ESRC_WIN",
        "assert_effective_spread_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "effective_spread_return_crosscorr_series",
    "bounce_signs",
    "is_esrc_climax",
    "find_esrc_fade",
    "esrc_side",
    "register_effective_spread_return_crosscorr_htf_runners",
    "strat_effective_spread_return_crosscorr_htf",
]
