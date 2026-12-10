"""
RESEARCH_ONLY — Thick-edge candidate: quote-revision-intensity-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ quote-arrival-return-crosscorr-htf — lag-1 cross-corr of *binary κ* × r
    (here = flow-gated *|Δmid|/mid size ι* × r; continuous revision size).
  - ≠ quote-revision-intensity-htf — climax on mean gated revision *level*
    (not |ρ| of ι×r).
  - ≠ quote-arrival-rate-htf — mean revision *count* rate.
  - ≠ TARC/TAARC λ×r/|r|; ≠ UVRC V×r; ≠ paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of ι and r:
  - mid_t = (high+low)/2; Δm_t = mid_t − mid_{t−1}.
  - s_t = signed volume (CLV·V); flow gate on prior bar:
      |s_{t−1}| ≥ FLOW_MULT · mean(|s|[t−W … t−1]) (FLOW_MULT=1.5; W=24).
  - Per-bar revision size:
      ι_t = |Δm_t| / max(mid_{t−1}, ε)  if flow gate; else 0.
  - Per-bar mid return r[i] = (mid[i]−mid[i−1]) / mid[i−1].
  - Rolling centered lag-1 cross-corr over QRIRC_WIN (a priori = 24):
      ρ = mean((ι[k]−μ_ι)(r[k−1]−μ_r))
          / sqrt(mean((ι−μ_ι)²)·mean((r−μ_r)²))
    Warm → NaN. Soft-clamp ≈[−1,1].
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j]).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|.
  - QrircFade → −d; QrircWith → +d; QrircBoth → Fade preferred.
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

MODE_NAMES = ("QrircFade", "QrircWith", "QrircBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Flow-gated revision-size×return lag-1 crosscorr window / flow gate.
QRIRC_WIN = 24
FLOW_MULT = 1.5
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
            "quote_revision_intensity_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def quote_revision_intensity_return_crosscorr_series(
    bars: np.ndarray,
    win: int = QRIRC_WIN,
    flow_mult: float = FLOW_MULT,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of flow-gated |Δmid|/mid size ι and signed r.

    ι[t] = |Δmid[t]|/mid[t−1] if |s[t−1]| ≥ FLOW_MULT·mean(|s|) else 0.

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("qrirc win must be >= 4")

    from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series

    mid = _mid_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(mid)
    abs_s = np.abs(np.nan_to_num(np.asarray(signed, dtype=np.float64), nan=0.0))
    mean_abs_s = rolling_mean_mag(abs_s, win)

    iota = np.zeros(n, dtype=np.float64)
    r = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            r[i] = 0.0
            iota[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        r[i] = rr if np.isfinite(rr) else 0.0
        s_prev = float(signed[i - 1]) if np.isfinite(signed[i - 1]) else 0.0
        mas = float(mean_abs_s[i - 1]) if np.isfinite(mean_abs_s[i - 1]) else 0.0
        if mas <= EPS or abs(s_prev) < float(flow_mult) * mas - EPS:
            iota[i] = 0.0
        else:
            rel = abs(m1 - m0) / max(abs(m0), EPS)
            iota[i] = rel if np.isfinite(rel) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        iw = iota[i - win + 1 : i + 1]
        mu_i = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_i += float(iw[j])
            mu_r += float(r[i - win + j])
        mu_i /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_i = 0.0
        den_r = 0.0
        for j in range(win):
            aa = float(iw[j]) - mu_i
            bb = float(r[i - win + j]) - mu_r
            num += aa * bb
            den_i += aa * aa
            den_r += bb * bb
        den = (den_i * den_r) ** 0.5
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


def is_qrirc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_qrirc_fade(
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
        if not is_qrirc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_qrirc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def qrirc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "QrircWith":
        return d
    if mode == "QrircFade":
        return -d
    return -d


def assert_quote_revision_intensity_return_crosscorr_htf_geometry() -> None:
    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_qrirc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected qrirc fade at j=4 sign=+1 got side={side} j={j}")
    if qrirc_side(1, "QrircFade") != -1:
        raise RuntimeError(
            "QrircFade must fade high quote-revision-intensity-return-crosscorr regime"
        )
    if qrirc_side(1, "QrircWith") != 1:
        raise RuntimeError(
            "QrircWith must follow high quote-revision-intensity-return-crosscorr regime"
        )
    if qrirc_side(1, "QrircBoth") != -1:
        raise RuntimeError("QrircBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_qrirc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg qrirc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_qrirc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+qrirc climax must fire")
    if not is_qrirc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-qrirc climax must fire on |rho|")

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

    # Large +moves after spike signed flow (buy CLV + extreme V) → ι tracks +r
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        # After high-V bar (odd), next even bar makes large mid move
        step = 0.8 if (i % 2) == 0 else 0.05
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9  # buy CLV → +s
        # Odd bars: extreme V so flow gate opens for following even revision
        bars_hi["tick_volume"][i] = 20000.0 if (i % 2) == 1 else 100.0

    rho_hi, _ = quote_revision_intensity_return_crosscorr_series(
        bars_hi, win=QRIRC_WIN, flow_mult=FLOW_MULT
    )
    warm = QRIRC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("QRIRC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.05):
        raise RuntimeError(f"QRIRC hi |rho| must be >0.05 got {hi_abs}")

    # Sparse large revisions after flow spikes
    bars_alt = np.zeros(n, dtype=dtype)
    level_alt = float(base)
    for i in range(n):
        step = 0.8 if (i % 3) == 0 else 0.02
        level_alt = level_alt + step
        bars_alt["time"][i] = i
        bars_alt["open"][i] = level_alt
        bars_alt["high"][i] = level_alt + half
        bars_alt["low"][i] = level_alt - half
        bars_alt["close"][i] = level_alt + half * 0.9
        bars_alt["tick_volume"][i] = 20000.0 if (i % 3) == 2 else 100.0

    rho_alt, _ = quote_revision_intensity_return_crosscorr_series(
        bars_alt, win=QRIRC_WIN, flow_mult=FLOW_MULT
    )
    lo = warm
    qrirc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(qrirc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("QRIRC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.02):
        raise RuntimeError(f"QRIRC structured |rho| must be >0.02 got {alt_m}")

    from a6research.quote_arrival_return_crosscorr_htf_strats_v1 import (
        quote_arrival_return_crosscorr_series,
    )
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )
    from a6research.trade_arrival_return_crosscorr_htf_strats_v1 import (
        trade_arrival_return_crosscorr_series,
    )
    from a6research.unsigned_volume_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_return_crosscorr_series,
    )

    # ≠ QARC: continuous ι vs binary κ — use path with varying revision size
    # Always-revise path (every bar moves) with size alternating large/small;
    # κ≈1 flat → QARC den≈0; ι tracks size → QRIRC structure
    bars_sz = np.zeros(n, dtype=dtype)
    level_sz = float(base)
    for i in range(n):
        step = 0.8 if (i % 2) == 0 else 0.05
        level_sz = level_sz + step
        bars_sz["time"][i] = i
        bars_sz["open"][i] = level_sz
        bars_sz["high"][i] = level_sz + half
        bars_sz["low"][i] = level_sz - half
        bars_sz["close"][i] = level_sz + half * 0.9
        bars_sz["tick_volume"][i] = 20000.0 if (i % 2) == 1 else 100.0

    qrirc_sz, _ = quote_revision_intensity_return_crosscorr_series(
        bars_sz, win=QRIRC_WIN, flow_mult=FLOW_MULT
    )
    qarc_sz, _ = quote_arrival_return_crosscorr_series(
        bars_sz, win=24, rev_floor=1e-5
    )
    qs = np.nan_to_num(qrirc_sz[lo:], nan=0.0)
    qa = np.nan_to_num(qarc_sz[lo:], nan=0.0)
    if float(np.nanmean(np.abs(qrirc_sz[lo:]))) < 0.05:
        raise RuntimeError("QRIRC on size-vary path must have structure")
    if np.allclose(qs, qa, rtol=1e-6, atol=1e-9):
        raise RuntimeError("QRIRC path must not equal QARC on size-vary path")
    if float(np.max(np.abs(qs - qa))) < 0.05:
        raise RuntimeError("QRIRC must diverge from QARC when size vs flag differ")

    # ≠ QRI mean intensity / QAR rate / TARC / UVRC
    qri_sz, _ = quote_revision_intensity_series(bars_sz, win=24, flow_mult=FLOW_MULT)
    qar_sz, _ = quote_arrival_rate_series(bars_sz, win=24, rev_floor=1e-5)
    tarc_sz, _ = trade_arrival_return_crosscorr_series(bars_sz, win=24, vol_floor=1.0)
    uvrc_sz, _ = unsigned_volume_return_crosscorr_series(bars_sz, win=24, vol_floor=1.0)
    for name, ser in (
        ("QRI", qri_sz),
        ("QAR", qar_sz),
        ("TARC", tarc_sz),
        ("UVRC", uvrc_sz),
    ):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(qs, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"QRIRC path must not equal {name} path")

    from a6research.unsigned_volume_autocorr_htf_strats_v1 import (
        unsigned_volume_autocorr_series,
    )
    from a6research.signed_volume_autocorr_htf_strats_v1 import (
        signed_volume_autocorr_series,
    )
    from a6research.trade_sign_autocorr_htf_strats_v1 import trade_sign_autocorr_series
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    for name, fn in (
        ("UVAC", unsigned_volume_autocorr_series),
        ("SVAC", signed_volume_autocorr_series),
        ("TSA", trade_sign_autocorr_series),
    ):
        other, _ = fn(bars_alt, win=24, vol_floor=1.0)
        if np.allclose(qrirc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"QRIRC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(qrirc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("QRIRC path must not equal Amihud path")


def strat_quote_revision_intensity_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "QrircFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    qrirc_win = int(params.get("qrirc_win", QRIRC_WIN))
    flow_mult = float(params.get("flow_mult", FLOW_MULT))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or qrirc_win != QRIRC_WIN:
        raise ValueError("look/fade_max/qrirc_win invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = quote_revision_intensity_return_crosscorr_series(
        bars,
        win=qrirc_win,
        flow_mult=flow_mult,
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, qrirc_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_qrirc_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = qrirc_side(bounce_sign, mode)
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
                reason="QUOTE_REVISION_INTENSITY_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_quote_revision_intensity_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_quote_revision_intensity_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"quote_revision_intensity_return_crosscorr_htf": strat_quote_revision_intensity_return_crosscorr_htf}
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
    "QRIRC_WIN",
    "FLOW_MULT",
    "assert_quote_revision_intensity_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "quote_revision_intensity_return_crosscorr_series",
    "bounce_signs",
    "is_qrirc_climax",
    "find_qrirc_fade",
    "qrirc_side",
    "register_quote_revision_intensity_return_crosscorr_htf_runners",
    "strat_quote_revision_intensity_return_crosscorr_htf",
]
