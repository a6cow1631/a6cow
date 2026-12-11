"""
RESEARCH_ONLY — multi-lag-ptis-return-crosscorr HTF.

PTIS × signed mid r at forward lag k≥2 (a priori LAG=2 primary).
≠ PTISRC lag-contemporaneous window (claimable ≈0.2782%/day);
≠ PTIS climax; ≠ CTC; ≠ PTISARC; ≠ paused / fake leverage.
ENABLE=false. Geometry-only on cloud; sealed 24-cell needs bars.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Sequence, Tuple

import numpy as np

from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("MlptisFade", "MlptisWith", "MlptisBoth")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
MLPTIS_WIN = 24
PTIS_WIN = 24
PERM_H_H1 = 12
PERM_H_H4 = 6
SHOCK_MULT = 2.0
# Primary a priori lag (≠ 1 / contemporaneous PTISRC window alignment).
PRIMARY_LAG = 2
# Follow-on lags (separate screens after primary; not in first 24-cell).
FOLLOWON_LAGS: Sequence[int] = (3, 4, 6, 8, 12)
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
            "multi_lag_ptis_return_crosscorr_htf: call bind_wave2_helpers() after bootstrap()"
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


def multi_lag_ptis_return_crosscorr_series(
    bars: np.ndarray,
    lag: int = PRIMARY_LAG,
    win: int = MLPTIS_WIN,
    ptis_win: int = PTIS_WIN,
    perm_h: int = PERM_H_H1,
    shock_mult: float = SHOCK_MULT,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal rolling centered cross-corr of PTIS[t] with r[t+lag], lag≥2.

    r[i]=(M[i]−M[i−1])/M[i−1]. For each i, window correlates PTIS[i-win+1:i+1]
    with ret[i-win+1+lag:i+1+lag] (forward lag). ≠ PTISRC same-index window.
    """
    if lag < 2:
        raise ValueError("multi-lag PTIS requires lag>=2 (lag=1 ≡ PTISRC path)")
    if win < 4:
        raise ValueError("mlptis win must be >= 4")
    if ptis_win < 4:
        raise ValueError("ptis_win must be >= 4")
    if perm_h < 1:
        raise ValueError("perm_h must be >= 1")

    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )

    mid = _mid_series(bars)
    ptis, _ = perm_temp_impact_share_series(
        bars, win=ptis_win, perm_h=perm_h, shock_mult=shock_mult
    )
    n = len(mid)
    ret = np.zeros(n, dtype=np.float64)
    for i in range(n):
        if i == 0:
            ret[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            ret[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        ret[i] = float(rr) if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + ptis_win + perm_h + lag + 1
    for i in range(warm, n - lag):
        sw = ptis[i - win + 1 : i + 1]
        rw = ret[i - win + 1 + lag : i + 1 + lag]
        if len(rw) != win:
            continue
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            mu_s += pv
            mu_r += float(rw[j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            aa = pv - mu_s
            bb = float(rw[j]) - mu_r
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
            rr = max(-1.0, min(1.0, rr))
        rho[i] = rr
        shock_signs[i] = 0 if abs(rr) <= EPS else (1 if rr > 0 else -1)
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


def is_mlptis_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_mlptis_fade(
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
        if not is_mlptis_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_mlptis_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def mlptis_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "MlptisWith":
        return d
    if mode == "MlptisFade":
        return -d
    return -d


def _synth_ptis_bars(n: int = 600) -> np.ndarray:
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    bars = np.zeros(n, dtype=dtype)
    mid = 100.0
    for i in range(n):
        sticky = ((i // 48) % 2) == 0
        sign = 1.0 if sticky else -1.0
        phase = i % 16
        shock = phase == 4
        if sticky:
            hold = 0 <= (phase - 4) <= 12
            step = (0.80 if shock else (0.0 if hold else 0.01)) * sign
            mid = mid + step
            half = 0.12
            vol = 8000.0 if shock else 1200.0
            close = mid + half * 0.85 * sign if shock else mid + half * 0.1 * sign
        else:
            if shock:
                mid = mid + 0.80 * sign
                half = 0.12
                vol = 8000.0
                close = mid + half * 0.85 * sign
            elif 5 <= phase <= 15:
                mid = mid - (0.80 / 11.0) * sign
                half = 0.10
                vol = 1200.0
                close = mid
            else:
                mid = mid + 0.01 * sign
                half = 0.08
                vol = 1200.0
                close = mid
        bars["time"][i] = i
        bars["open"][i] = mid
        bars["high"][i] = mid + half
        bars["low"][i] = mid - half
        bars["close"][i] = close
        bars["tick_volume"][i] = vol
        bars["real_volume"][i] = vol
    return bars


def assert_multi_lag_ptis_return_crosscorr_htf_geometry() -> None:
    """Fade helpers + lag≥2 ρ ≇ PTISRC same-index ρ."""
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_mlptis_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if mlptis_side(1, "MlptisFade") != -1 or mlptis_side(1, "MlptisWith") != 1:
        raise RuntimeError("sides")
    if not is_mlptis_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")

    bars = _synth_ptis_bars(600)
    from a6research.perm_temp_impact_share_return_crosscorr_htf_strats_v1 import (
        PTISRC_WIN,
        perm_temp_impact_share_return_crosscorr_series,
    )

    rho1, _ = perm_temp_impact_share_return_crosscorr_series(
        bars, win=PTISRC_WIN, ptis_win=PTIS_WIN, perm_h=PERM_H_H1
    )
    rho2, _ = multi_lag_ptis_return_crosscorr_series(
        bars, lag=2, win=MLPTIS_WIN, ptis_win=PTIS_WIN, perm_h=PERM_H_H1
    )
    rho3, _ = multi_lag_ptis_return_crosscorr_series(
        bars, lag=3, win=MLPTIS_WIN, ptis_win=PTIS_WIN, perm_h=PERM_H_H1
    )
    warm = MLPTIS_WIN + PTIS_WIN + PERM_H_H1 + PRIMARY_LAG + 1
    a = np.nan_to_num(rho1[warm:], nan=0.0)
    b = np.nan_to_num(rho2[warm : warm + len(a)], nan=0.0)
    if len(b) < len(a):
        a = a[: len(b)]
    if np.allclose(a, b):
        raise RuntimeError("lag2 ≡ PTISRC")
    if float(np.max(np.abs(a - b))) < 0.03:
        raise RuntimeError("lag2 too close to PTISRC")
    c = np.nan_to_num(rho3[warm : warm + len(a)], nan=0.0)
    if len(c) < len(a):
        a2 = a[: len(c)]
        b2 = b[: len(c)]
    else:
        a2, b2, c = a, b, c[: len(a)]
    if np.allclose(b2, c):
        raise RuntimeError("lag2 ≡ lag3")
    # lag=1 API must reject
    try:
        multi_lag_ptis_return_crosscorr_series(bars, lag=1)
        raise RuntimeError("lag=1 must raise")
    except ValueError:
        pass


def strat_multi_lag_ptis_return_crosscorr_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "MlptisFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    mlptis_win = int(params.get("mlptis_win", MLPTIS_WIN))
    ptis_win = int(params.get("ptis_win", PTIS_WIN))
    perm_h = int(params.get("perm_h", PERM_H_H1))
    lag = int(params.get("lag", PRIMARY_LAG))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if lag < 2:
        raise ValueError("lag must be >= 2")
    if look < 4 or fade_max < 1 or mlptis_win != MLPTIS_WIN or ptis_win != PTIS_WIN:
        raise ValueError("look/fade_max/mlptis_win invalid")
    if perm_h not in (PERM_H_H1, PERM_H_H4):
        raise ValueError("perm_h invalid")

    atr = _atr(bars, atr_len)
    intensity, shock_signs = multi_lag_ptis_return_crosscorr_series(
        bars, lag=lag, win=mlptis_win, ptis_win=ptis_win, perm_h=perm_h, shock_mult=SHOCK_MULT
    )
    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))
    mean_lam = rolling_mean_mag(intens_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, mlptis_win + ptis_win + perm_h + lag) + 2
    for e in range(warm, n - 2 - lag):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        bounce_sign, _j = find_mlptis_fade(
            intensity, shock_signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = mlptis_side(bounce_sign, mode)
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
                reason="MULTI_LAG_PTIS_RETURN_CROSSCORR_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_multi_lag_ptis_return_crosscorr_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_multi_lag_ptis_return_crosscorr_htf_runners requires w2 or prior bind"
        )
    runners = {"multi_lag_ptis_return_crosscorr_htf": strat_multi_lag_ptis_return_crosscorr_htf}
    w19.RUNNERS.update(runners)
    return runners


def declare_24_cell_books() -> List[dict[str, Any]]:
    """A priori 24-cell: 4 symbols × 2 TF × 3 modes; lag fixed PRIMARY_LAG=2."""
    symbols = ("EURUSD", "GBPUSD", "XAUUSD", "XAGUSD")
    books: List[dict[str, Any]] = []
    for sym in symbols:
        for tf, look, fade, perm_h, ts in (
            ("H1", LOOK_H1, FADE_MAX_H1, PERM_H_H1, RETEST_MAX_H1),
            ("H4", LOOK_H4, FADE_MAX_H4, PERM_H_H4, RETEST_MAX_H4),
        ):
            for mode in MODE_NAMES:
                books.append(
                    {
                        "cell_id": f"{sym}-MLPTIS-L{PRIMARY_LAG}-{tf}-{mode}-L{look}-F{fade}-W{MLPTIS_WIN}",
                        "symbol": sym,
                        "timeframe": tf,
                        "family": "multi-lag-ptis-return-crosscorr-htf",
                        "hypothesis": f"PTIS×r forward lag={PRIMARY_LAG} climax→fade",
                        "runner": "multi_lag_ptis_return_crosscorr_htf",
                        "params": {
                            "mode_name": mode,
                            "look": look,
                            "fade_max": fade,
                            "climax_mult": CLIMAX_MULT,
                            "fade_frac": FADE_FRAC,
                            "mlptis_win": MLPTIS_WIN,
                            "ptis_win": PTIS_WIN,
                            "perm_h": perm_h,
                            "lag": PRIMARY_LAG,
                            "time_stop_bars": ts,
                            "rr_overlay": 2.0,
                            "atr_len": 14,
                            "stop_atr_mult": 2.0,
                        },
                    }
                )
    assert len(books) == 24
    return books


__all__ = [
    "PRIMARY_LAG",
    "FOLLOWON_LAGS",
    "MLPTIS_WIN",
    "MODE_NAMES",
    "assert_multi_lag_ptis_return_crosscorr_htf_geometry",
    "bind_wave2_helpers",
    "declare_24_cell_books",
    "multi_lag_ptis_return_crosscorr_series",
    "register_multi_lag_ptis_return_crosscorr_htf_runners",
    "strat_multi_lag_ptis_return_crosscorr_htf",
]
