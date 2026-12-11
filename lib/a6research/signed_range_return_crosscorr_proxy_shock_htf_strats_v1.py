"""
RESEARCH_ONLY — Thick-edge candidate: signed-range-return-crosscorr-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (lag-1 centered signed-range × return_lag crosscorr).
After MRC ZERO_FAMILY_EXHAUSTED 0/24 ≈0.0823%/d (#761; not admitted).
Banned: ≠ RAC/ARAC/RNGAC/MRC; MEANREV_STAT; ≠ RACB.

Distinct from exhausted / paused / below-target families:
  - != #741 RAC; != #744 ARAC; != #758 RNGAC; != #761 MRC mid×range_lag
  - != UVARC/SVARC/UVRC; != classic SrrcFade/With/Both
  - != ATR/HistVol/Keltner/Donchian; != MEANREV_STAT; != BAR_PATTERN; != catalog

Mechanism (frozen before any cell result) — microstructure lag-1 signed-range×r ρ:
  - mid=(H+L)/2; r=Δmid/mid_lag; R=(H−L)/mid; Sr=sign(r)·R
  - ρ=mean((Sr−μ_Sr)(r_lag−μ_r))/√(var_Sr·var_r) over SRRC_WIN (pairs Sr[k], r[k−1])
  - demean ρ → SrrcFail/Clear/Both; oil_mass=0; ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("SrrcFail", "SrrcClear", "SrrcBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
SRRC_WIN = 24
VOL_FLOOR = 1.0
EPS = 1e-12
SRRC_FLOOR = 1e-5  # mean |demeaned ρ| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
SRRC_MIN_H1 = 2
SRRC_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18

# Peer refs = same-sleeve EW partner (signal-only). ≠ index US30/USTEC; ≠ basis log-z.

_REF_BARS: Dict[str, np.ndarray] = {}
_REF_TIME_INDEX: Dict[str, Dict[int, int]] = {}

_PANEL_BARS: Dict[str, Dict[str, np.ndarray]] = {}  # tf -> symbol -> bars


def clear_panel_cache() -> None:
    _PANEL_BARS.clear()
    clear_ref_cache()


def set_panel_bars(tf: str, symbol_bars: Dict[str, np.ndarray]) -> None:
    """Register full cross-section panel for a timeframe (causal align later)."""
    _PANEL_BARS[str(tf).upper()] = dict(symbol_bars)
    for sym, bars in symbol_bars.items():
        set_ref_bars(sym, tf, bars)


def align_panel_closes(traded_times: np.ndarray, tf: str) -> Dict[str, np.ndarray]:
    tf = str(tf).upper()
    if tf not in _PANEL_BARS:
        raise RuntimeError(f"panel bars not set for {tf}")
    out: Dict[str, np.ndarray] = {}
    for sym in _PANEL_BARS[tf]:
        out[sym] = align_ref_closes(traded_times, f"{sym}|{tf}")
    return out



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
            "signed_range_return_crosscorr_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
        )


def clear_ref_cache() -> None:
    _REF_BARS.clear()
    _REF_TIME_INDEX.clear()


def set_ref_bars(ref_symbol: str, tf: str, bars: np.ndarray) -> None:
    key = f"{ref_symbol}|{tf}"
    _REF_BARS[key] = bars
    _REF_TIME_INDEX[key] = {int(bars["time"][i]): i for i in range(len(bars))}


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


def look_for(tf: str) -> int:
    return LOOK_H1 if str(tf).upper() == "H1" else LOOK_H4


def eom_min_for(tf: str) -> int:
    return SRRC_MIN_H1 if str(tf).upper() == "H1" else SRRC_MIN_H4


def fade_max_for(tf: str) -> int:
    return FADE_MAX_H1 if str(tf).upper() == "H1" else FADE_MAX_H4


def retest_max_for(tf: str) -> int:
    return RETEST_MAX_H1 if str(tf).upper() == "H1" else RETEST_MAX_H4


def _ref_index_at_or_before(key: str, t: int) -> Optional[int]:
    idx_map = _REF_TIME_INDEX.get(key) or {}
    if t in idx_map:
        return int(idx_map[t])
    times = [tt for tt in idx_map if tt <= t]
    if not times:
        return None
    return int(idx_map[max(times)])


def align_ref_closes(traded_times: np.ndarray, key: str) -> np.ndarray:
    """Causal peer close aligned onto traded clock (NaN if no prior peer bar)."""
    ref = _REF_BARS.get(key)
    n = len(traded_times)
    out = np.full(n, np.nan, dtype=np.float64)
    if ref is None:
        return out
    ref_c = ref["close"]
    for i in range(n):
        ri = _ref_index_at_or_before(key, int(traded_times[i]))
        if ri is None:
            continue
        c = float(ref_c[ri])
        if np.isfinite(c) and c > 0:
            out[i] = c
    return out



def rolling_mean(x: np.ndarray, look: int) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 1:
        return out
    for i in range(look - 1, n):
        window = x[i - look + 1 : i + 1]
        if not np.all(np.isfinite(window)):
            continue
        out[i] = float(np.mean(window))
    return out

def rolling_sum(x: np.ndarray, look: int) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 1:
        return out
    for i in range(look - 1, n):
        window = x[i - look + 1 : i + 1]
        if not np.all(np.isfinite(window)):
            continue
        out[i] = float(np.sum(window))
    return out

def rolling_zscore(x: np.ndarray, look: int) -> np.ndarray:
    """Causal rolling z-score; uses only past `look` bars ending at i (inclusive)."""
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 2:
        return out
    for i in range(look - 1, n):
        window = x[i - look + 1 : i + 1]
        if not np.all(np.isfinite(window)):
            continue
        mu = float(np.mean(window))
        sd = float(np.std(window, ddof=0))
        if sd <= 1e-12:
            continue
        out[i] = (float(x[i]) - mu) / sd
    return out

def rolling_median(x: np.ndarray, look: int) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 1:
        return out
    for i in range(look - 1, n):
        window = x[i - look + 1 : i + 1]
        vals = window[np.isfinite(window)]
        if len(vals) < max(2, look // 2):
            continue
        out[i] = float(np.median(vals))
    return out

def rolling_std(x: np.ndarray, look: int) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 2:
        return out
    for i in range(look - 1, n):
        window = x[i - look + 1 : i + 1]
        vals = window[np.isfinite(window)]
        if len(vals) < max(2, look // 2):
            continue
        out[i] = float(np.std(vals))
    return out













def _bar_signed_volume(high: float, low: float, close: float, vol: float) -> float:
    if not (np.isfinite(high) and np.isfinite(low) and np.isfinite(close) and np.isfinite(vol)):
        return 0.0
    rng = high - low
    if abs(rng) <= EPS:
        return 0.0
    clv = (close - low) / rng
    return float(vol) * (2.0 * clv - 1.0)


def signed_volume_series(bars: np.ndarray):
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(bars)
    signed = np.zeros(n, dtype=np.float64)
    for i in range(n):
        signed[i] = _bar_signed_volume(
            float(bars["high"][i]),
            float(bars["low"][i]),
            float(bars["close"][i]),
            float(vol[i]) if np.isfinite(vol[i]) else 0.0,
        )
    return signed, vol


def _mid_series(bars: np.ndarray) -> np.ndarray:
    return 0.5 * (
        np.asarray(bars["high"], dtype=np.float64)
        + np.asarray(bars["low"], dtype=np.float64)
    )










def signed_range_return_crosscorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Causal lag-1 centered crosscorr of signed-range × return_lag (≠ RAC/ARAC/RNGAC/MRC)."""
    if win < 4:
        raise ValueError("srrc win must be >= 4")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    mid = _mid_series(bars)
    n = len(mid)
    r = np.zeros(n, dtype=np.float64)
    Sr = np.zeros(n, dtype=np.float64)
    for i in range(n):
        m = float(mid[i])
        h = float(high[i])
        l = float(low[i])
        if i == 0:
            r[i] = 0.0
            Sr[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        if not (np.isfinite(m0) and np.isfinite(m)) or abs(m0) <= EPS:
            r[i] = 0.0
        else:
            rv = (m - m0) / m0
            r[i] = rv if np.isfinite(rv) else 0.0
        if not (np.isfinite(m) and np.isfinite(h) and np.isfinite(l)) or abs(m) <= EPS:
            Sr[i] = 0.0
        else:
            R = (h - l) / m
            if not (np.isfinite(R) and R >= 0.0):
                Sr[i] = 0.0
            else:
                s = 1.0 if r[i] > 0 else (-1.0 if r[i] < 0 else 0.0)
                Sr[i] = s * R
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            mu_s += float(Sr[idx])
            mu_r += float(r[idx - 1])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            a = float(Sr[idx]) - mu_s
            b = float(r[idx - 1]) - mu_r
            num += a * b
            den_s += a * a
            den_r += b * b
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
    return rho


def mid_range_crosscorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#761 MRC path: lag-1 mid-return × range_lag — non-iso assert only."""
    if win < 4:
        raise ValueError("mrc helper win must be >= 4")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    mid = _mid_series(bars)
    n = len(mid)
    r = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)
    for i in range(n):
        m = float(mid[i])
        h = float(high[i])
        l = float(low[i])
        if not (np.isfinite(m) and np.isfinite(h) and np.isfinite(l)) or abs(m) <= EPS:
            R[i] = 0.0
        else:
            rr = (h - l) / m
            R[i] = rr if np.isfinite(rr) and rr >= 0.0 else 0.0
        if i == 0:
            r[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        if not (np.isfinite(m0) and np.isfinite(m)) or abs(m0) <= EPS:
            r[i] = 0.0
        else:
            rv = (m - m0) / m0
            r[i] = rv if np.isfinite(rv) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        mu_r = 0.0
        mu_R = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            mu_r += float(r[idx])
            mu_R += float(R[idx - 1])
        mu_r /= float(win)
        mu_R /= float(win)
        num = 0.0
        den_r = 0.0
        den_R = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            a = float(r[idx]) - mu_r
            b = float(R[idx - 1]) - mu_R
            num += a * b
            den_r += a * a
            den_R += b * b
        den = (den_r * den_R) ** 0.5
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
    return rho


def range_autocorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#758 RNGAC path: lag-1 centered relative-range AC — non-iso assert only."""
    if win < 4:
        raise ValueError("rngac helper win must be >= 4")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    mid = _mid_series(bars)
    n = len(mid)
    R = np.zeros(n, dtype=np.float64)
    for i in range(n):
        m = float(mid[i])
        h = float(high[i])
        l = float(low[i])
        if not (np.isfinite(m) and np.isfinite(h) and np.isfinite(l)) or abs(m) <= EPS:
            R[i] = 0.0
        else:
            rr = (h - l) / m
            R[i] = rr if np.isfinite(rr) and rr >= 0.0 else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        window = R[i - win + 1 : i + 1]
        mu = 0.0
        for j in range(win):
            mu += float(window[j])
        mu /= float(win)
        num = 0.0
        den = 0.0
        for k in range(1, win):
            a = float(window[k]) - mu
            b = float(window[k - 1]) - mu
            num += a * b
            den += a * a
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
    return rho


def unsigned_volume_abs_return_crosscorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#754 UVARC path: lag-1 centered V×|r_lag| — non-iso assert only."""
    if win < 4:
        raise ValueError("uvarc helper win must be >= 4")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    v = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    mid = _mid_series(bars)
    rabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            rabs[i] = 0.0
        else:
            rr = abs((m1 - m0) / m0)
            rabs[i] = rr if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        vw = v[i - win + 1 : i + 1]
        mu_v = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_v += float(vw[j])
            mu_r += float(rabs[i - win + j])
        mu_v /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_v = 0.0
        den_r = 0.0
        for j in range(win):
            a = float(vw[j]) - mu_v
            b = float(rabs[i - win + j]) - mu_r
            num += a * b
            den_v += a * a
            den_r += b * b
        den = (den_v * den_r) ** 0.5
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
    return rho


def signed_volume_abs_return_crosscorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#750 SVARC path: lag-1 centered s×|r_lag| — non-iso assert only."""
    if win < 4:
        raise ValueError("svarc helper win must be >= 4")
    _ = float(vol_floor)
    signed, _vol = signed_volume_series(bars)
    n = len(signed)
    s = np.nan_to_num(np.asarray(signed, dtype=np.float64), nan=0.0)
    mid = _mid_series(bars)
    rabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            rabs[i] = 0.0
        else:
            rr = abs((m1 - m0) / m0)
            rabs[i] = rr if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        sw = s[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(rabs[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            a = float(sw[j]) - mu_s
            b = float(rabs[i - win + j]) - mu_r
            num += a * b
            den_s += a * a
            den_r += b * b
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
    return rho



def trade_sign_abs_return_crosscorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#734 TSARC path: lag-1 centered σ×|r_lag| — non-iso assert only."""
    if win < 4:
        raise ValueError("tsarc helper win must be >= 4")
    _ = float(vol_floor)
    signed, _vol = signed_volume_series(bars)
    n = len(signed)
    sig = np.zeros(n, dtype=np.float64)
    for i in range(n):
        sv = float(signed[i]) if np.isfinite(signed[i]) else 0.0
        if abs(sv) <= EPS:
            sig[i] = 0.0
        elif sv > 0:
            sig[i] = 1.0
        else:
            sig[i] = -1.0
    mid = _mid_series(bars)
    rabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            rabs[i] = 0.0
        else:
            rr = abs((m1 - m0) / m0)
            rabs[i] = rr if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        sw = sig[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(rabs[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            a = float(sw[j]) - mu_s
            b = float(rabs[i - win + j]) - mu_r
            num += a * b
            den_s += a * a
            den_r += b * b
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
    return rho



def signed_volume_return_crosscorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#725 SVRC path: lag-1 centered s×r_lag — non-iso assert only."""
    if win < 4:
        raise ValueError("svrc helper win must be >= 4")
    _ = float(vol_floor)
    signed, _vol = signed_volume_series(bars)
    n = len(signed)
    s = np.nan_to_num(np.asarray(signed, dtype=np.float64), nan=0.0)
    mid = _mid_series(bars)
    r = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            r[i] = 0.0
        else:
            rr = (m1 - m0) / m0
            r[i] = rr if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        sw = s[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(r[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            a = float(sw[j]) - mu_s
            b = float(r[i - win + j]) - mu_r
            num += a * b
            den_s += a * a
            den_r += b * b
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
    return rho


def abs_return_autocorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#744 ARAC path: lag-1 centered |r| autocorr — non-iso assert only."""
    if win < 4:
        raise ValueError("arac helper win must be >= 4")
    _ = float(vol_floor)
    mid = _mid_series(bars)
    n = len(mid)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
        else:
            rr = abs((m1 - m0) / m0)
            aabs[i] = rr if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        window = aabs[i - win + 1 : i + 1]
        mu = 0.0
        for j in range(win):
            mu += float(window[j])
        mu /= float(win)
        num = 0.0
        den = 0.0
        for k in range(1, win):
            a = float(window[k]) - mu
            b = float(window[k - 1]) - mu
            num += a * b
            den += a * a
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
    return rho


def return_autocorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#741 RAC path: lag-1 centered signed-return autocorr — non-iso assert only."""
    if win < 4:
        raise ValueError("rac helper win must be >= 4")
    _ = float(vol_floor)
    mid = _mid_series(bars)
    n = len(mid)
    r = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            r[i] = 0.0
        else:
            rr = (m1 - m0) / m0
            r[i] = rr if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        window = r[i - win + 1 : i + 1]
        mu = 0.0
        for j in range(win):
            mu += float(window[j])
        mu /= float(win)
        num = 0.0
        den = 0.0
        for k in range(1, win):
            a = float(window[k]) - mu
            b = float(window[k - 1]) - mu
            num += a * b
            den += a * a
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
    return rho


def unsigned_volume_return_crosscorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#737 UVRC path: lag-1 centered V×r_lag — non-iso assert only."""
    if win < 4:
        raise ValueError("uvrc helper win must be >= 4")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    v = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    mid = _mid_series(bars)
    r = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            r[i] = 0.0
        else:
            rr = (m1 - m0) / m0
            r[i] = rr if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        vw = v[i - win + 1 : i + 1]
        mu_v = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_v += float(vw[j])
            mu_r += float(r[i - win + j])
        mu_v /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_v = 0.0
        den_r = 0.0
        for j in range(win):
            a = float(vw[j]) - mu_v
            b = float(r[i - win + j]) - mu_r
            num += a * b
            den_v += a * a
            den_r += b * b
        den = (den_v * den_r) ** 0.5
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
    return rho


def trade_sign_abs_return_crosscorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#734 TSARC path: lag-1 centered σ×|r_lag| — non-iso assert only."""
    if win < 4:
        raise ValueError("tsarc helper win must be >= 4")
    _ = float(vol_floor)
    signed, _vol = signed_volume_series(bars)
    n = len(signed)
    sig = np.zeros(n, dtype=np.float64)
    for i in range(n):
        sv = float(signed[i]) if np.isfinite(signed[i]) else 0.0
        if abs(sv) <= EPS:
            sig[i] = 0.0
        elif sv > 0:
            sig[i] = 1.0
        else:
            sig[i] = -1.0
    mid = _mid_series(bars)
    rabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            rabs[i] = 0.0
        else:
            rr = abs((m1 - m0) / m0)
            rabs[i] = rr if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        sw = sig[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(rabs[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            a = float(sw[j]) - mu_s
            b = float(rabs[i - win + j]) - mu_r
            num += a * b
            den_s += a * a
            den_r += b * b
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
    return rho


def trade_sign_return_crosscorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#730 TSRC path: lag-1 centered σ×r_lag — non-iso assert only."""
    if win < 4:
        raise ValueError("tsrc helper win must be >= 4")
    _ = float(vol_floor)
    signed, _vol = signed_volume_series(bars)
    n = len(signed)
    sig = np.zeros(n, dtype=np.float64)
    for i in range(n):
        sv = float(signed[i]) if np.isfinite(signed[i]) else 0.0
        if abs(sv) <= EPS:
            sig[i] = 0.0
        elif sv > 0:
            sig[i] = 1.0
        else:
            sig[i] = -1.0
    mid = _mid_series(bars)
    r = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            r[i] = 0.0
        else:
            rr = (m1 - m0) / m0
            r[i] = rr if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        sw = sig[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(r[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            a = float(sw[j]) - mu_s
            b = float(r[i - win + j]) - mu_r
            num += a * b
            den_s += a * a
            den_r += b * b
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
    return rho


def signed_volume_return_crosscorr_rho(
    bars: np.ndarray,
    win: int = SRRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#725 SVRC path: lag-1 centered s×r_lag cross-corr — non-iso assert only."""
    if win < 4:
        raise ValueError("svrc helper win must be >= 4")
    _ = float(vol_floor)
    signed, _vol = signed_volume_series(bars)
    n = len(signed)
    s = np.nan_to_num(np.asarray(signed, dtype=np.float64), nan=0.0)
    mid = _mid_series(bars)
    r = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            r[i] = 0.0
        else:
            rr = (m1 - m0) / m0
            r[i] = rr if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        sw = s[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(r[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            a = float(sw[j]) - mu_s
            b = float(r[i - win + j]) - mu_r
            num += a * b
            den_s += a * a
            den_r += b * b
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
    return rho


def unsigned_volume_autocorr_rho(bars: np.ndarray, win: int = SRRC_WIN) -> np.ndarray:
    """#718 UVAC path: centered lag-1 autocorr of V — non-iso assert only."""
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    v = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        window = v[i - win + 1 : i + 1]
        mu = float(np.mean(window))
        num = 0.0
        den = 0.0
        for k in range(1, len(window)):
            a = float(window[k]) - mu
            b = float(window[k - 1]) - mu
            num += a * b
            den += a * a
        if den <= EPS:
            r = 0.0
        else:
            r = float(num / den)
            if not np.isfinite(r):
                r = 0.0
            if r > 1.0:
                r = 1.0
            elif r < -1.0:
                r = -1.0
        rho[i] = r
    return rho


def signed_volume_autocorr_rho(bars: np.ndarray, win: int = SRRC_WIN) -> np.ndarray:
    """#713 SVAC path: uncentered lag-1 autocorr of s — non-iso assert only."""
    signed, _vol = signed_volume_series(bars)
    n = len(signed)
    s = np.nan_to_num(np.asarray(signed, dtype=np.float64), nan=0.0)
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        window = s[i - win + 1 : i + 1]
        num = 0.0
        den = 0.0
        for k in range(1, len(window)):
            a = float(window[k])
            b = float(window[k - 1])
            num += a * b
            den += a * a
        if den <= EPS:
            r = 0.0
        else:
            r = float(num / den)
            if not np.isfinite(r):
                r = 0.0
            if r > 1.0:
                r = 1.0
            elif r < -1.0:
                r = -1.0
        rho[i] = r
    return rho


def trade_sign_autocorr_rho(bars: np.ndarray, win: int = SRRC_WIN) -> np.ndarray:
    """#709 TSA path: lag-1 autocorr of σ=sign(s) — non-iso assert only."""
    signed, _vol = signed_volume_series(bars)
    n = len(signed)
    sig = np.zeros(n, dtype=np.float64)
    for i in range(n):
        sv = float(signed[i]) if np.isfinite(signed[i]) else 0.0
        if abs(sv) <= EPS:
            sig[i] = 0.0
        elif sv > 0:
            sig[i] = 1.0
        else:
            sig[i] = -1.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        window = sig[i - win + 1 : i + 1]
        num = 0.0
        den = 0.0
        for k in range(1, len(window)):
            a = float(window[k])
            b = float(window[k - 1])
            num += a * b
            den += a * a
        if den <= EPS:
            r = 0.0
        else:
            r = float(num / den)
            if not np.isfinite(r):
                r = 0.0
            if r > 1.0:
                r = 1.0
            elif r < -1.0:
                r = -1.0
        rho[i] = r
    return rho


def compute_srrc_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """SRRC shock — lag-1 centered signed-range × return_lag crosscorr demeaned.

    ρ=mean((Sr−μ_Sr)(r_lag−μ_r))/√(var_Sr·var_r); Sr=sign(r)·R; r=Δmid/mid_lag; demean over look.
    != #741 RAC; != #744 ARAC; != #758 RNGAC; != #761 MRC; != RACB; != classic SrrcFade/With/Both.
    """
    _ = sig_floor
    Lw = max(int(look), 4)
    rho = signed_range_return_crosscorr_rho(bars, win=SRRC_WIN)
    n = len(rho)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(rho, Lw)
    for i in range(n):
        if np.isfinite(rho[i]) and np.isfinite(mu[i]):
            dem[i] = float(rho[i]) - float(mu[i])
    srrc_z = rolling_zscore(dem, Lw)
    srrc_level = rolling_mean(np.abs(dem), Lw)
    return srrc_z, srrc_level

def is_srrc_arm(
    srrc_z: float, srrc_level: float, z_hi: float, srrc_floor: float
) -> bool:
    return (
        np.isfinite(srrc_z)
        and np.isfinite(srrc_level)
        and abs(float(srrc_z)) >= float(z_hi)
        and float(srrc_level) >= float(srrc_floor)
    )


def residual_direction(srrc_z: float) -> int:
    if not np.isfinite(srrc_z) or abs(float(srrc_z)) < 1e-12:
        return 0
    return 1 if float(srrc_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |srrc_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """SRRC shock fades → intensity collapses or sign flips."""
    if not (np.isfinite(z) and np.isfinite(z_ref)):
        return False
    if abs(float(z)) <= float(z_fail):
        return True
    if float(z_ref) > 0 and float(z) < 0:
        return True
    if float(z_ref) < 0 and float(z) > 0:
        return True
    return False


def fade_confirm_side(direction: int) -> int:
    if direction > 0:
        return -1
    if direction < 0:
        return 1
    return 0


def assert_signed_range_return_crosscorr_proxy_shock_htf_geometry() -> None:
    """Srrc Clear/Fail; != RAC; != ARAC; != RNGAC; != MRC."""
    n = 360
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    c = 100.0
    for i in range(n):
        bars["time"][i] = i
        if i < n // 2:
            # Up-moves with wide range → positive signed-range; couple to prior return
            q = 1.0 if (i % 2 == 0) else -1.0
            c = c + 0.10 * q
            pad = 0.60 if q > 0 else 0.07
        else:
            q = 1.0 if (i % 3 == 0) else -1.0
            c = c + 0.03 * q
            pad = 0.18 if (i % 4 == 0) else 0.06
        bars["open"][i] = c
        bars["high"][i] = c + pad
        bars["low"][i] = c - pad
        bars["close"][i] = c + 0.01 * q
        bars["tick_volume"][i] = 1000.0 + 20.0 * (i % 9)

    rho = signed_range_return_crosscorr_rho(bars, win=SRRC_WIN)
    warm = SRRC_WIN + 2
    mid_m = float(np.nanmean(np.abs(rho[warm : n // 2])))
    if not (np.isfinite(mid_m) and mid_m > 0.02):
        raise RuntimeError(f"SRRC |ρ| magnitude must be >0 got {mid_m}")
    if float(np.nanstd(rho[warm:])) < 1e-3:
        raise RuntimeError("SRRC ρ must vary")
    srrc_z, srrc_level = compute_srrc_z_level(bars, 24)
    if not np.any(np.isfinite(srrc_level)):
        raise RuntimeError("srrc_level must produce finite values")
    if not np.any(np.isfinite(srrc_z)):
        raise RuntimeError("srrc_z must produce finite values")
    if float(np.nanstd(srrc_z[np.isfinite(srrc_z)])) < 1e-9:
        raise RuntimeError("srrc_z must vary")
    rac = return_autocorr_rho(bars, win=SRRC_WIN)
    mask = np.isfinite(rho) & np.isfinite(rac) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask)) < 20:
        raise RuntimeError("need overlapping SRRC vs RAC samples")
    if float(np.max(np.abs(rho[mask] - rac[mask]))) < 1e-9:
        raise RuntimeError("SRRC ρ path must not be identical to RAC return AC")
    if float(np.mean(np.abs(rho[mask] - rac[mask]))) < 1e-3:
        raise RuntimeError("SRRC must diverge from RAC by >=1e-3 on synthetic")
    arac = abs_return_autocorr_rho(bars, win=SRRC_WIN)
    mask2 = np.isfinite(rho) & np.isfinite(arac) & (np.arange(n) >= warm)
    if float(np.max(np.abs(rho[mask2] - arac[mask2]))) < 1e-9:
        raise RuntimeError("SRRC ρ path must not be identical to ARAC |r| AC")
    if float(np.mean(np.abs(rho[mask2] - arac[mask2]))) < 1e-3:
        raise RuntimeError("SRRC must diverge from ARAC by >=1e-3 on synthetic")
    rngac = range_autocorr_rho(bars, win=SRRC_WIN)
    mask3 = np.isfinite(rho) & np.isfinite(rngac) & (np.arange(n) >= warm)
    if float(np.max(np.abs(rho[mask3] - rngac[mask3]))) < 1e-9:
        raise RuntimeError("SRRC ρ path must not be identical to RNGAC range AC")
    if float(np.mean(np.abs(rho[mask3] - rngac[mask3]))) < 1e-3:
        raise RuntimeError("SRRC must diverge from RNGAC by >=1e-3 on synthetic")
    mrc = mid_range_crosscorr_rho(bars, win=SRRC_WIN)
    mask4 = np.isfinite(rho) & np.isfinite(mrc) & (np.arange(n) >= warm)
    if float(np.max(np.abs(rho[mask4] - mrc[mask4]))) < 1e-9:
        raise RuntimeError("SRRC ρ path must not be identical to MRC mid×range")
    if float(np.mean(np.abs(rho[mask4] - mrc[mask4]))) < 1e-3:
        raise RuntimeError("SRRC must diverge from MRC by >=1e-3 on synthetic")
    if not is_srrc_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |srrc_z|>=Z_HI and level>=SRRC_FLOOR")
    if is_srrc_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny srrc_level must not arm (floor gate)")
    if is_srrc_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |srrc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(srrc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend srrc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend srrc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |srrc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SRRC_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("srrc_floor must stay locked at 1e-5")
    if SRRC_WIN != 24:
        raise RuntimeError("SRRC_WIN must stay locked at 24")
    if MODE_NAMES != ("SrrcFail", "SrrcClear", "SrrcBoth"):
        raise RuntimeError("modes must stay SrrcFail/SrrcClear/SrrcBoth (≠ RAC/RACB/MRC)")


def strat_signed_range_return_crosscorr_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Rngac Clear / Fail under |srrc_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "SrrcBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    srrc_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    srrc_floor = float(params.get("srrc_floor", SRRC_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if srrc_min < 1:
        raise ValueError("eom_min_bars>=1 required")
    if fade_max < 1 or retest_max < 1:
        raise ValueError("fade_max/retest_max>=1 required")
    if z_hi <= 0 or ext_z <= 0:
        raise ValueError("z_hi/ext_z must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")

    atr = _atr(bars, atr_len)
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    srrc_z, srrc_level = compute_srrc_z_level(bars, look)

    trades: List[Any] = []
    streak = 0
    armed = False
    arm_i = -1
    locked_z = float("nan")
    locked_dir = 0
    collapse_pending = False
    collapse_i = -1
    last_day = None
    start = max(atr_len, look * 2) + 2

    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        iz = float(srrc_z[e]) if np.isfinite(srrc_z[e]) else float("nan")
        al = float(srrc_level[e]) if np.isfinite(srrc_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_srrc_arm(iz, al, z_hi, srrc_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= srrc_min and d != 0 and np.isfinite(iz):
            armed = True
            arm_i = e
            locked_z = iz
            locked_dir = d
            collapse_pending = False
            collapse_i = -1

        if not armed:
            continue

        if arm_i >= 0 and (e - arm_i) > retest_max and not collapse_pending:
            armed = False
            arm_i = -1
            locked_z = float("nan")
            locked_dir = 0
            continue

        if day == last_day:
            continue

        if mode in ("SrrcClear", "SrrcBoth") and not collapse_pending:
            side = clear_confirm_side(iz, locked_z, locked_dir, ext_z)
            if side != 0:
                stop_dist = max(atr_mult * a, injected, 1e-12)
                take_dist = stop_dist * rr
                sim = _simulate_exits(
                    bars,
                    e,
                    side,
                    c,
                    float(stop_dist),
                    float(take_dist),
                    time_stop,
                    n - 1,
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
                        reason="CROSS_RANK_HTF",
                    )
                )
                last_day = day
                armed = False
                arm_i = -1
                locked_z = float("nan")
                locked_dir = 0
                collapse_pending = False
                collapse_i = -1
                continue

        if mode in ("SrrcFail", "SrrcBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "SrrcBoth":
                    side = fade_confirm_side(locked_dir)
                    if side != 0:
                        stop_dist = max(atr_mult * a, injected, 1e-12)
                        take_dist = stop_dist * rr
                        sim = _simulate_exits(
                            bars,
                            e,
                            side,
                            c,
                            float(stop_dist),
                            float(take_dist),
                            time_stop,
                            n - 1,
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
                                reason="CROSS_RANK_HTF",
                            )
                        )
                        last_day = day
                        armed = False
                        arm_i = -1
                        locked_z = float("nan")
                        locked_dir = 0
                        collapse_pending = False
                        collapse_i = -1
                    continue

            if mode == "SrrcFail" and collapse_pending:
                if collapse_i >= 0 and (e - collapse_i) > fade_max:
                    armed = False
                    arm_i = -1
                    locked_z = float("nan")
                    locked_dir = 0
                    collapse_pending = False
                    collapse_i = -1
                    continue
                side = fade_confirm_side(locked_dir)
                if side != 0:
                    stop_dist = max(atr_mult * a, injected, 1e-12)
                    take_dist = stop_dist * rr
                    sim = _simulate_exits(
                        bars,
                        e,
                        side,
                        c,
                        float(stop_dist),
                        float(take_dist),
                        time_stop,
                        n - 1,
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
                            reason="CROSS_RANK_HTF",
                        )
                    )
                    last_day = day
                    armed = False
                    arm_i = -1
                    locked_z = float("nan")
                    locked_dir = 0
                    collapse_pending = False
                    collapse_i = -1
                    continue

    return _dedup(trades)


def register_signed_range_return_crosscorr_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_signed_range_return_crosscorr_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"signed_range_return_crosscorr_proxy_shock_htf": strat_signed_range_return_crosscorr_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "SRRC_FLOOR",
    "SRRC_WIN",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "SRRC_MIN_H1",
    "SRRC_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "signed_range_return_crosscorr_rho",
    "mid_range_crosscorr_rho",
    "range_autocorr_rho",
    "return_autocorr_rho",
    "abs_return_autocorr_rho",
    "unsigned_volume_abs_return_crosscorr_rho",
    "assert_signed_range_return_crosscorr_proxy_shock_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "clear_panel_cache",
    "set_ref_bars",
    "set_panel_bars",
    "align_ref_closes",
    "align_panel_closes",
    "log_returns",
    "rolling_mean",
    "rolling_median",
    "rolling_std",
    "rolling_sum",
    "rolling_zscore",
    "compute_srrc_z_level",
    "is_srrc_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_signed_range_return_crosscorr_proxy_shock_htf_runners",
    "strat_signed_range_return_crosscorr_proxy_shock_htf",
]
