"""
RESEARCH_ONLY — Thick-edge candidate: pin-ekop HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ espread-rspread-htf — ES−RS |ES−RS| adverse-selection mid-horizon.
  - ≠ mrr-htf — Madhavan–Richardson–Roomans (1997) unexpected-q |λ|.
  - ≠ huang-stoll-htf — HS (1997) three-way φ/θ/IH.
  - ≠ glosten-harris-htf — GH (1988) λ/ψ on continuous s + Δq.
  - ≠ hasbrouck-gibbs-htf — Hasbrouck (2009) Gibbs latent q MCMC.
  - ≠ holden-edge-htf — Holden (2009) EDGE two-moment GMM.
  - ≠ effective-tick-htf — Effective Tick clustering F1–F8.
  - ≠ pastor-stambaugh-liquidity-htf — PS (2003) γ.
  - ≠ amihud-illiquidity-htf — Amihud (2002) |r|/V.
  - ≠ fht-zero-return-spread-htf — FHT (2017) z×σ.
  - ≠ abdi-ranaldo-spread-htf — Abdi–Ranaldo mid-range S.
  - ≠ corwin-schultz-spread-htf — Corwin–Schultz two-bar HL.
  - ≠ roll-effective-spread-htf — Roll serial-cov S.
  - ≠ vpin-toxicity-proxy-htf — equal-VOLUME-bucket τ (≠ time-block PIN).
  - ≠ kyle-lambda-proxy-htf — λ=|ΔP|/|Σs|.
  - ≠ order-flow-imbalance-htf — rolling FIXED-BAR |OFI| LEVEL (continuous Σs).
  - ≠ absorption / VDE / CDD / SVP / RVOL / body-gap / jump / MEANREV / ISO

Mechanism (frozen before any cell result) — Easley–Kiefer–O'Hara–Paperman PIN:
  Informed-trade probability from B/S counts on time blocks (≠ VPIN volume buckets;
  ≠ OFI continuous signed-volume level; ≠ ES−RS mid-horizon):
  - s_t = V·(2·CLV−1); q_t = sign(s_t) with last non-zero carry.
  - Window PIN_WIN=24 bars; block PIN_BLOCK=4 → N_BLOCKS=6 pseudo-days (a priori).
  - Per block d: B_d = #bars with q>0; S_d = #bars with q<0 (count, not Σs).
  - Moment proxies (causal rolling, ending at i):
      α̂ = fraction of blocks with |B_d − S_d| ≥ 1  (info-event rate)
      μ̂ = mean(|B_d − S_d|) over info blocks (else 0)
      ε̂ = mean(min(B_d, S_d)) over all blocks
      denom = α̂·μ̂ + 2·ε̂
      PIN = (α̂·μ̂) / denom if denom>ε else 0   ∈ [0,1]
  - Direction d = sign(Δclose) at climax bar.
  - Climax when PIN[j] ≥ CLIMAX_MULT · mean(PIN[j−LOOK+1 … j]) and PIN[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0 a priori).
  - Fade: within FADE_MAX, PIN[i] ≤ FADE_FRAC · climax_PIN
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - PinFade → −d; PinWith → +d; PinBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

from a6research.amihud_illiquidity_htf_strats_v1 import one_bar_delta
from a6research.glosten_harris_htf_strats_v1 import trade_direction_from_signed
from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("PinFade", "PinWith", "PinBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# PIN time-block window (≠ VPIN equal-volume buckets; ≠ OFI continuous Σs; ≠ ER_WIN identity).
PIN_WIN = 24
PIN_BLOCK = 4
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
            "pin_ekop_htf: call bind_wave2_helpers() after bootstrap()"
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


def _pin_from_blocks(q: np.ndarray, j0: int, j1: int, block: int) -> float:
    """
    Moment PIN on q[j0:j1+1] split into blocks of `block` bars.
    Returns PIN in [0,1] or 0 if undefined.
    """
    n = j1 - j0 + 1
    if n < block or block < 1:
        return 0.0
    n_blocks = n // block
    if n_blocks < 2:
        return 0.0
    # Align to end: use last n_blocks*block bars
    start = j1 - n_blocks * block + 1
    abs_diffs: List[float] = []
    mins: List[float] = []
    info_n = 0
    for b in range(n_blocks):
        a0 = start + b * block
        a1 = a0 + block
        bb = 0
        ss = 0
        for k in range(a0, a1):
            qk = float(q[k])
            if qk > 0:
                bb += 1
            elif qk < 0:
                ss += 1
        diff = abs(bb - ss)
        abs_diffs.append(float(diff))
        mins.append(float(min(bb, ss)))
        if diff >= 1:
            info_n += 1
    alpha = float(info_n) / float(n_blocks)
    if info_n > 0:
        mu = float(np.mean([d for d in abs_diffs if d >= 1.0 - 1e-15]))
    else:
        mu = 0.0
    eps_u = float(np.mean(mins)) if mins else 0.0
    numer = alpha * mu
    denom = numer + 2.0 * eps_u
    if denom <= EPS:
        return 0.0
    pin = numer / denom
    if not np.isfinite(pin):
        return 0.0
    return float(min(max(pin, 0.0), 1.0))


def pin_ekop_intensity(
    bars: np.ndarray, win: int = PIN_WIN, block: int = PIN_BLOCK
) -> np.ndarray:
    """
    Causal rolling EKOP moment PIN ending at i.
    Index < win → NaN; invalid → 0.
    """
    if win < 8:
        raise ValueError("pin win must be >= 8")
    if block < 2 or win % block != 0:
        raise ValueError("pin block must divide win and be >= 2")
    signed, _vol = signed_volume_series(bars)
    q = trade_direction_from_signed(signed)
    n = len(q)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(win, n):
        j0 = i - win + 1
        pin = _pin_from_blocks(q, j0, i, block)
        out[i] = float(pin) if pin > EPS else 0.0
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


def is_pin_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    if lam_i <= EPS or mean_lam <= EPS:
        return False
    return float(lam_i) >= float(climax_mult) * float(mean_lam)


def find_pin_fade(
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
        if not is_pin_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = float(intensity[j])
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or float(intensity[i]) > float(fade_frac) * best_lam:
        return 0, -1
    if is_pin_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def pin_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "PinWith":
        return d
    if mode == "PinFade":
        return -d
    return -d


def assert_pin_ekop_htf_geometry() -> None:
    intens = np.array([0.1, 0.1, 0.1, 0.1, 0.5, 0.15], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(intens, look=4)
    side, j = find_pin_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected pin fade at j=4 sign=+1 got side={side} j={j}")
    if pin_side(1, "PinFade") != -1:
        raise RuntimeError("PinFade must fade up-bounce")
    if pin_side(1, "PinWith") != 1:
        raise RuntimeError("PinWith must follow up-bounce")
    if pin_side(1, "PinBoth") != -1:
        raise RuntimeError("PinBoth prefers fade")
    side2, _ = find_pin_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire pin fade")
    if not is_pin_climax(0.5, 0.2, 2.0):
        raise RuntimeError("pin climax gate broken")

    # Unit: alternating balanced blocks → low PIN; one-sided → high PIN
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
    # Balanced q: +-+-+- ... → PIN near 0
    bars_bal = np.zeros(n, dtype=dtype)
    mid = 100.0
    for i in range(n):
        q = 1.0 if (i % 2 == 0) else -1.0
        half = 0.05
        low = mid - half
        high = mid + half
        clv = 0.5 * (q + 1.0)
        close = low + clv * (high - low)
        bars_bal["time"][i] = i
        bars_bal["open"][i] = mid
        bars_bal["high"][i] = high
        bars_bal["low"][i] = low
        bars_bal["close"][i] = close
        bars_bal["tick_volume"][i] = 100.0
    pin_bal = pin_ekop_intensity(bars_bal, win=PIN_WIN, block=PIN_BLOCK)
    warm = PIN_WIN
    if np.any(np.isfinite(pin_bal[:warm])):
        raise RuntimeError("PIN before warm must be NaN")
    if float(np.nanmean(pin_bal[warm:])) > 0.15:
        raise RuntimeError(
            f"balanced blocks should yield low PIN got {float(np.nanmean(pin_bal[warm:]))}"
        )

    # One-sided buys → high PIN
    bars_buy = np.zeros(n, dtype=dtype)
    for i in range(n):
        half = 0.05
        low = mid - half
        high = mid + half
        close = high - 0.001
        bars_buy["time"][i] = i
        bars_buy["open"][i] = mid
        bars_buy["high"][i] = high
        bars_buy["low"][i] = low
        bars_buy["close"][i] = close
        bars_buy["tick_volume"][i] = 100.0
    pin_buy = pin_ekop_intensity(bars_buy, win=PIN_WIN, block=PIN_BLOCK)
    if float(np.nanmean(pin_buy[warm:])) < 0.5:
        raise RuntimeError(
            f"one-sided buys should yield high PIN got {float(np.nanmean(pin_buy[warm:]))}"
        )

    # ≠ ES−RS path
    from a6research.espread_rspread_htf_strats_v1 import espread_rspread_intensity

    er = espread_rspread_intensity(bars_buy, win=24, tau=1)
    er_w = 24 + 1
    if np.allclose(
        np.nan_to_num(pin_buy[max(warm, er_w) :], nan=0.0),
        np.nan_to_num(er[max(warm, er_w) :], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("PIN path must not be identical to ES−RS path")

    # ≠ OFI continuous |Σs| ratio shape (counts vs signed volume sum)
    from a6research.order_flow_imbalance_htf_strats_v1 import (
        rolling_ofi_ratio,
        signed_volume_series as ofi_signed_vol,
    )

    s_ofi, v_ofi = ofi_signed_vol(bars_buy)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=PIN_WIN)
    if np.allclose(
        np.nan_to_num(pin_buy[warm:], nan=0.0),
        np.nan_to_num(np.abs(ofi[warm:]), nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("PIN path must not be identical to OFI ratio path")


def strat_pin_ekop_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "PinFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    pin_win = int(params.get("pin_win", PIN_WIN))
    pin_block = int(params.get("pin_block", PIN_BLOCK))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or pin_win != PIN_WIN or pin_block != PIN_BLOCK:
        raise ValueError("look/fade_max/pin_win/pin_block invalid")

    atr = _atr(bars, atr_len)
    dp = one_bar_delta(bars)
    intensity = pin_ekop_intensity(bars, win=pin_win, block=pin_block)
    intens_fill = np.nan_to_num(intensity, nan=0.0)
    mean_lam = rolling_mean_mag(intens_fill, look)
    signs = bounce_signs(dp)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, pin_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_pin_fade(
            intensity, signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = pin_side(bounce_sign, mode)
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
                reason="PIN_EKOP_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_pin_ekop_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_pin_ekop_htf_runners requires w2 or prior bind"
        )
    runners = {"pin_ekop_htf": strat_pin_ekop_htf}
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
    "PIN_WIN",
    "PIN_BLOCK",
    "assert_pin_ekop_htf_geometry",
    "bind_wave2_helpers",
    "pin_ekop_intensity",
    "bounce_signs",
    "is_pin_climax",
    "find_pin_fade",
    "pin_side",
    "register_pin_ekop_htf_runners",
    "strat_pin_ekop_htf",
]
