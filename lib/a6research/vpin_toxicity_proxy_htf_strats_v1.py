"""
RESEARCH_ONLY — Thick-edge candidate: vpin-toxicity-proxy HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ kyle-lambda-proxy-htf — λ=|ΔP|/|Σs| price-impact climax (needs ΔP).
  - ≠ amihud |r|/V — UNSIGNED return / UNSIGNED volume illiquidity.
  - ≠ absorption-delta-htf — same-bar |s| effort AND compressed range dual gate.
  - ≠ volume-delta-exhaustion-htf — |signed-vol| CLIMAX then FADE (mag on s).
  - ≠ order-flow-imbalance-htf — rolling FIXED-BAR-WINDOW |OFI| LEVEL extreme.
  - ≠ cum-delta-divergence-htf — price HH/LL vs cum_delta path divergence.
  - ≠ signed-volume-persistence-htf — same-sign RUN LENGTH ≥RUN_MIN.
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL intensity.
  - ≠ volume-imbalance-htf — body-gap FILL FADE (no signed vol).
  - ≠ jump/skew/kurtosis / MEANREV_STAT / CROSS_RESIDUAL_ISO / fake leverage

Mechanism (frozen before any cell result):
  - Per-bar signed volume s = V·(2·CLV−1); V=tick_volume.
  - Equal-VOLUME buckets: target V_bucket = median(V)·BUCKET_BARS (BUCKET_BARS=5).
    Accumulate bars until ΣV ≥ V_bucket; close bucket (non-overlapping).
  - Bucket toxicity τ = |Σs| / ΣV  (VPIN one-bucket proxy; informed-flow intensity).
  - Direction d = sign(Σs) at climax bucket (≠ Kyle sign(ΔP); ≠ amihud unsigned).
  - Climax when τ[j] ≥ CLIMAX_MULT · mean(τ over prior LOOK buckets)
    (LOOK H1=24 / H4=12 buckets; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX buckets, τ[i] ≤ FADE_FRAC · climax_τ
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bucket itself not a fresh climax.
  - VpinFade → −d; VpinWith → +d; VpinBoth → Fade preferred.
  - Entry on the last bar of the fade bucket. One trade / UTC day.
  - Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
  - ≠ OFI: volume-clock buckets + climax→fade, not fixed-bar |OFI| level gate.
  - ≠ Kyle: no |ΔP| in toxicity; denominator/numerator are volume-bucket flow only.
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

MODE_NAMES = ("VpinFade", "VpinWith", "VpinBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24  # buckets
LOOK_H4 = 12
FADE_MAX_H1 = 6  # buckets
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
BUCKET_BARS = 5  # V_bucket = median(V) * BUCKET_BARS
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
            "vpin_toxicity_proxy_htf: call bind_wave2_helpers() after bootstrap()"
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


def volume_bucket_target(vol: np.ndarray, bucket_bars: int) -> float:
    """V_bucket = median(positive V) · bucket_bars."""
    v = vol.astype(np.float64)
    pos = v[np.isfinite(v) & (v > 0)]
    if len(pos) < 8:
        med = float(np.nanmedian(v)) if np.any(np.isfinite(v)) else 1.0
    else:
        med = float(np.median(pos))
    if not np.isfinite(med) or med <= EPS:
        med = 1.0
    bb = max(int(bucket_bars), 1)
    return float(med * bb)


def build_volume_buckets(
    signed: np.ndarray, vol: np.ndarray, v_bucket: float
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Non-overlapping equal-volume buckets.
    Returns (end_bar_index, toxicity τ=|Σs|/ΣV, flow_sign) arrays of length n_buckets.
    """
    n = len(signed)
    if n < 2 or v_bucket <= EPS:
        return (
            np.zeros(0, dtype=np.int64),
            np.zeros(0, dtype=np.float64),
            np.zeros(0, dtype=np.int8),
        )
    ends: List[int] = []
    taus: List[float] = []
    signs: List[int] = []
    acc_v = 0.0
    acc_s = 0.0
    started = False
    for i in range(n):
        vi = float(vol[i]) if np.isfinite(vol[i]) else 0.0
        si = float(signed[i]) if np.isfinite(signed[i]) else 0.0
        if vi < 0:
            vi = 0.0
        acc_v += vi
        acc_s += si
        started = True
        if acc_v + EPS >= v_bucket and started:
            if acc_v <= EPS:
                tau = 0.0
                sg = 0
            else:
                tau = abs(acc_s) / acc_v
                if abs(acc_s) <= EPS:
                    sg = 0
                elif acc_s > 0:
                    sg = 1
                else:
                    sg = -1
            ends.append(i)
            taus.append(float(tau))
            signs.append(int(sg))
            acc_v = 0.0
            acc_s = 0.0
            started = False
    return (
        np.asarray(ends, dtype=np.int64),
        np.asarray(taus, dtype=np.float64),
        np.asarray(signs, dtype=np.int8),
    )


