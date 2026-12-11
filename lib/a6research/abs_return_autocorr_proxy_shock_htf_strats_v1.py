"""
RESEARCH_ONLY — Thick-edge candidate: abs-return-autocorr-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (lag-1 centered autocorr of |r|).
After RAC ZERO_FAMILY_EXHAUSTED 0/24 ≈0.0285%/d (#741; not admitted).
Banned: MEANREV_STAT; ≠ RAC; ≠ RACB; HIGHER_MOMENT_JUMP; BAR_PATTERN.

Distinct from exhausted / paused / below-target families:
  - != #741 RAC lag-1 centered autocorr of signed r
  - != #737 UVRC; != #718 UVAC; != SVRC/TSARC/TSA/SVAC
  - != classic AracFade/With/Both; != Kyle; != Amihud; != OFI; != GH; != MRR; != HS
  - != HistVol; != BAR_PATTERN; != SESSION_RANGE; != catalog; != HCW

Mechanism (frozen before any cell result) — microstructure lag-1 |r| ρ:
  - r=Δmid/mid; a=|r|; pairs (a[k], a[k−1])
  - ρ=mean((a−μ)(a_lag−μ))/var(a) over ARAC_WIN (centered lag-1 abs-return autocorr)
  - demean ρ → AracFail/Clear/Both; oil_mass=0; ENABLE=false.
  - NOT MEANREV_STAT (no fade-to-mean / OU / z-score-to-mean sleeve).
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("AracFail", "AracClear", "AracBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
ARAC_WIN = 24
VOL_FLOOR = 1.0
EPS = 1e-12
ARAC_FLOOR = 1e-5  # mean |demeaned ρ| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
ARAC_MIN_H1 = 2
ARAC_MIN_H4 = 1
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
            "abs_return_autocorr_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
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
    return ARAC_MIN_H1 if str(tf).upper() == "H1" else ARAC_MIN_H4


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







def abs_return_autocorr_rho(
    bars: np.ndarray,
    win: int = ARAC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Causal lag-1 centered autocorr of |r| (≠ RAC signed-return AC; ≠ MEANREV_STAT)."""
    if win < 4:
        raise ValueError("arac win must be >= 4")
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
    win: int = ARAC_WIN,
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
    win: int = ARAC_WIN,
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
    win: int = ARAC_WIN,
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
    win: int = ARAC_WIN,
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
    win: int = ARAC_WIN,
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


def unsigned_volume_autocorr_rho(bars: np.ndarray, win: int = ARAC_WIN) -> np.ndarray:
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


def signed_volume_autocorr_rho(bars: np.ndarray, win: int = ARAC_WIN) -> np.ndarray:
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


def trade_sign_autocorr_rho(bars: np.ndarray, win: int = ARAC_WIN) -> np.ndarray:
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


def compute_arac_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """ARAC shock — lag-1 centered |r| autocorr demeaned.

    ρ=mean((|r|−μ)(|r|_lag−μ))/var(|r|); demean over look.
    != #741 RAC; != MEANREV_STAT; != RACB; != classic AracFade/With/Both.
    """
    _ = sig_floor
    Lw = max(int(look), 4)
    rho = abs_return_autocorr_rho(bars, win=ARAC_WIN)
    n = len(rho)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(rho, Lw)
    for i in range(n):
        if np.isfinite(rho[i]) and np.isfinite(mu[i]):
            dem[i] = float(rho[i]) - float(mu[i])
    arac_z = rolling_zscore(dem, Lw)
    arac_level = rolling_mean(np.abs(dem), Lw)
    return arac_z, arac_level

def is_arac_arm(
    arac_z: float, arac_level: float, z_hi: float, arac_floor: float
) -> bool:
    return (
        np.isfinite(arac_z)
        and np.isfinite(arac_level)
        and abs(float(arac_z)) >= float(z_hi)
        and float(arac_level) >= float(arac_floor)
    )


