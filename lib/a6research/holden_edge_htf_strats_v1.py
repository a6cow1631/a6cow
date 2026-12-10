"""
RESEARCH_ONLY — Thick-edge candidate: holden-edge HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ effective-tick-htf — Holden (2009) Effective Tick price-clustering F1–F8 → S.
  - ≠ pastor-stambaugh-liquidity-htf — PS (2003) γ from r_{t+1}~θ+φr+γ·sign(r)·V.
  - ≠ amihud-illiquidity-htf — Amihud (2002) unsigned |r|/V ILLIQ average.
  - ≠ fht-zero-return-spread-htf — FHT (2017) zero-return z×σ latent S.
  - ≠ abdi-ranaldo-spread-htf — Abdi–Ranaldo (2017) mid-range vs close S.
  - ≠ corwin-schultz-spread-htf — Corwin–Schultz (2012) two-bar HL α → S.
  - ≠ roll-effective-spread-htf — Roll (1984) serial-cov ONLY S=2√max(−γ₁,0).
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

Mechanism (frozen before any cell result) — Holden (2009) EDGE:
  Efficiently Estimated Effective Spread via two-moment GMM on returns
  (≠ Roll single-moment γ₁; ≠ Effective Tick clustering):
  - r_t = Δclose_t (price change; FX-safe).
  - EDGE_WIN=24 rolling window ending at i (≥8 lag-1 / lag-2 pairs; a priori;
    ≠ Roll COV_WIN=12; ≠ ET_WIN clustering freqs; ≠ Amihud/FHT W=12; ≠ PS_WIN=20).
  - Moments over window:
      γ0 = Var(r_t)
      γ1 = Cov(r_t, r_{t−1})
      σ²_2 = Var(r_t + r_{t−1}) / 2   # two-period return cancels bounce → fund. var
  - Half-spread squared candidates:
      c²_roll = max(−γ1, 0)                 # Roll moment
      c²_var  = max( (γ0 − σ²_2) / 2, 0 )   # variance-decomposition moment
  - Identity-weight first-stage GMM blend (Holden EDGE proxy):
      c²_EDGE = 0.5 · (c²_roll + c²_var)
      S_EDGE  = 2 · √c²_EDGE
    (If both moments zero → S=0. EDGE ≠ pure 2√max(−γ1,0).)
  - Direction d = sign(Δclose) at climax bar.
  - Climax when S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j]) and S[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade after climax: within FADE_MAX bars, S[i] ≤ FADE_FRAC · climax_S
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not a fresh climax.
  - EdgeFade → −d; EdgeWith → +d; EdgeBoth → Fade preferred.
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

MODE_NAMES = ("EdgeFade", "EdgeWith", "EdgeBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# GMM moment window (≠ Roll COV_WIN=12; ≠ ET_WIN=24 clustering use).
EDGE_WIN = 24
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
            "holden_edge_htf: call bind_wave2_helpers() after bootstrap()"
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


def _window_moments(
    r: np.ndarray, i: int, win: int
) -> Tuple[float, float, float]:
    """
    Causal γ0, γ1, σ²_2 over returns ending at i.
    Returns (nan,nan,nan) if insufficient finite pairs.
    """
    w = max(int(win), 8)
    # Need returns at j and j-1 for j in [i-w+1, i]; also two-period at j.
    j0 = i - w + 1
    if j0 < 2:
        return float("nan"), float("nan"), float("nan")
    rs: List[float] = []
    pairs_x: List[float] = []
    pairs_y: List[float] = []
    two: List[float] = []
    for j in range(j0, i + 1):
        a = float(r[j])
        b = float(r[j - 1])
        if not (np.isfinite(a) and np.isfinite(b)):
            continue
        rs.append(a)
        pairs_x.append(a)
        pairs_y.append(b)
        two.append(a + b)
    m = len(pairs_x)
    if m < max(w // 2, 6) or len(rs) < 6 or len(two) < 6:
        return float("nan"), float("nan"), float("nan")
    mr = sum(rs) / len(rs)
    g0 = sum((x - mr) ** 2 for x in rs) / len(rs)
    mx = sum(pairs_x) / m
    my = sum(pairs_y) / m
    g1 = sum((a - mx) * (b - my) for a, b in zip(pairs_x, pairs_y)) / m
    mt = sum(two) / len(two)
    var_two = sum((x - mt) ** 2 for x in two) / len(two)
    sig2 = 0.5 * var_two
    return float(g0), float(g1), float(sig2)


def holden_edge_from_moments(g0: float, g1: float, sig2: float) -> float:
    """
    Holden EDGE two-moment GMM (identity-weight first stage).
    S = 2·√(0.5·(c²_roll + c²_var)); ≠ Roll-only 2√max(−γ1,0).
    """
    if not (np.isfinite(g0) and np.isfinite(g1) and np.isfinite(sig2)):
        return 0.0
    c2_roll = max(-g1, 0.0)
    c2_var = max((g0 - sig2) / 2.0, 0.0)
    c2 = 0.5 * (c2_roll + c2_var)
    if c2 <= EPS:
        return 0.0
    return float(2.0 * np.sqrt(c2))


def holden_edge_spread(bars: np.ndarray, win: int = EDGE_WIN) -> np.ndarray:
    """
    Causal rolling Holden EDGE S_i.
    Index < win+1 → NaN; invalid moments → 0.
    """
    if win < 8:
        raise ValueError("edge win must be >= 8")
    r = one_bar_delta(bars)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 1
    for i in range(warm, n):
        g0, g1, sig2 = _window_moments(r, i, win)
        if not (np.isfinite(g0) and np.isfinite(g1) and np.isfinite(sig2)):
            out[i] = 0.0
            continue
        out[i] = holden_edge_from_moments(g0, g1, sig2)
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


def is_edge_climax(s_i: float, mean_s_i: float, climax_mult: float) -> bool:
    if not (np.isfinite(s_i) and np.isfinite(mean_s_i)):
        return False
    if s_i <= EPS or mean_s_i <= EPS:
        return False
    return float(s_i) >= float(climax_mult) * float(mean_s_i)


def find_edge_fade(
    spread: np.ndarray,
    signs: np.ndarray,
    mean_s: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    """
    Search EDGE S climax in [i-fade_max, i) then require S[i] ≤ fade_frac·climax_S.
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
        if not is_edge_climax(float(spread[j]), float(mean_s[j]), climax_mult):
            continue
        sj = float(spread[j])
        if sj > best_s:
            best_s = sj
            best_j = j
    if best_j < 0 or best_s <= EPS:
        return 0, -1
    if not np.isfinite(spread[i]) or float(spread[i]) > float(fade_frac) * best_s:
        return 0, -1
    if is_edge_climax(float(spread[i]), float(mean_s[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def edge_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "EdgeWith":
        return d
    if mode == "EdgeFade":
        return -d
    return -d  # EdgeBoth prefers Fade


def assert_holden_edge_htf_geometry() -> None:
    # Handcrafted S path: climax then fade
    spread = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_s = rolling_mean_mag(spread, look=4)
    side, j = find_edge_fade(
        spread, signs, mean_s, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected edge fade at j=4 sign=+1 got side={side} j={j}")
    if edge_side(1, "EdgeFade") != -1:
        raise RuntimeError("EdgeFade must fade up-bounce")
    if edge_side(1, "EdgeWith") != 1:
        raise RuntimeError("EdgeWith must follow up-bounce")
    if edge_side(1, "EdgeBoth") != -1:
        raise RuntimeError("EdgeBoth prefers fade")
    side2, _ = find_edge_fade(
        spread, signs, mean_s, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire edge fade")
    if not is_edge_climax(5.0, 2.0, 2.0):
        raise RuntimeError("edge climax gate broken")

    # Unit moments: pure Roll γ1=-0.01, γ0=σ²+2c² with σ²=sig2 → both moments agree
    # c²=0.01 → S=2*√0.01=0.2
    s_agree = holden_edge_from_moments(g0=0.05, g1=-0.01, sig2=0.03)
    # c2_roll=0.01; c2_var=(0.05-0.03)/2=0.01; c2=0.01; S=0.2
    if abs(s_agree - 0.2) > 1e-9:
        raise RuntimeError(f"agreeing moments must yield S=0.2 got {s_agree}")
    # Roll-only would be 0.2; EDGE with only var moment:
    s_var = holden_edge_from_moments(g0=0.05, g1=0.0, sig2=0.03)
    # c2_roll=0; c2_var=0.01; c2=0.005; S=2*√0.005≈0.14142
    if abs(s_var - 2.0 * np.sqrt(0.005)) > 1e-9:
        raise RuntimeError(f"var-only EDGE must blend ≠ Roll-zero got {s_var}")
    # Pure Roll γ1 negative but var moment zero → EDGE half of Roll
    s_rollish = holden_edge_from_moments(g0=0.03, g1=-0.01, sig2=0.03)
    # c2_roll=0.01; c2_var=0; c2=0.005; S≈0.14142 ≠ Roll 0.2
    roll_only = 2.0 * np.sqrt(0.01)
    if abs(s_rollish - roll_only) < 1e-9:
        raise RuntimeError("EDGE must differ from pure Roll when moments disagree")
    if abs(s_rollish - 2.0 * np.sqrt(0.005)) > 1e-9:
        raise RuntimeError(f"rollish EDGE blend broken got {s_rollish}")

    # Synthetic bounce path → positive EDGE
    n = 160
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
    rng = np.random.default_rng(17)
    # Bid-ask bounce: alternate ±c around random walk mid
    c = 0.05
    mid = 100.0
    q = 1
    for i in range(n):
        mid = mid + float(rng.normal(0.0, 0.01))
        q = -q
        px = mid + q * c
        bars["time"][i] = i
        bars["open"][i] = px
        bars["high"][i] = px + 0.01
        bars["low"][i] = px - 0.01
        bars["close"][i] = px
        bars["tick_volume"][i] = 100.0
    s = holden_edge_spread(bars, win=EDGE_WIN)
    finite = s[np.isfinite(s)]
    if len(finite) < 10:
        raise RuntimeError("EDGE must produce finite S on bounce synthetic")
    if float(np.nanmax(finite)) <= EPS:
        raise RuntimeError("bounce synthetic must yield positive EDGE")
    warm = EDGE_WIN + 1
    if np.any(np.isfinite(s[:warm])):
        raise RuntimeError("EDGE before warm must be NaN (causal)")
    # Smooth random walk (little bounce) still finite path
    bars2 = bars.copy()
    px2 = 100.0
    for i in range(n):
        px2 = px2 + float(rng.normal(0.0, 0.02))
        bars2["close"][i] = px2
        bars2["open"][i] = px2
        bars2["high"][i] = px2 + 0.005
        bars2["low"][i] = px2 - 0.005
    s2 = holden_edge_spread(bars2, win=EDGE_WIN)
    if not np.any(np.isfinite(s2)):
        raise RuntimeError("RW path must still yield finite EDGE path")


def strat_holden_edge_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "EdgeFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    edge_win = int(params.get("edge_win", EDGE_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or edge_win != EDGE_WIN:
        raise ValueError("look/fade_max/edge_win invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    spread = holden_edge_spread(bars, win=edge_win)
    spread_fill = np.nan_to_num(spread, nan=0.0)
    mean_s = rolling_mean_mag(spread_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, edge_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_edge_fade(
            spread, signs, mean_s, e, fade_max, climax_mult, fade_frac
        )
        side = edge_side(bounce_sign, mode)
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
                reason="HOLDEN_EDGE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_holden_edge_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_holden_edge_htf_runners requires w2 or prior bind"
        )
    runners = {"holden_edge_htf": strat_holden_edge_htf}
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
    "EDGE_WIN",
    "assert_holden_edge_htf_geometry",
    "bind_wave2_helpers",
    "holden_edge_from_moments",
    "holden_edge_spread",
    "bounce_signs",
    "is_edge_climax",
    "find_edge_fade",
    "edge_side",
    "register_holden_edge_htf_runners",
    "strat_holden_edge_htf",
]
