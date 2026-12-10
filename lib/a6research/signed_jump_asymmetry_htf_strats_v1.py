"""
RESEARCH_ONLY — Thick-edge candidate: signed-jump-asymmetry HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ jump-intensity-decay-htf — UNSIGNED jump-intensity FRACTION
      (mean(|r|≥z·s) ∈[0,1]); THIS FAMILY = SIGNED large-move imbalance
      among jump members of a cluster: Σr_j / Σ|r_j| ∈[-1,1].
  - ≠ realized-kurtosis-crush-htf — fourth-moment excess kurtosis of ALL returns.
  - ≠ realized-skew-fade-htf — third-moment skew of ALL returns (includes non-jumps).
  - ≠ MEANREV_STAT_PAUSE — ADF / Hurst / variance-ratio / KPSS / half-life /
      return-autocorr micro-layer (no unit-root / long-memory / VR statistic).
  - ≠ CROSS_RESIDUAL_ISO_PAUSE / cross-* residual iso / paused reopen
  - ≠ pair-spread z-score / holding-cost-wall / range-return / path-efficiency /
      vol-compression / Kaufman ER / MQ / VCB / BAR_OHLC / session-range /
      calendar / opening-gap / MP daytypes / ICT stack / ultrashort / fake leverage

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - r[i] = log(C[i] / C[i−1]) completed close-to-close return.
  - Robust scale s[i] = 1.4826·MAD(r[i−LOOK+1 … i]) (need LOOK≥12, finite, s>0).
  - Jump membership j[k]=1 iff |r[k]| ≥ JUMP_Z · s[i] for k in the same window.
  - Cluster when n_jumps ≥ MIN_JUMPS (locked a priori).
  - Signed asymmetry a[i] = Σ(r_j) / Σ(|r_j|) over jump members ∈[-1,1].
    (≠ intensity fraction; ≠ sample skew of all returns; ≠ excess kurtosis.)
  - Extreme when |a| ≥ ASYM_HI (locked a priori = 0.55).
  - Direction d = sign(a); flat if a==0.
  - AsymFade → fade signed-jump imbalance (−d).
  - AsymWith → continue signed-jump imbalance (+d).
  - AsymBoth → With preferred; else Fade.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("AsymFade", "AsymWith", "AsymBoth")
# Frozen geometry (≠ jump intensity fraction; ≠ kurtosis; ≠ skew; ≠ ADF/Hurst/VR/KPSS).
JUMP_Z = 2.50
ASYM_HI = 0.55
MIN_JUMPS = 5
LOOK_H1 = 96  # ≈4 UTC days of H1 closes
LOOK_H4 = 40  # ≈6.7 trading days of H4 closes
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18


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
            "signed_jump_asymmetry_htf: call bind_wave2_helpers() after bootstrap()"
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


def log_returns(close: np.ndarray) -> np.ndarray:
    c = np.asarray(close, dtype=np.float64)
    out = np.full(len(c), np.nan, dtype=np.float64)
    if len(c) < 2:
        return out
    prev = c[:-1]
    cur = c[1:]
    ok = np.isfinite(prev) & np.isfinite(cur) & (prev > 0) & (cur > 0)
    out[1:][ok] = np.log(cur[ok] / prev[ok])
    return out


def rolling_signed_jump_asymmetry(
    x: np.ndarray,
    win: int,
    jump_z: float = JUMP_Z,
    min_jumps: int = MIN_JUMPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal signed jump asymmetry after a jump cluster.

    Returns (asym, n_jumps):
      asym[i] = Σ(r_j) / Σ(|r_j|) over |r|≥jump_z·s members ∈[-1,1]
      n_jumps[i] = count of jump members (cluster size)

    Distinct from:
      - jump intensity = mean(I_|r|≥z·s) fraction ∈[0,1] (unsigned)
      - sample skew of ALL returns (includes non-jumps; 3rd moment)
      - excess kurtosis of ALL returns (4th moment)
    """
    n = len(x)
    asym = np.full(n, np.nan, dtype=np.float64)
    nj = np.full(n, np.nan, dtype=np.float64)
    if win < 12 or n < win or jump_z <= 0 or min_jumps < 1:
        return asym, nj
    for i in range(win - 1, n):
        w = x[i - win + 1 : i + 1]
        ok = np.isfinite(w)
        if int(ok.sum()) < win:
            continue
        v = w[ok]
        med = float(np.median(v))
        mad = float(np.median(np.abs(v - med)))
        scale = 1.4826 * mad
        if scale <= 1e-18:
            continue
        thr = float(jump_z) * scale
        mask = np.abs(v) >= thr
        n_j = int(mask.sum())
        nj[i] = float(n_j)
        if n_j < int(min_jumps):
            continue
        jumps = v[mask]
        denom = float(np.sum(np.abs(jumps)))
        if denom <= 1e-18:
            continue
        asym[i] = float(np.sum(jumps) / denom)
    return asym, nj