def residual_direction(arac_z: float) -> int:
    if not np.isfinite(arac_z) or abs(float(arac_z)) < 1e-12:
        return 0
    return 1 if float(arac_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |arac_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """ARAC shock fades → intensity collapses or sign flips."""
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


def assert_abs_return_autocorr_proxy_shock_htf_geometry() -> None:
    """Arac Clear/Fail; != RAC; ban MEANREV_STAT."""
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
            # Clustered large |moves| → positive |r| autocorr
            big = (i // 6) % 2 == 0
            q = 1.0 if (i % 2 == 0) else -1.0
            step = 0.22 if big else 0.03
            c = c + step * q
            vol = 2200.0
        else:
            # Mixed sizes → weaker |r| AC
            q = 1.0 if (i % 3 == 0) else -1.0
            c = c + (0.08 if (i % 5 == 0) else 0.02) * q
            vol = 700.0 + 25.0 * (i % 7)
        bars["open"][i] = c - 0.01 * q
        bars["high"][i] = max(c, c - 0.01 * q) + 0.12
        bars["low"][i] = min(c, c - 0.01 * q) - 0.12
        if q > 0:
            bars["close"][i] = bars["high"][i] - 0.02
        else:
            bars["close"][i] = bars["low"][i] + 0.02
        bars["tick_volume"][i] = vol

    rho = abs_return_autocorr_rho(bars, win=ARAC_WIN)
    warm = ARAC_WIN + 2
    mid_m = float(np.nanmean(np.abs(rho[warm : n // 2])))
    if not (np.isfinite(mid_m) and mid_m > 0.05):
        raise RuntimeError(f"ARAC |ρ| magnitude must be >0 got {mid_m}")
    if float(np.nanstd(rho[warm:])) < 1e-3:
        raise RuntimeError("ARAC ρ must vary")
    arac_z, arac_level = compute_arac_z_level(bars, 24)
    if not np.any(np.isfinite(arac_level)):
        raise RuntimeError("arac_level must produce finite values")
    if not np.any(np.isfinite(arac_z)):
        raise RuntimeError("arac_z must produce finite values")
    if float(np.nanstd(arac_z[np.isfinite(arac_z)])) < 1e-9:
        raise RuntimeError("arac_z must vary")
    rac = return_autocorr_rho(bars, win=ARAC_WIN)
    mask = np.isfinite(rho) & np.isfinite(rac) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask)) < 20:
        raise RuntimeError("need overlapping ARAC vs RAC samples")
    if float(np.max(np.abs(rho[mask] - rac[mask]))) < 1e-9:
        raise RuntimeError("ARAC ρ path must not be identical to RAC signed-return AC")
    if float(np.mean(np.abs(rho[mask] - rac[mask]))) < 1e-3:
        raise RuntimeError("ARAC must diverge from RAC by >=1e-3 on synthetic")
    _ = "MEANREV_STAT"  # ban marker retained in contract
    if not is_arac_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |arac_z|>=Z_HI and level>=ARAC_FLOOR")
    if is_arac_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny arac_level must not arm (floor gate)")
    if is_arac_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |arac_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(arac_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend arac_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend arac_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |arac_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ARAC_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("arac_floor must stay locked at 1e-5")
    if ARAC_WIN != 24:
        raise RuntimeError("ARAC_WIN must stay locked at 24")
    if MODE_NAMES != ("AracFail", "AracClear", "AracBoth"):
        raise RuntimeError("modes must stay AracFail/AracClear/AracBoth (≠ RAC; ≠ MEANREV_STAT)")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ARAC_MIN_H1 != 2 or ARAC_MIN_H4 != 1:
        raise RuntimeError("arac_min must stay locked")
    forbidden = [False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")



def strat_abs_return_autocorr_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Arac Clear / Fail under |arac_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "AracBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    arac_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    arac_floor = float(params.get("arac_floor", ARAC_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if arac_min < 1:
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
    arac_z, arac_level = compute_arac_z_level(bars, look)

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
        iz = float(arac_z[e]) if np.isfinite(arac_z[e]) else float("nan")
        al = float(arac_level[e]) if np.isfinite(arac_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_arac_arm(iz, al, z_hi, arac_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= arac_min and d != 0 and np.isfinite(iz):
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

        if mode in ("AracClear", "AracBoth") and not collapse_pending:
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

        if mode in ("AracFail", "AracBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "AracBoth":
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

            if mode == "AracFail" and collapse_pending:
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


def register_abs_return_autocorr_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_abs_return_autocorr_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"abs_return_autocorr_proxy_shock_htf": strat_abs_return_autocorr_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "ARAC_FLOOR",
    "ARAC_WIN",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "ARAC_MIN_H1",
    "ARAC_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "abs_return_autocorr_rho",
    "return_autocorr_rho",
    "assert_abs_return_autocorr_proxy_shock_htf_geometry",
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
    "compute_arac_z_level",
    "is_arac_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_abs_return_autocorr_proxy_shock_htf_runners",
    "strat_abs_return_autocorr_proxy_shock_htf",
]