def map_buckets_to_bars(
    n_bars: int, ends: np.ndarray, taus: np.ndarray, signs: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """Place τ and sign only on bucket end bars; elsewhere NaN / 0."""
    tau_b = np.full(n_bars, np.nan, dtype=np.float64)
    sig_b = np.zeros(n_bars, dtype=np.int8)
    for e, t, s in zip(ends, taus, signs):
        ei = int(e)
        if 0 <= ei < n_bars:
            tau_b[ei] = float(t)
            sig_b[ei] = int(s)
    return tau_b, sig_b


def bucket_mean_tau(taus: np.ndarray, look: int) -> np.ndarray:
    """Rolling mean of bucket toxicities (bucket index space)."""
    return rolling_mean_mag(np.nan_to_num(taus.astype(np.float64), nan=0.0), look)


def is_vpin_climax(tau_i: float, mean_tau_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(tau_i) and np.isfinite(mean_tau_i)):
        return False
    if tau_i <= EPS or mean_tau_i <= EPS:
        return False
    return float(tau_i) >= float(climax_mult) * float(mean_tau_i)


def find_vpin_fade_bucket(
    taus: np.ndarray,
    signs: np.ndarray,
    mean_tau: np.ndarray,
    b: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search τ climax in buckets [b-fade_max, b) then require tau[b] ≤ fade_frac·climax_τ.
    Returns (flow_sign_at_climax, climax_bucket_index) or (0, -1).
    """
    if b < 1 or fade_max < 1:
        return 0, -1
    lo = max(0, b - fade_max)
    best_j = -1
    best_tau = -1.0
    for j in range(lo, b):
        if int(signs[j]) == 0:
            continue
        if not is_vpin_climax(float(taus[j]), float(mean_tau[j]), climax_mult):
            continue
        tj = float(taus[j])
        if tj > best_tau:
            best_tau = tj
            best_j = j
    if best_j < 0 or best_tau <= EPS:
        return 0, -1
    if not np.isfinite(taus[b]) or float(taus[b]) > float(fade_frac) * best_tau:
        return 0, -1
    if is_vpin_climax(float(taus[b]), float(mean_tau[b]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def vpin_side(flow_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if flow_sign not in (-1, 1):
        return 0
    d = int(flow_sign)
    if mode == "VpinWith":
        return d
    if mode == "VpinFade":
        return -d
    return -d  # VpinBoth prefers Fade


def assert_vpin_toxicity_proxy_htf_geometry() -> None:
    # Synthetic: equal vol bars → buckets of 2 bars when V_bucket=2
    vol = np.ones(12, dtype=np.float64)
    # signs: mostly balanced then toxic buy bucket then fade
    signed = np.array(
        [0.1, -0.1, 0.1, -0.1, 0.1, -0.1, 0.9, 0.9, 0.1, 0.05, 0.1, -0.05],
        dtype=np.float64,
    )
    ends, taus, signs = build_volume_buckets(signed, vol, v_bucket=2.0)
    if len(ends) < 4:
        raise RuntimeError(f"expected ≥4 buckets got {len(ends)}")
    # Bucket with two +0.9 → τ=0.9; later small imbalance → fade
    mean_t = bucket_mean_tau(taus, look=3)
    # Find a fade: pick last bucket index and search
    fired = False
    for b in range(3, len(taus)):
        side, j = find_vpin_fade_bucket(
            taus, signs, mean_t, b, fade_max=3, climax_mult=2.0, fade_frac=0.45
        )
        if side != 0:
            fired = True
            if vpin_side(side, "VpinFade") == 0:
                raise RuntimeError("VpinFade side broken")
            break
    # Force explicit climax→fade on handcrafted bucket series
    taus2 = np.array([0.2, 0.2, 0.2, 0.2, 0.8, 0.25], dtype=np.float64)
    signs2 = np.array([1, 1, 1, 1, 1, 1], dtype=np.int8)
    mean2 = bucket_mean_tau(taus2, look=4)
    side, j = find_vpin_fade_bucket(
        taus2, signs2, mean2, b=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected vpin fade at j=4 sign=+1 got side={side} j={j}")
    if vpin_side(1, "VpinFade") != -1:
        raise RuntimeError("VpinFade must fade buy toxicity")
    if vpin_side(1, "VpinWith") != 1:
        raise RuntimeError("VpinWith must follow buy toxicity")
    if vpin_side(1, "VpinBoth") != -1:
        raise RuntimeError("VpinBoth prefers fade")
    side2, _ = find_vpin_fade_bucket(
        taus2, signs2, mean2, b=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bucket itself must not fire vpin fade")
    if not is_vpin_climax(0.8, 0.2, 2.0):
        raise RuntimeError("vpin climax gate broken")
    # Median bucket target
    vt = volume_bucket_target(np.array([10.0, 10.0, 10.0, 10.0], dtype=np.float64), 5)
    if abs(vt - 50.0) > 1e-9:
        raise RuntimeError("volume_bucket_target broken")
    # Map to bars
    tau_b, sig_b = map_buckets_to_bars(10, ends[:2], taus[:2], signs[:2])
    if not np.isfinite(tau_b[int(ends[0])]):
        raise RuntimeError("map_buckets_to_bars broken")
    _ = fired  # geometry may or may not fire on first synthetic; explicit test above is binding


def strat_vpin_toxicity_proxy_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "VpinFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    bucket_bars = int(params.get("bucket_bars", BUCKET_BARS))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or bucket_bars < 1:
        raise ValueError("look/fade_max/bucket_bars invalid")

    atr = _atr(bars, atr_len)
    signed, vol = signed_volume_series(bars)
    v_bucket = volume_bucket_target(vol, bucket_bars)
    ends, taus, signs = build_volume_buckets(signed, vol, v_bucket)
    if len(taus) < look + fade_max + 2:
        return []
    mean_tau = bucket_mean_tau(taus, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Signal only on bucket-completion bars
    for b in range(look + 1, len(taus)):
        flow_sign, _j = find_vpin_fade_bucket(
            taus, signs, mean_tau, b, fade_max, climax_mult, fade_frac
        )
        side = vpin_side(flow_sign, mode)
        if side == 0:
            continue
        e = int(ends[b])
        if e < atr_len + 2 or e >= n - 2:
            continue
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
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
                reason="VPIN_TOXICITY_PROXY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_vpin_toxicity_proxy_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_vpin_toxicity_proxy_htf_runners requires w2 or prior bind"
        )
    runners = {"vpin_toxicity_proxy_htf": strat_vpin_toxicity_proxy_htf}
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
    "BUCKET_BARS",
    "assert_vpin_toxicity_proxy_htf_geometry",
    "bind_wave2_helpers",
    "volume_bucket_target",
    "build_volume_buckets",
    "map_buckets_to_bars",
    "bucket_mean_tau",
    "is_vpin_climax",
    "find_vpin_fade_bucket",
    "vpin_side",
    "register_vpin_toxicity_proxy_htf_runners",
    "strat_vpin_toxicity_proxy_htf",
]