def asym_side(
    asymmetry: float,
    mode: str,
    asym_hi: float = ASYM_HI,
) -> int:
    """
    Map signed-jump-asymmetry extreme → trade side.
    Fade: fade imbalance. With: continue. Both: With else Fade.
    """
    if mode not in MODE_NAMES:
        return 0
    if not (np.isfinite(asymmetry) and np.isfinite(asym_hi) and asym_hi > 0):
        return 0
    a = float(asymmetry)
    if abs(a) < float(asym_hi):
        return 0
    if a > 0:
        d = 1
    elif a < 0:
        d = -1
    else:
        return 0
    fade = -d
    with_side = d
    if mode == "AsymFade":
        return fade
    if mode == "AsymWith":
        return with_side
    # AsymBoth: With preferred; else Fade
    return with_side


def assert_signed_jump_asymmetry_htf_geometry() -> None:
    """Toy: jump cluster with bullish signed imbalance → Fade shorts; With longs."""
    rng = np.random.default_rng(23)
    # Quiet body (≥96) + mostly UP jumps so signed asymmetry is strongly positive
    body = rng.normal(0.0, 0.00015, size=120)
    up_spikes = np.array(
        [
            0.0065,
            0.0071,
            0.0059,
            0.0068,
            0.0074,
            0.0062,
            0.0069,
            0.0057,
            0.0070,
            0.0064,
            -0.0008,  # tiny down (well below jump thr once scale set by quiet body)
            0.0066,
            0.0072,
            0.0058,
            0.0063,
            0.0067,
            0.0073,
            0.0061,
            0.0060,
            0.0068,
            0.0071,
            0.0056,
            0.0069,
            0.0065,
        ]
    )
    r = np.concatenate([body, up_spikes])
    a, nj = rolling_signed_jump_asymmetry(r, 96, JUMP_Z, MIN_JUMPS)
    last_a = float(a[-1])
    last_n = float(nj[-1])
    if not (np.isfinite(last_n) and last_n >= MIN_JUMPS):
        raise RuntimeError(f"expected toy jump cluster ≥{MIN_JUMPS}, got n={last_n}")
    if not (np.isfinite(last_a) and last_a >= ASYM_HI):
        raise RuntimeError(
            f"expected high positive signed asymmetry ≥{ASYM_HI}, got {last_a}"
        )
    if asym_side(last_a, "AsymFade", ASYM_HI) != -1:
        raise RuntimeError("AsymFade must fade positive signed-jump imbalance")
    if asym_side(last_a, "AsymWith", ASYM_HI) != 1:
        raise RuntimeError("AsymWith must follow positive signed-jump imbalance")
    if asym_side(last_a, "AsymBoth", ASYM_HI) != 1:
        raise RuntimeError("AsymBoth prefers With under positive asymmetry")
    if asym_side(0.0, "AsymFade", ASYM_HI) != 0:
        raise RuntimeError("non-extreme must be flat")
    if asym_side(0.20, "AsymFade", ASYM_HI) != 0:
        raise RuntimeError("|a|<ASYM_HI must be flat")
    # Distinctness: asymmetry ∈[-1,1], not an unsigned intensity fraction of bars
    if not (-1.0 <= last_a <= 1.0):
        raise RuntimeError("signed jump asymmetry must lie in [-1,1]")
    # Intensity of same window would be n_jumps/win — different scalar
    intensity_proxy = last_n / 96.0
    if abs(last_a - intensity_proxy) < 1e-6:
        raise RuntimeError("asymmetry must not equal intensity fraction")


def strat_signed_jump_asymmetry_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Jump-cluster signed large-move imbalance → fade / with / both."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "AsymFade")
    look = int(params.get("jump_look", LOOK_H1))
    asym_hi = float(params.get("asym_hi", ASYM_HI))
    jump_z = float(params.get("jump_z", JUMP_Z))
    min_jumps = int(params.get("min_jumps", MIN_JUMPS))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 12:
        raise ValueError("jump_look invalid")
    if asym_hi <= 0 or asym_hi > 1.0:
        raise ValueError("asym_hi must be in (0,1]")
    if jump_z <= 0:
        raise ValueError("jump_z must be > 0")
    if min_jumps < 1:
        raise ValueError("min_jumps must be ≥1")

    atr = _atr(bars, atr_len)
    rets = log_returns(bars["close"])
    asym, _nj = rolling_signed_jump_asymmetry(rets, look, jump_z, min_jumps)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        a = float(asym[e])
        aa = float(atr[e])
        if not (np.isfinite(a) and np.isfinite(aa) and aa > 0):
            continue
        side = asym_side(a, mode, asym_hi)
        if side == 0:
            continue
        c = float(bars["close"][e])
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
                reason="SIGNED_JUMP_ASYMMETRY_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_signed_jump_asymmetry_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_signed_jump_asymmetry_htf_runners requires w2 module or prior bind"
        )
    runners = {"signed_jump_asymmetry_htf": strat_signed_jump_asymmetry_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "LOOK_H1",
    "LOOK_H4",
    "MODE_NAMES",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "JUMP_Z",
    "ASYM_HI",
    "MIN_JUMPS",
    "assert_signed_jump_asymmetry_htf_geometry",
    "bind_wave2_helpers",
    "log_returns",
    "register_signed_jump_asymmetry_htf_runners",
    "rolling_signed_jump_asymmetry",
    "asym_side",
    "strat_signed_jump_asymmetry_htf",
]
