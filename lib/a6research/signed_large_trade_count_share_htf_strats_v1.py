"""
RESEARCH_ONLY — Thick-edge candidate: signed-large-trade-count-share HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ large-trade-count-share-htf — *unsigned* count share n(large)/n(trades)
    (here = *signed* count net share (n(large buy)−n(large sell))/n(trades)).
  - ≠ signed-large-trade-share-htf — *signed volume* net share
    sum(signed_V|large)/sum(V) (geometric: one mega buy + many mid sells of
    equal total V → SLTCS≈0 while SLTCS count can stay net-buy).
  - ≠ large-trade-share-htf — unsigned volume share sum(V|large)/sum(V).
  - ≠ trade-size-htf — conditional *mean* V | trade-event bars.
  - ≠ trade-duration-htf — mean inter-trade *waiting time*.
  - ≠ quote-duration / quote-arrival-rate / trade-quote-ratio /
    quote-revision-intensity.
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN / OFI /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE /
    SIGNED_LARGE_TRADE_SHARE / LARGE_TRADE_COUNT_SHARE — exhausted;
    this is signed large-trade *count* net share.

Mechanism (frozen before any cell result) — signed large-trade *count* net share:
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Trade-event flag:
      trade_flag_t = 1 if V_t ≥ VOL_FLOOR else 0
    (VOL_FLOOR=1.0 a priori).
  - Rolling mean size μ_i over SLTCS_WIN (a priori = 24) on trade-event bars.
  - Large flag: V_t ≥ LARGE_K · μ_i (LARGE_K=1.5 a priori; frozen).
  - Signed count share:
      SLTCS_i = (n(large buy) − n(large sell)) / n(trade-event in W)
      buy:= large & signed_V>0; sell:= large & signed_V<0; signed≈0 ignored.
      if no trade-event → NaN.
    Warm → NaN. Ratio in [-1,1]; ≠ LTCS unsigned count; ≠ SLTCS signed volume;
    ≠ LTS unsigned volume; ≠ TS mean; ≠ OFI all-print volume ratio.
  - Direction d = sign(SLTCS).
  - Climax when |SLTCS|[j] ≥ CLIMAX_MULT · mean(|SLTCS|[j−LOOK+1 … j])
    and |SLTCS|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |SLTCS|[i] ≤ FADE_FRAC · climax_|SLTCS|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - SltcsFade → −d; SltcsWith → +d; SltcsBoth → Fade preferred.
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

MODE_NAMES = ("SltcsFade", "SltcsWith", "SltcsBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Signed-large-trade-share window / volume event floor / large threshold vs mean size.
SLTCS_WIN = 24
VOL_FLOOR = 1.0
LARGE_K = 1.5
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
            "signed_large_trade_count_share_htf: call bind_wave2_helpers() after bootstrap()"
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
    if "tick_volume" in bars.dtype.names:
        v = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        v = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        raise ValueError("bars missing tick_volume/real_volume")
    return np.nan_to_num(v, nan=0.0)


def signed_large_trade_count_share_series(
    bars: np.ndarray,
    win: int = SLTCS_WIN,
    vol_floor: float = VOL_FLOOR,
    large_k: float = LARGE_K,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal *signed* large-trade *count* net share.

    SLTCS = (n(large buy) − n(large sell)) / n(trade-event) on trade-event bars in W.
    buy := large & signed_V > 0; sell := large & signed_V < 0.

    Returns
    -------
    share : ratio in [-1,1]; warm / empty → NaN
    shock_signs : sign(SLTCS) at i (0 if |SLTCS|≈0 or NaN)
    """
    if win < 4:
        raise ValueError("sltcs win must be >= 4")
    if large_k <= 1.0 + EPS:
        raise ValueError("large_k must be > 1 (else share collapses)")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    trade_flag = (vol >= float(vol_floor) - EPS).astype(np.float64)

    share = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        mask = trade_flag[start : i + 1] > 0.5
        if not np.any(mask):
            share[i] = np.nan
            shock_signs[i] = 0
            continue
        vv = vol[start : i + 1][mask]
        ss = signed[start : i + 1][mask]
        n_trades = int(np.sum(mask))
        if n_trades < 1:
            share[i] = np.nan
            shock_signs[i] = 0
            continue
        mu = float(np.mean(vv))
        if not np.isfinite(mu) or mu <= EPS:
            share[i] = np.nan
            shock_signs[i] = 0
            continue
        thr = float(large_k) * mu
        large_mask = vv >= thr - EPS
        if not np.any(large_mask):
            net_count = 0.0
        else:
            ss_l = ss[large_mask]
            n_buy = int(np.sum(ss_l > EPS))
            n_sell = int(np.sum(ss_l < -EPS))
            net_count = float(n_buy - n_sell)
        share[i] = net_count / float(n_trades)
        if abs(share[i]) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if share[i] > 0 else -1
    return share, shock_signs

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


