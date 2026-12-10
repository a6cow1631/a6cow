"""
RESEARCH_ONLY — Thick-edge candidate: effective-tick HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ pastor-stambaugh-liquidity-htf — PS (2003) γ from r_{t+1}~θ+φr+γ·sign(r)·V.
  - ≠ amihud-illiquidity-htf — Amihud (2002) unsigned |r|/V ILLIQ average.
  - ≠ fht-zero-return-spread-htf — FHT (2017) zero-return z×σ latent S.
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
  - ≠ relative-volume-thrust-htf — UNSIGNED RVOL intensity (V/meanV).
  - ≠ volume-imbalance-htf — body-gap FILL FADE (no signed vol).
  - ≠ jump/skew/kurtosis / MEANREV_STAT / CROSS_RESIDUAL_ISO / fake leverage

Mechanism (frozen before any cell result) — Holden (2009) Effective Tick:
  - Infer causal local tick τ_i = median of positive |Δclose| over TICK_LOOK
    bars ending at i (FX-safe; no quote tape required).
  - In ET_WIN closes ending at i, count clustering frequencies on odd
    multiples of 1τ / 2τ / 4τ and multiples of 8τ:
      F1, F2, F4, F8
  - Unconstrained quoted-spread probabilities (Holden):
      U1 = clip(2·F1 − F2, 0, 1)
      U2 = clip(2·F2 − F1 − F4, 0, 1)
      U4 = clip(2·F4 − F2 − F8, 0, 1)
      U8 = clip(2·F8 − F4, 0, 1)
    If ΣU > 1 → proportional rescale (constrained).
  - Effective Tick S_i = τ · (1·U1 + 2·U2 + 4·U4 + 8·U8)
    (price-unit clustering spread proxy; ≠ PS γ; ≠ Amihud |r|/V; ≠ FHT z×σ;
     ≠ AR mid; ≠ CS HL; ≠ Roll cov; ≠ VPIN; ≠ Kyle |ΔP|/|Σs|).
  - Direction d = sign(Δclose) at climax bar.
  - Climax when S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j]) and S[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, S[i] ≤ FADE_FRAC · climax_S
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - EtFade → −d; EtWith → +d; EtBoth → Fade preferred.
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

MODE_NAMES = ("EtFade", "EtWith", "EtBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Clustering window (≠ FHT/Amihud W=12; ≠ PS_WIN=20).
ET_WIN = 24
# Causal tick-inference lookback (≥ ET_WIN; median |ΔP|>0).
TICK_LOOK = 96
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
            "effective_tick_htf: call bind_wave2_helpers() after bootstrap()"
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


def _clip01(x: float) -> float:
    if not np.isfinite(x):
        return 0.0
    if x < 0.0:
        return 0.0
    if x > 1.0:
        return 1.0
    return float(x)


def infer_tick(dp: np.ndarray, i: int, tick_look: int = TICK_LOOK) -> float:
    """
    Causal local tick τ_i = median of positive |Δclose| in (i−tick_look, i].
    Returns NaN if fewer than 3 positive moves.
    """
    if i < 1 or tick_look < 4:
        return float("nan")
    lo = max(1, i - tick_look + 1)
    vals: List[float] = []
    for j in range(lo, i + 1):
        v = float(dp[j]) if np.isfinite(dp[j]) else float("nan")
        if np.isfinite(v) and abs(v) > EPS:
            vals.append(abs(v))
    if len(vals) < 3:
        return float("nan")
    return float(np.median(np.asarray(vals, dtype=np.float64)))


def _cluster_freqs(closes: np.ndarray, tick: float) -> Tuple[float, float, float, float]:
    """
    Frequencies F1/F2/F4/F8 of closes on odd multiples of 1/2/4 ticks
    and multiples of 8 ticks (Holden price-clustering layers).
    """
    if not (np.isfinite(tick) and tick > EPS):
        return 0.0, 0.0, 0.0, 0.0
    n1 = n2 = n4 = n8 = 0
    n = 0
    inv = 1.0 / tick
    for c in closes:
        if not np.isfinite(c):
            continue
        units = int(round(float(c) * inv))
        n += 1
        if units % 2 != 0:
            n1 += 1
        if units % 4 == 2:
            n2 += 1
        if units % 8 == 4:
            n4 += 1
        if units % 8 == 0:
            n8 += 1
    if n < 4:
        return 0.0, 0.0, 0.0, 0.0
    nf = float(n)
    return n1 / nf, n2 / nf, n4 / nf, n8 / nf


def holden_effective_tick_from_freqs(
    f1: float, f2: float, f4: float, f8: float, tick: float
) -> float:
    """
    Holden (2009) Effective Tick from clustering freqs + tick.
    S = τ · (1·U1 + 2·U2 + 4·U4 + 8·U8) with constrained U's.
    """
    if not (np.isfinite(tick) and tick > EPS):
        return 0.0
    u1 = _clip01(2.0 * f1 - f2)
    u2 = _clip01(2.0 * f2 - f1 - f4)
    u4 = _clip01(2.0 * f4 - f2 - f8)
    u8 = _clip01(2.0 * f8 - f4)
    su = u1 + u2 + u4 + u8
    if su > 1.0 + EPS:
        u1 /= su
        u2 /= su
        u4 /= su
        u8 /= su
    s = tick * (1.0 * u1 + 2.0 * u2 + 4.0 * u4 + 8.0 * u8)
    if not np.isfinite(s) or s < 0.0:
        return 0.0
    return float(s)


def effective_tick_spread(
    bars: np.ndarray, win: int = ET_WIN, tick_look: int = TICK_LOOK
) -> np.ndarray:
    """
    Causal rolling Holden Effective Tick S_i.
    Index < max(win, tick_look) → NaN; invalid → 0.
    """
    if win < 8:
        raise ValueError("et win must be >= 8")
    close = bars["close"].astype(np.float64)
    dp = one_bar_delta(bars)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = max(win, tick_look)
    for i in range(warm, n):
        tick = infer_tick(dp, i, tick_look=tick_look)
        if not (np.isfinite(tick) and tick > EPS):
            out[i] = 0.0
            continue
        window = close[i - win + 1 : i + 1]
        f1, f2, f4, f8 = _cluster_freqs(window, tick)
        out[i] = holden_effective_tick_from_freqs(f1, f2, f4, f8, tick)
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


def is_et_climax(s_i: float, mean_s_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(s_i) and np.isfinite(mean_s_i)):
        return False
    if s_i <= EPS or mean_s_i <= EPS:
        return False
    return float(s_i) >= float(climax_mult) * float(mean_s_i)


def find_et_fade(
    spread: np.ndarray,
    signs: np.ndarray,
    mean_s: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search ET S climax in [i-fade_max, i) then require S[i] ≤ fade_frac·climax_S.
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
        if not is_et_climax(float(spread[j]), float(mean_s[j]), climax_mult):
            continue
        sj = float(spread[j])
        if sj > best_s:
            best_s = sj
            best_j = j
    if best_j < 0 or best_s <= EPS:
        return 0, -1
    if not np.isfinite(spread[i]) or float(spread[i]) > float(fade_frac) * best_s:
        return 0, -1
    if is_et_climax(float(spread[i]), float(mean_s[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def et_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "EtWith":
        return d
    if mode == "EtFade":
        return -d
    return -d  # EtBoth prefers Fade


def assert_effective_tick_htf_geometry() -> None:
    # Handcrafted S path: climax then fade
    spread = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_s = rolling_mean_mag(spread, look=4)
    side, j = find_et_fade(
        spread, signs, mean_s, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected et fade at j=4 sign=+1 got side={side} j={j}")
    if et_side(1, "EtFade") != -1:
        raise RuntimeError("EtFade must fade up-bounce")
    if et_side(1, "EtWith") != 1:
        raise RuntimeError("EtWith must follow up-bounce")
    if et_side(1, "EtBoth") != -1:
        raise RuntimeError("EtBoth prefers fade")
    side2, _ = find_et_fade(
        spread, signs, mean_s, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire et fade")
    if not is_et_climax(5.0, 2.0, 2.0):
        raise RuntimeError("et climax gate broken")

    # Unit tick clustering → known Effective Tick
    # All on odd 1-tick → F1=1,F2=F4=F8=0 → U1=clip(2-0)=1 → S=1*tick
    s_odd = holden_effective_tick_from_freqs(1.0, 0.0, 0.0, 0.0, tick=0.01)
    if abs(s_odd - 0.01) > 1e-12:
        raise RuntimeError(f"odd-tick only must yield S=tick got {s_odd}")
    # All on multiples of 8 → F8=1 → U8=clip(2-0)=1 → S=8*tick
    s8 = holden_effective_tick_from_freqs(0.0, 0.0, 0.0, 1.0, tick=0.01)
    if abs(s8 - 0.08) > 1e-12:
        raise RuntimeError(f"8-tick cluster must yield S=8*tick got {s8}")

    # Synthetic clustered prices on coarse grid → positive S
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
    bars = np.zeros(n, dtype=dtype)
    rng = np.random.default_rng(11)
    # Coarse clustering: closes on 0.08 grid (8*0.01)
    px = 100.0
    for i in range(n):
        bars["time"][i] = i
        step = float(rng.choice([-0.08, 0.0, 0.08, 0.16, -0.16]))
        px = max(px + step, 1.0)
        # Snap to 0.08
        px = round(px / 0.08) * 0.08
        bars["open"][i] = px
        bars["high"][i] = px + 0.01
        bars["low"][i] = px - 0.01
        bars["close"][i] = px
        bars["tick_volume"][i] = 100.0
    s = effective_tick_spread(bars, win=ET_WIN, tick_look=TICK_LOOK)
    finite = s[np.isfinite(s)]
    if len(finite) < 10:
        raise RuntimeError("ET must produce finite S on clustered synthetic")
    if float(np.max(finite)) <= EPS:
        raise RuntimeError("clustered synthetic must yield positive Effective Tick")
    # Causal warm NaN
    warm = max(ET_WIN, TICK_LOOK)
    if np.any(np.isfinite(s[:warm])):
        raise RuntimeError("ET before warm must be NaN (causal)")
    # Fine-tick random walk (little clustering beyond 1-tick) still finite
    bars2 = bars.copy()
    px2 = 100.0
    for i in range(n):
        px2 = px2 + float(rng.choice([-0.01, 0.01]))
        bars2["close"][i] = px2
        bars2["open"][i] = px2
        bars2["high"][i] = px2 + 0.005
        bars2["low"][i] = px2 - 0.005
    s2 = effective_tick_spread(bars2, win=ET_WIN, tick_look=TICK_LOOK)
    if not np.any(np.isfinite(s2)):
        raise RuntimeError("fine-tick path must still yield finite ET path")


def strat_effective_tick_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "EtFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    et_win = int(params.get("et_win", ET_WIN))
    tick_look = int(params.get("tick_look", TICK_LOOK))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or et_win != ET_WIN or tick_look != TICK_LOOK:
        raise ValueError("look/fade_max/et_win/tick_look invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    spread = effective_tick_spread(bars, win=et_win, tick_look=tick_look)
    spread_fill = np.nan_to_num(spread, nan=0.0)
    mean_s = rolling_mean_mag(spread_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, et_win, tick_look) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_et_fade(
            spread, signs, mean_s, e, fade_max, climax_mult, fade_frac
        )
        side = et_side(bounce_sign, mode)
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
                reason="EFFECTIVE_TICK_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_effective_tick_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_effective_tick_htf_runners requires w2 or prior bind"
        )
    runners = {"effective_tick_htf": strat_effective_tick_htf}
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
    "ET_WIN",
    "TICK_LOOK",
    "assert_effective_tick_htf_geometry",
    "bind_wave2_helpers",
    "infer_tick",
    "holden_effective_tick_from_freqs",
    "effective_tick_spread",
    "bounce_signs",
    "is_et_climax",
    "find_et_fade",
    "et_side",
    "register_effective_tick_htf_runners",
    "strat_effective_tick_htf",
]