def is_sltcs_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |SLTCS| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_sltcs_fade(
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
        if not is_sltcs_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_sltcs_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def sltcs_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "SltcsWith":
        return d
    if mode == "SltcsFade":
        return -d
    return -d


def assert_signed_large_trade_count_share_htf_geometry() -> None:
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_sltcs_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected sltcs fade at j=4 sign=+1 got side={side} j={j}")
    if sltcs_side(1, "SltcsFade") != -1:
        raise RuntimeError("SltcsFade must fade signed-large-count-share regime")
    if sltcs_side(1, "SltcsWith") != 1:
        raise RuntimeError("SltcsWith must follow signed-large-count-share regime")
    if sltcs_side(1, "SltcsBoth") != -1:
        raise RuntimeError("SltcsBoth prefers fade")
    side2, _ = find_sltcs_fade(
        intens, signs, mean_lam, i=4, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side2 != 0:
        raise RuntimeError("climax bar itself must not fire sltcs fade")
    if not is_sltcs_climax(0.9, 0.2, 2.0):
        raise RuntimeError("sltcs climax gate broken")
    if not is_sltcs_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("sltcs climax must use |SLTCS|")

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
    warm = SLTCS_WIN + 2
    lo = warm

    def _mk(close_off: float, vol: float, i: int, base: float = 100.0, half: float = 0.05):
        m = base + 0.02 * i
        return m, m + half, m - half, m + close_off, vol

    # Uniform small prints → no large → SLTCS≈0.
    bars_small = np.zeros(n, dtype=dtype)
    for i in range(n):
        o, h, l, c, v = _mk(0.02, 100.0, i)
        bars_small["time"][i] = i
        bars_small["open"][i] = o
        bars_small["high"][i] = h
        bars_small["low"][i] = l
        bars_small["close"][i] = c
        bars_small["tick_volume"][i] = v

    sh_small, _ = signed_large_trade_count_share_series(
        bars_small, win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    if np.any(np.isfinite(sh_small[:warm])):
        raise RuntimeError("SLTCS before warm must be NaN")
    small_m = float(np.nanmean(sh_small[warm:]))
    if not (np.isfinite(small_m) and abs(small_m) < 1e-9):
        raise RuntimeError(f"uniform-small SLTCS must be ~0 got {small_m}")

    # One-sided fat buys: close near high → positive signed; SLTCS >> 0.
    bars_buy = np.zeros(n, dtype=dtype)
    for i in range(n):
        fat = (i % 12) == 0
        o, h, l, c, v = _mk(0.045 if fat else 0.02, 8000.0 if fat else 100.0, i)
        bars_buy["time"][i] = i
        bars_buy["open"][i] = o
        bars_buy["high"][i] = h
        bars_buy["low"][i] = l
        bars_buy["close"][i] = c
        bars_buy["tick_volume"][i] = v
    sh_buy, signs_buy = signed_large_trade_count_share_series(
        bars_buy, win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    buy_m = float(np.nanmean(sh_buy[warm:]))
    # Count share ≈ 2/24 ≈ 0.083 on 1-fat-per-12 (≪ volume-weighted SLTS).
    if not (np.isfinite(buy_m) and buy_m > 0.04):
        raise RuntimeError(f"one-sided fat-buy SLTCS must be >>0 got {buy_m}")
    if int(np.nanmax(signs_buy[warm:])) < 1:
        raise RuntimeError("fat-buy path must produce + shock signs")

    # ≠ SLTS signed *volume* net share — geometric:
    # 5× large buy @2000 + 1× large sell @10000 → volume net≈0, count net-buy.
    from a6research.signed_large_trade_share_htf_strats_v1 import (
        signed_large_trade_share_series,
    )

    bars_vol_vs_count = np.zeros(n, dtype=dtype)
    for i in range(n):
        phase = i % 24
        o = 100.0 + 0.02 * i
        half = 0.05
        if phase < 5:
            c, v = o + 0.045, 2000.0  # large buys
        elif phase == 5:
            c, v = o - 0.045, 10000.0  # canceling large sell (volume)
        else:
            c, v = o + 0.02, 100.0
        bars_vol_vs_count["time"][i] = i
        bars_vol_vs_count["open"][i] = o
        bars_vol_vs_count["high"][i] = o + half
        bars_vol_vs_count["low"][i] = o - half
        bars_vol_vs_count["close"][i] = c
        bars_vol_vs_count["tick_volume"][i] = v
    sltcs_vc, _ = signed_large_trade_count_share_series(
        bars_vol_vs_count, win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    slts_vc, _ = signed_large_trade_share_series(
        bars_vol_vs_count, win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    sltcs_vc_m = float(np.nanmean(sltcs_vc[warm:]))
    slts_vc_abs = float(np.nanmean(np.abs(slts_vc[warm:])))
    sltcs_vc_v = np.nan_to_num(sltcs_vc[lo:], nan=0.0)
    slts_vc_v = np.nan_to_num(slts_vc[lo:], nan=0.0)
    if np.allclose(sltcs_vc_v, slts_vc_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SLTCS path must not be identical to SLTS signed-vol path")
    if float(np.max(np.abs(sltcs_vc_v - slts_vc_v))) < 1e-5:
        raise RuntimeError("SLTCS must diverge from SLTS by >=1e-5 on count≠vol synthetic")
    if not (np.isfinite(sltcs_vc_m) and sltcs_vc_m > 0.05):
        raise RuntimeError(
            f"5buy+1sell SLTCS count must be net-buy got {sltcs_vc_m}"
        )
    # Volume-weighted |SLTS| near 0 while count SLTCS stays clearly positive.
    if not (np.isfinite(slts_vc_abs) and slts_vc_abs < 0.15):
        raise RuntimeError(
            f"volume-cancel path |SLTS| must be ≪0.15 got {slts_vc_abs}"
        )
    if not (sltcs_vc_m > slts_vc_abs + 0.03):
        raise RuntimeError(
            f"SLTCS count must exceed |SLTS| on volume-cancel got "
            f"SLTCS={sltcs_vc_m} |SLTS|={slts_vc_abs}"
        )

    # ≠ LTCS unsigned count share — signed cancels while unsigned stays high.
    from a6research.large_trade_count_share_htf_strats_v1 import (
        large_trade_count_share_series,
    )

    # Symmetric alternating fat buy / fat sell → unsigned LTS/LTCS high, SLTCS ≈ 0.
    # Fat buy: close near high; fat sell: close near low; same size.
    bars_sym = np.zeros(n, dtype=dtype)
    for i in range(n):
        fat = (i % 12) == 0
        sell = fat and ((i // 12) % 2 == 1)
        off = -0.045 if sell else (0.045 if fat else 0.02)
        o, h, l, c, v = _mk(off, 8000.0 if fat else 100.0, i)
        bars_sym["time"][i] = i
        bars_sym["open"][i] = o
        bars_sym["high"][i] = h
        bars_sym["low"][i] = l
        bars_sym["close"][i] = c
        bars_sym["tick_volume"][i] = v

    from a6research.large_trade_share_htf_strats_v1 import large_trade_share_series

    lts_sym, _ = large_trade_share_series(
        bars_sym, win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    ltcs_sym, _ = large_trade_count_share_series(
        bars_sym, win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    sltcs_sym, _ = signed_large_trade_count_share_series(
        bars_sym, win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    lts_m = float(np.nanmean(lts_sym[warm:]))
    ltcs_m = float(np.nanmean(ltcs_sym[warm:]))
    sltcs_m = float(np.nanmean(np.abs(sltcs_sym[warm:])))
    if not (np.isfinite(lts_m) and lts_m > 0.3):
        raise RuntimeError(f"symmetric fat path LTS must be >>0 got {lts_m}")
    if not (np.isfinite(ltcs_m) and ltcs_m > 0.04):
        raise RuntimeError(f"symmetric fat path LTCS must be >>0 got {ltcs_m}")
    if not (np.isfinite(sltcs_m) and sltcs_m < 0.12):
        raise RuntimeError(
            f"symmetric fat buy/sell SLTCS |mean| must be ≪ LTS got |SLTCS|={sltcs_m} LTS={lts_m}"
        )
    lts_v = np.nan_to_num(lts_sym[lo:], nan=0.0)
    ltcs_v = np.nan_to_num(ltcs_sym[lo:], nan=0.0)
    sltcs_v = np.nan_to_num(sltcs_sym[lo:], nan=0.0)
    if np.allclose(lts_v, sltcs_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SLTCS path must not be identical to unsigned LTS path")
    if float(np.max(np.abs(lts_v - sltcs_v))) < 1e-5:
        raise RuntimeError("SLTCS must diverge from LTS by >=1e-5 on symmetric synthetic")
    if np.allclose(ltcs_v, sltcs_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SLTCS path must not be identical to unsigned LTCS path")
    if float(np.max(np.abs(ltcs_v - sltcs_v))) < 1e-5:
        raise RuntimeError("SLTCS must diverge from LTCS by >=1e-5 on symmetric synthetic")
    # Economic ranking: LTS/LTCS high; |SLTCS| near 0 on canceling large flow
    if not (lts_m > sltcs_m + 0.15):
        raise RuntimeError(
            f"LTS must exceed |SLTCS| on canceling large flow got LTS={lts_m} |SLTCS|={sltcs_m}"
        )
    if not (ltcs_m > sltcs_m + 0.02):
        raise RuntimeError(
            f"LTCS must exceed |SLTCS| on canceling large flow got LTCS={ltcs_m} |SLTCS|={sltcs_m}"
        )

    # ≠ TS conditional mean size
    from a6research.trade_size_htf_strats_v1 import trade_size_series

    bars_decouple = np.zeros(n, dtype=dtype)
    for i in range(n):
        o, h, l, c, v = _mk(0.02, 50.0 if (i % 2) == 0 else 5000.0, i, base=100.0)
        # mild close drift so signed ≠ 0
        c = o + (0.04 if (i % 3) else -0.03)
        bars_decouple["time"][i] = i
        bars_decouple["open"][i] = o
        bars_decouple["high"][i] = h
        bars_decouple["low"][i] = l
        bars_decouple["close"][i] = c
        bars_decouple["tick_volume"][i] = v
    slts_d, _ = signed_large_trade_count_share_series(
        bars_decouple, win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    ts_d, _ = trade_size_series(bars_decouple, win=24, vol_floor=VOL_FLOOR)
    slts_dv = np.nan_to_num(slts_d[lo:], nan=0.0)
    ts_dv = np.nan_to_num(ts_d[lo:], nan=0.0)
    if np.allclose(slts_dv, ts_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SLTCS path must not be identical to TS mean-size path")
    if float(np.max(np.abs(slts_dv - ts_dv))) < 1e-5:
        raise RuntimeError("SLTCS must diverge from TS by >=1e-5 on alternating synthetic")
    if not (float(np.nanmean(np.abs(slts_d[warm:]))) <= 1.0 + 1e-9):
        raise RuntimeError("SLTCS |share| must be ≤1")
    if not (float(np.nanmean(ts_d[warm:])) > 100.0):
        raise RuntimeError("TS mean must stay absolute-scale on alternating")

    # ≠ TD / QD / QAR / TQR / QRI
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series
    from a6research.quote_duration_htf_strats_v1 import quote_duration_series
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series
    from a6research.trade_quote_ratio_htf_strats_v1 import trade_quote_ratio_series
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )

    for name, series in (
        ("TD", trade_duration_series(bars_decouple, win=24, vol_floor=VOL_FLOOR)[0]),
        ("QD", quote_duration_series(bars_decouple, win=24, rev_floor=1e-5)[0]),
        ("QAR", quote_arrival_rate_series(bars_decouple, win=24, rev_floor=1e-5)[0]),
    ):
        other = np.nan_to_num(series[lo:], nan=0.0)
        if np.allclose(slts_dv, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SLTCS path must not be identical to {name} path")
        if float(np.max(np.abs(slts_dv - other))) < 1e-5:
            raise RuntimeError(f"SLTCS must diverge from {name} by >=1e-5")

    bars_tqr = np.zeros(n, dtype=dtype)
    half = 0.05
    base = 100.0
    for i in range(n):
        phase = i % 10
        m = base + (0.5 * i if phase != 5 else 0.0)
        vol_i = 200.0 if phase < 4 else (5000.0 if phase == 4 else 0.0)
        bars_tqr["time"][i] = i
        bars_tqr["open"][i] = m if phase != 5 else bars_tqr["open"][max(i - 1, 0)]
        bars_tqr["high"][i] = bars_tqr["open"][i] + half
        bars_tqr["low"][i] = bars_tqr["open"][i] - half
        bars_tqr["close"][i] = bars_tqr["open"][i] + (0.04 if phase == 4 else 0.02)
        bars_tqr["tick_volume"][i] = vol_i
    slts_m2, _ = signed_large_trade_count_share_series(
        bars_tqr, win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    tqr, _ = trade_quote_ratio_series(bars_tqr, win=24, rev_floor=1e-5)
    slts_mv = np.nan_to_num(slts_m2[lo:], nan=0.0)
    tqr_v = np.nan_to_num(tqr[lo:], nan=0.0)
    if np.allclose(slts_mv, tqr_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SLTCS path must not be identical to TQR mix path")

    qri, _ = quote_revision_intensity_series(bars_buy, win=24, flow_mult=1.5)
    slts_buy_v = np.nan_to_num(sh_buy[lo:], nan=0.0)
    qri_v = np.nan_to_num(qri[lo:], nan=0.0)
    if np.allclose(slts_buy_v, qri_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SLTCS path must not be identical to QRI intensity path")

    # ≠ OFI (all-print signed ratio — no large gate)
    from a6research.order_flow_imbalance_htf_strats_v1 import rolling_ofi_ratio

    # Many mid-size signed buys (below large thr) + rare large sells
    # → volume-weighted OFI can stay net-buy while SLTCS (large-only) is net-sell.
    bars_ofi = np.zeros(n, dtype=dtype)
    for i in range(n):
        large_sell = (i % 20) == 0
        o = 100.0 + 0.02 * i
        half = 0.05
        if large_sell:
            c = o - 0.045
            v = 5000.0
        else:
            c = o + 0.04
            v = 400.0
        bars_ofi["time"][i] = i
        bars_ofi["open"][i] = o
        bars_ofi["high"][i] = o + half
        bars_ofi["low"][i] = o - half
        bars_ofi["close"][i] = c
        bars_ofi["tick_volume"][i] = v
    s_ofi, v_ofi = signed_volume_series(bars_ofi)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=24)
    slts_ofi, _ = signed_large_trade_count_share_series(
        bars_ofi, win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    ofi_m = float(np.nanmean(ofi[warm:]))
    slts_ofi_m = float(np.nanmean(slts_ofi[warm:]))
    if not (np.isfinite(ofi_m) and ofi_m > 0.05):
        raise RuntimeError(f"OFI split path must be net-buy got OFI={ofi_m}")
    if not (np.isfinite(slts_ofi_m) and slts_ofi_m < -0.03):
        raise RuntimeError(
            f"SLTCS on large-sell path must be net-sell got SLTCS={slts_ofi_m}"
        )
    ofi_v = np.nan_to_num(ofi[lo:], nan=0.0)
    slts_ofi_v = np.nan_to_num(slts_ofi[lo:], nan=0.0)
    if np.allclose(slts_ofi_v, ofi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SLTCS path must not be identical to OFI path")
    if float(np.max(np.abs(slts_ofi_v - ofi_v))) < 1e-5:
        raise RuntimeError("SLTCS must diverge from OFI by >=1e-5 on split synthetic")

    # ≠ Kyle / Amihud / QS / ITS / ICX / IAS / PTIS / TID / DR / RHL
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )
    from a6research.impact_convexity_htf_strats_v1 import impact_convexity_series
    from a6research.impact_asymmetry_htf_strats_v1 import impact_asymmetry_series
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )
    from a6research.temp_impact_decay_htf_strats_v1 import temp_impact_decay_series
    from a6research.depth_replenishment_htf_strats_v1 import depth_replenishment_series
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )

    for name, arr in (
        ("QS", quote_slope_intensity(bars_buy, win=24, lag=0)),
        (
            "ITS",
            impact_term_structure_series(
                bars_buy, win=24, h_short=4, h_long=12, shock_mult=2.0
            )[0],
        ),
        ("ICX", impact_convexity_series(bars_buy, win=24, perm_h=12, shock_mult=2.0)[0]),
        ("IAS", impact_asymmetry_series(bars_buy, win=24, perm_h=12, shock_mult=2.0)[0]),
        (
            "PTIS",
            perm_temp_impact_share_series(
                bars_buy, win=24, perm_h=12, shock_mult=2.0
            )[0],
        ),
        ("TID", temp_impact_decay_series(bars_buy, win=24, tid_max=12, shock_mult=2.0)[0]),
        ("DR", depth_replenishment_series(bars_buy, win=24, dr_max=12)[0]),
        ("RHL", resilience_half_life_series(bars_buy, win=24, rhl_max=12, look=24)[0]),
        ("Amihud", amihud_illiquidity(bars_buy, win=12)),
    ):
        other = np.nan_to_num(arr[lo:], nan=0.0)
        if np.allclose(slts_buy_v, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SLTCS path must not be identical to {name} path")

    s, _v = signed_volume_series(bars_buy)
    dp_w = window_price_delta(bars_buy, win=12)
    sum_s = window_sum_signed(s, win=12)
    kyle = kyle_lambda_series(dp_w, sum_s)
    if np.allclose(slts_buy_v, np.nan_to_num(kyle[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SLTCS path must not be identical to Kyle λ path")


def strat_signed_large_trade_count_share_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "SltcsFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    sltcs_win = int(params.get("sltcs_win", SLTCS_WIN))
    vol_floor = float(params.get("vol_floor", VOL_FLOOR))
    large_k = float(params.get("large_k", LARGE_K))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1 or sltcs_win != SLTCS_WIN:
        raise ValueError("look/fade_max/sltcs_win invalid")
    if abs(large_k - LARGE_K) > 1e-12:
        raise ValueError("large_k must stay frozen at LARGE_K")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = signed_large_trade_count_share_series(
        bars,
        win=sltcs_win,
        vol_floor=vol_floor,
        large_k=large_k,
    )
    # Climax mean on |SLTCS|
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, sltcs_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_sltcs_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = sltcs_side(bounce_sign, mode)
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
                reason="SIGNED_LARGE_TRADE_COUNT_SHARE_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_signed_large_trade_count_share_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_signed_large_trade_count_share_htf_runners requires w2 or prior bind"
        )
    runners = {"signed_large_trade_count_share_htf": strat_signed_large_trade_count_share_htf}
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
    "SLTCS_WIN",
    "VOL_FLOOR",
    "LARGE_K",
    "assert_signed_large_trade_count_share_htf_geometry",
    "bind_wave2_helpers",
    "signed_large_trade_count_share_series",
    "bounce_signs",
    "is_sltcs_climax",
    "find_sltcs_fade",
    "sltcs_side",
    "register_signed_large_trade_count_share_htf_runners",
    "strat_signed_large_trade_count_share_htf",
]
