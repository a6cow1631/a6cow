"""
RESEARCH_ONLY — Thick-edge candidate: quote-close-step-half-window-half-fourth-sign-change-location-agree-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (close-step half-window half fourth sign-change location agreement).
Opened after accepted #1242 close-step half-window half third up-step location agreement.
#1242 stays accepted. #1240 stays accepted. #1238 stays accepted. #1236 stays accepted. #1234 stays accepted. #1232 stays accepted. #1229 stays accepted. #1227 stays accepted. #1226 stays accepted. #1221 stays accepted. Held #1223 fourth-smallest-step location stays held and is not an ancestor. Held #1219 stays held and is not an ancestor. #1218 stays accepted. #1216 stays accepted. #1214 stays accepted. #1212 stays accepted. #1210 stays accepted. #1207 stays sealed. #1205 stays sealed. #1203 stays sealed. #1201 stays sealed. #1199 stays sealed. #1197 stays sealed. #1195 stays sealed. #1193 stays sealed. #1191 stays sealed. #1189 stays sealed. #1187 stays sealed. #1185 stays sealed. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed. #1173 stays sealed. #1171 stays sealed. #1169 stays sealed. #1166 stays sealed. #1162 stays sealed. #1160 stays sealed. #1158 stays sealed. #1156 stays sealed. #1152 stays sealed.
#1128 stays held and is not an ancestor.
#1104 is held unsealed and is not an ancestor. #1101 is a separate seal and is not an ancestor.
Banned: not a higher-order fit residual ratio, not a cubic or later polynomial residual,
not a quadratic-coefficient bow, not a residual-from-line share, not a linear residual-to-span
ratio, not a run length, not a sign-run, not a reversal delay, not a post-high share,
not adjacent-window size expansion, not last-step sign agreement,
not the sealed close-step half-window second-step magnitude agreement,
not the sealed close-step half-window third-last size-change magnitude agreement,
not the sealed close-step half-window fourth-last size-change magnitude agreement,
not the sealed close-step half-window mid-to-last size-change magnitude agreement,
not the sealed close-step half-window mid size-change magnitude agreement,
not the sealed close-step half-window second-last size-change magnitude agreement,
not the sealed close-step half-window last-step size-change magnitude agreement,
not the sealed close-step half-window open-end magnitude agreement,
not the sealed close-step half-window fourth-last size agreement,
not the sealed close-step half-window open-end size agreement,
not the sealed close-step half-window last-two absolute-size agreement,
not the sealed close-step half-window second-last size agreement,
not the sealed close-step half-window mid-size agreement,
not the sealed close-step half-window tercile agreement,
not the sealed close-step half-window absolute last-step size agreement,
not the sealed close-step half-window last-step size-change agreement,
not the sealed dominant harmonic share, not the sealed dominant-bin location,
not the sealed close half-window dominant-bin agreement,
not the sealed close-step half-window dominant-bin agreement,
not the sealed close-step half-window centroid-bin agreement,
not the sealed close-step half-window largest-step side agreement,
not the sealed close-step half-window up-count agreement,
not the sealed close-step half-window sign-change agreement,
not the sealed close-step half-window displacement-sign agreement,
and not a mirror, complement, or affine rescale of those.

Distinct:
  - != QCSHWHHUCA #1229 close-step half-window half up-count agreement
  - != QCSHWHSCCA #1227 close-step half-window half sign-change count agreement
  - != QCSHWH5SSLA #1226 close-step half-window half fifth-smallest-step location agreement
  - != QCSHWH3SSLA #1221 close-step half-window half third-smallest-step location agreement
  - != QCSHWH2SSLA #1218 close-step half-window half second-smallest-step location agreement
  - != QCSHWHSSLA #1216 close-step half-window half smallest-step location agreement
  - != QCSHWFSTLA #1214 close-step half-window half first size-turn location agreement
  - != QCSHWSTCA #1212 close-step half-window half size-turn count agreement
  - != QCSHWSSMA #1210 close-step half-window second-step magnitude agreement
  - != QCSHWTLSCMA #1207 close-step half-window third-last size-change magnitude agreement
  - != QCSHWFLSCMA #1205 close-step half-window fourth-last size-change magnitude agreement
  - != QCSHWMLCMA #1203 close-step half-window mid-to-last size-change magnitude agreement
  - != QCSHWMSCMA #1201 close-step half-window mid size-change magnitude agreement
  - != QCSHWSLSCMA #1199 close-step half-window second-last size-change magnitude agreement
  - != QCSHWLSCMA #1197 close-step half-window last-step size-change magnitude agreement
  - != QCSHWOEMA #1195 close-step half-window open-end magnitude agreement
  - != QCSHWFLSA #1193 close-step half-window fourth-last size agreement
  - != QCSHWOESA #1191 close-step half-window open-end size agreement
  - != QCSHWLTASA #1189 close-step half-window last-two absolute-size agreement
  - != QCSHWSLSA #1187 close-step half-window second-last size agreement
  - != QCSHWMSA #1185 close-step half-window mid-size agreement
  - != QCSHWTA #1183 close-step half-window tercile agreement
  - != QCSHWALSA #1180 close-step half-window absolute last-step size agreement
  - != QCSHWLSCA #1176 close-step half-window last-step size-change agreement
  - != QCSHWDSA #1173 close-step half-window displacement-sign agreement
  - != QCSHWLSSA #1171 close-step half-window largest-step side agreement
  - != QCSHWUCA #1169 close-step half-window up-count agreement
  - != QCSHWSCA #1166 close-step half-window sign-change agreement
  - != QCSHWCBA #1162 close-step half-window centroid-bin agreement
  - != QCSHWBA #1160 close-step half-window dominant-bin agreement
  - != QCHWBA #1158 close-path half-window dominant-bin agreement
  - != QCDBL #1156 close-path dominant-bin location
  - != QCDHS #1152 close-path dominant harmonic share
  - != QPHM #1145 post-high close-step mass
  - != quadratic close residual ratio
  - != close-path quadratic bow
  - != close-line residual exceedance share
  - != adjacent-window close-step size expansion
  - != largest-step reversal delay

Mechanism — close-step half-window half fourth sign-change location agreement:
  - inside WIN=24, take the 24 closes
  - split them into the first 12 and the last 12
  - each half has 11 signed close steps
  - drop exact-zero steps on each half
  - the fourth sign-change location is the index, among those remaining steps, of the fourth step whose sign differs from the previous remaining step
  - a half with fewer than two remaining steps, or with fewer than four sign changes, has location -1
  - live series = 1 when the two halves have the same fourth sign-change location, else 0
  - windows need fully finite closes
  - demean → QcshwhfsclaFail/Clear/Both
  - oil_mass=0; ENABLE=false; _safe_sim retained.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("QcshwhfsclaFail", "QcshwhfsclaClear", "QcshwhfsclaBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff range-change-per-volume-change shock.
Z_HI = 1.50
QCSHWHFSCLA_WIN = 24
QCSHWTLSCMA_WIN = QCSHWHFSCLA_WIN  # sealed #1207 third-last change-magnitude window
QCSHWFLSCMA_WIN = QCSHWHFSCLA_WIN  # sealed #1205 fourth-last change-magnitude window
QCSHWHFSCLA_SMOOTH = 1  # use raw Δes (WIN smooth applied in series)
QCSHWHFSCLA_SHORT = 6  # short burst window; long = QCSHWHFSCLA_WIN
VOL_FLOOR = 1.0
EPS = 1e-12
QCSHWHFSCLA_FLOOR = 1e-5  # mean |demeaned ρ| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
QCSHWHFSCLA_MIN_H1 = 2
QCSHWHFSCLA_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18

# Peer refs = same-sleeve EW partner (signal-only). ≠ index US30/USTEC; ≠ basis log-z.

_REF_BARS: Dict[str, np.ndarray] = {}
_REF_TIME_INDEX: Dict[str, Dict[int, int]] = {}
_LEAD_KEY: Optional[str] = None
LEAD_PEER = {
    "EURUSD": "GBPUSD",
    "GBPUSD": "EURUSD",
    "XAUUSD": "XAGUSD",
    "XAGUSD": "XAUUSD",
}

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
            "quote_close_step_half_window_half_fourth_sign_change_location_agree_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
        )


def clear_ref_cache() -> None:
    global _LEAD_KEY
    _REF_BARS.clear()
    _REF_TIME_INDEX.clear()
    _LEAD_KEY = None


def set_lead_peer(ref_symbol: str, tf: str, bars: np.ndarray) -> None:
    """Register the one peer whose prior return is the lead series."""
    global _LEAD_KEY
    set_ref_bars(ref_symbol, tf, bars)
    _LEAD_KEY = f"{ref_symbol}|{tf}"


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


def qcshwhfscla_min_for(tf: str) -> int:
    return QCSHWHFSCLA_MIN_H1 if str(tf).upper() == "H1" else QCSHWHFSCLA_MIN_H4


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


def align_ref_volumes(traded_times: np.ndarray, key: str) -> np.ndarray:
    """Causal peer tick volume aligned onto traded clock."""
    ref = _REF_BARS.get(key)
    n = len(traded_times)
    out = np.full(n, np.nan, dtype=np.float64)
    if ref is None:
        return out
    ref_v = ref["tick_volume"]
    for i in range(n):
        ri = _ref_index_at_or_before(key, int(traded_times[i]))
        if ri is None:
            continue
        v = float(ref_v[ri])
        if np.isfinite(v) and v >= 0.0:
            out[i] = v
    return out


def align_ref_high(traded_times: np.ndarray, key: str) -> np.ndarray:
    """Causal peer high aligned onto traded clock."""
    ref = _REF_BARS.get(key)
    n = len(traded_times)
    out = np.full(n, np.nan, dtype=np.float64)
    if ref is None:
        return out
    ref_h = ref["high"]
    for i in range(n):
        ri = _ref_index_at_or_before(key, int(traded_times[i]))
        if ri is None:
            continue
        h = float(ref_h[ri])
        if np.isfinite(h) and h > 0.0:
            out[i] = h
    return out


def align_ref_low(traded_times: np.ndarray, key: str) -> np.ndarray:
    """Causal peer low aligned onto traded clock."""
    ref = _REF_BARS.get(key)
    n = len(traded_times)
    out = np.full(n, np.nan, dtype=np.float64)
    if ref is None:
        return out
    ref_l = ref["low"]
    for i in range(n):
        ri = _ref_index_at_or_before(key, int(traded_times[i]))
        if ri is None:
            continue
        low = float(ref_l[ri])
        if np.isfinite(low) and low > 0.0:
            out[i] = low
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










def _loc_tercile(x: float) -> int:
    if x < 0.33:
        return 0
    if x > 0.67:
        return 2
    return 1


def _signed_flow_share(high: float, low: float, close: float) -> float:
    span = float(high) - float(low)
    if not (np.isfinite(high) and np.isfinite(low) and np.isfinite(close)):
        return float("nan")
    if span <= SIG_FLOOR:
        return 0.0
    loc = (float(close) - float(low)) / span
    if loc < 0.0:
        loc = 0.0
    elif loc > 1.0:
        loc = 1.0
    return 2.0 * loc - 1.0


def _relative_range(high: float, low: float) -> float:
    if not (np.isfinite(high) and np.isfinite(low)):
        return float("nan")
    span = float(high) - float(low)
    mid = 0.5 * (float(high) + float(low))
    if span < 0.0 or mid <= EPS:
        return float("nan")
    return span / mid


def _ordinal_ranks(values: np.ndarray) -> np.ndarray:
    """Rank 0 is the smallest value. Equal values keep the later bar higher."""
    n = int(values.shape[0])
    order = sorted(range(n), key=lambda j: (float(values[j]), j))
    ranks = np.empty(n, dtype=np.float64)
    for rank, j in enumerate(order):
        ranks[j] = float(rank)
    return ranks


def quote_absolute_return_volume_peak_lag_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QARVPL absolute-return volume peak lag. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    scale = float(win - 1)
    for i in range(warm, n):
        start = i - win + 1
        if start < 1:
            continue
        steps = np.empty(win, dtype=np.float64)
        vols = np.empty(win, dtype=np.float64)
        ok = True
        for j in range(win):
            k = start + j
            c0 = float(close[k - 1])
            c1 = float(close[k])
            v = float(vol[k])
            if not (np.isfinite(c0) and np.isfinite(c1) and np.isfinite(v) and v >= floor):
                ok = False
                break
            steps[j] = abs(c1 - c0)
            vols[j] = v
        if not ok:
            continue
        step_max = float(np.max(steps))
        vol_max = float(np.max(vols))
        if step_max <= EPS or vol_max <= floor:
            continue
        rp = int(np.where(steps == step_max)[0][-1])
        vp = int(np.where(vols == vol_max)[0][-1])
        out[i] = abs(rp - vp) / scale
    return out


def quote_absolute_return_volume_rank_gap_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QARVRG absolute-return volume rank gap. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    scale = float(win - 1)
    reverse = 0.0
    for j in range(win):
        reverse += abs(float(j) - float(win - 1 - j))
    reverse = reverse / float(win) / scale
    if reverse <= EPS:
        raise ValueError("qcshwhfscla reverse scale invalid")
    for i in range(warm, n):
        start = i - win + 1
        if start < 1:
            continue
        steps = np.empty(win, dtype=np.float64)
        vols = np.empty(win, dtype=np.float64)
        ok = True
        for j in range(win):
            k = start + j
            c0 = float(close[k - 1])
            c1 = float(close[k])
            v = float(vol[k])
            if not (np.isfinite(c0) and np.isfinite(c1) and np.isfinite(v) and v >= floor):
                ok = False
                break
            steps[j] = abs(c1 - c0)
            vols[j] = v
        if not ok:
            continue
        step_max = float(np.max(steps))
        vol_max = float(np.max(vols))
        if step_max <= EPS or vol_max <= floor:
            continue
        step_rank = _ordinal_ranks(steps)
        vol_rank = _ordinal_ranks(vols)
        gap = 0.0
        for j in range(win):
            gap += abs(float(step_rank[j]) - float(vol_rank[j]))
        raw = gap / float(win) / scale
        scaled = raw / reverse
        if scaled < 0.0:
            scaled = 0.0
        if scaled > 1.0:
            scaled = 1.0
        out[i] = scaled
    return out


def quote_absolute_return_volume_change_disagreement_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QARVCD change-sign disagreement. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 2:
            continue
        disagree = 0
        comparable = 0
        ok = True
        for k in range(start, i + 1):
            c0 = float(close[k - 2])
            c1 = float(close[k - 1])
            c2 = float(close[k])
            v0 = float(vol[k - 1])
            v1 = float(vol[k])
            if not (
                np.isfinite(c0) and np.isfinite(c1) and np.isfinite(c2)
                and np.isfinite(v0) and np.isfinite(v1)
                and v0 >= floor and v1 >= floor
            ):
                ok = False
                break
            ds = abs(c2 - c1) - abs(c1 - c0)
            dv = v1 - v0
            if abs(ds) <= EPS or abs(dv) <= EPS:
                continue
            comparable += 1
            if (ds > 0.0) != (dv > 0.0):
                disagree += 1
        if (not ok) or comparable < 8:
            continue
        out[i] = float(disagree) / float(comparable)
    return out


def quote_absolute_return_volume_change_magnitude_gap_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QARVCMG change-magnitude gap. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 2:
            continue
        step_changes = []
        vol_changes = []
        ok = True
        for k in range(start, i + 1):
            c0 = float(close[k - 2])
            c1 = float(close[k - 1])
            c2 = float(close[k])
            v0 = float(vol[k - 1])
            v1 = float(vol[k])
            if not (
                np.isfinite(c0) and np.isfinite(c1) and np.isfinite(c2)
                and np.isfinite(v0) and np.isfinite(v1)
                and v0 >= floor and v1 >= floor
            ):
                ok = False
                break
            ds = abs(abs(c2 - c1) - abs(c1 - c0))
            dv = abs(v1 - v0)
            if ds <= EPS or dv <= EPS:
                continue
            step_changes.append(ds)
            vol_changes.append(dv)
        if (not ok) or len(step_changes) < 8:
            continue
        mean_step = float(np.mean(step_changes))
        mean_vol = float(np.mean(vol_changes))
        if mean_step <= EPS or mean_vol <= EPS:
            continue
        gap = 0.0
        for ds, dv in zip(step_changes, vol_changes):
            gap += abs(ds / mean_step - dv / mean_vol)
        out[i] = gap / float(len(step_changes))
    return out


def quote_close_step_shrink_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
) -> np.ndarray:
    """Peer helper: CSHR close-step shrink share. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 2:
            continue
        shrink = 0
        comparable = 0
        ok = True
        for k in range(start, i + 1):
            c0 = float(close[k - 2])
            c1 = float(close[k - 1])
            c2 = float(close[k])
            if not (np.isfinite(c0) and np.isfinite(c1) and np.isfinite(c2)):
                ok = False
                break
            prev = abs(c1 - c0)
            cur = abs(c2 - c1)
            if prev <= EPS or cur <= EPS:
                continue
            comparable += 1
            if cur + EPS < prev:
                shrink += 1
        if (not ok) or comparable < 8:
            continue
        out[i] = float(shrink) / float(comparable)
    return out


def quote_absolute_step_change_reversal_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QASCRS step-change reversal share. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 3:
            continue
        reversals = 0
        comparable = 0
        ok = True
        for k in range(start, i + 1):
            c0 = float(close[k - 3])
            c1 = float(close[k - 2])
            c2 = float(close[k - 1])
            c3 = float(close[k])
            if not (
                np.isfinite(c0) and np.isfinite(c1) and np.isfinite(c2) and np.isfinite(c3)
            ):
                ok = False
                break
            prev = abs(c2 - c1) - abs(c1 - c0)
            cur = abs(c3 - c2) - abs(c2 - c1)
            if abs(prev) <= EPS or abs(cur) <= EPS:
                continue
            comparable += 1
            if (prev > 0.0) != (cur > 0.0):
                reversals += 1
        if (not ok) or comparable < 8:
            continue
        out[i] = float(reversals) / float(comparable)
    return out


def quote_close_step_size_dispersion_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
) -> np.ndarray:
    """Peer helper: CSSD close-step size dispersion. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 1:
            continue
        steps = []
        ok = True
        for k in range(start, i + 1):
            c0 = float(close[k - 1])
            c1 = float(close[k])
            if not (np.isfinite(c0) and np.isfinite(c1)):
                ok = False
                break
            step = abs(c1 - c0)
            if step <= EPS:
                continue
            steps.append(step)
        if (not ok) or len(steps) < 8:
            continue
        mean_step = float(np.mean(steps))
        if mean_step <= EPS:
            continue
        out[i] = float(np.std(steps)) / mean_step
    return out


def quote_absolute_step_change_size_dispersion_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QASCSD change-size dispersion. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 2:
            continue
        changes = []
        ok = True
        for k in range(start, i + 1):
            c0 = float(close[k - 2])
            c1 = float(close[k - 1])
            c2 = float(close[k])
            if not (np.isfinite(c0) and np.isfinite(c1) and np.isfinite(c2)):
                ok = False
                break
            change = abs(abs(c2 - c1) - abs(c1 - c0))
            if change <= EPS:
                continue
            changes.append(change)
        if (not ok) or len(changes) < 8:
            continue
        mean_change = float(np.mean(changes))
        if mean_change <= EPS:
            continue
        out[i] = float(np.std(changes)) / mean_change
    return out


def quote_absolute_step_change_size_persistence_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QASCSP change-size persistence. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 2:
            continue
        changes = []
        ok = True
        for k in range(start, i + 1):
            c0 = float(close[k - 2])
            c1 = float(close[k - 1])
            c2 = float(close[k])
            if not (np.isfinite(c0) and np.isfinite(c1) and np.isfinite(c2)):
                ok = False
                break
            changes.append(abs(abs(c2 - c1) - abs(c1 - c0)))
        if (not ok) or len(changes) < 8:
            continue
        prev = np.asarray(changes[:-1], dtype=np.float64)
        cur = np.asarray(changes[1:], dtype=np.float64)
        if float(np.std(prev)) <= 1e-12 or float(np.std(cur)) <= 1e-12:
            continue
        corr = float(np.corrcoef(prev, cur)[0, 1])
        if not np.isfinite(corr):
            continue
        if corr > 1.0:
            corr = 1.0
        elif corr < -1.0:
            corr = -1.0
        out[i] = 0.5 * (1.0 - corr)
    return out


def quote_close_dominant_harmonic_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Largest non-DC power share of the demeaned WIN=24 close window.

    Inside WIN, demean the closes and take the real FFT. The live series is
    the largest non-DC power divided by the sum of non-DC powers. A
    zero-variance window scores 0. Windows need fully finite closes.

    A dominant harmonic share. Not a higher-order fit residual ratio, not a
    cubic or later polynomial residual, not a quadratic-coefficient bow, not
    a residual-from-line share, not a linear residual-to-span ratio, not a
    run length, not a reversal delay, not a post-high share, and not
    adjacent-window size expansion.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        y = window - float(np.mean(window))
        power = np.abs(np.fft.rfft(y)) ** 2
        ac = power[1:]
        total = float(np.sum(ac))
        if total <= EPS:
            out[i] = 0.0
        else:
            out[i] = float(np.max(ac)) / total
    return out


def quote_close_dominant_bin_location_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Low-frequency location of the dominant non-DC close bin.

    Inside WIN, demean the closes and take the real FFT. The live series is
    1 − k/12, where k is the non-DC bin with the largest power. Ties take
    the lowest non-DC bin. A zero-variance window scores 0. Windows need
    fully finite closes.

    A dominant-bin location. Not the sealed dominant harmonic share, not a
    higher-order fit residual ratio, not a cubic or later polynomial
    residual, not a quadratic-coefficient bow, not a residual-from-line
    share, not a linear residual-to-span ratio, not a run length, not a
    reversal delay, not a post-high share, and not adjacent-window size
    expansion.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        y = window - float(np.mean(window))
        power = np.abs(np.fft.rfft(y)) ** 2
        ac = power[1:]
        total = float(np.sum(ac))
        if total <= EPS:
            out[i] = 0.0
        else:
            out[i] = 1.0 - float(np.argmax(ac) + 1) / float(len(ac))
    return out



def quote_close_half_window_bin_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of the dominant non-DC close bin across the two WIN halves.

    Inside WIN, split the closes into the first half and the last half.
    Demean each half and take the real FFT. The live series is 1 when both
    halves share the same non-DC dominant bin, and 0 otherwise. A power
    within 1e-9 relative of the half maximum is a tie. Ties take the lowest
    non-DC bin. A zero-variance half scores 0. Windows need fully finite
    closes. WIN must be even.

    A half-window bin agreement. Not the sealed dominant-bin location, not
    the sealed dominant harmonic share, not a higher-order fit residual
    ratio, not a cubic or later polynomial residual, not a
    quadratic-coefficient bow, not a residual-from-line share, not a linear
    residual-to-span ratio, not a run length, not a reversal delay, not a
    post-high share, and not adjacent-window size expansion.
    """
    if win < 4 or win % 2 != 0:
        raise ValueError("qcshwhfscla win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    half = win // 2

    def dominant_bin(part: np.ndarray) -> int:
        y = part - float(np.mean(part))
        power = np.abs(np.fft.rfft(y)) ** 2
        ac = power[1:]
        total = float(np.sum(ac))
        if total <= EPS:
            return 0
        peak = float(np.max(ac))
        # A power within 1e-9 relative of the half maximum is a tie.
        floor = peak * (1.0 - 1e-9)
        for k, value in enumerate(ac):
            if float(value) >= floor:
                return int(k + 1)
        return 0

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = dominant_bin(window[:half])
        right = dominant_bin(window[half:])
        if left == 0 or right == 0:
            out[i] = 0.0
        else:
            out[i] = 1.0 if left == right else 0.0
    return out


def quote_close_step_half_window_bin_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of the dominant non-DC close-step bin across the unequal step halves.

    Inside WIN, form the close-to-close steps and split them into the first
    half and the remaining steps. For WIN=24 that split is the first 11 steps
    and the last 12. Demean each part and take the real FFT. The live series
    is 1 when both parts share the same non-DC dominant bin, and 0 otherwise.
    A power within 1e-9 relative of the part maximum is a tie. Ties take the
    lowest non-DC bin. A zero-variance part scores 0. Windows need fully
    finite closes.

    A close-step half-window bin agreement. Not the sealed close half-window
    agreement, not the sealed dominant-bin location, not the sealed dominant
    harmonic share, not a higher-order fit residual ratio, not a cubic or
    later polynomial residual, not a quadratic-coefficient bow, not a
    residual-from-line share, not a linear residual-to-span ratio, not a run
    length, not a reversal delay, not a post-high share, and not
    adjacent-window size expansion.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def dominant_bin(part: np.ndarray) -> int:
        y = part - float(np.mean(part))
        power = np.abs(np.fft.rfft(y)) ** 2
        ac = power[1:]
        total = float(np.sum(ac))
        if total <= EPS:
            return 0
        peak = float(np.max(ac))
        # A power within 1e-9 relative of the part maximum is a tie.
        floor = peak * (1.0 - 1e-9)
        for k, value in enumerate(ac):
            if float(value) >= floor:
                return int(k + 1)
        return 0

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        steps = np.diff(window)
        half = int(steps.size // 2)
        left = dominant_bin(steps[:half])
        right = dominant_bin(steps[half:])
        if left == 0 or right == 0:
            out[i] = 0.0
        else:
            out[i] = 1.0 if left == right else 0.0
    return out


def quote_close_step_half_window_centroid_bin_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of the rounded close-step spectral centroid across the unequal step halves.

    Inside WIN, form the close-to-close steps and split them into the first
    half and the remaining steps. For WIN=24 that split is the first 11 steps
    and the last 12. Demean each part and take the real FFT. Compute the
    power-weighted centroid of the non-DC bins and round it to the nearest
    integer bin. A centroid exactly halfway rounds upward. The live series is
    1 when both parts have positive non-DC power and the same rounded centroid
    bin, and 0 otherwise. A zero-variance part scores 0. Windows need fully
    finite closes.

    A close-step half-window displacement-sign agreement. Not the sealed
    close-step half-window dominant-bin agreement, not the sealed close
    half-window agreement, not the sealed dominant-bin location, not the
    sealed dominant harmonic share, not a higher-order fit residual ratio,
    not a cubic or later polynomial residual, not a quadratic-coefficient
    bow, not a residual-from-line share, not a linear residual-to-span
    ratio, not a run length, not a reversal delay, not a post-high share,
    and not adjacent-window size expansion.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def centroid_bin(part: np.ndarray) -> int:
        y = part - float(np.mean(part))
        power = np.abs(np.fft.rfft(y)) ** 2
        ac = power[1:]
        total = float(np.sum(ac))
        if total <= EPS:
            return 0
        idx = np.arange(1, ac.size + 1, dtype=np.float64)
        cent = float(np.sum(idx * ac) / total)
        # A centroid exactly halfway rounds upward.
        return int(np.floor(cent + 0.5))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        steps = np.diff(window)
        half = int(steps.size // 2)
        left = centroid_bin(steps[:half])
        right = centroid_bin(steps[half:])
        if left == 0 or right == 0:
            out[i] = 0.0
        else:
            out[i] = 1.0 if left == right else 0.0
    return out


def quote_close_step_half_window_up_count_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of close-step up counts across the unequal step halves.

    Inside WIN, form the close-to-close steps and split them into the first
    half and the remaining steps. For WIN=24 that split is the first 11 steps
    and the last 12. Drop exact-zero steps on each part and count the
    remaining steps that are strictly positive. A part with no remaining step
    contributes count 0. The live series is 1 when the two counts are equal,
    and 0 otherwise. Windows need fully finite closes.

    A close-step half-window displacement-sign agreement. Not the sealed
    close-step half-window sign-change agreement, not the sealed close-step
    half-window centroid-bin agreement, not the sealed close-step
    half-window dominant-bin agreement, not the sealed close half-window
    agreement, not the sealed dominant-bin location, not the sealed dominant
    harmonic share, not a higher-order fit residual ratio, not a cubic or
    later polynomial residual, not a quadratic-coefficient bow, not a
    residual-from-line share, not a linear residual-to-span ratio, not a run
    length, not a reversal delay, not a post-high share, and not
    adjacent-window size expansion.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def up_count(part: np.ndarray) -> int:
        kept = part[part != 0.0]
        return int(np.sum(kept > 0.0))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        steps = np.diff(window)
        half = int(steps.size // 2)
        left = up_count(steps[:half])
        right = up_count(steps[half:])
        out[i] = 1.0 if left == right else 0.0
    return out


def quote_close_step_half_window_largest_step_side_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of the early-or-late side of the largest close step.

    Inside WIN, form the close-to-close steps and split them into the first
    half and the remaining steps. For WIN=24 that split is the first 11 steps
    and the last 12. In each half, take the first index of the largest
    absolute step. A step whose absolute size is within 1e-12 of that half's
    maximum is the same size, so the first of those indices wins. A half
    whose largest absolute step is 0 has no peak. The live series is 0 when
    either half has no peak. Otherwise a half is late when its peak index is
    at least floor(half-size/2): the first half is late at index 5 or later,
    and the last half is late at index 6 or later. The live series is 1 when
    both halves are late or both are early, and 0 otherwise. Windows need
    fully finite closes.

    A close-step half-window displacement-sign agreement. Not the sealed
    close-step half-window displacement-sign agreement, not the sealed close-step
    half-window sign-change agreement, not the sealed close-step
    half-window centroid-bin agreement, not the sealed close-step
    half-window dominant-bin agreement, not the sealed close half-window
    agreement, not the sealed dominant-bin location, not the sealed dominant
    harmonic share, not a peak count, not a peak spacing, not a whole-window
    peak index, not a run length, not a reversal delay, not a post-high
    share, and not adjacent-window size expansion.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def peak_index(part: np.ndarray) -> int:
        sizes = np.abs(part)
        if sizes.size == 0:
            return -1
        peak = float(np.max(sizes))
        if peak <= EPS:
            return -1
        tied = np.flatnonzero(sizes >= peak - EPS)
        return int(tied[0])

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        steps = np.diff(window)
        half = int(steps.size // 2)
        left = steps[:half]
        right = steps[half:]
        a = peak_index(left)
        b = peak_index(right)
        if a < 0 or b < 0:
            out[i] = 0.0
            continue
        left_late = a >= int(left.size // 2)
        right_late = b >= int(right.size // 2)
        out[i] = 1.0 if left_late == right_late else 0.0
    return out


def quote_close_step_half_window_displacement_sign_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1173 close-step half-window displacement-sign agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 the first half is the first 12
    closes and the last half is the last 12 closes. The first-half
    displacement is close[11] - close[0]. The last-half displacement is
    close[23] - close[12], which skips the middle step from close[11] to
    close[12]. A half whose absolute displacement is at most 1e-12 has no
    sign. The live series is 0 when either half has no sign. Otherwise the
    live series is 1 when the two displacements have the same sign, and 0
    otherwise. Windows need fully finite closes.
    """
    if win < 6:
        raise ValueError("qcshwdsa win invalid")
    if win != 24:
        raise ValueError("qcshwdsa displacement win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = float(window[11] - window[0])
        right = float(window[23] - window[12])
        if abs(left) <= EPS or abs(right) <= EPS:
            out[i] = 0.0
            continue
        out[i] = 1.0 if np.sign(left) == np.sign(right) else 0.0
    return out


def quote_close_step_half_window_last_step_size_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of the last absolute close-step size change across the two close halves.

    Inside WIN, take the closes. For WIN=24 the first half is the first 12
    closes and the last half is the last 12 closes. The first-half last size
    change compares abs(close[11] - close[10]) with abs(close[10] - close[9]).
    The last-half last size change compares abs(close[23] - close[22]) with
    abs(close[22] - close[21]). A half has no size-change sign when both of
    those absolute steps are at most 1e-12, or when the two absolute steps
    differ by at most 1e-12. The live series is 0 when either half has no
    size-change sign. Otherwise the live series is 1 when both halves grew,
    or both halves shrank, and 0 otherwise. Windows need fully finite closes.

    This is last-step size-change agreement. It is not last-step sign
    agreement, not the sealed close-step half-window displacement-sign
    agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla last-step size win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def size_change(window: np.ndarray, last: int) -> int:
        prev = abs(float(window[last - 1] - window[last - 2]))
        curr = abs(float(window[last] - window[last - 1]))
        if prev <= EPS and curr <= EPS:
            return 0
        if abs(curr - prev) <= EPS:
            return 0
        return 1 if curr > prev else -1

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = size_change(window, 11)
        right = size_change(window, 23)
        if left == 0 or right == 0:
            out[i] = 0.0
            continue
        out[i] = 1.0 if left == right else 0.0
    return out


def quote_close_step_half_window_absolute_last_step_size_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of the absolute last close-step size across the two close halves.

    Inside WIN, take the closes. For WIN=24 the first-half last absolute
    step is abs(close[11] - close[10]). The last-half last absolute step is
    abs(close[23] - close[22]). If the larger of those two absolute steps is
    at most 1e-12, the live series is 0. Otherwise the live series is 1 when
    the two absolute steps differ by at most one quarter of the larger
    absolute step, and 0 otherwise. Windows need fully finite closes.

    This is absolute last-step size agreement. It is not last-step sign
    agreement, not the sealed last-step size-change agreement, not a run
    length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla absolute last-step size win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = abs(float(window[11] - window[10]))
        right = abs(float(window[23] - window[22]))
        scale = max(left, right)
        if scale <= EPS:
            out[i] = 0.0
            continue
        out[i] = 1.0 if abs(left - right) <= 0.25 * scale else 0.0
    return out


def quote_close_step_half_window_tercile_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of the window-tercile location of the two half-end closes.

    Inside WIN, take the closes. For WIN=24 the window tercile uses the
    minimum and maximum close of those 24 closes. A flat window, whose
    close range is at most 1e-12, scores 0. Otherwise close[11] and
    close[23] are each placed in the lower, middle, or upper tercile of
    that window range. A location below one third is the lower tercile.
    A location below two thirds is the middle tercile. The live series
    is 1 when both half-end closes fall in the same tercile, and 0
    otherwise. Windows need fully finite closes.

    This is close-step half-window tercile agreement. It is not last-step
    sign agreement, not the sealed last-step size-change agreement, not
    the sealed absolute last-step size agreement, not a run length, and
    not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla tercile win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def tercile(window: np.ndarray, idx: int) -> int:
        lo = float(np.min(window))
        hi = float(np.max(window))
        if hi - lo <= EPS:
            return -1
        loc = (float(window[idx]) - lo) / (hi - lo)
        if loc < 1.0 / 3.0:
            return 0
        if loc < 2.0 / 3.0:
            return 1
        return 2

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = tercile(window, 11)
        right = tercile(window, 23)
        if left < 0 or right < 0:
            out[i] = 0.0
            continue
        out[i] = 1.0 if left == right else 0.0
    return out


def quote_close_step_half_window_mid_size_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of the middle absolute-step size change across the two close halves.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. The middle consecutive pair of a half is absolute step
    index 5 and absolute step index 6 of that half. For the first half those
    steps are abs(close[6] - close[5]) and abs(close[7] - close[6]). For the
    last half those steps are abs(close[18] - close[17]) and
    abs(close[19] - close[18]). A pair with no size-change sign, including a
    pair whose two absolute steps are equal within 1e-12, scores that half
    as 0 and the window as 0. Otherwise the half scores 1 when the later
    absolute step grew and -1 when it shrank. The live series is 1 when both
    halves have the same grow or shrink sign, and 0 otherwise. Windows need
    fully finite closes.

    This is close-step half-window mid-size agreement. It is not last-step
    sign agreement, not the sealed last-step size-change agreement, not
    the sealed absolute last-step size agreement, not the sealed tercile
    agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwmsa win invalid")
    if win != 24:
        raise ValueError("qcshwmsa mid-size win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def mid_rise(part: np.ndarray) -> int:
        steps = np.abs(np.diff(part))
        if steps.size < 7:
            return 0
        left = float(steps[5])
        right = float(steps[6])
        if left <= EPS and right <= EPS:
            return 0
        if abs(right - left) <= EPS:
            return 0
        return 1 if right > left else -1

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = mid_rise(window[:12])
        right = mid_rise(window[12:])
        if left == 0 or right == 0:
            out[i] = 0.0
            continue
        out[i] = 1.0 if left == right else 0.0
    return out


def quote_close_step_half_window_second_last_size_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of the second-last absolute-step size change across the two close halves.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. The second-last consecutive pair of a half is absolute
    step index 9 and absolute step index 8 of that half. For the first half
    those steps are abs(close[10] - close[9]) and abs(close[9] - close[8]).
    For the last half those steps are abs(close[22] - close[21]) and
    abs(close[21] - close[20]). A pair with no size-change sign, including a
    pair whose two absolute steps are equal within 1e-12, scores that half
    as 0 and the window as 0. Otherwise the half scores 1 when the later
    absolute step grew and -1 when it shrank. The live series is 1 when both
    halves have the same grow or shrink sign, and 0 otherwise. Windows need
    fully finite closes.

    This is close-step half-window second-last size agreement. It is not
    last-step sign agreement, not the sealed last-step size-change
    agreement, not the sealed absolute last-step size agreement, not the
    sealed tercile agreement, not the sealed mid-size agreement, not a run
    length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwslsa win invalid")
    if win != 24:
        raise ValueError("qcshwslsa second-last-size win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def second_last_rise(part: np.ndarray) -> int:
        steps = np.abs(np.diff(part))
        if steps.size < 3:
            return 0
        prev = float(steps[-3])
        later = float(steps[-2])
        if later <= EPS and prev <= EPS:
            return 0
        if abs(later - prev) <= EPS:
            return 0
        return 1 if later > prev else -1

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = second_last_rise(window[:12])
        right = second_last_rise(window[12:])
        if left == 0 or right == 0:
            out[i] = 0.0
            continue
        out[i] = 1.0 if left == right else 0.0
    return out


def quote_close_step_half_window_last_two_absolute_size_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of each half's larger last-two absolute close step.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes.
    The first half's last two absolute steps are abs(close[11] - close[10])
    and abs(close[10] - close[9]). The last half's last two absolute steps
    are abs(close[23] - close[22]) and abs(close[22] - close[21]). Each half
    keeps the larger of those two absolute steps. A window whose larger
    kept step is at most 1e-12 scores 0. Otherwise the live series is 1
    when the two kept steps differ by at most one quarter of the larger
    kept step, and 0 otherwise. Windows need fully finite closes.

    This is close-step half-window last-two absolute-size agreement. It is
    not last-step sign agreement, not the sealed last-step size-change
    agreement, not the sealed absolute last-step size agreement, not the
    sealed tercile agreement, not the sealed mid-size agreement, not the
    sealed second-last size agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwltasa win invalid")
    if win != 24:
        raise ValueError("qcshwltasa last-two-absolute-size win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = max(abs(float(window[11] - window[10])), abs(float(window[10] - window[9])))
        right = max(abs(float(window[23] - window[22])), abs(float(window[22] - window[21])))
        scale = max(left, right)
        if scale <= EPS:
            out[i] = 0.0
            continue
        out[i] = 1.0 if abs(left - right) <= 0.25 * scale else 0.0
    return out


def quote_close_step_half_window_open_end_size_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of each half's open-to-end absolute-step size change.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes.
    Each half compares its last absolute close step with its first
    absolute close step. A half with no size-change sign, including a
    half whose first and last absolute steps differ by at most 1e-12,
    scores the window 0. Otherwise a half scores 1 when the last
    absolute step grew versus the first, and -1 when it shrank. The
    live series is 1 when both halves share that grow or shrink sign,
    and 0 otherwise. Windows need fully finite closes.

    This is close-step half-window open-end size agreement. It is not
    last-step sign agreement, not the sealed last-step size-change
    agreement, not the sealed absolute last-step size agreement, not the
    sealed tercile agreement, not the sealed mid-size agreement, not the
    sealed second-last size agreement, not the sealed last-two
    absolute-size agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwoesa win invalid")
    if win != 24:
        raise ValueError("qcshwoesa open-end-size win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def open_end_rise(part: np.ndarray) -> int:
        steps = np.abs(np.diff(part))
        if steps.size < 2:
            return 0
        if steps[0] <= EPS and steps[-1] <= EPS:
            return 0
        if abs(float(steps[-1] - steps[0])) <= EPS:
            return 0
        return 1 if steps[-1] > steps[0] else -1

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = open_end_rise(window[:12])
        right = open_end_rise(window[12:])
        if left == 0 or right == 0:
            out[i] = 0.0
            continue
        out[i] = 1.0 if left == right else 0.0
    return out


def quote_close_step_half_window_fourth_last_size_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of the fourth-last absolute-step size change across the two close halves.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. The fourth-last consecutive pair of a half is absolute
    step index 7 and absolute step index 6 of that half. For the first half
    those steps are abs(close[8] - close[7]) and abs(close[7] - close[6]).
    For the last half those steps are abs(close[20] - close[19]) and
    abs(close[19] - close[18]). A pair with no size-change sign, including a
    pair whose two absolute steps are equal within 1e-12, scores that half
    as 0 and the window as 0. Otherwise the half scores 1 when the later
    absolute step grew and -1 when it shrank. The live series is 1 when both
    halves have the same grow or shrink sign, and 0 otherwise. Windows need
    fully finite closes.

    This is close-step half-window fourth-last size agreement. It is not
    last-step sign agreement, not the sealed last-step size-change
    agreement, not the sealed absolute last-step size agreement, not the
    sealed tercile agreement, not the sealed mid-size agreement, not the
    sealed second-last size agreement, not the sealed last-two
    absolute-size agreement, not the sealed open-end size agreement, not a
    run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwflsa win invalid")
    if win != 24:
        raise ValueError("qcshwflsa fourth-last-size win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def fourth_last_rise(part: np.ndarray) -> int:
        steps = np.abs(np.diff(part))
        if steps.size < 5:
            return 0
        prev = float(steps[-5])
        later = float(steps[-4])
        if later <= EPS and prev <= EPS:
            return 0
        if abs(later - prev) <= EPS:
            return 0
        return 1 if later > prev else -1

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = fourth_last_rise(window[:12])
        right = fourth_last_rise(window[12:])
        if left == 0 or right == 0:
            out[i] = 0.0
            continue
        out[i] = 1.0 if left == right else 0.0
    return out


def quote_close_step_half_window_open_end_magnitude_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of each half's open-to-end absolute-step change magnitude.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. Each half measures the absolute size of the change from
    its first absolute close step to its last absolute close step. For the
    first half that magnitude is abs(abs(close[11] - close[10]) -
    abs(close[1] - close[0])). For the last half it is
    abs(abs(close[23] - close[22]) - abs(close[13] - close[12])). A window
    whose larger open-end change magnitude is at most 1e-12 scores 0.
    Otherwise the live series is 1 when the two magnitudes differ by at
    most one quarter of the larger magnitude, and 0 otherwise. Windows need
    fully finite closes.

    This is close-step half-window open-end magnitude agreement. It is not
    last-step sign agreement, not the sealed last-step size-change
    agreement, not the sealed absolute last-step size agreement, not the
    sealed tercile agreement, not the sealed mid-size agreement, not the
    sealed second-last size agreement, not the sealed last-two
    absolute-size agreement, not the sealed open-end size agreement, not
    the sealed fourth-last size agreement, not a run length, and not a
    sign-run.
    """
    if win < 6:
        raise ValueError("qcshwoema win invalid")
    if win != 24:
        raise ValueError("qcshwoema open-end-magnitude win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def open_end_change(part: np.ndarray) -> float:
        steps = np.abs(np.diff(part))
        return abs(float(steps[-1] - steps[0]))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = open_end_change(window[:12])
        right = open_end_change(window[12:])
        scale = max(left, right)
        if scale <= EPS:
            out[i] = 0.0
            continue
        out[i] = 1.0 if abs(left - right) <= 0.25 * scale else 0.0
    return out


def quote_close_step_half_window_last_step_change_magnitude_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of each half's last absolute-step size-change magnitude.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. Each half measures the absolute size of the change from
    its second-last absolute close step to its last absolute close step. For
    the first half that magnitude is abs(abs(close[11] - close[10]) -
    abs(close[10] - close[9])). For the last half it is
    abs(abs(close[23] - close[22]) - abs(close[22] - close[21])). A window
    whose larger last-step change magnitude is at most 1e-12 scores 0.
    Otherwise the live series is 1 when the two magnitudes differ by at
    most one quarter of the larger magnitude, and 0 otherwise. Windows need
    fully finite closes.

    This is close-step half-window last-step size-change magnitude
    agreement. It is not last-step sign agreement, not the sealed
    last-step size-change agreement, not the sealed absolute last-step
    size agreement, not the sealed tercile agreement, not the sealed
    mid-size agreement, not the sealed second-last size agreement, not
    the sealed last-two absolute-size agreement, not the sealed open-end
    size agreement, not the sealed fourth-last size agreement, not the
    sealed open-end magnitude agreement, not a run length, and not a
    sign-run.
    """
    if win < 6:
        raise ValueError("qcshlscma win invalid")
    if win != 24:
        raise ValueError("qcshlscma last-step-change-magnitude win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def last_change(part: np.ndarray) -> float:
        steps = np.abs(np.diff(part))
        return abs(float(steps[-1] - steps[-2]))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = last_change(window[:12])
        right = last_change(window[12:])
        scale = max(left, right)
        if scale <= EPS:
            out[i] = 0.0
            continue
        out[i] = 1.0 if abs(left - right) <= 0.25 * scale else 0.0
    return out


def quote_close_step_half_window_second_last_change_magnitude_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of each half's second-last absolute-step size-change magnitude.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. Each half measures the absolute size of the change from
    the absolute close step before its second-last step to its second-last
    absolute close step. For the first half that magnitude is
    abs(abs(close[10] - close[9]) - abs(close[9] - close[8])). For the last
    half it is abs(abs(close[22] - close[21]) - abs(close[21] - close[20])).
    A window whose larger second-last change magnitude is at most 1e-12
    scores 0. Otherwise the live series is 1 when the two magnitudes differ
    by at most one quarter of the larger magnitude, and 0 otherwise.
    Windows need fully finite closes.

    This is close-step half-window second-last size-change magnitude
    agreement. It is not last-step sign agreement, not the sealed
    last-step size-change magnitude agreement, not the sealed last-step
    size-change agreement, not the sealed absolute last-step size
    agreement, not the sealed tercile agreement, not the sealed mid-size
    agreement, not the sealed second-last size agreement, not the sealed
    last-two absolute-size agreement, not the sealed open-end size
    agreement, not the sealed fourth-last size agreement, not the sealed
    open-end magnitude agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwslscma win invalid")
    if win != 24:
        raise ValueError("qcshwslscma second-last-change-magnitude win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def second_change(part: np.ndarray) -> float:
        steps = np.abs(np.diff(part))
        return abs(float(steps[-2] - steps[-3]))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = second_change(window[:12])
        right = second_change(window[12:])
        scale = max(left, right)
        if scale <= EPS:
            out[i] = 0.0
            continue
        out[i] = 1.0 if abs(left - right) <= 0.25 * scale else 0.0
    return out


def quote_close_step_half_window_mid_change_magnitude_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of each half's mid absolute-step size-change magnitude.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. Each half measures the absolute size of the change from
    absolute close step index 5 to absolute close step index 6. For the
    first half that magnitude is
    abs(abs(close[7] - close[6]) - abs(close[6] - close[5])). For the last
    half it is abs(abs(close[19] - close[18]) - abs(close[18] - close[17])).
    A window whose larger mid change magnitude is at most 1e-12 scores 0.
    Otherwise the live series is 1 when the two magnitudes differ by at
    most one quarter of the larger magnitude, and 0 otherwise.
    Windows need fully finite closes.

    This is close-step half-window mid size-change magnitude agreement.
    It is not last-step sign agreement, not the sealed second-last
    size-change magnitude agreement, not the sealed last-step size-change
    magnitude agreement, not the sealed last-step size-change agreement,
    not the sealed absolute last-step size agreement, not the sealed
    tercile agreement, not the sealed mid-size agreement, not the sealed
    second-last size agreement, not the sealed last-two absolute-size
    agreement, not the sealed open-end size agreement, not the sealed
    fourth-last size agreement, not the sealed open-end magnitude
    agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwmscma win invalid")
    if win != 24:
        raise ValueError("qcshwmscma mid-change-magnitude win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def mid_change(part: np.ndarray) -> float:
        steps = np.abs(np.diff(part))
        return abs(float(steps[6] - steps[5]))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = mid_change(window[:12])
        right = mid_change(window[12:])
        scale = max(left, right)
        if scale <= EPS:
            out[i] = 0.0
            continue
        out[i] = 1.0 if abs(left - right) <= 0.25 * scale else 0.0
    return out


def quote_close_step_half_window_mid_to_last_change_magnitude_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of each half's mid-to-last absolute-step size-change magnitude.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. Each half measures the absolute size of the change from
    absolute close step index 5 to the last absolute close step. For the
    first half that magnitude is
    abs(abs(close[11] - close[10]) - abs(close[6] - close[5])). For the last
    half it is abs(abs(close[23] - close[22]) - abs(close[18] - close[17])).
    A window whose larger mid-to-last change magnitude is at most 1e-12
    scores 0. Otherwise the live series is 1 when the two magnitudes differ
    by at most one quarter of the larger magnitude, and 0 otherwise.
    Windows need fully finite closes.

    This is close-step half-window mid-to-last size-change magnitude
    agreement. It is not last-step sign agreement, not the sealed mid
    size-change magnitude agreement, not the sealed second-last
    size-change magnitude agreement, not the sealed last-step size-change
    magnitude agreement, not the sealed last-step size-change agreement,
    not the sealed absolute last-step size agreement, not the sealed
    tercile agreement, not the sealed mid-size agreement, not the sealed
    second-last size agreement, not the sealed last-two absolute-size
    agreement, not the sealed open-end size agreement, not the sealed
    fourth-last size agreement, not the sealed open-end magnitude
    agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwmlcma win invalid")
    if win != 24:
        raise ValueError("qcshwmlcma mid-to-last-change-magnitude win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def mid_to_last_change(part: np.ndarray) -> float:
        steps = np.abs(np.diff(part))
        return abs(float(steps[-1] - steps[5]))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = mid_to_last_change(window[:12])
        right = mid_to_last_change(window[12:])
        scale = max(left, right)
        if scale <= EPS:
            out[i] = 0.0
            continue
        out[i] = 1.0 if abs(left - right) <= 0.25 * scale else 0.0
    return out


def quote_close_step_half_window_fourth_last_change_magnitude_agree_series(
    bars: np.ndarray,
    win: int = QCSHWFLSCMA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of each half's fourth-last absolute-step size-change magnitude.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. Each half measures the absolute size of the change from
    absolute close step index 6 to absolute close step index 7. For the
    first half that magnitude is
    abs(abs(close[8] - close[7]) - abs(close[7] - close[6])). For the last
    half it is abs(abs(close[20] - close[19]) - abs(close[19] - close[18])).
    A window whose larger fourth-last change magnitude is at most 1e-12
    scores 0. Otherwise the live series is 1 when the two magnitudes differ
    by at most one quarter of the larger magnitude, and 0 otherwise.
    Windows need fully finite closes.

    This is close-step half-window fourth-last size-change magnitude
    agreement. It is not sealed fourth-last size agreement, not last-step
    sign agreement, not the sealed mid-to-last size-change magnitude
    agreement, not the sealed mid size-change magnitude agreement, not the
    sealed second-last size-change magnitude agreement, not the sealed
    last-step size-change magnitude agreement, not the sealed last-step
    size-change agreement, not the sealed absolute last-step size
    agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwflscma win invalid")
    if win != 24:
        raise ValueError("qcshwflscma fourth-last-change-magnitude win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def fourth_last_change(part: np.ndarray) -> float:
        steps = np.abs(np.diff(part))
        return abs(float(steps[-4] - steps[-5]))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = fourth_last_change(window[:12])
        right = fourth_last_change(window[12:])
        scale = max(left, right)
        if scale <= EPS:
            out[i] = 0.0
            continue
        out[i] = 1.0 if abs(left - right) <= 0.25 * scale else 0.0
    return out


def quote_close_step_half_window_third_last_change_magnitude_agree_series(
    bars: np.ndarray,
    win: int = QCSHWTLSCMA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of each half's third-last absolute-step size-change magnitude.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. Each half measures the absolute size of the change from
    absolute close step index 7 to absolute close step index 8. For the
    first half that magnitude is
    abs(abs(close[9] - close[8]) - abs(close[8] - close[7])). For the last
    half it is abs(abs(close[21] - close[20]) - abs(close[20] - close[19])).
    A window whose larger third-last change magnitude is at most 1e-12
    scores 0. Otherwise the live series is 1 when the two magnitudes differ
    by at most one quarter of the larger magnitude, and 0 otherwise.
    Windows need fully finite closes.

    This is close-step half-window third-last size-change magnitude
    agreement. It is not sealed fourth-last size-change magnitude
    agreement, not sealed fourth-last size agreement, not last-step sign
    agreement, not the sealed mid-to-last size-change magnitude agreement,
    not the sealed mid size-change magnitude agreement, not the sealed
    second-last size-change magnitude agreement, not the sealed last-step
    size-change magnitude agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwtlscma win invalid")
    if win != 24:
        raise ValueError("qcshwtlscma third-last-change-magnitude win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def third_last_change(part: np.ndarray) -> float:
        steps = np.abs(np.diff(part))
        return abs(float(steps[-3] - steps[-4]))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = third_last_change(window[:12])
        right = third_last_change(window[12:])
        scale = max(left, right)
        if scale <= EPS:
            out[i] = 0.0
            continue
        out[i] = 1.0 if abs(left - right) <= 0.25 * scale else 0.0
    return out


def quote_close_step_half_window_second_step_magnitude_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of each half's second absolute close-step size.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. Each half measures its second absolute close step. For
    the first half that size is abs(close[2] - close[1]). For the last half
    it is abs(close[14] - close[13]). A window whose larger second-step size
    is at most 1e-12 scores 0. Otherwise the live series is 1 when the two
    sizes differ by at most one quarter of the larger size, and 0 otherwise.
    Windows need fully finite closes.

    This is sealed #1210 close-step half-window second-step magnitude
    agreement, kept as a peer. It is not the live series.
    """
    if win < 6:
        raise ValueError("qcshwssma win invalid")
    if win != 24:
        raise ValueError("qcshwssma second-step-magnitude win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        left = abs(float(window[2] - window[1]))
        right = abs(float(window[14] - window[13]))
        scale = max(left, right)
        if scale <= EPS:
            out[i] = 0.0
            continue
        out[i] = 1.0 if abs(left - right) <= 0.25 * scale else 0.0
    return out


def quote_close_step_half_window_half_size_turn_count_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1212 agreement of each half's absolute-step size-turn count."""
    if win < 6:
        raise ValueError("qcshwstca win invalid")
    if win != 24:
        raise ValueError("qcshwstca half-size-turn-count win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def turns(part: np.ndarray) -> int:
        steps = np.abs(np.diff(part))
        changes = np.diff(steps)
        kept = changes[np.abs(changes) > EPS]
        if kept.size < 2:
            return 0
        signs = np.sign(kept)
        return int(np.sum(signs[1:] != signs[:-1]))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if turns(window[:12]) == turns(window[12:]) else 0.0
    return out



def quote_close_step_half_window_half_first_size_turn_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1214 close-step half-window half first size-turn location agreement, kept as a peer."""
    if win < 6:
        raise ValueError("qcshwfstla win invalid")
    if win != 24:
        raise ValueError("qcshwfstla half-first-size-turn-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def first_turn(part: np.ndarray) -> int:
        steps = np.abs(np.diff(part))
        changes = np.diff(steps)
        kept = changes[np.abs(changes) > EPS]
        if kept.size < 2:
            return -1
        signs = np.sign(kept)
        flips = np.flatnonzero(signs[1:] != signs[:-1])
        if flips.size == 0:
            return -1
        return int(flips[0])

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if first_turn(window[:12]) == first_turn(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_smallest_step_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1216 close-step half-window half smallest-step location agreement, kept as a peer."""
    if win < 6:
        raise ValueError("qcshwhssla win invalid")
    if win != 24:
        raise ValueError("qcshwhssla half-smallest-step-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def smallest_loc(part: np.ndarray) -> int:
        steps = np.abs(np.diff(part))
        if steps.size == 0 or float(np.max(steps)) <= EPS:
            return -1
        return int(np.argmin(steps))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if smallest_loc(window[:12]) == smallest_loc(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_second_smallest_step_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1218 close-step half-window half second-smallest-step location agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. The second-smallest-step location is the index of the
    minimum absolute step after the first minimum index is excluded. A half
    with fewer than two absolute steps, or whose largest absolute step is at
    most 1e-12, has location -1.
    The peer series is 1 when the two locations are equal, and 0 otherwise.
    Windows need fully finite closes.

    This is sealed close-step half-window half second-smallest-step location agreement.
    It is not sealed smallest-step location agreement, not a median-step
    location, not a size-turn location, not a size-turn span, not sealed half
    size-turn count agreement, not sealed first size-turn location
    agreement, not sealed second-step magnitude agreement, not held
    last-step sign agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwh2ssla win invalid")
    if win != 24:
        raise ValueError("qcshwh2ssla half-second-smallest-step-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def second_small_loc(part: np.ndarray) -> int:
        steps = np.abs(np.diff(part))
        if steps.size < 2 or float(np.max(steps)) <= EPS:
            return -1
        first = int(np.argmin(steps))
        rest = steps.copy()
        rest[first] = np.inf
        return int(np.argmin(rest))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if second_small_loc(window[:12]) == second_small_loc(window[12:]) else 0.0
    return out



def quote_close_step_half_window_half_fourth_sign_change_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Agreement of each half's fourth sign-change location.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    signed close steps. Drop exact-zero steps on each half. The fourth
    sign-change location is the index, among those remaining steps, of the
    fourth step whose sign differs from the previous remaining step. A half
    with fewer than two remaining steps, or with fewer than four sign
    changes, has location -1. The live series is 1 when the two locations
    are equal, and 0 otherwise. Windows need fully finite closes.

    This is close-step half-window half fourth sign-change location agreement.
    It is not sealed #1242 third up-step location agreement, not held third
    sign-change location agreement, not held first, second, or last
    sign-change location agreement, not sealed #1240 second down-step
    location agreement, not sealed #1238 second up-step location agreement,
    not sealed #1232 first up-step location agreement, not held last
    up-step location agreement, not held first or last down-step location
    agreement, not sealed #1236 down-step span agreement, not sealed #1234
    up-step span agreement, not held sign-change span, not sealed #1229
    half up-count agreement, not held down-count, not sealed #1227 half
    sign-change count agreement, not sealed #1166, not sealed
    fifth-smallest-step location agreement, not held fourth-smallest-step
    location agreement, not sealed third-smallest-step location agreement,
    not sealed second-smallest-step location agreement, not sealed
    smallest-step location agreement, not held last minimum-step location
    agreement, not a median-step location, not a run length, and not a
    sign-run.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla half-fourth-sign-change-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def fourth_sign(part: np.ndarray) -> int:
        steps = np.diff(part)
        kept = steps[steps != 0.0]
        if kept.size < 2:
            return -1
        signs = np.sign(kept)
        changes = np.where(signs[1:] != signs[:-1])[0]
        if changes.size < 4:
            return -1
        return int(changes[3] + 1)

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if fourth_sign(window[:12]) == fourth_sign(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_third_up_step_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1242 close-step half-window half third up-step location agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    signed close steps. Drop exact-zero steps on each half. The third
    up-step location is the index, among those remaining steps, of the
    third strictly positive step. A half with fewer than three remaining
    positive steps has location -1. The live series is 1 when the two
    locations are equal, and 0 otherwise. Windows need fully finite closes.
    """
    if win < 6:
        raise ValueError("qcshwhtusla win invalid")
    if win != 24:
        raise ValueError("qcshwhtusla half-third-up-step-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def third_up(part: np.ndarray) -> int:
        steps = np.diff(part)
        kept = steps[steps != 0.0]
        hits = np.flatnonzero(kept > 0.0)
        if hits.size < 3:
            return -1
        return int(hits[2])

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if third_up(window[:12]) == third_up(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_third_sign_change_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Held third sign-change location agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    signed close steps. Drop exact-zero steps on each half. The third
    sign-change location is the index, among those remaining steps, of the
    third step whose sign differs from the previous remaining step. A half
    with fewer than two remaining steps, or with fewer than three sign
    changes, has location -1. The live series is 1 when the two locations
    are equal, and 0 otherwise. Windows need fully finite closes.
    """
    if win < 6:
        raise ValueError("qcshwhtscla win invalid")
    if win != 24:
        raise ValueError("qcshwhtscla half-third-sign-change-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def third_sign(part: np.ndarray) -> int:
        steps = np.diff(part)
        kept = steps[steps != 0.0]
        if kept.size < 2:
            return -1
        signs = np.sign(kept)
        changes = np.where(signs[1:] != signs[:-1])[0]
        if changes.size < 3:
            return -1
        return int(changes[2] + 1)

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if third_sign(window[:12]) == third_sign(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_second_down_step_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1240 close-step half-window half second down-step location agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    signed close steps. Drop exact-zero steps on each half. The second
    down-step location is the index, among those remaining steps, of the
    second strictly negative step. A half with fewer than two remaining
    negative steps has location -1. The live series is 1 when the two
    locations are equal, and 0 otherwise. Windows need fully finite closes.

    This is close-step half-window half second down-step location agreement.
    It is not sealed #1238 second up-step location agreement, not held first
    or last down-step location agreement, not sealed #1236 down-step span
    agreement, not sealed #1234 up-step span agreement, not sealed #1232
    first up-step location agreement, not held last up-step location
    agreement, not held sign-change span, not sealed #1229 half up-count
    agreement, not held down-count, not sealed #1227 half sign-change count
    agreement, not sealed #1166, not sealed fifth-smallest-step location
    agreement, not held fourth-smallest-step location agreement, not sealed
    third-smallest-step location agreement, not sealed
    second-smallest-step location agreement, not sealed
    smallest-step location agreement, not held last minimum-step location
    agreement, not a median-step location, not a run length, and not a
    sign-run.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla peer second-down-step-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def second_down(part: np.ndarray) -> int:
        steps = np.diff(part)
        kept = steps[steps != 0.0]
        hits = np.flatnonzero(kept < 0.0)
        if hits.size < 2:
            return -1
        return int(hits[1])

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if second_down(window[:12]) == second_down(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_second_up_step_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1238 close-step half-window half second up-step location agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    signed close steps. Drop exact-zero steps on each half. The second
    up-step location is the index, among those remaining steps, of the
    second strictly positive step. A half with fewer than two remaining
    positive steps has location -1. The live series is 1 when the two
    locations are equal, and 0 otherwise. Windows need fully finite closes.

    This is close-step half-window half second up-step location agreement.
    It is not sealed #1236 down-step span agreement, not sealed #1234
    up-step span agreement, not sealed #1232 first up-step location
    agreement, not held last up-step location agreement, not held first or
    last down-step location agreement, not held sign-change span, not
    sealed #1229 half up-count agreement, not held down-count, not sealed
    #1227 half sign-change count agreement, not sealed #1166, not sealed
    fifth-smallest-step location agreement, not held fourth-smallest-step
    location agreement, not sealed third-smallest-step location agreement,
    not sealed second-smallest-step location agreement, not sealed
    smallest-step location agreement, not held last minimum-step location
    agreement, not a median-step location, not a run length, and not a
    sign-run.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla peer second-up-step-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def second_up(part: np.ndarray) -> int:
        steps = np.diff(part)
        kept = steps[steps != 0.0]
        hits = np.flatnonzero(kept > 0.0)
        if hits.size < 2:
            return -1
        return int(hits[1])

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if second_up(window[:12]) == second_up(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_down_step_span_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1236 close-step half-window half down-step span agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    signed close steps. Drop exact-zero steps on each half. A down-step is a
    remaining step less than zero. The first down-step location is the
    index, among those remaining steps, of the first down-step. The last
    down-step location is the index of the last down-step. The down-step
    span is the last location minus the first location. A half with no
    remaining down-step has span -1. A half with one down-step has span 0.
    The live series is 1 when the two spans are equal, and 0 otherwise.
    Windows need fully finite closes.

    This is close-step half-window half down-step span agreement. It is not
    sealed #1234 up-step span agreement, not sealed #1232 first up-step
    location agreement, not held last up-step location agreement, not held
    first or last down-step location agreement, not held sign-change span,
    not sealed #1229 half up-count agreement, not held down-count, not
    sealed #1227 half sign-change count agreement, not sealed #1166, not
    sealed fifth-smallest-step location agreement, not held
    fourth-smallest-step location agreement, not sealed
    third-smallest-step location agreement, not sealed
    second-smallest-step location agreement, not sealed
    smallest-step location agreement, not held last minimum-step location
    agreement, not a median-step location, not a run length, and not a
    sign-run.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla peer down-step-span win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def down_span(part: np.ndarray) -> int:
        steps = np.diff(part)
        kept = steps[steps != 0.0]
        hits = np.flatnonzero(kept < 0.0)
        if hits.size == 0:
            return -1
        return int(hits[-1] - hits[0])

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if down_span(window[:12]) == down_span(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_up_step_span_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1234 close-step half-window half up-step span agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    signed close steps. Drop exact-zero steps on each half. An up-step is a
    remaining step greater than zero. The first up-step location is the
    index, among those remaining steps, of the first up-step. The last
    up-step location is the index of the last up-step. The up-step span is
    the last location minus the first location. A half with no remaining
    up-step has span -1. A half with one up-step has span 0. The live
    series is 1 when the two spans are equal, and 0 otherwise. Windows
    need fully finite closes.

    This is close-step half-window half up-step span agreement. It is not
    sealed #1232 first up-step location agreement, not held last up-step
    location agreement, not a sign-change location, not held sign-change
    span, not sealed #1229 half up-count agreement, not sealed #1169, not
    sealed #1227 half sign-change count agreement, not sealed #1166, not
    sealed fifth-smallest-step location agreement, not held
    fourth-smallest-step location agreement, not sealed
    third-smallest-step location agreement, not sealed
    second-smallest-step location agreement, not sealed
    smallest-step location agreement, not held last minimum-step location
    agreement, not a median-step location, not a run length, and not a
    sign-run.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla peer up-step-span win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def up_span(part: np.ndarray) -> int:
        steps = np.diff(part)
        kept = steps[steps != 0.0]
        hits = np.flatnonzero(kept > 0.0)
        if hits.size == 0:
            return -1
        return int(hits[-1] - hits[0])

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if up_span(window[:12]) == up_span(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_first_up_step_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1232 close-step half-window half first up-step location agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    signed close steps. Drop exact-zero steps on each half. The first
    up-step location is the index, among those remaining steps, of the
    first strictly positive step. A half with no remaining positive step
    has location -1. The live series is 1 when the two locations are
    equal, and 0 otherwise. Windows need fully finite closes.

    This is close-step half-window half first up-step location agreement.
    It is not a sign-change location. It is not sealed #1229 half
    up-count agreement, not sealed #1169, not sealed #1227 half
    sign-change count agreement, not sealed #1166, not sealed
    fifth-smallest-step location agreement, not held fourth-smallest-step
    location agreement, not sealed third-smallest-step location agreement,
    not sealed second-smallest-step location agreement, not sealed
    smallest-step location agreement, not held last minimum-step location
    agreement, not a median-step location, not a run length, and not a
    sign-run. Last up-step location is not this series.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla peer first-up-step-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def first_up_loc(part: np.ndarray) -> int:
        steps = np.diff(part)
        kept = steps[steps != 0.0]
        hits = np.flatnonzero(kept > 0.0)
        if hits.size == 0:
            return -1
        return int(hits[0])

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if first_up_loc(window[:12]) == first_up_loc(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_up_count_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1229 close-step half-window half up-count agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    signed close steps. Drop exact-zero steps on each half. Count the
    remaining steps that are strictly positive. A half with no remaining
    step contributes count 0. The live series is 1 when the two counts are
    equal, and 0 otherwise. Windows need fully finite closes.

    This is close-step half-window half up-count agreement.
    It is not sealed #1169 close-step half-window up-count agreement,
    which splits the 23 close steps into the first 11 and the last 12.
    It is not sealed #1227 half sign-change count agreement, not a
    sign-change location, not sealed #1166, not sealed fifth-smallest-step
    location agreement, not held fourth-smallest-step location agreement,
    not sealed third-smallest-step location agreement, not sealed
    second-smallest-step location agreement, not sealed smallest-step
    location agreement, not held last minimum-step location agreement,
    not a median-step location, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwhhuca win invalid")
    if win != 24:
        raise ValueError("qcshwhhuca half-up-count win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def up_count(part: np.ndarray) -> int:
        steps = np.diff(part)
        kept = steps[steps != 0.0]
        return int(np.count_nonzero(kept > 0.0))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if up_count(window[:12]) == up_count(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_sign_change_count_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1227 close-step half-window half sign-change count agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    signed close steps. Drop exact-zero steps on each half. Count sign
    changes among the remaining steps. A half with fewer than two remaining
    steps contributes count 0. The live series is 1 when the two counts are
    equal, and 0 otherwise. Windows need fully finite closes.

    This is close-step half-window half sign-change count agreement.
    It is not sealed #1166 close-step half-window sign-change agreement,
    which splits the 23 close steps into the first 11 and the last 12.
    It is not sealed fifth-smallest-step location agreement, not held
    fourth-smallest-step location agreement, not sealed third-smallest-step
    location agreement, not sealed second-smallest-step location agreement,
    not sealed smallest-step location agreement, not a median-step location,
    not a size-turn location, not a size-turn span, not sealed half size-turn
    count agreement, not sealed first size-turn location agreement, not
    sealed second-step magnitude agreement, not held last-step sign
    agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwhscca win invalid")
    if win != 24:
        raise ValueError("qcshwhscca half-sign-change-count win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def sign_change_count(part: np.ndarray) -> int:
        steps = np.diff(part)
        kept = steps[steps != 0.0]
        if kept.size < 2:
            return 0
        signs = np.sign(kept)
        return int(np.sum(signs[1:] != signs[:-1]))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if sign_change_count(window[:12]) == sign_change_count(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_fifth_smallest_step_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1226 close-step half-window half fifth-smallest-step location agreement, kept as a peer.

    Inside WIN, take the closes. For WIN=24 each half has 12 closes and 11
    absolute steps. The fifth-smallest-step location is the index of the
    minimum absolute step after the first, second, third, and fourth minimum indices
    are excluded. A half with fewer than five absolute steps, or whose largest
    absolute step is at most 1e-12, has location -1.
    The live series is 1 when the two locations are equal, and 0 otherwise.
    Windows need fully finite closes.

    This is close-step half-window half fifth-smallest-step location agreement.
    It is not held fourth-smallest-step location agreement, not sealed third-smallest-step location agreement, not sealed
    second-smallest-step location agreement, not sealed
    smallest-step location agreement, not a median-step location, not a
    size-turn location, not a size-turn span, not sealed half size-turn
    count agreement, not sealed first size-turn location agreement, not
    sealed second-step magnitude agreement, not held last-step sign
    agreement, not a run length, and not a sign-run.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla half-fifth-smallest-step-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def fifth_small_loc(part: np.ndarray) -> int:
        steps = np.abs(np.diff(part))
        if steps.size < 5 or float(np.max(steps)) <= EPS:
            return -1
        rest = steps.copy()
        for _ in range(4):
            idx = int(np.argmin(rest))
            rest[idx] = np.inf
        return int(np.argmin(rest))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if fifth_small_loc(window[:12]) == fifth_small_loc(window[12:]) else 0.0
    return out



def quote_close_step_half_window_half_fourth_smallest_step_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Held #1223 close-step half-window half fourth-smallest-step location agreement, kept as a peer.

    The fourth-smallest-step location is the index of the minimum absolute
    step after the first, second, and third minimum indices are excluded.
    A half with fewer than four absolute steps, or whose largest absolute
    step is at most 1e-12, has location -1. This peer is not the live series.
    """
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla half-fourth-smallest-step-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def fourth_small_loc(part: np.ndarray) -> int:
        steps = np.abs(np.diff(part))
        if steps.size < 4 or float(np.max(steps)) <= EPS:
            return -1
        rest = steps.copy()
        for _ in range(3):
            idx = int(np.argmin(rest))
            rest[idx] = np.inf
        return int(np.argmin(rest))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if fourth_small_loc(window[:12]) == fourth_small_loc(window[12:]) else 0.0
    return out


def quote_close_step_half_window_half_third_smallest_step_location_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1221 close-step half-window half third-smallest-step location agreement, kept as a peer."""
    if win < 6:
        raise ValueError("qcshwhfscla win invalid")
    if win != 24:
        raise ValueError("qcshwhfscla half-third-smallest-step-location win must be 24")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def third_small_loc(part: np.ndarray) -> int:
        steps = np.abs(np.diff(part))
        if steps.size < 3 or float(np.max(steps)) <= EPS:
            return -1
        first = int(np.argmin(steps))
        rest = steps.copy()
        rest[first] = np.inf
        second = int(np.argmin(rest))
        rest[second] = np.inf
        return int(np.argmin(rest))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        out[i] = 1.0 if third_small_loc(window[:12]) == third_small_loc(window[12:]) else 0.0
    return out


def quote_close_step_half_window_sign_change_agree_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Sealed #1166 close-step half-window sign-change agreement, kept as a peer."""
    if win < 6:
        raise ValueError("qcshwsca win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2

    def sign_changes(part: np.ndarray) -> int:
        kept = part[part != 0.0]
        if kept.size < 2:
            return 0
        signs = np.sign(kept)
        return int(np.sum(signs[1:] != signs[:-1]))

    for i in range(warm, n):
        start = i - win + 1
        if start < 0:
            continue
        window = close[start : i + 1]
        if window.size != win or (not np.all(np.isfinite(window))):
            continue
        steps = np.diff(window)
        half = int(steps.size // 2)
        left = sign_changes(steps[:half])
        right = sign_changes(steps[half:])
        out[i] = 1.0 if left == right else 0.0
    return out


def quote_absolute_step_change_size_rise_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Share of consecutive absolute close-step change sizes that strictly rise.

    A rise count. Not a skew, not a kurtosis, not a jump, not change-size
    persistence, not change-size dispersion, not close-step size dispersion,
    not a reversal share, not a shrink share, and not return autocorrelation.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = vol_floor
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 2:
            continue
        changes = []
        ok = True
        for k in range(start, i + 1):
            c0 = float(close[k - 2])
            c1 = float(close[k - 1])
            c2 = float(close[k])
            if not (np.isfinite(c0) and np.isfinite(c1) and np.isfinite(c2)):
                ok = False
                break
            changes.append(abs(abs(c2 - c1) - abs(c1 - c0)))
        if (not ok) or len(changes) < 9:
            continue
        rises = 0
        comparable = 0
        for prev, cur in zip(changes[:-1], changes[1:]):
            comparable += 1
            if cur > prev:
                rises += 1
        if comparable < 8:
            continue
        out[i] = float(rises) / float(comparable)
    return out


def quote_high_volume_absolute_return_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QHVARS high-volume absolute-return share. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 1:
            continue
        vols = []
        steps = []
        n_pos = 0
        ok = True
        for j in range(win):
            k = start + j
            c0 = float(close[k - 1])
            c1 = float(close[k])
            v = float(vol[k])
            if not (np.isfinite(c0) and np.isfinite(c1) and np.isfinite(v) and v >= floor):
                ok = False
                break
            step = abs(c1 - c0)
            steps.append(step)
            vols.append(v)
            if step > 0.0:
                n_pos += 1
        if (not ok) or n_pos < 4:
            continue
        total = float(sum(steps))
        if total <= EPS:
            continue
        med = float(np.median(np.asarray(vols, dtype=np.float64)))
        hi = 0.0
        n_hi = 0
        for step, v in zip(steps, vols):
            if v > med:
                hi += step
                n_hi += 1
        if n_hi < 1:
            continue
        out[i] = hi / total
    return out


def quote_absolute_return_time_centroid_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QARTC absolute-return time centroid. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    scale = float(win - 1)
    for i in range(warm, n):
        start = i - win + 1
        if start < 1:
            continue
        acc = 0.0
        total = 0.0
        n_pos = 0
        ok = True
        for j in range(win):
            k = start + j
            c0 = float(close[k - 1])
            c1 = float(close[k])
            if not (np.isfinite(c0) and np.isfinite(c1)):
                ok = False
                break
            step = abs(c1 - c0)
            total += step
            acc += float(j) * step
            if step > 0.0:
                n_pos += 1
        if (not ok) or n_pos < 4 or total <= EPS:
            continue
        out[i] = acc / total / scale
    return out


def quote_volume_curvature_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QVCUR volume curvature. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        if start < 2:
            continue
        acc = 0.0
        total = 0.0
        ok = True
        for k in range(start, i + 1):
            v = float(vol[k])
            if not np.isfinite(v) or v < 0.0:
                ok = False
                break
            total += v
        if not ok:
            continue
        n_d2 = 0
        for j in range(start, i + 1):
            v0 = float(vol[j - 2]); v1 = float(vol[j - 1]); v2 = float(vol[j])
            if not (np.isfinite(v0) and np.isfinite(v1) and np.isfinite(v2)):
                ok = False
                break
            acc += abs(v2 - 2.0 * v1 + v0)
            n_d2 += 1
        if (not ok) or n_d2 < 4:
            continue
        mean_v = total / float(win)
        if mean_v < floor:
            mean_v = floor
        out[i] = (acc / float(n_d2)) / mean_v
    return out


def quote_range_expansion_giveback_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QREGB range-expansion giveback. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    rng = np.full(n, np.nan, dtype=np.float64)
    expand = np.zeros(n, dtype=bool)
    for i in range(n):
        h = float(high[i]); l = float(low[i])
        if np.isfinite(h) and np.isfinite(l) and h >= l:
            rng[i] = h - l
    for i in range(1, n):
        r0 = float(rng[i - 1]); r1 = float(rng[i])
        if np.isfinite(r0) and np.isfinite(r1) and r1 > r0 + SIG_FLOOR:
            expand[i] = True
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        vals = []
        for j in range(max(start, 1), i):
            if not expand[j]:
                continue
            r = float(rng[j])
            h0 = float(high[j]); l0 = float(low[j])
            h1 = float(high[j + 1]); l1 = float(low[j + 1])
            if not (np.isfinite(r) and np.isfinite(h0) and np.isfinite(l0) and np.isfinite(h1) and np.isfinite(l1)):
                continue
            if r <= SIG_FLOOR or h1 < l1:
                continue
            overlap = min(h0, h1) - max(l0, l1)
            if overlap < 0.0:
                overlap = 0.0
            covered = overlap / r
            if covered > 1.0:
                covered = 1.0
            vals.append(1.0 - covered)
        if len(vals) < 3:
            continue
        out[i] = float(np.mean(vals))
    return out


def quote_range_expansion_follow_through_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QREFT range-expansion follow-through. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    rng = np.full(n, np.nan, dtype=np.float64)
    expand = np.zeros(n, dtype=bool)
    for i in range(n):
        h = float(high[i]); l = float(low[i])
        if np.isfinite(h) and np.isfinite(l) and h >= l:
            rng[i] = h - l
    for i in range(1, n):
        r0 = float(rng[i - 1]); r1 = float(rng[i])
        if np.isfinite(r0) and np.isfinite(r1) and r1 > r0 + SIG_FLOOR:
            expand[i] = True
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        vals = []
        for j in range(max(start, 1), i - 1):
            if not expand[j]:
                continue
            r = float(rng[j])
            c0 = float(close[j]); c2 = float(close[j + 2])
            if not (np.isfinite(r) and np.isfinite(c0) and np.isfinite(c2)):
                continue
            if r <= SIG_FLOOR:
                continue
            vals.append(abs(c2 - c0) / r)
        if len(vals) < 3:
            continue
        out[i] = float(np.mean(vals))
    return out


def quote_volume_rise_range_expansion_delay_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QVRRED volume-rise range-expansion delay. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    rng = np.full(n, np.nan, dtype=np.float64)
    rise = np.zeros(n, dtype=bool)
    expand = np.zeros(n, dtype=bool)
    for i in range(n):
        h = float(high[i]); l = float(low[i])
        if np.isfinite(h) and np.isfinite(l) and h >= l:
            rng[i] = h - l
    for i in range(1, n):
        v0 = float(vol[i - 1]); v1 = float(vol[i])
        if np.isfinite(v0) and np.isfinite(v1) and v0 >= floor and v1 >= floor and v1 > v0:
            rise[i] = True
        r0 = float(rng[i - 1]); r1 = float(rng[i])
        if np.isfinite(r0) and np.isfinite(r1) and r1 > r0 + SIG_FLOOR:
            expand[i] = True
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        delays = []
        for j in range(start, i):
            if not rise[j]:
                continue
            delay = None
            for k in range(j + 1, i + 1):
                if expand[k]:
                    delay = float(k - j)
                    break
            if delay is None:
                delay = float(i - j)
            delays.append(delay)
        if len(delays) < 4:
            continue
        out[i] = float(np.mean(delays))
    return out


def quote_post_range_peak_volume_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Tick-volume share printed after the widest bar in the window.

    Not a volume-time centroid, not late-range share, not volume-peak spacing,
    and not a direction-split mean volume or mean range gap.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    rng = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); l = float(low[i])
        if np.isfinite(h) and np.isfinite(l) and h >= l:
            rng[i] = h - l
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        peak = -1
        peak_rng = -1.0
        total = 0.0
        ok = True
        for k in range(start, i + 1):
            r = float(rng[k]); v = float(vol[k])
            if (not np.isfinite(r)) or (not np.isfinite(v)) or v < 0.0:
                ok = False
                break
            total += v
            if r > peak_rng:
                peak_rng = r
                peak = k
        if (not ok) or peak < 0 or total <= floor:
            continue
        after = 0.0
        for k in range(peak + 1, i + 1):
            after += float(vol[k])
        out[i] = 100.0 * after / total
    return out


def quote_close_direction_volume_gap_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QCDVG close-direction volume gap. Not the live series.

    Not a range-direction volume gap, not a volume-direction range gap,
    not a range-change volume share, and not a signed volume share.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    direction = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        c0 = float(close[i - 1]); c1 = float(close[i])
        v1 = float(vol[i])
        if not (np.isfinite(c0) and np.isfinite(c1) and np.isfinite(v1)):
            continue
        if v1 < floor:
            continue
        if c1 > c0 + SIG_FLOOR:
            direction[i] = 1.0
        elif c1 < c0 - SIG_FLOOR:
            direction[i] = -1.0
    warm = win + 2
    for i in range(warm, n):
        up = []
        down = []
        for j in range(i - win + 1, i + 1):
            v = float(vol[j])
            if not np.isfinite(v) or v < floor:
                continue
            if direction[j] > 0.0:
                up.append(v)
            elif direction[j] < 0.0:
                down.append(v)
        if len(up) < 4 or len(down) < 4:
            continue
        mean_up = float(np.mean(up))
        mean_down = float(np.mean(down))
        den = 0.5 * (mean_up + mean_down)
        if den <= floor:
            continue
        out[i] = 100.0 * (mean_up - mean_down) / den
    return out


def quote_range_direction_volume_gap_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QRDRVG range-direction volume gap. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    rng = np.full(n, np.nan, dtype=np.float64)
    direction = np.zeros(n, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); l = float(low[i])
        if np.isfinite(h) and np.isfinite(l) and h >= l:
            rng[i] = h - l
    for i in range(1, n):
        r0 = float(rng[i - 1]); r1 = float(rng[i])
        v1 = float(vol[i])
        if not (np.isfinite(r0) and np.isfinite(r1) and np.isfinite(v1)):
            continue
        if v1 < floor:
            continue
        if r1 > r0 + SIG_FLOOR:
            direction[i] = 1.0
        elif r1 < r0 - SIG_FLOOR:
            direction[i] = -1.0
    warm = win + 2
    for i in range(warm, n):
        up = []
        down = []
        for j in range(i - win + 1, i + 1):
            v = float(vol[j])
            if not np.isfinite(v) or v < floor:
                continue
            if direction[j] > 0.0:
                up.append(v)
            elif direction[j] < 0.0:
                down.append(v)
        if len(up) < 4 or len(down) < 4:
            continue
        mean_up = float(np.mean(up))
        mean_down = float(np.mean(down))
        den = 0.5 * (mean_up + mean_down)
        if den <= floor:
            continue
        out[i] = 100.0 * (mean_up - mean_down) / den
    return out


def quote_volume_direction_range_gap_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QVDRG volume-direction range gap. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    rel = np.full(n, np.nan, dtype=np.float64)
    direction = np.zeros(n, dtype=np.float64)
    for i in range(n):
        rel[i] = _relative_range(float(high[i]), float(low[i]))
    for i in range(1, n):
        v0 = float(vol[i - 1]); v1 = float(vol[i])
        if not (np.isfinite(v0) and np.isfinite(v1)):
            continue
        if v0 < floor or v1 < floor:
            continue
        if v1 > v0:
            direction[i] = 1.0
        elif v1 < v0:
            direction[i] = -1.0
    warm = win + 2
    for i in range(warm, n):
        up = []
        down = []
        for j in range(i - win + 1, i + 1):
            if not np.isfinite(rel[j]):
                continue
            if direction[j] > 0.0:
                up.append(float(rel[j]))
            elif direction[j] < 0.0:
                down.append(float(rel[j]))
        if len(up) < 4 or len(down) < 4:
            continue
        out[i] = 10000.0 * (float(np.mean(up)) - float(np.mean(down)))
    return out


def quote_range_change_per_volume_change_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QRCPVC range change per volume change. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    ratio = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1])
        h1 = float(high[i]); l1 = float(low[i])
        v0 = float(vol[i - 1]); v1 = float(vol[i])
        if not (np.isfinite(h0) and np.isfinite(l0) and np.isfinite(h1) and np.isfinite(l1)):
            continue
        if not (np.isfinite(v0) and np.isfinite(v1)):
            continue
        if v0 < floor or v1 < floor:
            continue
        prev_range = h0 - l0
        prev_vol = v0 if v0 > floor else floor
        if prev_range <= SIG_FLOOR:
            continue
        range_step = ((h1 - l1) - prev_range) / prev_range
        vol_step = (v1 - v0) / prev_vol
        if abs(vol_step) < 0.05:
            continue
        value = range_step / vol_step
        if value > 8.0:
            value = 8.0
        elif value < -8.0:
            value = -8.0
        ratio[i] = float(value)
    warm = win + 2
    for i in range(warm, n):
        window = ratio[i - win + 1 : i + 1]
        finite = window[np.isfinite(window)]
        if finite.size < 8:
            continue
        out[i] = float(np.mean(finite))
    return out


def quote_volume_rise_range_contraction_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QVRRC volume-rise range-contraction share. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    joint = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1])
        h1 = float(high[i]); l1 = float(low[i])
        v0 = float(vol[i - 1]); v1 = float(vol[i])
        if not (np.isfinite(h0) and np.isfinite(l0) and np.isfinite(h1) and np.isfinite(l1)):
            continue
        if not (np.isfinite(v0) and np.isfinite(v1)):
            continue
        if v0 < floor or v1 < floor:
            joint[i] = 0.0
            continue
        rose = v1 > v0
        contracted = (h1 - l1) < (h0 - l0) - SIG_FLOOR
        joint[i] = 1.0 if rose and contracted else 0.0
    warm = win + 2
    for i in range(warm, n):
        window = joint[i - win + 1 : i + 1]
        finite = window[np.isfinite(window)]
        if finite.size < 8:
            continue
        out[i] = float(np.mean(finite))
    return out


def quote_cross_symbol_range_step_agreement_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QCSRA peer range-step agreement. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    times = np.asarray(bars["time"], dtype=np.int64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    if not _LEAD_KEY:
        return out
    peer_h = align_ref_high(times, _LEAD_KEY)
    peer_l = align_ref_low(times, _LEAD_KEY)
    traded_rr = np.full(n, np.nan, dtype=np.float64)
    peer_rr = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        traded_rr[i] = _relative_range(float(high[i]), float(low[i]))
        peer_rr[i] = _relative_range(float(peer_h[i]), float(peer_l[i]))
    agree = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (
            np.isfinite(traded_rr[i])
            and np.isfinite(traded_rr[i - 1])
            and np.isfinite(peer_rr[i])
            and np.isfinite(peer_rr[i - 1])
        ):
            continue
        traded_step = float(traded_rr[i]) - float(traded_rr[i - 1])
        peer_step = float(peer_rr[i]) - float(peer_rr[i - 1])
        if traded_step > 0.0 and peer_step > 0.0:
            agree[i] = 1.0
        elif traded_step < 0.0 and peer_step < 0.0:
            agree[i] = 1.0
        elif traded_step == 0.0 and peer_step == 0.0:
            agree[i] = 1.0
        else:
            agree[i] = 0.0
    warm = win + 2
    for i in range(warm, n):
        window = agree[i - win + 1 : i + 1]
        finite = window[np.isfinite(window)]
        if finite.size < 8:
            continue
        out[i] = float(np.mean(finite))
    return out


def quote_cross_symbol_range_dominance_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QCSRD peer range dominance. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    times = np.asarray(bars["time"], dtype=np.int64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    if not _LEAD_KEY:
        return out
    peer_h = align_ref_high(times, _LEAD_KEY)
    peer_l = align_ref_low(times, _LEAD_KEY)
    dom = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        traded = _relative_range(float(high[i]), float(low[i]))
        peer = _relative_range(float(peer_h[i]), float(peer_l[i]))
        if np.isfinite(traded) and np.isfinite(peer):
            dom[i] = 1.0 if peer > traded else 0.0
    warm = win + 2
    for i in range(warm, n):
        window = dom[i - win + 1 : i + 1]
        finite = window[np.isfinite(window)]
        if finite.size < 8:
            continue
        out[i] = float(np.mean(finite))
    return out


def quote_cross_symbol_signed_flow_gap_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QCSFG signed-flow gap. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    times = np.asarray(bars["time"], dtype=np.int64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    if not _LEAD_KEY:
        return out
    peer_h = align_ref_high(times, _LEAD_KEY)
    peer_l = align_ref_low(times, _LEAD_KEY)
    peer_c = align_ref_closes(times, _LEAD_KEY)
    gap = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        traded = _signed_flow_share(float(high[i]), float(low[i]), float(close[i]))
        peer = _signed_flow_share(float(peer_h[i]), float(peer_l[i]), float(peer_c[i]))
        if np.isfinite(traded) and np.isfinite(peer):
            gap[i] = traded - peer
    warm = win + 2
    for i in range(warm, n):
        window = gap[i - win + 1 : i + 1]
        finite = window[np.isfinite(window)]
        if finite.size < 8:
            continue
        out[i] = float(np.mean(finite))
    return out


def quote_peer_volume_conditioned_return_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QPVCR peer-volume median split of traded return. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    times = np.asarray(bars["time"], dtype=np.int64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    if not _LEAD_KEY:
        return out
    peer = align_ref_volumes(times, _LEAD_KEY)
    ret = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        c0 = float(close[i - 1])
        c1 = float(close[i])
        if np.isfinite(c0) and np.isfinite(c1) and c0 > 0.0 and c1 > 0.0:
            ret[i] = c1 / c0 - 1.0
    warm = win + 2
    for i in range(warm, n):
        peer_w = peer[i - win + 1 : i + 1]
        ret_w = ret[i - win + 1 : i + 1]
        ok = np.isfinite(peer_w) & np.isfinite(ret_w) & (peer_w >= floor)
        if int(np.count_nonzero(ok)) < 8:
            continue
        med = float(np.median(peer_w[ok]))
        hi = ok & (peer_w > med)
        lo = ok & (peer_w <= med)
        if int(np.count_nonzero(hi)) < 4 or int(np.count_nonzero(lo)) < 4:
            continue
        out[i] = (float(np.mean(ret_w[hi])) - float(np.mean(ret_w[lo]))) * 10000.0
    return out


def quote_cross_symbol_participation_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QCSP same-bar peer volume share. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    floor = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    times = np.asarray(bars["time"], dtype=np.int64)
    n = len(vol)
    out = np.full(n, np.nan, dtype=np.float64)
    if not _LEAD_KEY:
        return out
    peer = align_ref_volumes(times, _LEAD_KEY)
    share = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        tv = float(vol[i])
        pv = float(peer[i])
        if not (np.isfinite(tv) and np.isfinite(pv)):
            continue
        if tv < 0.0 or pv < 0.0:
            continue
        total = tv + pv
        if total < floor:
            continue
        share[i] = tv / total
    warm = win + 2
    for i in range(warm, n):
        window = share[i - win + 1 : i + 1]
        finite = window[np.isfinite(window)]
        if finite.size < 8:
            continue
        out[i] = float(np.mean(finite))
    return out


def quote_cross_symbol_lead_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QCSL one-bar peer return lead. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    times = np.asarray(bars["time"], dtype=np.int64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    if not _LEAD_KEY:
        return out
    peer = align_ref_closes(times, _LEAD_KEY)
    traded_ret = np.full(n, np.nan, dtype=np.float64)
    peer_ret = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        c0 = float(close[i - 1]); c1 = float(close[i])
        if np.isfinite(c0) and np.isfinite(c1) and c0 > 0.0 and c1 > 0.0:
            traded_ret[i] = c1 / c0 - 1.0
        p0 = float(peer[i - 1]); p1 = float(peer[i])
        if np.isfinite(p0) and np.isfinite(p1) and p0 > 0.0 and p1 > 0.0:
            peer_ret[i] = p1 / p0 - 1.0
    warm = win + 2
    for i in range(warm, n):
        xs = []
        ys = []
        for k in range(i - win + 1, i + 1):
            if k < 2:
                continue
            a = float(peer_ret[k - 1])
            b = float(traded_ret[k])
            if np.isfinite(a) and np.isfinite(b):
                xs.append(a)
                ys.append(b)
        if len(xs) < 8:
            continue
        x = np.asarray(xs, dtype=np.float64)
        y = np.asarray(ys, dtype=np.float64)
        if float(np.std(x)) < 1e-12 or float(np.std(y)) < 1e-12:
            out[i] = 0.0
            continue
        corr = float(np.corrcoef(x, y)[0, 1])
        if np.isfinite(corr):
            out[i] = corr
    return out


def quote_volume_time_centroid_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QVTC volume-time centroid. Not the live series."""
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    scale = float(win - 1)
    for i in range(warm, n):
        total = 0.0
        acc = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            v = float(vol[k])
            if (not np.isfinite(v)) or v < 0.0:
                ok = False
                break
            total += v
            acc += float(j) * v
        if (not ok) or total <= EPS:
            continue
        out[i] = acc / total / scale
    return out


def quote_extreme_step_imbalance_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QESI extreme step imbalance. Not the live series.

    Not a volume-time centroid, not a rise share, and not peak spacing.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    step = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        h0 = float(high[i - 1]); h1 = float(high[i])
        l0 = float(low[i - 1]); l1 = float(low[i])
        if not (np.isfinite(h0) and np.isfinite(h1) and np.isfinite(l0) and np.isfinite(l1)):
            continue
        step[i] = abs(h1 - h0) - abs(l1 - l0)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        vals = []
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if k < 1 or not np.isfinite(step[k]):
                ok = False
                break
            vals.append(float(step[k]))
        if not ok:
            continue
        out[i] = float(np.median(np.asarray(vals, dtype=np.float64)))
    return out


def quote_open_close_step_disagreement_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QOCSD open-close step disagreement. Not the live series.

    Not a prior-body containment, not a range ratio, and not a volume share.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    hit = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        o0 = float(open_[i - 1]); o1 = float(open_[i])
        c0 = float(close[i - 1]); c1 = float(close[i])
        if not (np.isfinite(o0) and np.isfinite(o1) and np.isfinite(c0) and np.isfinite(c1)):
            continue
        do = o1 - o0
        dc = c1 - c0
        if do * dc < 0.0:
            hit[i] = 1.0
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        acc = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if k < 1:
                ok = False
                break
            acc += float(hit[k])
        if not ok:
            continue
        out[i] = acc / float(win)
    return out


def quote_close_in_prior_body_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QCIPB close-in-prior-body share. Not the live series.

    Not a range ratio, not a volume share, and not prior-close containment.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    hit = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        o0 = float(open_[i - 1]); c0 = float(close[i - 1]); c1 = float(close[i])
        if not (np.isfinite(o0) and np.isfinite(c0) and np.isfinite(c1)):
            continue
        lo = min(o0, c0); hi = max(o0, c0)
        if hi - lo > 1e-12 and lo < c1 < hi:
            hit[i] = 1.0
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        acc = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if k < 1:
                ok = False
                break
            acc += float(hit[k])
        if not ok:
            continue
        out[i] = acc / float(win)
    return out


def quote_range_step_ratio_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QRSR median capped range step ratio. Not the live series.

    Not a volume share and not a late-range share.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        steps = []
        start = i - win + 1
        ok = True
        for k in range(start, i + 1):
            if k < 1:
                continue
            hi = float(high[k]); lo = float(low[k])
            phi = float(high[k - 1]); plo = float(low[k - 1])
            if not (np.isfinite(hi) and np.isfinite(lo) and np.isfinite(phi) and np.isfinite(plo)):
                ok = False
                break
            prev = max(0.0, phi - plo)
            cur = max(0.0, hi - lo)
            steps.append(min(cur / max(prev, 1e-12), 4.0))
        if not ok:
            continue
        out[i] = 1.0 if not steps else float(np.median(np.asarray(steps, dtype=np.float64)))
    return out


def quote_late_range_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QLRS newer-half range share. Not the live series.

    Not a tick-volume share, spacing, stretch, peak, or rise series.
    """
    if win < 4 or win % 2 != 0:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    half = win // 2
    for i in range(warm, n):
        start = i - win + 1
        older = 0.0
        newer = 0.0
        ok = True
        for k in range(start, i + 1):
            hi = float(high[k]); lo = float(low[k])
            if not (np.isfinite(hi) and np.isfinite(lo)):
                ok = False
                break
            rng = max(0.0, hi - lo)
            if k < start + half:
                older += rng
            else:
                newer += rng
        if not ok:
            continue
        tot = older + newer
        out[i] = 0.5 if tot <= 1e-12 else newer / tot
    return out


def quote_volume_rise_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QVRS share of window bars whose tick volume rose. Not the live series.

    Not volume-peak spacing, not a peak count, not an overlap-volume share.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        ups = 0
        changed = 0
        start = i - win + 1
        for k in range(start, i + 1):
            if k < 1:
                continue
            prev = float(vol[k - 1]); cur = float(vol[k])
            if not (np.isfinite(prev) and np.isfinite(cur)):
                continue
            if cur > prev:
                ups += 1
                changed += 1
            elif cur < prev:
                changed += 1
        out[i] = 0.5 if changed == 0 else float(ups) / float(changed)
    return out


def quote_volume_peak_spacing_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QVPS bars since the last confirmed tick-volume peak. Not the live series.

    Not an overlap-bar volume share, not overlap density, not a recovery-bar count.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        last = -1
        start = i - win + 1
        for k in range(i - 1, start - 1, -1):
            if k < 1:
                break
            left = float(vol[k - 1]); mid = float(vol[k]); right = float(vol[k + 1])
            if not (np.isfinite(left) and np.isfinite(mid) and np.isfinite(right)):
                continue
            if mid > left and mid >= right:
                last = k
                break
        out[i] = 1.0 if last < 0 else float(i - last) / float(win)
    return out


def quote_overlap_bar_volume_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QOBVS overlap-bar volume share. Not the live series.

    Not an above-median volume stretch, not a recovery-bar count, not a relative-volume ratio.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        total = 0.0
        overlap_vol = 0.0
        ok = True
        for k in range(start, i + 1):
            h = float(high[k]); l = float(low[k]); v = float(vol[k])
            ph = float(high[k - 1]); pl = float(low[k - 1])
            if not (
                np.isfinite(h) and np.isfinite(l) and h >= l
                and np.isfinite(ph) and np.isfinite(pl) and ph >= pl
                and np.isfinite(v) and v >= 0.0
            ):
                ok = False
                break
            total += v
            if h >= pl and l <= ph:
                overlap_vol += v
        if not ok:
            continue
        out[i] = 0.0 if total <= SIG_FLOOR else overlap_vol / total
    return out


def quote_volume_recovery_bars_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QVRB volume recovery bars. Not the live series.

    Not an extreme-bar volume share, not a body/range statistic, not a clock-hour volume statistic.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        window = vol[i - win + 1 : i + 1]
        if not np.all(np.isfinite(window)):
            continue
        med = float(np.median(window))
        age = 0
        j = i
        while j >= i - win + 1 and np.isfinite(vol[j]) and float(vol[j]) > med:
            age += 1
            j -= 1
        out[i] = float(age) / float(win)
    return out


def quote_extreme_bar_volume_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QEBVS extreme-bar volume share. Not the live series.

    Not a body/range lag, not a body/range ratio, not a clock-hour volume statistic.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        hh = -np.inf
        ll = np.inf
        total = 0.0
        ok = True
        for k in range(start, i + 1):
            h = float(high[k]); l = float(low[k]); v = float(vol[k])
            if not (np.isfinite(h) and np.isfinite(l) and h >= l and np.isfinite(v) and v >= 0.0):
                ok = False
                break
            if h > hh:
                hh = h
            if l < ll:
                ll = l
            total += v
        if not ok:
            continue
        if total <= SIG_FLOOR:
            out[i] = 0.0
            continue
        extreme = 0.0
        for k in range(start, i + 1):
            if float(high[k]) >= hh - 1e-12 or float(low[k]) <= ll + 1e-12:
                extreme += float(vol[k])
        out[i] = extreme / total
    return out


def quote_body_range_lag_corr_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QBRL body-range lag correlation. Not the live series.

    rho = corr(high−low, prior |close−open|).
    Not a clock-hour volume statistic, not a disagreement rate, not a body-range ratio.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    rng = np.full(n, np.nan, dtype=np.float64)
    body = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); l = float(low[i]); o = float(open_[i]); c = float(close[i])
        if np.isfinite(h) and np.isfinite(l) and h >= l:
            rng[i] = h - l
        if np.isfinite(o) and np.isfinite(c):
            body[i] = abs(c - o)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        xs = []
        ys = []
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if k < 1 or not (np.isfinite(rng[k]) and np.isfinite(body[k - 1])):
                ok = False
                break
            xs.append(float(rng[k]))
            ys.append(float(body[k - 1]))
        if not ok:
            continue
        x = np.asarray(xs, dtype=np.float64)
        y = np.asarray(ys, dtype=np.float64)
        if float(np.std(x)) <= SIG_FLOOR or float(np.std(y)) <= SIG_FLOOR:
            out[i] = 0.0
            continue
        rho = float(np.corrcoef(x, y)[0, 1])
        if not np.isfinite(rho):
            continue
        out[i] = -1.0 if rho < -1.0 else (1.0 if rho > 1.0 else rho)
    return out


def quote_volume_hour_resultant_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QVHR volume-hour resultant. Not the live series.

    R = sqrt(C^2 + S^2) of volume-weighted clock angles.
    Not a tick-volume moment, not volume skew, not Fano, not hour |return| fragmentation.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    ts = np.asarray(bars["time"], dtype=np.int64)
    n = len(vol)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    two_pi = 2.0 * np.pi
    for i in range(warm, n):
        c_acc = 0.0
        s_acc = 0.0
        v_acc = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            v = float(vol[k])
            if not np.isfinite(v):
                ok = False
                break
            if v < 0.0:
                v = 0.0
            hour = int((int(ts[k]) // 3600) % 24)
            theta = two_pi * float(hour) / 24.0
            c_acc += v * float(np.cos(theta))
            s_acc += v * float(np.sin(theta))
            v_acc += v
        if not ok or v_acc <= SIG_FLOOR:
            continue
        r = float(np.sqrt(c_acc * c_acc + s_acc * s_acc) / v_acc)
        if not np.isfinite(r):
            continue
        out[i] = 0.0 if r < 0.0 else (1.0 if r > 1.0 else r)
    return out


def quote_volume_skew_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QVSK volume skew. Not the live series.

    skew = m3 / m2^(3/2). Zero when window variance is ~0.
    Not volume per range, not Fano, not HHI, not return quarticity.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        window = vol[i - win + 1 : i + 1]
        if not np.all(np.isfinite(window)):
            continue
        mu = float(np.mean(window))
        centered = window - mu
        m2 = float(np.mean(centered * centered))
        if m2 <= SIG_FLOOR:
            out[i] = 0.0
            continue
        m3 = float(np.mean(centered * centered * centered))
        skew = m3 / (m2 ** 1.5)
        if not np.isfinite(skew):
            continue
        out[i] = skew
    return out


def quote_volume_per_range_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QVPR volume per range. Not the live series.

    intensity = tick_volume / max(high − low, SIG_FLOOR).
    level = mean(intensity). Not a body/range ratio and not body-range disagreement.
    ≠ QRCVS; ≠ range-vol corr; ≠ Amihud; ≠ IPP signed volume share.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    intensity = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); l = float(low[i]); v = float(vol[i])
        if not (np.isfinite(h) and np.isfinite(l) and np.isfinite(v) and h >= l):
            continue
        if v < 0.0:
            v = 0.0
        span = h - l
        if span < SIG_FLOOR:
            span = SIG_FLOOR
        intensity[i] = v / span
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        acc = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if not np.isfinite(intensity[k]):
                ok = False
                break
            acc += float(intensity[k])
        if not ok:
            continue
        out[i] = acc / float(win)
    return out


def quote_body_range_disagreement_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QBRD body-range disagreement. Not the live series.

    disagree = 1 if range and |close − open| change in opposite directions.
    A zero change on either side is not a disagreement.
    ≠ QPCC containment; ≠ QRCVS volume share; ≠ QBRE body-range entropy; ≠ close-path.
    """
    if win < 4:
        raise ValueError("qcshwhfscla win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    rng = np.full(n, np.nan, dtype=np.float64)
    body = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); l = float(low[i]); o = float(open_[i]); c = float(close[i])
        if np.isfinite(h) and np.isfinite(l) and h >= l:
            rng[i] = h - l
        if np.isfinite(o) and np.isfinite(c):
            body[i] = abs(c - o)
    hit = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        if not (np.isfinite(rng[i]) and np.isfinite(rng[i - 1]) and np.isfinite(body[i]) and np.isfinite(body[i - 1])):
            continue
        dr = float(rng[i]) - float(rng[i - 1])
        db = float(body[i]) - float(body[i - 1])
        if dr > SIG_FLOOR and db < -SIG_FLOOR:
            hit[i] = 1.0
        elif dr < -SIG_FLOOR and db > SIG_FLOOR:
            hit[i] = 1.0
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        acc = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if k < 1 or not np.isfinite(hit[k]):
                ok = False
                break
            acc += float(hit[k])
        if not ok:
            continue
        rate = acc / float(win)
        out[i] = 0.0 if rate < 0.0 else (1.0 if rate > 1.0 else rate)
    return out


def quote_prior_close_containment_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QPCC prior-close containment. Not the live series."""
    if win < 4:
        raise ValueError("qpcc win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    hit = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        h = float(high[i]); l = float(low[i]); c0 = float(close[i - 1])
        if not (np.isfinite(h) and np.isfinite(l) and np.isfinite(c0)):
            continue
        if l <= c0 <= h:
            hit[i] = 1.0
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        acc = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if k < 1 or not np.isfinite(hit[k]):
                ok = False
                break
            acc += float(hit[k])
        if not ok:
            continue
        rate = acc / float(win)
        out[i] = 0.0 if rate < 0.0 else (1.0 if rate > 1.0 else rate)
    return out


def quote_range_change_volume_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QRCVS range-change volume share. Not the live series."""
    if win < 4:
        raise ValueError("qrcvs win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    rng = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); l = float(low[i])
        if np.isfinite(h) and np.isfinite(l) and h >= l:
            rng[i] = h - l
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        ve = 0.0
        vc = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if k < 1 or not (np.isfinite(rng[k]) and np.isfinite(rng[k - 1])):
                ok = False
                break
            v = float(vol[k]) if np.isfinite(vol[k]) else 0.0
            if v < 0.0:
                v = 0.0
            dr = float(rng[k]) - float(rng[k - 1])
            if dr > SIG_FLOOR:
                ve += v
            elif dr < -SIG_FLOOR:
                vc += v
        if not ok:
            continue
        den = ve + vc
        if den <= SIG_FLOOR:
            out[i] = 0.0
            continue
        share = (ve - vc) / den
        out[i] = -1.0 if share < -1.0 else (1.0 if share > 1.0 else share)
    return out


def quote_prior_range_occupation_skew_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QPROS prior-range occupation skew. Not the live series."""
    if win < 4:
        raise ValueError("qpros win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    skew = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        start = i - win if i >= win else 0
        eh = float("-inf")
        el = float("inf")
        ok = True
        for k in range(start, i):
            hk = float(high[k]); lk = float(low[k])
            if not (np.isfinite(hk) and np.isfinite(lk)):
                ok = False
                break
            if hk > eh:
                eh = hk
            if lk < el:
                el = lk
        h1 = float(high[i]); l1 = float(low[i])
        if (not ok) or (not (np.isfinite(h1) and np.isfinite(l1))) or eh <= el:
            skew[i] = 0.0
            continue
        mid = 0.5 * (eh + el)
        up_occ = max(0.0, min(h1, eh) - max(l1, mid))
        dn_occ = max(0.0, min(h1, mid) - max(l1, el))
        den = up_occ + dn_occ
        if den <= SIG_FLOOR:
            skew[i] = 0.0
            continue
        s = (up_occ - dn_occ) / den
        skew[i] = -1.0 if s < -1.0 else (1.0 if s > 1.0 else s)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        acc = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if k < 1 or not np.isfinite(skew[k]):
                ok = False
                break
            acc += float(skew[k])
        if not ok:
            continue
        out[i] = acc / float(win)
    return out


def quote_range_boundary_extension_asymmetry_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QRBE boundary-extension asymmetry. Not the live series."""
    if win < 4:
        raise ValueError("qrbe win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    up = np.zeros(n, dtype=np.float64)
    dn = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        h0 = float(high[i - 1]); h1 = float(high[i])
        l0 = float(low[i - 1]); l1 = float(low[i])
        if not (np.isfinite(h0) and np.isfinite(h1) and np.isfinite(l0) and np.isfinite(l1)):
            continue
        up[i] = max(h1 - h0, 0.0)
        dn[i] = max(l0 - l1, 0.0)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        su = 0.0
        sd = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if k < 1 or not (np.isfinite(up[k]) and np.isfinite(dn[k])):
                ok = False
                break
            su += float(up[k])
            sd += float(dn[k])
        if not ok:
            continue
        den = su + sd
        if den <= SIG_FLOOR:
            out[i] = 0.0
            continue
        asym = (su - sd) / den
        out[i] = -1.0 if asym < -1.0 else (1.0 if asym > 1.0 else asym)
    return out


def quote_close_step_concentration_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QCSC close-step Herfindahl. Not the live series."""
    if win < 4:
        raise ValueError("qcsc win invalid")
    _ = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    step = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        c0 = float(close[i - 1]); c1 = float(close[i])
        if np.isfinite(c0) and np.isfinite(c1):
            step[i] = abs(c1 - c0)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    flat = 1.0 / float(win)
    for i in range(warm, n):
        path = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if k < 1 or not np.isfinite(step[k]):
                ok = False
                break
            path += float(step[k])
        if not ok:
            continue
        if path <= SIG_FLOOR:
            out[i] = flat
            continue
        h = 0.0
        for j in range(win):
            w = float(step[i - win + 1 + j]) / path
            h += w * w
        out[i] = 0.0 if h < 0.0 else (1.0 if h > 1.0 else h)
    return out


def quote_close_path_tortuosity_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QCPT close-path waste (path−net)/path. Not the live series."""
    if win < 4:
        raise ValueError("qcpt win invalid")
    _ = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    step = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        c0 = float(close[i - 1]); c1 = float(close[i])
        if np.isfinite(c0) and np.isfinite(c1):
            step[i] = abs(c1 - c0)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        path = 0.0
        ok = True
        for j in range(win):
            k = i - win + 1 + j
            if k < 1 or not np.isfinite(step[k]):
                ok = False
                break
            path += float(step[k])
        c_now = float(close[i]); c_then = float(close[i - win])
        if (not ok) or (not np.isfinite(c_now)) or (not np.isfinite(c_then)):
            continue
        if path <= SIG_FLOOR:
            out[i] = 0.0
            continue
        net = abs(c_now - c_then)
        tort = (path - net) / path
        out[i] = 0.0 if tort < 0.0 else (1.0 if tort > 1.0 else tort)
    return out


def quote_body_center_travel_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QBCT unsigned body-center travel. Not the live series."""
    if win < 4:
        raise ValueError("qbct win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    step = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        o0 = float(open_[i - 1]); c0 = float(close[i - 1])
        o1 = float(open_[i]); c1 = float(close[i])
        h0 = float(high[i - 1]); l0 = float(low[i - 1])
        if not (
            np.isfinite(o0) and np.isfinite(c0) and np.isfinite(o1) and np.isfinite(c1)
            and np.isfinite(h0) and np.isfinite(l0)
        ):
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        step[i] = abs(0.5 * (o1 + c1) - 0.5 * (o0 + c0)) / pr
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        acc = 0.0
        for j in range(win):
            acc += float(step[i - win + 1 + j])
        out[i] = acc / float(win)
    return out


def quote_range_reentry_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QRRE prior-range exit then close-reentry rate. Not the live series."""
    if win < 4:
        raise ValueError("qrre win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    exited = np.zeros(n, dtype=np.int8)
    reentry = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1]); c = float(close[i])
        if not (np.isfinite(h0) and np.isfinite(l0) and np.isfinite(c)):
            continue
        if c > h0 or c < l0:
            exited[i] = 1
    for i in range(2, n):
        if exited[i - 1] != 1:
            continue
        h_left = float(high[i - 2]); l_left = float(low[i - 2]); c = float(close[i])
        if not (np.isfinite(h_left) and np.isfinite(l_left) and np.isfinite(c)):
            continue
        if l_left <= c <= h_left:
            reentry[i] = 1.0
    rate = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        acc = 0.0
        for j in range(win):
            acc += float(reentry[i - win + 1 + j])
        r = acc / float(win)
        rate[i] = 0.0 if r < 0.0 else (1.0 if r > 1.0 else r)
    return rate


def quote_oc_mid_touch_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Peer helper: QOCMTE 5-bin OC-mid vs prior-range touch Shannon H. Not the live series."""
    if win < 4:
        raise ValueError("qocmte win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    ev = np.full(n, 2, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1])
        o = float(open_[i]); c = float(close[i])
        if not (np.isfinite(h0) and np.isfinite(l0) and np.isfinite(o) and np.isfinite(c)):
            ev[i] = 2
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        band = 0.19 * pr
        mid0 = 0.5 * (h0 + l0)
        oc = 0.5 * (o + c)
        if oc >= h0 - band:
            ev[i] = 0
        elif oc <= l0 + band:
            ev[i] = 1
        elif abs(oc - mid0) <= band:
            ev[i] = 2
        elif oc < mid0:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_ohlc_average_touch_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#934 QOATE path — non-iso assert only (5-bin OHLC average vs prior-range touch H)."""
    if win < 4:
        raise ValueError("qoate helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    ev = np.full(n, 2, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1])
        h1 = float(high[i]); l1 = float(low[i])
        o = float(open_[i]); c = float(close[i])
        if not (
            np.isfinite(h0) and np.isfinite(l0) and np.isfinite(h1)
            and np.isfinite(l1) and np.isfinite(o) and np.isfinite(c)
        ):
            ev[i] = 2
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        band = 0.18 * pr
        mid0 = 0.5 * (h0 + l0)
        oa = (o + h1 + l1 + c) / 4.0
        if oa >= h0 - band:
            ev[i] = 0
        elif oa <= l0 + band:
            ev[i] = 1
        elif abs(oa - mid0) <= band:
            ev[i] = 2
        elif oa < mid0:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_weighted_open_touch_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#931 QWOTE path — non-iso assert only (5-bin weighted open vs prior-range touch H)."""
    if win < 4:
        raise ValueError("qwote helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    n = len(high)
    ev = np.full(n, 2, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1])
        h1 = float(high[i]); l1 = float(low[i]); o = float(open_[i])
        if not (
            np.isfinite(h0) and np.isfinite(l0) and np.isfinite(h1)
            and np.isfinite(l1) and np.isfinite(o)
        ):
            ev[i] = 2
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        band = 0.17 * pr
        mid0 = 0.5 * (h0 + l0)
        wo = (h1 + l1 + 2.0 * o) / 4.0
        if wo >= h0 - band:
            ev[i] = 0
        elif wo <= l0 + band:
            ev[i] = 1
        elif abs(wo - mid0) <= band:
            ev[i] = 2
        elif wo < mid0:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_weighted_close_touch_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#929 QWCTE path — non-iso assert only (5-bin weighted close vs prior-range touch H)."""
    if win < 4:
        raise ValueError("qwcte helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    ev = np.full(n, 2, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1])
        h1 = float(high[i]); l1 = float(low[i]); c = float(close[i])
        if not (
            np.isfinite(h0) and np.isfinite(l0) and np.isfinite(h1)
            and np.isfinite(l1) and np.isfinite(c)
        ):
            ev[i] = 2
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        band = 0.16 * pr
        mid0 = 0.5 * (h0 + l0)
        wc = (h1 + l1 + 2.0 * c) / 4.0
        if wc >= h0 - band:
            ev[i] = 0
        elif wc <= l0 + band:
            ev[i] = 1
        elif abs(wc - mid0) <= band:
            ev[i] = 2
        elif wc < mid0:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_typical_touch_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#926 QTTE path — non-iso assert only (5-bin typical price vs prior-range touch H)."""
    if win < 4:
        raise ValueError("qtte helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    ev = np.full(n, 2, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1])
        h1 = float(high[i]); l1 = float(low[i]); c = float(close[i])
        if not (
            np.isfinite(h0) and np.isfinite(l0) and np.isfinite(h1)
            and np.isfinite(l1) and np.isfinite(c)
        ):
            ev[i] = 2
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        band = 0.15 * pr
        mid0 = 0.5 * (h0 + l0)
        tp = (h1 + l1 + c) / 3.0
        if tp >= h0 - band:
            ev[i] = 0
        elif tp <= l0 + band:
            ev[i] = 1
        elif abs(tp - mid0) <= band:
            ev[i] = 2
        elif tp < mid0:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_wick_touch_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#923 QWTE path — non-iso assert only (5-bin wick vs prior-range touch H)."""
    if win < 4:
        raise ValueError("qwte helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    ev = np.full(n, 4, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1])
        h1 = float(high[i]); l1 = float(low[i])
        o = float(open_[i]); c = float(close[i])
        if not (
            np.isfinite(h0) and np.isfinite(l0) and np.isfinite(h1) and np.isfinite(l1)
            and np.isfinite(o) and np.isfinite(c)
        ):
            ev[i] = 4
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        band = 0.14 * pr
        mid0 = 0.5 * (h0 + l0)
        body_lo = o if o < c else c
        body_hi = c if c > o else o
        uw_high = (h1 >= (h0 - band)) and (body_hi < (h0 - band))
        lw_low = (l1 <= (l0 + band)) and (body_lo > (l0 + band))
        uw_mid = (body_hi <= (mid0 + band)) and (h1 >= (mid0 - band)) and (not uw_high)
        lw_mid = (body_lo >= (mid0 - band)) and (l1 <= (mid0 + band)) and (not lw_low)
        if uw_high and lw_low:
            ev[i] = 2
        elif uw_high:
            ev[i] = 0
        elif lw_low:
            ev[i] = 1
        elif uw_mid or lw_mid:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_body_touch_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#920 QBTE path — non-iso assert only (5-bin candle-body vs prior-range touch H)."""
    if win < 4:
        raise ValueError("qbte helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    ev = np.full(n, 2, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1])
        o = float(open_[i]); c = float(close[i])
        if not (np.isfinite(h0) and np.isfinite(l0) and np.isfinite(o) and np.isfinite(c)):
            ev[i] = 2
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        band = 0.13 * pr
        mid0 = 0.5 * (h0 + l0)
        body_lo = o if o < c else c
        body_hi = c if c > o else o
        touches_high = body_hi >= (h0 - band)
        touches_low = body_lo <= (l0 + band)
        straddles_mid = (body_lo <= (mid0 + band)) and (body_hi >= (mid0 - band))
        if touches_high and not touches_low:
            ev[i] = 0
        elif touches_low and not touches_high:
            ev[i] = 1
        elif straddles_mid:
            ev[i] = 2
        elif body_hi < mid0:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_mid_touch_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#916 QMTE path — non-iso assert only (5-bin bar-mid vs prior-range touch H)."""
    if win < 4:
        raise ValueError("qmte helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    ev = np.full(n, 2, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1])
        h1 = float(high[i]); l1 = float(low[i])
        if not (np.isfinite(h0) and np.isfinite(l0) and np.isfinite(h1) and np.isfinite(l1)):
            ev[i] = 2
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        band = 0.11 * pr
        mid0 = 0.5 * (h0 + l0)
        m = 0.5 * (h1 + l1)
        if m >= h0 - band:
            ev[i] = 0
        elif m <= l0 + band:
            ev[i] = 1
        elif abs(m - mid0) <= band:
            ev[i] = 2
        elif m < mid0:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_open_touch_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#913 QOTE path — non-iso assert only (5-bin open vs prior-range touch H)."""
    if win < 4:
        raise ValueError("qote helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    n = len(open_)
    ev = np.full(n, 2, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1]); o = float(open_[i])
        if not (np.isfinite(h0) and np.isfinite(l0) and np.isfinite(o)):
            ev[i] = 2
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        band = 0.10 * pr
        mid0 = 0.5 * (h0 + l0)
        if o >= h0 - band:
            ev[i] = 0
        elif o <= l0 + band:
            ev[i] = 1
        elif abs(o - mid0) <= band:
            ev[i] = 2
        elif o < mid0:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_close_touch_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#909 QCTE path — non-iso assert only (5-bin close vs prior-range touch H)."""
    if win < 4:
        raise ValueError("qcte helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    ev = np.full(n, 2, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); l0 = float(low[i - 1]); c = float(close[i])
        if not (np.isfinite(h0) and np.isfinite(l0) and np.isfinite(c)):
            ev[i] = 2
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        band = 0.12 * pr
        mid0 = 0.5 * (h0 + l0)
        if c >= h0 - band:
            ev[i] = 0
        elif c <= l0 + band:
            ev[i] = 1
        elif abs(c - mid0) <= band:
            ev[i] = 2
        elif c < mid0:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_range_touch_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#906 QRTE path — non-iso assert only (5-bin prior-range retouch H)."""
    if win < 4:
        raise ValueError("qrte helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    ev = np.full(n, 3, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); h1 = float(high[i])
        l0 = float(low[i - 1]); l1 = float(low[i])
        if not (np.isfinite(h0) and np.isfinite(h1) and np.isfinite(l0) and np.isfinite(l1)):
            ev[i] = 3
            continue
        pr = h0 - l0
        if pr <= SIG_FLOOR:
            pr = SIG_FLOOR
        band = 0.15 * pr
        dh = abs(h1 - h0)
        dl = abs(l1 - l0)
        near_h = dh <= band
        near_l = dl <= band
        exact = (dh <= SIG_FLOOR) or (dl <= SIG_FLOOR)
        if exact and not (near_h and near_l and dh <= SIG_FLOOR and dl <= SIG_FLOOR):
            ev[i] = 4
        elif near_h and near_l:
            ev[i] = 2
        elif near_h:
            ev[i] = 0
        elif near_l:
            ev[i] = 1
        else:
            ev[i] = 3
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_oc_path_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#902 QOCP path — non-iso assert only (5-bin open→close path H)."""
    if win < 4:
        raise ValueError("qocp helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    ev = np.full(n, 4, dtype=np.int8)
    for i in range(n):
        h = float(high[i]); l = float(low[i]); o = float(open_[i]); c = float(close[i])
        if not (np.isfinite(h) and np.isfinite(l) and np.isfinite(o) and np.isfinite(c)):
            ev[i] = 4
            continue
        rng = h - l
        if rng <= SIG_FLOOR:
            ev[i] = 2
            continue
        ol = (o - l) / (rng + EPS)
        cl = (c - l) / (rng + EPS)
        if ol < 0.0:
            ol = 0.0
        elif ol > 1.0:
            ol = 1.0
        if cl < 0.0:
            cl = 0.0
        elif cl > 1.0:
            cl = 1.0
        to = _loc_tercile(ol)
        tc = _loc_tercile(cl)
        if to == 0 and tc == 2:
            ev[i] = 0
        elif to == 2 and tc == 0:
            ev[i] = 1
        elif to == 1 and tc == 1:
            ev[i] = 2
        elif to == 0 and tc == 0:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_hl_sequence_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#899 QHLSE path — non-iso assert only (5-bin Δhigh/Δlow sequence H)."""
    if win < 4:
        raise ValueError("qhlse helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    ev = np.full(n, 4, dtype=np.int8)
    for i in range(1, n):
        h0 = float(high[i - 1]); h1 = float(high[i])
        l0 = float(low[i - 1]); l1 = float(low[i])
        if not (np.isfinite(h0) and np.isfinite(h1) and np.isfinite(l0) and np.isfinite(l1)):
            ev[i] = 4
            continue
        dh = h1 - h0
        dl = l1 - l0
        if abs(dh) <= SIG_FLOOR and abs(dl) <= SIG_FLOOR:
            ev[i] = 4
        elif dh > SIG_FLOOR and dl > SIG_FLOOR:
            ev[i] = 0
        elif dh < -SIG_FLOOR and dl < -SIG_FLOOR:
            ev[i] = 1
        elif dh > SIG_FLOOR and dl < -SIG_FLOOR:
            ev[i] = 2
        elif dh < -SIG_FLOOR and dl > SIG_FLOOR:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_close_open_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#896 QCOE path — non-iso assert only (5-bin signed close−open/range H)."""
    if win < 4:
        raise ValueError("qcoe helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    ev = np.full(n, 2, dtype=np.int8)
    for i in range(n):
        h = float(high[i]); l = float(low[i]); o = float(open_[i]); c = float(close[i])
        if not (np.isfinite(h) and np.isfinite(l) and np.isfinite(o) and np.isfinite(c)):
            ev[i] = 2
            continue
        rng = h - l
        if rng <= SIG_FLOOR:
            ev[i] = 2
            continue
        s = (c - o) / (rng + EPS)
        if s <= -0.50:
            ev[i] = 0
        elif s < -0.15:
            ev[i] = 1
        elif s <= 0.15:
            ev[i] = 2
        elif s < 0.50:
            ev[i] = 3
        else:
            ev[i] = 4
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_body_range_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#894 QBRE path — non-iso assert only (unsigned 4-bin body/range H)."""
    if win < 4:
        raise ValueError("qbre helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    ev = np.full(n, 0, dtype=np.int8)
    for i in range(n):
        h = float(high[i]); l = float(low[i]); o = float(open_[i]); c = float(close[i])
        if not (np.isfinite(h) and np.isfinite(l) and np.isfinite(o) and np.isfinite(c)):
            ev[i] = 0
            continue
        rng = h - l
        if rng <= SIG_FLOOR:
            ev[i] = 3
            continue
        br = abs(c - o) / (rng + EPS)
        if br < 0.25:
            ev[i] = 0
        elif br < 0.50:
            ev[i] = 1
        elif br < 0.75:
            ev[i] = 2
        else:
            ev[i] = 3
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(4.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_wick_asymmetry_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#891 QWAE path — non-iso assert only (4-bin body/wick type H)."""
    if win < 4:
        raise ValueError("qwae helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    ev = np.full(n, 3, dtype=np.int8)
    for i in range(n):
        h = float(high[i]); l = float(low[i]); o = float(open_[i]); c = float(close[i])
        if not (np.isfinite(h) and np.isfinite(l) and np.isfinite(o) and np.isfinite(c)):
            ev[i] = 3
            continue
        rng = h - l
        if rng <= SIG_FLOOR:
            ev[i] = 0
            continue
        body_hi = o if o > c else c
        body_lo = o if o < c else c
        body = body_hi - body_lo
        uw = h - body_hi
        lw = body_lo - l
        if uw < 0.0:
            uw = 0.0
        if lw < 0.0:
            lw = 0.0
        if body > 0.60 * rng:
            ev[i] = 0
        elif uw > lw + SIG_FLOOR and uw > body:
            ev[i] = 1
        elif lw > uw + SIG_FLOOR and lw > body:
            ev[i] = 2
        else:
            ev[i] = 3
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(4.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_range_position_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#888 QRPE path — non-iso assert only (open-in-range position H)."""
    if win < 4:
        raise ValueError("qrpe helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    n = len(open_)
    ev = np.full(n, 1, dtype=np.int8)
    for i in range(n):
        h = float(high[i]); l = float(low[i]); o = float(open_[i])
        if not (np.isfinite(h) and np.isfinite(l) and np.isfinite(o)):
            ev[i] = 1
            continue
        rng = h - l
        if rng <= SIG_FLOOR:
            ev[i] = 1
            continue
        loc = (o - l) / (rng + EPS)
        if loc > 2.0 / 3.0:
            ev[i] = 0
        elif loc < 1.0 / 3.0:
            ev[i] = 2
        else:
            ev[i] = 1
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(3.0))
    for i in range(warm, n):
        counts = [0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_side_hit_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#885 QSHE path — non-iso assert only (close-in-range ask/mid/bid H)."""
    if win < 4:
        raise ValueError("qshe helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    ev = np.full(n, 1, dtype=np.int8)
    for i in range(n):
        h = float(high[i]); l = float(low[i]); c = float(close[i])
        if not (np.isfinite(h) and np.isfinite(l) and np.isfinite(c)):
            ev[i] = 1
            continue
        rng = h - l
        if rng <= SIG_FLOOR:
            ev[i] = 1
            continue
        loc = (c - l) / (rng + EPS)
        if loc > 2.0 / 3.0:
            ev[i] = 0
        elif loc < 1.0 / 3.0:
            ev[i] = 2
        else:
            ev[i] = 1
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(3.0))
    for i in range(warm, n):
        counts = [0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_update_type_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#882 QUTE path — non-iso assert only (5-bin Δmid-type Shannon H)."""
    if win < 4:
        raise ValueError("qute helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    dm = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        if np.isfinite(m0) and np.isfinite(m1):
            dm[i] = m1 - m0
        else:
            dm[i] = 0.0
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(5.0))
    for i in range(warm, n):
        abs_vals = []
        for j in range(win):
            abs_vals.append(abs(float(dm[i - win + 1 + j])))
        abs_vals.sort()
        mid_i = len(abs_vals) // 2
        if len(abs_vals) % 2 == 1:
            sigma = abs_vals[mid_i]
        else:
            sigma = 0.5 * (abs_vals[mid_i - 1] + abs_vals[mid_i])
        if not np.isfinite(sigma) or sigma < SIG_FLOOR:
            sigma = SIG_FLOOR
        counts = [0, 0, 0, 0, 0]
        for j in range(win):
            d = float(dm[i - win + 1 + j])
            ad = abs(d)
            if ad <= SIG_FLOOR:
                counts[2] += 1
            elif d > 0.0:
                if d > 2.0 * sigma:
                    counts[0] += 1
                else:
                    counts[1] += 1
            else:
                if d < -2.0 * sigma:
                    counts[4] += 1
                else:
                    counts[3] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_microstructure_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#879 QME path — non-iso assert only (4-way U/D/W/N event H)."""
    if win < 4:
        raise ValueError("qme helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    rng = high - low
    ev = np.full(n, 3, dtype=np.int8)
    for i in range(1, n):
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        r0 = float(rng[i - 1]); r1 = float(rng[i])
        if not (np.isfinite(m0) and np.isfinite(m1)):
            ev[i] = 3
            continue
        dlt = m1 - m0
        if dlt > SIG_FLOOR:
            ev[i] = 0
        elif dlt < -SIG_FLOOR:
            ev[i] = 1
        else:
            if np.isfinite(r0) and np.isfinite(r1) and (r1 - r0) > SIG_FLOOR:
                ev[i] = 2
            else:
                ev[i] = 3
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    log_k = float(np.log(4.0))
    for i in range(warm, n):
        counts = [0, 0, 0, 0]
        for j in range(win):
            counts[int(ev[i - win + 1 + j])] += 1
        ent = 0.0
        for c in counts:
            if c <= 0:
                continue
            p = float(c) / float(win)
            ent -= p * float(np.log(p))
        hn = ent / log_k if log_k > EPS else 0.0
        if not np.isfinite(hn):
            hn = 0.0
        H[i] = 0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn)
    return H


def quote_gap_fill_asymmetry_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#876 QGFA path — non-iso assert only (bar open-gap fill log-asym)."""
    if win < 4:
        raise ValueError("qgfa helper win invalid")
    _ = float(vol_floor)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    fu = np.full(n, np.nan, dtype=np.float64)
    fd = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        o = float(open_[i]); c0 = float(close[i - 1]); c1 = float(close[i])
        if not (np.isfinite(o) and np.isfinite(c0) and np.isfinite(c1)):
            continue
        g = o - c0
        if g > SIG_FLOOR:
            fu[i] = max(0.0, o - c1) / g
            if fu[i] > 1.0:
                fu[i] = 1.0
        elif g < -SIG_FLOOR:
            fd[i] = max(0.0, c1 - o) / (-g)
            if fd[i] > 1.0:
                fd[i] = 1.0
    A = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        su = 0.0; cu = 0
        sd = 0.0; cd = 0
        for j in range(win):
            idx = i - win + 1 + j
            u = float(fu[idx]) if np.isfinite(fu[idx]) else float("nan")
            d = float(fd[idx]) if np.isfinite(fd[idx]) else float("nan")
            if np.isfinite(u):
                su += u; cu += 1
            if np.isfinite(d):
                sd += d; cd += 1
        mu = (su / float(cu)) if cu > 0 else 0.0
        md = (sd / float(cd)) if cd > 0 else 0.0
        A[i] = float(np.log((mu + EPS) / (md + EPS)))
    return A


def quote_staleness_skew_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#873 QSS path — non-iso assert only (age|up vs age|down log-skew)."""
    if win < 4:
        raise ValueError("qss helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    age = np.zeros(n, dtype=np.float64)
    last_sign = np.zeros(n, dtype=np.float64)
    cur_sign = 0.0
    for i in range(1, n):
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        if np.isfinite(m0) and np.isfinite(m1) and abs(m1 - m0) > SIG_FLOOR:
            age[i] = 0.0
            cur_sign = 1.0 if (m1 - m0) > 0.0 else -1.0
        else:
            age[i] = float(age[i - 1] + 1.0)
        last_sign[i] = cur_sign
    S = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        su = 0.0; cu = 0
        sd = 0.0; cd = 0
        for j in range(win):
            idx = i - win + 1 + j
            a = float(age[idx]); sg = float(last_sign[idx])
            if sg > 0.5:
                su += a; cu += 1
            elif sg < -0.5:
                sd += a; cd += 1
        mu = (su / float(cu)) if cu > 0 else 0.0
        md = (sd / float(cd)) if cd > 0 else 0.0
        S[i] = float(np.log((mu + EPS) / (md + EPS)))
    return S


def opening_gap_session_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """OPENING_GAP-like session open gap size — non-iso assert only.

    Uses day-change open−prior_close; mean abs gap (≠ every-bar fill asym).
    """
    if win < 4:
        raise ValueError("opening_gap helper win invalid")
    _ = float(vol_floor)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    times = np.asarray(bars["time"], dtype=np.int64)
    n = len(close)
    gabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        # session proxy: day boundary via UTC day id from unix time
        d0 = int(times[i - 1]) // 86400
        d1 = int(times[i]) // 86400
        if d1 == d0:
            gabs[i] = 0.0
            continue
        o = float(open_[i]); c0 = float(close[i - 1])
        if not (np.isfinite(o) and np.isfinite(c0)):
            gabs[i] = 0.0
        else:
            gabs[i] = abs(o - c0)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(gabs[i - win + 1 + j])
        out[i] = s / float(win)
    return out


def quote_age_dispersion_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#870 QAD path — non-iso assert only (std of quote age)."""
    if win < 4:
        raise ValueError("qad helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    age = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        if np.isfinite(m0) and np.isfinite(m1) and abs(m1 - m0) > SIG_FLOOR:
            age[i] = 0.0
        else:
            age[i] = float(age[i - 1] + 1.0)
    D = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(age[i - win + 1 + j])
        mu = s / float(win)
        ss = 0.0
        for j in range(win):
            d = float(age[i - win + 1 + j]) - mu
            ss += d * d
        D[i] = float(np.sqrt(ss / float(win)))
    return D


def quote_refresh_intensity_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#868 QFI path — non-iso assert only (mean mid-update rate)."""
    if win < 4:
        raise ValueError("qfi helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    u = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)):
            u[i] = 0.0
        else:
            u[i] = 1.0 if abs(m1 - m0) > SIG_FLOOR else 0.0
    R = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(u[i - win + 1 + j])
        R[i] = s / float(win)
    return R


def quote_lifetime_skew_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#865 QLS path — non-iso assert only (up/down lifetime log-skew)."""
    if win < 4:
        raise ValueError("qls helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    life = np.full(n, np.nan, dtype=np.float64)
    start_sign = np.zeros(n, dtype=np.float64)
    last_u = 0
    last_dm_sign = 0.0
    for i in range(1, n):
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)):
            continue
        dm = m1 - m0
        if abs(dm) <= SIG_FLOOR:
            continue
        L = float(i - last_u)
        life[i] = L
        start_sign[i] = last_dm_sign
        last_u = i
        last_dm_sign = 1.0 if dm > 0.0 else -1.0
    S = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        su = 0.0; cu = 0
        sd = 0.0; cd = 0
        for j in range(win):
            idx = i - win + 1 + j
            L = float(life[idx]) if np.isfinite(life[idx]) else float("nan")
            sg = float(start_sign[idx])
            if not np.isfinite(L):
                continue
            if sg > 0.5:
                su += L; cu += 1
            elif sg < -0.5:
                sd += L; cd += 1
        mu = (su / float(cu)) if cu > 0 else 0.0
        md = (sd / float(cd)) if cd > 0 else 0.0
        S[i] = float(np.log((mu + EPS) / (md + EPS)))
    return S


def quote_update_clustering_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#862 QUC path — non-iso assert only (adjacent mid-update clustering)."""
    if win < 4:
        raise ValueError("quc helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    u = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)):
            u[i] = 0.0
        else:
            u[i] = 1.0 if abs(m1 - m0) > SIG_FLOOR else 0.0
    C = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        adj = 0.0
        tot = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            uj = float(u[idx])
            tot += uj
            if uj > 0.5 and float(u[idx - 1]) > 0.5:
                adj += 1.0
        C[i] = adj / (tot + EPS)
    return C


def quote_touch_asymmetry_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#860 QTA path — non-iso assert only (touch-half level log-asymmetry)."""
    if win < 4:
        raise ValueError("qta helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    bh = np.full(n, np.nan, dtype=np.float64)
    ah = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); lo = float(low[i]); c = float(close[i])
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c)):
            bh[i] = 0.0; ah[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        bh[i] = max(0.0, c - lo)
        ah[i] = max(0.0, h - c)
    T = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        sa = 0.0; ca = 0
        sb = 0.0; cb = 0
        for j in range(win):
            idx = i - win + 1 + j
            a = float(ah[idx]); b = float(bh[idx])
            if np.isfinite(a):
                sa += a; ca += 1
            if np.isfinite(b):
                sb += b; cb += 1
        ma = (sa / float(ca)) if ca > 0 else 0.0
        mb = (sb / float(cb)) if cb > 0 else 0.0
        T[i] = float(np.log((ma + EPS) / (mb + EPS)))
    return T


def bid_ask_recovery_lag_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#857 BARL path — non-iso assert only (ask/bid unrecovered lag)."""
    if win < 4:
        raise ValueError("barl helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(high)
    bh = np.full(n, np.nan, dtype=np.float64)
    ah = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); lo = float(low[i]); c = float(close[i])
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c)):
            bh[i] = 0.0; ah[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        bh[i] = max(0.0, c - lo)
        ah[i] = max(0.0, h - c)
    dbh = np.full(n, np.nan, dtype=np.float64)
    dah = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        b0 = float(bh[i - 1]); b1 = float(bh[i])
        a0 = float(ah[i - 1]); a1 = float(ah[i])
        dbh[i] = (b1 - b0) if (np.isfinite(b0) and np.isfinite(b1)) else 0.0
        dah[i] = (a1 - a0) if (np.isfinite(a0) and np.isfinite(a1)) else 0.0
    Lser = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        sa = 0.0; ca = 0
        sb = 0.0; cb = 0
        for j in range(win):
            idx = i - win + 1 + j
            db0 = float(dbh[idx - 1]); db1 = float(dbh[idx])
            da0 = float(dah[idx - 1]); da1 = float(dah[idx])
            if np.isfinite(db0) and np.isfinite(db1) and db0 > EPS:
                lam_b = max(0.0, db0 + db1) / db0
                if lam_b > 1.0:
                    lam_b = 1.0
                sb += lam_b; cb += 1
            if np.isfinite(da0) and np.isfinite(da1) and da0 > EPS:
                lam_a = max(0.0, da0 + da1) / da0
                if lam_a > 1.0:
                    lam_a = 1.0
                sa += lam_a; ca += 1
        ma = (sa / float(ca)) if ca > 0 else 0.0
        mb = (sb / float(cb)) if cb > 0 else 0.0
        Lser[i] = float(np.log((ma + EPS) / (mb + EPS)))
    return Lser


def spread_recovery_skew_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#854 SRS path — non-iso assert only (mid-dir full-range recovery skew)."""
    if win < 4:
        raise ValueError("srs helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    es = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); lo = float(low[i])
        if not (np.isfinite(h) and np.isfinite(lo)):
            es[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        es[i] = h - lo
    des = np.full(n, np.nan, dtype=np.float64)
    dm = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        e0 = float(es[i - 1]); e1 = float(es[i])
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        des[i] = (e1 - e0) if (np.isfinite(e0) and np.isfinite(e1)) else 0.0
        dm[i] = (m1 - m0) if (np.isfinite(m0) and np.isfinite(m1)) else 0.0
    S = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        su = 0.0; cu = 0
        sd = 0.0; cd = 0
        for j in range(win):
            idx = i - win + 1 + j
            d_es0 = float(des[idx - 1]); d_es1 = float(des[idx])
            d_m0 = float(dm[idx - 1])
            if not (np.isfinite(d_es0) and np.isfinite(d_es1) and np.isfinite(d_m0)):
                continue
            if d_es0 <= EPS:
                continue
            r = max(0.0, -d_es1) / d_es0
            if d_m0 > EPS:
                su += r; cu += 1
            elif d_m0 < -EPS:
                sd += r; cd += 1
        mu = (su / float(cu)) if cu > 0 else 0.0
        md = (sd / float(cd)) if cd > 0 else 0.0
        S[i] = float(np.log((mu + EPS) / (md + EPS)))
    return S


def quote_resilience_asymmetry_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#851 QRA path — non-iso assert only (mid-jump resilience log-asymmetry)."""
    if win < 4:
        raise ValueError("qra helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    dm = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)):
            dm[i] = 0.0
        else:
            dm[i] = m1 - m0
    A = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        su = 0.0; cu = 0
        sd = 0.0; cd = 0
        for j in range(win):
            idx = i - win + 1 + j
            d0 = float(dm[idx - 1]); d1 = float(dm[idx])
            if not (np.isfinite(d0) and np.isfinite(d1)):
                continue
            if d0 > EPS:
                ru = max(0.0, -d1) / d0
                su += ru; cu += 1
            elif d0 < -EPS:
                rd = max(0.0, d1) / (-d0)
                sd += rd; cd += 1
        mu = (su / float(cu)) if cu > 0 else 0.0
        md = (sd / float(cd)) if cd > 0 else 0.0
        A[i] = float(np.log((mu + EPS) / (md + EPS)))
    return A


def mid_reversion_half_life_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#848 MRH path — non-iso assert only."""
    if win < 8:
        raise ValueError("mrh helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    HL = np.full(n, np.nan, dtype=np.float64)
    ln2 = float(np.log(2.0))
    warm = win + 2
    for i in range(warm, n):
        # local mean of mid over win
        mu = 0.0
        ok = True
        for j in range(win):
            x = float(mid[i - win + 1 + j])
            if not np.isfinite(x):
                ok = False
                break
            mu += x
        if not ok:
            continue
        mu /= float(win)
        # AR(1) on deviations: cov(d_t, d_{t-1}) / var(d_{t-1})
        num = 0.0
        den = 0.0
        for j in range(1, win):
            d0 = float(mid[i - win + j]) - mu
            d1 = float(mid[i - win + 1 + j]) - mu
            num += d1 * d0
            den += d0 * d0
        if den <= EPS:
            HL[i] = 0.0
            continue
        rho = num / den
        if not np.isfinite(rho):
            HL[i] = 0.0
            continue
        # half-life only for mean-reverting 0<ρ<1; else saturate
        if rho <= EPS or rho >= 1.0 - 1e-9:
            HL[i] = 0.0 if rho <= EPS else float(win)
        else:
            hl = -ln2 / float(np.log(rho))
            if not np.isfinite(hl) or hl < 0.0:
                HL[i] = 0.0
            else:
                # clip to window scale
                if hl > float(win):
                    hl = float(win)
                HL[i] = hl
    return HL


def meanrev_stat_z_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """MEANREV_STAT-like (mid−SMA)/σ — non-iso assert only."""
    if win < 4:
        raise ValueError("meanrev helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 1
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(mid[i - win + 1 + j])
        mu = s / float(win)
        var = 0.0
        for j in range(win):
            d = float(mid[i - win + 1 + j]) - mu
            var += d * d
        sd = (var / float(win)) ** 0.5
        if sd <= EPS:
            out[i] = 0.0
        else:
            out[i] = (float(mid[i]) - mu) / sd
    return out


def quote_flicker_rate_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#845 QFR path — non-iso assert only."""
    if win < 4:
        raise ValueError("qfr helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    dm = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)):
            dm[i] = 0.0
        else:
            dm[i] = m1 - m0
    flick = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        d0 = float(dm[i - 1]); d1 = float(dm[i])
        m1 = float(mid[i])
        if not (np.isfinite(d0) and np.isfinite(d1) and np.isfinite(m1)):
            flick[i] = 0.0
            continue
        if d0 * d1 < 0.0 and abs(m1) > EPS:
            flick[i] = abs(d1) / abs(m1)
        else:
            flick[i] = 0.0
    F = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(flick[i - win + 1 + j])
        F[i] = s / float(win)
    return F


def cancel_burst_asymmetry_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#843 CBA path — non-iso assert only."""
    if win < 4:
        raise ValueError("cba helper win invalid")
    _ = float(vol_floor)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        o = float(open_[i]); h = float(high[i]); lo = float(low[i]); c = float(close[i])
        v0 = float(V[i - 1]); v1 = float(V[i])
        if not all(np.isfinite(x) for x in (o, h, lo, c, v0, v1)):
            raw[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        rng = h - lo
        if rng <= EPS or v0 <= EPS or v1 >= v0:
            raw[i] = 0.0
            continue
        body_top = max(o, c); body_bot = min(o, c)
        cu = max(h - body_top, 0.0) / rng
        cd = max(body_bot - lo, 0.0) / rng
        raw[i] = cu - cd
    A = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(raw[i - win + 1 + j])
        A[i] = s / float(win)
    return A


def quote_pull_intensity_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#841 QPI path — non-iso assert only."""
    if win < 4:
        raise ValueError("qpi helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    mid = 0.5 * (high + low)
    pull = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        v0 = float(V[i - 1]); v1 = float(V[i])
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        if not all(np.isfinite(x) for x in (v0, v1, m0, m1)) or v0 <= EPS:
            pull[i] = 0.0
            continue
        dv = (v0 - v1) / v0
        dm = abs(m1 - m0) / max(abs(m1), EPS)
        if dv > 0.0 and np.isfinite(dm):
            pull[i] = dv * dm
        else:
            pull[i] = 0.0
    P = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(pull[i - win + 1 + j])
        P[i] = s / float(win)
    return P


def visible_depth_thinning_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#838 VDT path — non-iso assert only."""
    if win < 4:
        raise ValueError("vdt helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    rng = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); lo = float(low[i])
        if not (np.isfinite(h) and np.isfinite(lo)):
            rng[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        rng[i] = h - lo
    thin = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        r0 = float(rng[i - 1]); r1 = float(rng[i])
        v0 = float(V[i - 1]); v1 = float(V[i])
        if not all(np.isfinite(x) for x in (r0, r1, v0, v1)) or r0 <= EPS or v0 <= EPS:
            thin[i] = 0.0
            continue
        dr = (r1 - r0) / r0
        dv = (v0 - v1) / v0
        if dr > 0.0 and dv > 0.0:
            thin[i] = dr * dv
        else:
            thin[i] = 0.0
    T = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(thin[i - win + 1 + j])
        T[i] = s / float(win)
    return T


def hidden_liquidity_reveal_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#835 HLR path — non-iso assert only."""
    if win < 4:
        raise ValueError("hlr helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(high)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    absorb = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); lo = float(low[i]); vv = float(V[i])
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(vv)):
            absorb[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        rng = h - lo
        if rng <= EPS:
            absorb[i] = 0.0 if vv <= EPS else (vv / EPS)
        else:
            absorb[i] = vv / rng
    rev = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a0 = float(absorb[i - 1]); a1 = float(absorb[i])
        if not (np.isfinite(a0) and np.isfinite(a1)) or a0 <= EPS:
            rev[i] = 0.0
        else:
            d = a1 - a0
            rev[i] = (d / a0) if d > 0.0 else 0.0
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(rev[i - win + 1 + j])
        H[i] = s / float(win)
    return H


def resting_liquidity_skew_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#832 RLS path — non-iso assert only."""
    if win < 4:
        raise ValueError("rls helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    sk = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); lo = float(low[i]); c = float(close[i]); vv = float(V[i])
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c) and np.isfinite(vv)):
            sk[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        rng = h - lo
        if rng <= EPS or vv <= EPS:
            sk[i] = 0.0
            continue
        # clamp close into [lo,h]
        if c < lo:
            c = lo
        elif c > h:
            c = h
        bid_rest = vv * (h - c) / rng  # resting above close
        ask_rest = vv * (c - lo) / rng  # resting below close
        den = bid_rest + ask_rest
        if den <= EPS:
            sk[i] = 0.0
        else:
            s = (bid_rest - ask_rest) / den
            if not np.isfinite(s):
                sk[i] = 0.0
            else:
                if s > 1.0:
                    s = 1.0
                elif s < -1.0:
                    s = -1.0
                sk[i] = s
    R = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(sk[i - win + 1 + j])
        R[i] = s / float(win)
    return R


def queue_position_decay_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#830 QPD path — non-iso assert only."""
    if win < 4:
        raise ValueError("qpd helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    q = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); lo = float(low[i]); c = float(close[i])
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c)):
            q[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        rng = h - lo
        if rng <= EPS:
            q[i] = 0.0
        else:
            loc = (c - lo) / rng
            if not np.isfinite(loc):
                q[i] = 0.0
            else:
                if loc < 0.0:
                    loc = 0.0
                elif loc > 1.0:
                    loc = 1.0
                q[i] = abs(2.0 * loc - 1.0)
    dec = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        q0 = float(q[i - 1]); q1 = float(q[i])
        if not (np.isfinite(q0) and np.isfinite(q1)) or q0 <= EPS:
            dec[i] = 0.0
        else:
            d = q0 - q1
            dec[i] = (d / q0) if d > 0.0 else 0.0
    Q = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(dec[i - win + 1 + j])
        Q[i] = s / float(win)
    return Q


def wick_imbalance_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """WKI-like (upper−lower)/rng mean — non-iso assert only."""
    if win < 4:
        raise ValueError("wki helper win invalid")
    _ = float(vol_floor)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        o = float(open_[i]); h = float(high[i]); lo = float(low[i]); c = float(close[i])
        if not all(np.isfinite(x) for x in (o, h, lo, c)):
            raw[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        rng = h - lo
        if rng <= EPS:
            raw[i] = 0.0
            continue
        body_top = max(o, c); body_bot = min(o, c)
        upper = max(h - body_top, 0.0)
        lower = max(body_bot - lo, 0.0)
        raw[i] = (upper - lower) / rng
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 1
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(raw[i - win + 1 + j])
        out[i] = s / float(win)
    return out


def depth_replenish_speed_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#826 DRS path — non-iso assert only."""
    if win < 4:
        raise ValueError("drs helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    rng = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); lo = float(low[i])
        if not (np.isfinite(h) and np.isfinite(lo)):
            rng[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        rng[i] = h - lo
    spd = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        r0 = float(rng[i - 1]); r1 = float(rng[i])
        if not (np.isfinite(r0) and np.isfinite(r1)) or r0 <= EPS:
            spd[i] = 0.0
        else:
            d = r0 - r1
            spd[i] = (d / r0) if d > 0.0 else 0.0
    S = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(spd[i - win + 1 + j])
        S[i] = s / float(win)
    return S


def cancel_replace_ratio_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#823 CRR path — non-iso assert only."""
    if win < 4:
        raise ValueError("crr helper win invalid")
    _ = float(vol_floor)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        h = float(high[i]); lo = float(low[i]); o = float(open_[i]); c = float(close[i])
        m0 = float(mid[i - 1]); m1 = float(mid[i])
        if not all(np.isfinite(x) for x in (h, lo, o, c, m0, m1)):
            raw[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        wick = max((h - lo) - abs(c - o), 0.0)
        repl = abs(m1 - m0)
        floor = EPS * max(abs(m1), 1.0)
        raw[i] = wick / max(repl, floor)
    R = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(raw[i - win + 1 + j])
        R[i] = s / float(win)
    return R


def depth_replenish_rebound_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """DRP-like TV rebound-after-drain — non-iso assert only."""
    if win < 4:
        raise ValueError("drp helper win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    dlog = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        v0 = float(V[i - 1]); v1 = float(V[i])
        if v0 <= EPS or v1 <= EPS:
            dlog[i] = 0.0
        else:
            dlog[i] = float(np.log(v1 / v0))
    reb = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        d0 = float(dlog[i - 1]); d1 = float(dlog[i])
        reb[i] = d1 if (d0 < 0.0 and d1 > 0.0) else 0.0
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(reb[i - win + 1 + j])
        out[i] = s / float(win)
    return out


def quote_revision_asymmetry_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#820 QRA path — non-iso assert only."""
    if win < 4:
        raise ValueError("qra helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    dm = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(mid[i]); b = float(mid[i - 1])
        dm[i] = (a - b) if (np.isfinite(a) and np.isfinite(b)) else 0.0
    A = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        su = 0.0; cu = 0; sd = 0.0; cd = 0
        for j in range(win):
            x = float(dm[i - win + 1 + j])
            if not np.isfinite(x):
                continue
            if x > EPS:
                su += x; cu += 1
            elif x < -EPS:
                sd += -x; cd += 1
        lu = (su / float(cu)) if cu > 0 else 0.0
        ld = (sd / float(cd)) if cd > 0 else 0.0
        A[i] = float(np.log((lu + EPS) / (ld + EPS)))
    return A


def cancel_to_trade_share_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """CTT-like mean cancel_share=1−|r|/w — non-iso assert only."""
    if win < 4:
        raise ValueError("ctt helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    cs = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        h = float(high[i]); lo = float(low[i]); c0 = float(close[i - 1]); c1 = float(close[i])
        if not all(np.isfinite(x) for x in (h, lo, c0, c1)) or abs(c0) <= EPS or abs(c1) <= EPS:
            cs[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        w = (h - lo) / abs(c1)
        r_abs = abs(c1 / c0 - 1.0)
        if w <= EPS:
            cs[i] = 0.0
        else:
            cs[i] = 1.0 - min(1.0, r_abs / w)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(cs[i - win + 1 + j])
        out[i] = s / float(win)
    return out


def effective_spread_change_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#817 ESC path — non-iso assert only."""
    if win < 4:
        raise ValueError("esc helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    es = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); lo = float(low[i]); c = float(close[i])
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c)):
            es[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        m = 0.5 * (h + lo)
        es[i] = 0.0 if abs(m) <= EPS else 2.0 * abs(c - m) / abs(m)
    des = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(es[i]); b = float(es[i - 1])
        des[i] = (a - b) if (np.isfinite(a) and np.isfinite(b)) else 0.0
    E = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(des[i - win + 1 + j])
        E[i] = s / float(win)
    return E


def quote_revision_intensity_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """QRI-like mean revision-gated |r| — non-iso assert only."""
    if win < 4:
        raise ValueError("qri helper win invalid")
    _ = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rev = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        c0 = float(close[i - 2]); c1 = float(close[i - 1]); c2 = float(close[i])
        if not (np.isfinite(c0) and np.isfinite(c1) and np.isfinite(c2) and abs(c0) > EPS and abs(c1) > EPS):
            rev[i] = 0.0
            continue
        r1 = c1 / c0 - 1.0
        r2 = c2 / c1 - 1.0
        if (r1 > 0 and r2 < 0) or (r1 < 0 and r2 > 0):
            rev[i] = abs(r2)
        else:
            rev[i] = 0.0
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(rev[i - win + 1 + j])
        out[i] = s / float(win)
    return out


def effective_spread_level_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """ESP-like mean(es) level — non-iso assert only."""
    if win < 4:
        raise ValueError("esp helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    es = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]); lo = float(low[i]); c = float(close[i])
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c)):
            es[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        mid = 0.5 * (h + lo)
        es[i] = 0.0 if abs(mid) <= EPS else 2.0 * abs(c - mid) / abs(mid)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 1
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(es[i - win + 1 + j])
        out[i] = s / float(win)
    return out


def lot_size_clustering_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    band: float = 0.25,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#813 LSC path — non-iso assert only."""
    if win < 4:
        raise ValueError("lsc helper win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    C = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    b = float(band)
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(V[i - win + 1 + j])
        mu = s / float(win)
        if mu <= EPS:
            C[i] = 1.0
            continue
        same = 0.0
        for j in range(win):
            v0 = float(V[i - win + 1 + j]); v1 = float(V[i - win + j])
            if abs(v0 - v1) / mu <= b:
                same += 1.0
        C[i] = same / float(win)
    return C


def mid_quote_jump_intensity_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    jump_k: float = 2.0,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#808 MQJI path — non-iso assert only."""
    if win < 4:
        raise ValueError("mqji helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    dm = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(mid[i]); bmid = float(mid[i - 1])
        dm[i] = (a - bmid) if (np.isfinite(a) and np.isfinite(bmid)) else 0.0
    J = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    k = float(jump_k)
    for i in range(warm, n):
        sabs = 0.0
        for j in range(win):
            x = float(dm[i - win + 1 + j])
            sabs += abs(x) if np.isfinite(x) else 0.0
        mu = sabs / float(win)
        thr = k * mu if mu > EPS else 0.0
        cnt = 0.0
        for j in range(win):
            x = float(dm[i - win + 1 + j])
            if np.isfinite(x) and abs(x) >= thr and thr > EPS:
                cnt += 1.0
        J[i] = cnt / float(win)
    return J


def lot_impact_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#692 LIM |ΔP|/√V mean — non-iso assert only."""
    if win < 4:
        raise ValueError("lim helper win invalid")
    _ = float(vol_floor)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    li = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        dp = abs(float(close[i]) - float(close[i - 1]))
        vv = max(float(V[i]), 1.0)
        li[i] = dp / (vv ** 0.5) if np.isfinite(dp) else 0.0
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(li[i - win + 1 + j])
        out[i] = s / float(win)
    return out


def trade_size_cv_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """TSD-like CV of V — non-iso assert only."""
    if win < 4:
        raise ValueError("tsd helper win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 1
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(V[i - win + 1 + j])
        mu = s / float(win)
        if mu <= EPS:
            out[i] = 0.0
            continue
        var = 0.0
        for j in range(win):
            d = float(V[i - win + 1 + j]) - mu
            var += d * d
        out[i] = ((var / float(win)) ** 0.5) / mu
    return out


def quote_volatility_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#805 QVOL Parkinson path — non-iso assert only."""
    if win < 4:
        raise ValueError("qvol helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    pk = np.full(n, np.nan, dtype=np.float64)
    denom = 4.0 * float(np.log(2.0))
    for i in range(n):
        h = float(high[i]); lo = float(low[i])
        if not (np.isfinite(h) and np.isfinite(lo) and h > 0 and lo > 0):
            pk[i] = 0.0
            continue
        if h < lo:
            h, lo = lo, h
        if lo <= EPS:
            pk[i] = 0.0
            continue
        lr = float(np.log(h / lo))
        pk[i] = (lr * lr) / denom if np.isfinite(lr) else 0.0
    Q = np.full(n, np.nan, dtype=np.float64)
    warm = win + 1
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(pk[i - win + 1 + j])
        Q[i] = s / float(win)
    return Q


def midquote_drift_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """MQD-like mean Δmid — non-iso assert only."""
    if win < 4:
        raise ValueError("mqd helper win invalid")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            a = float(mid[i - win + 1 + j])
            b = float(mid[i - win + j])
            s += (a - b) if (np.isfinite(a) and np.isfinite(b)) else 0.0
        out[i] = s / float(win)
    return out


def trade_sign_autocorr_rho_simple(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
) -> np.ndarray:
    """#709 TSA-like lag-1 sign autocorr — non-iso assert only."""
    if win < 4:
        raise ValueError("tsa helper win invalid")
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    sig = np.zeros(n, dtype=np.float64)
    for i in range(n):
        d = float(close[i]) - float(open_[i])
        sig[i] = 1.0 if d > 0 else (-1.0 if d < 0 else 0.0)
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        num = 0.0; den = 0.0
        for j in range(win):
            s0 = float(sig[i - win + 1 + j])
            s1 = float(sig[i - win + j])
            num += s0 * s1
            den += s0 * s0
        rho[i] = (num / den) if den > EPS else 0.0
    return rho


def tick_arrival_intensity_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#801 TICKAI path — non-iso assert only."""
    if win < 4:
        raise ValueError("tickai helper win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    times = np.asarray(bars["time"], dtype=np.float64)
    n = len(vol)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        dt = float(times[i] - times[i - 1])
        if not np.isfinite(dt) or dt < 1.0:
            dt = 1.0
        vv = float(V[i])
        raw[i] = vv / dt if np.isfinite(vv) else 0.0
    lam = np.full(n, np.nan, dtype=np.float64)
    warm = win + 1
    for i in range(warm, n):
        s = 0.0; c = 0
        for j in range(win):
            x = float(raw[i - win + 1 + j])
            if np.isfinite(x):
                s += x; c += 1
        lam[i] = (s / float(c)) if c > 0 else 0.0
    return lam


def volume_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#797 VENT path — non-iso assert only."""
    if win < 4:
        raise ValueError("vent helper win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 1
    log_w = float(np.log(float(win)))
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(V[i - win + 1 + j])
        if s <= EPS:
            H[i] = 1.0
            continue
        ent = 0.0
        for j in range(win):
            p = float(V[i - win + 1 + j]) / s
            if p > EPS:
                ent -= p * float(np.log(p))
        hn = ent / log_w if log_w > EPS else 0.0
        H[i] = 0.0 if not np.isfinite(hn) else (0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn))
    return H


def trade_arrival_intensity_proxy_series(
    bars: np.ndarray,
    look: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#TAI proxy path tai=TV/mean(TV,look)−1 — non-iso assert only."""
    if look < 4:
        raise ValueError("tai helper look invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = look + 1
    for i in range(warm, n):
        s = 0.0
        for j in range(look):
            s += float(V[i - look + 1 + j])
        mu = s / float(look)
        if mu <= EPS:
            out[i] = 0.0
        else:
            out[i] = float(V[i]) / max(mu, 1.0) - 1.0
    return out


def volume_entropy_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#797 VENT path — non-iso assert only."""
    if win < 4:
        raise ValueError("vent helper win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    H = np.full(n, np.nan, dtype=np.float64)
    warm = win + 1
    log_w = float(np.log(float(win)))
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(V[i - win + 1 + j])
        if s <= EPS:
            H[i] = 1.0
            continue
        ent = 0.0
        for j in range(win):
            p = float(V[i - win + 1 + j]) / s
            if p > EPS:
                ent -= p * float(np.log(p))
        hn = ent / log_w if log_w > EPS else 0.0
        H[i] = 0.0 if not np.isfinite(hn) else (0.0 if hn < 0.0 else (1.0 if hn > 1.0 else hn))
    return H


def volume_concentration_series(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#794 VCONC HHI path — non-iso assert only."""
    if win < 4:
        raise ValueError("vconc helper win invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    C = np.full(n, np.nan, dtype=np.float64)
    warm = win + 1
    for i in range(warm, n):
        s = 0.0
        for j in range(win):
            s += float(V[i - win + 1 + j])
        if s <= EPS:
            C[i] = 1.0 / float(win)
            continue
        h = 0.0
        for j in range(win):
            w = float(V[i - win + 1 + j]) / s
            h += w * w
        C[i] = h if np.isfinite(h) else 1.0 / float(win)
        if C[i] < 0.0:
            C[i] = 0.0
        elif C[i] > 1.0:
            C[i] = 1.0
    return C


def signed_volume_burst_series(
    bars: np.ndarray,
    short: int = 6,
    long: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#791 SVBURST path — non-iso assert only."""
    if short < 2 or long < short + 2:
        raise ValueError("svburst helper windows invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(vol)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    s = np.zeros(n, dtype=np.float64)
    for i in range(n):
        o = float(open_[i]); c = float(close[i]); vv = float(V[i])
        if not (np.isfinite(o) and np.isfinite(c) and np.isfinite(vv)):
            s[i] = 0.0
            continue
        d = c - o
        if abs(d) <= EPS:
            if i == 0:
                sgn = 0.0
            else:
                d2 = c - float(close[i - 1])
                sgn = 1.0 if d2 > 0 else (-1.0 if d2 < 0 else 0.0)
        else:
            sgn = 1.0 if d > 0 else -1.0
        s[i] = sgn * vv
    B = np.full(n, np.nan, dtype=np.float64)
    warm = long + 1
    for i in range(warm, n):
        s_sum = 0.0; a_sum = 0.0
        for j in range(short):
            s_sum += float(s[i - short + 1 + j])
        for j in range(long):
            a_sum += abs(float(s[i - long + 1 + j]))
        mu_s = s_sum / float(short)
        mu_a = a_sum / float(long)
        B[i] = 0.0 if mu_a <= EPS else max(-1.0, min(1.0, mu_s / mu_a))
    return B


def relative_volume_burst_series(
    bars: np.ndarray,
    short: int = 6,
    long: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#785 RELVB path — non-iso assert only."""
    if short < 2 or long < short + 2:
        raise ValueError("relvb helper windows invalid")
    _ = float(vol_floor)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(vol)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    B = np.full(n, np.nan, dtype=np.float64)
    warm = long + 1
    for i in range(warm, n):
        s_sum = 0.0; l_sum = 0.0
        for j in range(short):
            s_sum += float(V[i - short + 1 + j])
        for j in range(long):
            l_sum += float(V[i - long + 1 + j])
        mu_s = s_sum / float(short)
        mu_l = l_sum / float(long)
        B[i] = 0.0 if mu_l <= EPS else (mu_s / mu_l if np.isfinite(mu_s / mu_l) else 0.0)
    return B


def gap_vol_crosscorr_rho(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#784 GVOLC path: lag-1 G×V_lag — non-iso assert only."""
    if win < 4:
        raise ValueError("gvolc helper win must be >= 4")
    _ = float(vol_floor)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    mid = _mid_series(bars)
    n = len(mid)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    G = np.zeros(n, dtype=np.float64)
    for i in range(n):
        if i == 0:
            G[i] = 0.0
            continue
        m = float(mid[i])
        o = float(open_[i])
        cprev = float(close[i - 1])
        if not all(np.isfinite(x) for x in (m, o, cprev)) or abs(m) <= EPS:
            G[i] = 0.0
            continue
        gg = (o - cprev) / m
        G[i] = gg if np.isfinite(gg) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        mu_G = 0.0
        mu_V = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            mu_G += float(G[idx])
            mu_V += float(V[idx - 1])
        mu_G /= float(win)
        mu_V /= float(win)
        num = 0.0
        den_G = 0.0
        den_V = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            a = float(G[idx]) - mu_G
            b = float(V[idx - 1]) - mu_V
            num += a * b
            den_G += a * a
            den_V += b * b
        den = (den_G * den_V) ** 0.5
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


def close_loc_vol_crosscorr_rho(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#780 CLVOLC path: lag-1 CL×V_lag — non-iso assert only."""
    if win < 4:
        raise ValueError("clvolc helper win must be >= 4")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    CL = np.zeros(n, dtype=np.float64)
    for i in range(n):
        h = float(high[i])
        l = float(low[i])
        c = float(close[i])
        if not all(np.isfinite(x) for x in (h, l, c)):
            CL[i] = 0.0
            continue
        rng = h - l
        if rng <= EPS:
            CL[i] = 0.0
        else:
            loc = (c - l) / rng
            if not np.isfinite(loc):
                CL[i] = 0.0
            else:
                if loc < 0.0:
                    loc = 0.0
                elif loc > 1.0:
                    loc = 1.0
                CL[i] = 2.0 * loc - 1.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        mu_c = 0.0
        mu_V = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            mu_c += float(CL[idx])
            mu_V += float(V[idx - 1])
        mu_c /= float(win)
        mu_V /= float(win)
        num = 0.0
        den_c = 0.0
        den_V = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            a = float(CL[idx]) - mu_c
            b = float(V[idx - 1]) - mu_V
            num += a * b
            den_c += a * a
            den_V += b * b
        den = (den_c * den_V) ** 0.5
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


def body_vol_crosscorr_rho(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#777 BVOLC path: lag-1 B×V_lag — non-iso assert only."""
    if win < 4:
        raise ValueError("bvolc helper win must be >= 4")
    _ = float(vol_floor)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    mid = _mid_series(bars)
    n = len(mid)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    B = np.zeros(n, dtype=np.float64)
    for i in range(n):
        m = float(mid[i])
        o = float(open_[i])
        c = float(close[i])
        if not all(np.isfinite(x) for x in (m, o, c)) or abs(m) <= EPS:
            B[i] = 0.0
            continue
        bb = abs(c - o) / m
        B[i] = bb if np.isfinite(bb) and bb >= 0.0 else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        mu_B = 0.0
        mu_V = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            mu_B += float(B[idx])
            mu_V += float(V[idx - 1])
        mu_B /= float(win)
        mu_V /= float(win)
        num = 0.0
        den_B = 0.0
        den_V = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            a = float(B[idx]) - mu_B
            b = float(V[idx - 1]) - mu_V
            num += a * b
            den_B += a * a
            den_V += b * b
        den = (den_B * den_V) ** 0.5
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


def wick_vol_crosscorr_rho(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#774 WVOLC path: lag-1 W×V_lag — non-iso assert only."""
    if win < 4:
        raise ValueError("wvolc helper win must be >= 4")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    mid = _mid_series(bars)
    n = len(mid)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
    W = np.zeros(n, dtype=np.float64)
    for i in range(n):
        m = float(mid[i])
        h = float(high[i])
        l = float(low[i])
        o = float(open_[i])
        c = float(close[i])
        if not all(np.isfinite(x) for x in (m, h, l, o, c)) or abs(m) <= EPS:
            W[i] = 0.0
            continue
        rng = h - l
        if not np.isfinite(rng) or rng < 0.0:
            W[i] = 0.0
            continue
        body = abs(c - o)
        wick = rng - body
        if wick < 0.0:
            wick = 0.0
        ww = wick / m
        W[i] = ww if np.isfinite(ww) and ww >= 0.0 else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        mu_W = 0.0
        mu_V = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            mu_W += float(W[idx])
            mu_V += float(V[idx - 1])
        mu_W /= float(win)
        mu_V /= float(win)
        num = 0.0
        den_W = 0.0
        den_V = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            a = float(W[idx]) - mu_W
            b = float(V[idx - 1]) - mu_V
            num += a * b
            den_W += a * a
            den_V += b * b
        den = (den_W * den_V) ** 0.5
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


def range_vol_crosscorr_rho(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#771 RVOLC path: lag-1 R×V_lag — non-iso assert only."""
    if win < 4:
        raise ValueError("rvolc helper win must be >= 4")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    mid = _mid_series(bars)
    n = len(mid)
    V = np.maximum(np.nan_to_num(vol, nan=0.0), 0.0)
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
        mu_R = 0.0
        mu_V = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            mu_R += float(R[idx])
            mu_V += float(V[idx - 1])
        mu_R /= float(win)
        mu_V /= float(win)
        num = 0.0
        den_R = 0.0
        den_V = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            a = float(R[idx]) - mu_R
            b = float(V[idx - 1]) - mu_V
            num += a * b
            den_R += a * a
            den_V += b * b
        den = (den_R * den_V) ** 0.5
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


def unsigned_range_abs_return_crosscorr_rho(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#768 URARC path: lag-1 R×|r|_lag — non-iso assert only."""
    if win < 4:
        raise ValueError("urarc helper win must be >= 4")
    _ = float(vol_floor)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    mid = _mid_series(bars)
    n = len(mid)
    rabs = np.zeros(n, dtype=np.float64)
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
            rabs[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        if not (np.isfinite(m0) and np.isfinite(m)) or abs(m0) <= EPS:
            rabs[i] = 0.0
        else:
            rv = abs((m - m0) / m0)
            rabs[i] = rv if np.isfinite(rv) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        mu_R = 0.0
        mu_a = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            mu_R += float(R[idx])
            mu_a += float(rabs[idx - 1])
        mu_R /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_R = 0.0
        den_a = 0.0
        for j in range(win):
            idx = i - win + 1 + j
            a = float(R[idx]) - mu_R
            b = float(rabs[idx - 1]) - mu_a
            num += a * b
            den_R += a * a
            den_a += b * b
        den = (den_R * den_a) ** 0.5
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


def signed_range_return_crosscorr_rho(
    bars: np.ndarray,
    win: int = QCSHWHFSCLA_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """#764 SRRC path: lag-1 Sr×r_lag — non-iso assert only."""
    if win < 4:
        raise ValueError("srrc helper win must be >= 4")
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
            RR = (h - l) / m
            if not (np.isfinite(RR) and RR >= 0.0):
                Sr[i] = 0.0
            else:
                s = 1.0 if r[i] > 0 else (-1.0 if r[i] < 0 else 0.0)
                Sr[i] = s * RR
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
    win: int = QCSHWHFSCLA_WIN,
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
    win: int = QCSHWHFSCLA_WIN,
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
    win: int = QCSHWHFSCLA_WIN,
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
    win: int = QCSHWHFSCLA_WIN,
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
    win: int = QCSHWHFSCLA_WIN,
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
    win: int = QCSHWHFSCLA_WIN,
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
    win: int = QCSHWHFSCLA_WIN,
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
    win: int = QCSHWHFSCLA_WIN,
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
    win: int = QCSHWHFSCLA_WIN,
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
    win: int = QCSHWHFSCLA_WIN,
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
    win: int = QCSHWHFSCLA_WIN,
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
    win: int = QCSHWHFSCLA_WIN,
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


def unsigned_volume_autocorr_rho(bars: np.ndarray, win: int = QCSHWHFSCLA_WIN) -> np.ndarray:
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


def signed_volume_autocorr_rho(bars: np.ndarray, win: int = QCSHWHFSCLA_WIN) -> np.ndarray:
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


def trade_sign_autocorr_rho(bars: np.ndarray, win: int = QCSHWHFSCLA_WIN) -> np.ndarray:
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


def compute_qcshwhfscla_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """QCSHWHFSCLA shock — close-step half-window half fourth sign-change location agreement, demeaned.

    Live series is 1 when the first 12 and the last 12 WIN=24 closes
    have the same fourth sign-change location, else 0. Each half drops
    exact-zero steps. The fourth sign-change location is the index, among
    the remaining steps, of the fourth step whose sign differs from the
    previous remaining step. A half with fewer than two remaining steps,
    or with fewer than four sign changes, has location -1.
    != QCSHWSSMA; != QCSHWLSCMA; != QCSHWOEMA; != QCSHWFLSA; != QCSHWOESA; != QCSHWLTASA; != QCSHWSLSA; != QCSHWMSA; != QCSHWTA; != QCSHWALSA; != QCSHWLSCA; != QCSHWDSA; != QCSHWLSSA; != QCSHWUCA; != QCSHWSCA; != QCSHWCBA; != QCSHWBA; != QCHWBA; != QCDBL; != QCDHS; != QPHM; != QBCT; != QARTC; != QCPT; != QASCSP.
    """
    _ = sig_floor
    Lw = max(int(look), 4)
    rho = quote_close_step_half_window_half_fourth_sign_change_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    n = len(rho)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(rho, Lw)
    for i in range(n):
        if np.isfinite(rho[i]) and np.isfinite(mu[i]):
            dem[i] = float(rho[i]) - float(mu[i])
    qcshwhfscla_z = rolling_zscore(dem, Lw)
    qcshwhfscla_level = rolling_mean(np.abs(dem), Lw)
    return qcshwhfscla_z, qcshwhfscla_level

def is_qcshwhfscla_arm(
    qcshwhfscla_z: float, qcshwhfscla_level: float, z_hi: float, qcshwhfscla_floor: float
) -> bool:
    return (
        np.isfinite(qcshwhfscla_z)
        and np.isfinite(qcshwhfscla_level)
        and abs(float(qcshwhfscla_z)) >= float(z_hi)
        and float(qcshwhfscla_level) >= float(qcshwhfscla_floor)
    )


def residual_direction(qcshwhfscla_z: float) -> int:
    if not np.isfinite(qcshwhfscla_z) or abs(float(qcshwhfscla_z)) < 1e-12:
        return 0
    return 1 if float(qcshwhfscla_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |qcshwhfscla_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """DRS shock fades → intensity collapses or sign flips."""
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


def assert_quote_close_step_half_window_half_fourth_sign_change_location_agree_proxy_shock_htf_geometry() -> None:
    """Qcshwhfscla Clear/Fail; != QPRPVS; != QVRRC; != QVRS; != QVRB; != QRSR; != RVOLC."""
    n = 420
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
    peer = np.zeros(n, dtype=bars.dtype)
    # Volume stays on one clock. Early step-change sizes are uneven.
    # Late step-change sizes stay even.
    t0 = 1_700_000_000
    clear_ref_cache()
    close_px = 1.10
    for i in range(n):
        bars["time"][i] = t0 + i * 3600
        peer["time"][i] = t0 + i * 3600
        slow_amp = 240.0 if ((i // 48) % 2) else 30.0
        slow = slow_amp * float(np.sin(2.0 * np.pi * float(i) / 48.0))
        fast = 180.0 * float(np.sin(2.0 * np.pi * float(i) / 24.0))
        fast += 150.0 if (i % 2) == 0 else -150.0
        bars["tick_volume"][i] = 880.0 + slow + fast
        peer["tick_volume"][i] = float(bars["tick_volume"][i - 2]) if i >= 2 else float(bars["tick_volume"][i])
        # Range alternates on its own clock, so range series do not follow the volume-conditioned step regime.
        swing = 0.00040 if ((i // 40) % 2) == 0 else 0.00015
        wide_even = ((i // 30) % 2) == 0
        traded_span = (0.0500 if ((i % 2) == 0) == wide_even else 0.0580) + swing
        body = 0.0092 if (i % 2) == 0 else -0.0088
        level = close_px
        range_level = close_px
        bars["low"][i] = range_level - 0.5 * traded_span
        bars["high"][i] = range_level + 0.5 * traded_span
        bars["close"][i] = level
        bars["open"][i] = level - body
        if bars["open"][i] > bars["high"][i]:
            bars["high"][i] = bars["open"][i]
        if bars["open"][i] < bars["low"][i]:
            bars["low"][i] = bars["open"][i]
    # Early closes follow a period-6 sine at amplitude 0.020, so each
    # half's fourth sign-change location stays aligned with the other half.
    # Late closes follow the hash clock, seed 17 and scale 0.008, so those
    # fourth sign-change locations disagree often enough to clear the late gate.
    # One named path survives every non-maxdiff gate. This hash period-6
    # amp 0.020 seed 17 path has nearest mean abs ≈0.2107 versus
    # half-window mid-to-last change magnitude agreement. The close clock
    # is not the volume clock. The hash clock matches geometry_bars hash
    # period-6 amp 0.020 seed 17.
    close_px = 1.30
    switch = 200
    for i in range(n):
        old = float(bars["close"][i])
        if i < switch:
            close_px = 1.30 + 0.020 * float(np.sin(2.0 * np.pi * float(i) / 6.0))
        else:
            close_px = 1.30 + 0.008 * float(((i * i * 13 + 17) % 17) - 8) / 8.0
        delta = close_px - old
        bars["close"][i] = close_px
        bars["open"][i] = float(bars["open"][i]) + delta
        bars["high"][i] = float(bars["high"][i]) + delta
        bars["low"][i] = float(bars["low"][i]) + delta
    # Volume-change size follows one 4-bar cycle in both regimes, so unsigned
    # volume autocorrelation stays similar while change-size rise share
    # switches. Volume-change sign stays on the original clock.
    sign_clock = np.asarray(bars["tick_volume"], dtype=np.float64).copy()
    bars["tick_volume"][0] = 880.0
    vol_mag = (1.8, 1.2, 0.7, 0.4)
    for i in range(1, n):
        mag = vol_mag[(i - 1) % 4]
        direction = 1.0 if float(sign_clock[i]) >= float(sign_clock[i - 1]) else -1.0
        # A bar-scale mismatch keeps the magnitude gap from being numerically flat.
        wobble = 1.0 + 0.18 * float(np.sin(2.0 * np.pi * float(i) / 7.0))
        nxt = float(bars["tick_volume"][i - 1]) + direction * (120.0 * mag * wobble)
        if nxt < 240.0:
            nxt = float(bars["tick_volume"][i - 1]) + 120.0 * mag
        bars["tick_volume"][i] = nxt
    # Range and volume stay on clocks that do not follow the close-high switch.
    for i in range(n):
        close_i = float(bars["close"][i])
        open_i = float(bars["close"][i - 1]) if i else close_i
        span = 0.006 + 0.001 * float(i % 5)
        loc = 0.35 + 0.30 * float(i % 4) / 3.0
        bars["open"][i] = open_i
        bars["low"][i] = close_i - loc * span
        bars["high"][i] = float(bars["low"][i]) + span
        bars["tick_volume"][i] = 800.0 + 40.0 * float((i * 5) % 9)
    for i in range(n):
        peer["tick_volume"][i] = float(bars["tick_volume"][i - 2]) if i >= 2 else float(bars["tick_volume"][i])
    # Peer return on each bar equals the next traded return, so one-bar lead stays high.
    peer_close = 1.30
    for i in range(n):
        if i:
            src = i + 1 if i + 1 < n else i
            traded_ret = float(bars["close"][src]) / float(bars["close"][src - 1]) - 1.0
            peer_close = peer_close * (1.0 + traded_ret)
        # Peer range steps oppose traded range steps, so range-step agreement stays low.
        traded_up = bool(i) and (float(bars["high"][i]) - float(bars["low"][i])) > (float(bars["high"][i - 1]) - float(bars["low"][i - 1]))
        # Peer range steps oppose traded range steps, including on a growing ramp.
        if traded_up:
            peer_span = 0.0056
        else:
            peer_span = 0.0082
        peer["low"][i] = peer_close - 0.5 * peer_span
        peer["high"][i] = peer_close + 0.5 * peer_span
        peer["close"][i] = peer_close
        peer["open"][i] = peer_close
    # Peer returns stay on their own clock, so cross-symbol signed flow does not
    # inherit the traded close-high switch.
    peer_close = 1.30
    for i in range(n):
        if i:
            peer_close = peer_close + (0.0008 if (i % 3) else -0.0011)
        peer_span = 0.0056 if (i % 2) == 0 else 0.0082
        peer["close"][i] = peer_close
        peer["open"][i] = peer_close
        peer["high"][i] = peer_close + 0.5 * peer_span
        peer["low"][i] = peer_close - 0.5 * peer_span
    set_lead_peer("GBPUSD", "H1", peer)

    Hser = quote_close_step_half_window_half_fourth_sign_change_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    warm = QCSHWHFSCLA_WIN + 2
    early = float(np.nanmean(Hser[40:120]))
    late = float(np.nanmean(Hser[280:400]))
    if not (np.isfinite(early) and np.isfinite(late)):
        raise RuntimeError(f"QCSHWHFSCLA H must be finite got {early} {late}")
    if not (early > 0.55):
        raise RuntimeError(f"QCSHWHFSCLA early close-step half-window half fourth sign-change location agreement must stay high got {early}")
    if not (late < 0.35 and early > late + 0.20):
        raise RuntimeError(f"QCSHWHFSCLA late close-step half-window half fourth sign-change location agreement must fall got late={late} early={early}")
    if float(np.nanstd(Hser[warm:])) < 1e-4:
        raise RuntimeError("QCSHWHFSCLA close-step half-window half fourth sign-change location agreement must vary")
    qcshwstca = quote_close_step_half_window_half_size_turn_count_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_turns = np.isfinite(Hser) & np.isfinite(qcshwstca) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_turns)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWSTCA samples")
    if float(np.mean(np.abs(Hser[mask_turns] - qcshwstca[mask_turns]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWSTCA by >=0.20 on synthetic")
    qcshwfstla = quote_close_step_half_window_half_first_size_turn_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_first = np.isfinite(Hser) & np.isfinite(qcshwfstla) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_first)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWFSTLA samples")
    if float(np.mean(np.abs(Hser[mask_first] - qcshwfstla[mask_first]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWFSTLA by >=0.20 on synthetic")
    qcshwhssla = quote_close_step_half_window_half_smallest_step_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_small = np.isfinite(Hser) & np.isfinite(qcshwhssla) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_small)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWHSSLA samples")
    if float(np.mean(np.abs(Hser[mask_small] - qcshwhssla[mask_small]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWHSSLA by >=0.20 on synthetic")
    qcshwh2ssla = quote_close_step_half_window_half_second_smallest_step_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_second_small = np.isfinite(Hser) & np.isfinite(qcshwh2ssla) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_second_small)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWH2SSLA samples")
    if float(np.mean(np.abs(Hser[mask_second_small] - qcshwh2ssla[mask_second_small]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWH2SSLA by >=0.20 on synthetic")
    qcshwh4ssla = quote_close_step_half_window_half_fourth_smallest_step_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_fourth_small = np.isfinite(Hser) & np.isfinite(qcshwh4ssla) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_fourth_small)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs held fourth-smallest samples")
    if float(np.mean(np.abs(Hser[mask_fourth_small] - qcshwh4ssla[mask_fourth_small]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from held fourth-smallest by >=0.20 on synthetic")
    qcshwh3ssla = quote_close_step_half_window_half_third_smallest_step_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_third_small = np.isfinite(Hser) & np.isfinite(qcshwh3ssla) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_third_small)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWH3SSLA samples")
    if float(np.mean(np.abs(Hser[mask_third_small] - qcshwh3ssla[mask_third_small]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWH3SSLA by >=0.20 on synthetic")
    qcshwh5ssla = quote_close_step_half_window_half_fifth_smallest_step_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_fifth_small = np.isfinite(Hser) & np.isfinite(qcshwh5ssla) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_fifth_small)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs sealed fifth-smallest samples")
    if float(np.mean(np.abs(Hser[mask_fifth_small] - qcshwh5ssla[mask_fifth_small]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from sealed fifth-smallest by >=0.20 on synthetic")
    qcshwhscca = quote_close_step_half_window_half_sign_change_count_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_sign_count = np.isfinite(Hser) & np.isfinite(qcshwhscca) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_sign_count)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs sealed #1227 samples")
    if float(np.mean(np.abs(Hser[mask_sign_count] - qcshwhscca[mask_sign_count]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from sealed #1227 by >=0.20 on synthetic")
    qcshwhhuca = quote_close_step_half_window_half_up_count_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_up_count = np.isfinite(Hser) & np.isfinite(qcshwhhuca) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_up_count)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs sealed #1229 samples")
    if float(np.mean(np.abs(Hser[mask_up_count] - qcshwhhuca[mask_up_count]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from sealed #1229 by >=0.20 on synthetic")
    qcshwhfusla = quote_close_step_half_window_half_first_up_step_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_first_up = np.isfinite(Hser) & np.isfinite(qcshwhfusla) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_first_up)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs sealed #1232 samples")
    if float(np.mean(np.abs(Hser[mask_first_up] - qcshwhfusla[mask_first_up]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from sealed #1232 by >=0.20 on synthetic")
    qcshwhussa = quote_close_step_half_window_half_up_step_span_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_up_span = np.isfinite(Hser) & np.isfinite(qcshwhussa) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_up_span)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs sealed #1234 samples")
    if float(np.mean(np.abs(Hser[mask_up_span] - qcshwhussa[mask_up_span]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from sealed #1234 by >=0.20 on synthetic")
    qcshwhdssa = quote_close_step_half_window_half_down_step_span_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_down_span = np.isfinite(Hser) & np.isfinite(qcshwhdssa) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_down_span)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs sealed #1236 samples")
    if float(np.mean(np.abs(Hser[mask_down_span] - qcshwhdssa[mask_down_span]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from sealed #1236 by >=0.20 on synthetic")
    qcshwhsusla = quote_close_step_half_window_half_second_up_step_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_second_up = np.isfinite(Hser) & np.isfinite(qcshwhsusla) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_second_up)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs sealed #1238 samples")
    if float(np.mean(np.abs(Hser[mask_second_up] - qcshwhsusla[mask_second_up]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from sealed #1238 by >=0.20 on synthetic")
    qcshwhsdsla = quote_close_step_half_window_half_second_down_step_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_second_down = np.isfinite(Hser) & np.isfinite(qcshwhsdsla) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_second_down)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs sealed #1240 samples")
    if float(np.mean(np.abs(Hser[mask_second_down] - qcshwhsdsla[mask_second_down]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from sealed #1240 by >=0.20 on synthetic")
    qcshwhtusla = quote_close_step_half_window_half_third_up_step_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_third_up = np.isfinite(Hser) & np.isfinite(qcshwhtusla) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_third_up)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs sealed #1242 samples")
    if float(np.mean(np.abs(Hser[mask_third_up] - qcshwhtusla[mask_third_up]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from sealed #1242 by >=0.20 on synthetic")
    held_third_sign = quote_close_step_half_window_half_third_sign_change_location_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_third_sign = np.isfinite(Hser) & np.isfinite(held_third_sign) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_third_sign)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs held third sign-change samples")
    if float(np.mean(np.abs(Hser[mask_third_sign] - held_third_sign[mask_third_sign]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from held third sign-change by >=0.20 on synthetic")
    qcshwssma = quote_close_step_half_window_second_step_magnitude_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_second = np.isfinite(Hser) & np.isfinite(qcshwssma) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_second)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWSSMA samples")
    if float(np.mean(np.abs(Hser[mask_second] - qcshwssma[mask_second]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWSSMA by >=0.20 on synthetic")
    qcshwflscma = quote_close_step_half_window_fourth_last_change_magnitude_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_fourthmag = np.isfinite(Hser) & np.isfinite(qcshwflscma) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_fourthmag)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWFLSCMA samples")
    if float(np.mean(np.abs(Hser[mask_fourthmag] - qcshwflscma[mask_fourthmag]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWFLSCMA by >=0.20 on synthetic")
    qcshwmlcma = quote_close_step_half_window_mid_to_last_change_magnitude_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_midlast = np.isfinite(Hser) & np.isfinite(qcshwmlcma) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_midlast)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWMLCMA samples")
    if float(np.mean(np.abs(Hser[mask_midlast] - qcshwmlcma[mask_midlast]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWMLCMA by >=0.20 on synthetic")
    qcshwmscma = quote_close_step_half_window_mid_change_magnitude_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_midmag = np.isfinite(Hser) & np.isfinite(qcshwmscma) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_midmag)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWMSCMA samples")
    if float(np.mean(np.abs(Hser[mask_midmag] - qcshwmscma[mask_midmag]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWMSCMA by >=0.20 on synthetic")
    qcshwslscma = quote_close_step_half_window_second_last_change_magnitude_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_secondmag = np.isfinite(Hser) & np.isfinite(qcshwslscma) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_secondmag)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWSLSCMA samples")
    if float(np.mean(np.abs(Hser[mask_secondmag] - qcshwslscma[mask_secondmag]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWSLSCMA by >=0.20 on synthetic")
    qcshlscma = quote_close_step_half_window_last_step_change_magnitude_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_lastmag = np.isfinite(Hser) & np.isfinite(qcshlscma) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_lastmag)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWLSCMA samples")
    if float(np.mean(np.abs(Hser[mask_lastmag] - qcshlscma[mask_lastmag]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWLSCMA by >=0.20 on synthetic")
    qcshwoema = quote_close_step_half_window_open_end_magnitude_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_openmag = np.isfinite(Hser) & np.isfinite(qcshwoema) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_openmag)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWOEMA samples")
    if float(np.mean(np.abs(Hser[mask_openmag] - qcshwoema[mask_openmag]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWOEMA by >=0.20 on synthetic")
    qcshwflsa = quote_close_step_half_window_fourth_last_size_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_fourth = np.isfinite(Hser) & np.isfinite(qcshwflsa) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_fourth)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWFLSA samples")
    if float(np.mean(np.abs(Hser[mask_fourth] - qcshwflsa[mask_fourth]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWFLSA by >=0.20 on synthetic")
    qcshwoesa = quote_close_step_half_window_open_end_size_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_open = np.isfinite(Hser) & np.isfinite(qcshwoesa) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_open)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWOESA samples")
    if float(np.mean(np.abs(Hser[mask_open] - qcshwoesa[mask_open]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWOESA by >=0.20 on synthetic")
    qcpt = quote_close_path_tortuosity_series(bars, win=QCSHWHFSCLA_WIN)
    mask_tort = np.isfinite(Hser) & np.isfinite(qcpt) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_tort)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCPT samples")
    if float(np.mean(np.abs(Hser[mask_tort] - qcpt[mask_tort]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCPT by >=0.20 on synthetic")
    qcshwltasa = quote_close_step_half_window_last_two_absolute_size_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_lasttwo = np.isfinite(Hser) & np.isfinite(qcshwltasa) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_lasttwo)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWLTASA samples")
    if float(np.mean(np.abs(Hser[mask_lasttwo] - qcshwltasa[mask_lasttwo]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWLTASA by >=0.20 on synthetic")
    qcshwslsa = quote_close_step_half_window_second_last_size_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_second = np.isfinite(Hser) & np.isfinite(qcshwslsa) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_second)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWSLSA samples")
    if float(np.mean(np.abs(Hser[mask_second] - qcshwslsa[mask_second]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWSLSA by >=0.20 on synthetic")
    qcshwmsa = quote_close_step_half_window_mid_size_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_mid = np.isfinite(Hser) & np.isfinite(qcshwmsa) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_mid)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWMSA samples")
    if float(np.mean(np.abs(Hser[mask_mid] - qcshwmsa[mask_mid]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWMSA by >=0.20 on synthetic")
    qcshwta = quote_close_step_half_window_tercile_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_tercile = np.isfinite(Hser) & np.isfinite(qcshwta) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_tercile)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWTA samples")
    if float(np.mean(np.abs(Hser[mask_tercile] - qcshwta[mask_tercile]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWTA by >=0.20 on synthetic")
    qcshwalsa = quote_close_step_half_window_absolute_last_step_size_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_abs = np.isfinite(Hser) & np.isfinite(qcshwalsa) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_abs)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWALSA samples")
    if float(np.mean(np.abs(Hser[mask_abs] - qcshwalsa[mask_abs]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWALSA by >=0.20 on synthetic")
    qcshwlsca = quote_close_step_half_window_last_step_size_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_size = np.isfinite(Hser) & np.isfinite(qcshwlsca) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_size)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWLSCA samples")
    if float(np.mean(np.abs(Hser[mask_size] - qcshwlsca[mask_size]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWLSCA by >=0.20 on synthetic")
    held_last = np.full(n, np.nan, dtype=np.float64)
    close_held = np.asarray(bars["close"], dtype=np.float64)
    for i in range(warm, n):
        window = close_held[i - QCSHWHFSCLA_WIN + 1 : i + 1]
        if window.size != QCSHWHFSCLA_WIN or (not np.all(np.isfinite(window))):
            continue
        a = float(window[11] - window[10])
        b = float(window[23] - window[22])
        if abs(a) <= EPS or abs(b) <= EPS:
            held_last[i] = 0.0
        else:
            held_last[i] = 1.0 if np.sign(a) == np.sign(b) else 0.0
    mask_held = np.isfinite(Hser) & np.isfinite(held_last) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_held)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs held last-step samples")
    if float(np.mean(np.abs(Hser[mask_held] - held_last[mask_held]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from held last-step sign agreement by >=0.20 on synthetic")
    qcshwdsa = quote_close_step_half_window_displacement_sign_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_disp = np.isfinite(Hser) & np.isfinite(qcshwdsa) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_disp)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWDSA samples")
    if float(np.mean(np.abs(Hser[mask_disp] - qcshwdsa[mask_disp]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWDSA by >=0.20 on synthetic")
    qascsr = quote_absolute_step_change_size_rise_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_rise = np.isfinite(Hser) & np.isfinite(qascsr) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_rise)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QASCSR samples")
    if float(np.mean(np.abs(Hser[mask_rise] - qascsr[mask_rise]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QASCSR by >=0.20 on synthetic")
    qcshwlssa = quote_close_step_half_window_largest_step_side_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_side = np.isfinite(Hser) & np.isfinite(qcshwlssa) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_side)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWLSSA samples")
    if float(np.mean(np.abs(Hser[mask_side] - qcshwlssa[mask_side]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWLSSA by >=0.20 on synthetic")
    qcshwuca = quote_close_step_half_window_up_count_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_up = np.isfinite(Hser) & np.isfinite(qcshwuca) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_up)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWUCA samples")
    if float(np.mean(np.abs(Hser[mask_up] - qcshwuca[mask_up]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWUCA by >=0.20 on synthetic")
    qcshwsca = quote_close_step_half_window_sign_change_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_sign = np.isfinite(Hser) & np.isfinite(qcshwsca) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_sign)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWSCA samples")
    if float(np.mean(np.abs(Hser[mask_sign] - qcshwsca[mask_sign]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWSCA by >=0.20 on synthetic")
    qcshwcba = quote_close_step_half_window_centroid_bin_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_cent = np.isfinite(Hser) & np.isfinite(qcshwcba) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_cent)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWCBA samples")
    if float(np.mean(np.abs(Hser[mask_cent] - qcshwcba[mask_cent]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWCBA by >=0.20 on synthetic")
    qcshwba = quote_close_step_half_window_bin_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_step = np.isfinite(Hser) & np.isfinite(qcshwba) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_step)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSHWBA samples")
    if float(np.mean(np.abs(Hser[mask_step] - qcshwba[mask_step]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSHWBA by >=0.20 on synthetic")
    qchwba = quote_close_half_window_bin_agree_series(bars, win=QCSHWHFSCLA_WIN)
    mask_agree = np.isfinite(Hser) & np.isfinite(qchwba) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_agree)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCHWBA samples")
    if float(np.mean(np.abs(Hser[mask_agree] - qchwba[mask_agree]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCHWBA by >=0.20 on synthetic")
    qcdhs = quote_close_dominant_harmonic_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_share = np.isfinite(Hser) & np.isfinite(qcdhs) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_share)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCDHS samples")
    if float(np.mean(np.abs(Hser[mask_share] - qcdhs[mask_share]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCDHS by >=0.20 on synthetic")
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qcdbl = quote_close_dominant_bin_location_series(bars, win=QCSHWHFSCLA_WIN)
    mask_loc = np.isfinite(Hser) & np.isfinite(qcdbl) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_loc)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCDBL samples")
    if float(np.mean(np.abs(Hser[mask_loc] - qcdbl[mask_loc]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCDBL by >=0.20 on synthetic")
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qarvrg = quote_absolute_return_volume_rank_gap_series(bars, win=QCSHWHFSCLA_WIN)
    mask_gap = np.isfinite(Hser) & np.isfinite(qarvrg) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_gap)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QARVRG samples")
    if float(np.mean(np.abs(Hser[mask_gap] - qarvrg[mask_gap]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QARVRG by >=0.20 on synthetic")
    gap_corr = float(np.corrcoef(Hser[mask_gap], qarvrg[mask_gap])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qarvcd = quote_absolute_return_volume_change_disagreement_series(bars, win=QCSHWHFSCLA_WIN)
    mask_cd = np.isfinite(Hser) & np.isfinite(qarvcd) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_cd)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QARVCD samples")
    if float(np.mean(np.abs(Hser[mask_cd] - qarvcd[mask_cd]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QARVCD by >=0.20 on synthetic")
    cd_corr = float(np.corrcoef(Hser[mask_cd], qarvcd[mask_cd])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qarvcmg = quote_absolute_return_volume_change_magnitude_gap_series(bars, win=QCSHWHFSCLA_WIN)
    mask_mg = np.isfinite(Hser) & np.isfinite(qarvcmg) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_mg)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QARVCMG samples")
    if float(np.mean(np.abs(Hser[mask_mg] - qarvcmg[mask_mg]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QARVCMG by >=0.20 on synthetic")
    mg_corr = float(np.corrcoef(Hser[mask_mg], qarvcmg[mask_mg])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    cshr = quote_close_step_shrink_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_sh = np.isfinite(Hser) & np.isfinite(cshr) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_sh)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs CSHR samples")
    if float(np.mean(np.abs(Hser[mask_sh] - cshr[mask_sh]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from CSHR by >=0.20 on synthetic")
    sh_corr = float(np.corrcoef(Hser[mask_sh], cshr[mask_sh])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qascrs = quote_absolute_step_change_reversal_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_rv = np.isfinite(Hser) & np.isfinite(qascrs) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_rv)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QASCRS samples")
    if float(np.mean(np.abs(Hser[mask_rv] - qascrs[mask_rv]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QASCRS by >=0.20 on synthetic")
    rv_corr = float(np.corrcoef(Hser[mask_rv], qascrs[mask_rv])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    cssd = quote_close_step_size_dispersion_series(bars, win=QCSHWHFSCLA_WIN)
    mask_sd = np.isfinite(Hser) & np.isfinite(cssd) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_sd)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs CSSD samples")
    if float(np.mean(np.abs(Hser[mask_sd] - cssd[mask_sd]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from CSSD by >=0.20 on synthetic")
    sd_corr = float(np.corrcoef(Hser[mask_sd], cssd[mask_sd])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qascsd = quote_absolute_step_change_size_dispersion_series(bars, win=QCSHWHFSCLA_WIN)
    mask_disp = np.isfinite(Hser) & np.isfinite(qascsd) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_disp)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QASCSD samples")
    if float(np.mean(np.abs(Hser[mask_disp] - qascsd[mask_disp]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QASCSD by >=0.20 on synthetic")
    disp_corr = float(np.corrcoef(Hser[mask_disp], qascsd[mask_disp])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qascsp = quote_absolute_step_change_size_persistence_series(bars, win=QCSHWHFSCLA_WIN)
    mask_pers = np.isfinite(Hser) & np.isfinite(qascsp) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_pers)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QASCSP samples")
    if float(np.mean(np.abs(Hser[mask_pers] - qascsp[mask_pers]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QASCSP by >=0.20 on synthetic")
    pers_corr = float(np.corrcoef(Hser[mask_pers], qascsp[mask_pers])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    spear = np.full(n, np.nan, dtype=np.float64)
    close_s = np.asarray(bars["close"], dtype=np.float64)
    vol_s = np.asarray(bars["tick_volume"], dtype=np.float64)
    for i in range(warm, n):
        start = i - QCSHWHFSCLA_WIN + 1
        steps = np.empty(QCSHWHFSCLA_WIN, dtype=np.float64)
        vols = np.empty(QCSHWHFSCLA_WIN, dtype=np.float64)
        ok = True
        for j in range(QCSHWHFSCLA_WIN):
            k = start + j
            c0 = float(close_s[k - 1]); c1 = float(close_s[k]); v = float(vol_s[k])
            if not (np.isfinite(c0) and np.isfinite(c1) and np.isfinite(v)):
                ok = False
                break
            steps[j] = abs(c1 - c0)
            vols[j] = v
        if not ok:
            continue
        sr = _ordinal_ranks(steps)
        vr = _ordinal_ranks(vols)
        if float(np.std(sr)) < 1e-12 or float(np.std(vr)) < 1e-12:
            spear[i] = 0.0
        else:
            spear[i] = float(np.corrcoef(sr, vr)[0, 1])
    mask_sp = np.isfinite(Hser) & np.isfinite(spear) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_sp)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs Spearman samples")
    if float(np.mean(np.abs(Hser[mask_sp] - spear[mask_sp]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from Spearman by >=0.20 on synthetic")
    spear_corr = float(np.corrcoef(Hser[mask_sp], spear[mask_sp])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qarvpl = quote_absolute_return_volume_peak_lag_series(bars, win=QCSHWHFSCLA_WIN)
    mask_lag = np.isfinite(Hser) & np.isfinite(qarvpl) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_lag)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QARVPL samples")
    if float(np.mean(np.abs(Hser[mask_lag] - qarvpl[mask_lag]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QARVPL by >=0.20 on synthetic")
    lag_corr = float(np.corrcoef(Hser[mask_lag], qarvpl[mask_lag])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qvhr = quote_volume_hour_resultant_series(bars, win=QCSHWHFSCLA_WIN)
    mask_h = np.isfinite(Hser) & np.isfinite(qvhr) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_h)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVHR samples")
    if float(np.max(np.abs(Hser[mask_h] - qvhr[mask_h]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QVHR")
    if float(np.mean(np.abs(Hser[mask_h] - qvhr[mask_h]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVHR by >=1e-3 on synthetic")
    qbrd = quote_body_range_disagreement_series(bars, win=QCSHWHFSCLA_WIN)
    mask_d = np.isfinite(Hser) & np.isfinite(qbrd) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_d)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QBRD samples")
    if float(np.mean(np.abs(Hser[mask_d] - qbrd[mask_d]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QBRD by >=1e-3 on synthetic")
    ratio = np.full(n, np.nan, dtype=np.float64)
    hi = np.asarray(bars["high"], dtype=np.float64)
    lo = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    cl = np.asarray(bars["close"], dtype=np.float64)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        span = float(hi[i]) - float(lo[i])
        if span > SIG_FLOOR:
            raw[i] = abs(float(cl[i]) - float(op[i])) / span
    for i in range(warm, n):
        ratio[i] = float(np.nanmean(raw[i - QCSHWHFSCLA_WIN + 1 : i + 1]))
    mask_r = np.isfinite(Hser) & np.isfinite(ratio) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_r)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs body-range ratio samples")
    if float(np.mean(np.abs(Hser[mask_r] - ratio[mask_r]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from body-range ratio by >=1e-3 on synthetic")
    qvsk = quote_volume_skew_series(bars, win=QCSHWHFSCLA_WIN)
    mask_s = np.isfinite(Hser) & np.isfinite(qvsk) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_s)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVSK samples")
    if float(np.max(np.abs(Hser[mask_s] - qvsk[mask_s]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QVSK")
    if float(np.mean(np.abs(Hser[mask_s] - qvsk[mask_s]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVSK by >=1e-3 on synthetic")
    qvsk_corr = float(np.corrcoef(Hser[mask_s], qvsk[mask_s])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qvpr = quote_volume_per_range_series(bars, win=QCSHWHFSCLA_WIN)
    mask_p = np.isfinite(Hser) & np.isfinite(qvpr) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_p)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVPR samples")
    if float(np.max(np.abs(Hser[mask_p] - qvpr[mask_p]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QVPR")
    if float(np.mean(np.abs(Hser[mask_p] - qvpr[mask_p]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVPR by >=1e-3 on synthetic")
    fano = np.full(n, np.nan, dtype=np.float64)
    hhi = np.full(n, np.nan, dtype=np.float64)
    vol_f = np.asarray(bars["tick_volume"], dtype=np.float64)
    for i in range(warm, n):
        window = vol_f[i - QCSHWHFSCLA_WIN + 1 : i + 1]
        mu = float(np.mean(window))
        fano[i] = 0.0 if mu <= SIG_FLOOR else float(np.var(window)) / mu
        total = float(np.sum(window))
        if total <= SIG_FLOOR:
            hhi[i] = 0.0
        else:
            share = window / total
            hhi[i] = float(np.sum(share * share))
    mask_f = np.isfinite(Hser) & np.isfinite(fano) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_f)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs Fano samples")
    if float(np.mean(np.abs(Hser[mask_f] - fano[mask_f]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from Fano by >=1e-3 on synthetic")
    fano_corr = float(np.corrcoef(Hser[mask_f], fano[mask_f])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    mask_h = np.isfinite(Hser) & np.isfinite(hhi) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_h)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs HHI samples")
    if float(np.mean(np.abs(Hser[mask_h] - hhi[mask_h]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from HHI by >=1e-3 on synthetic")
    qbrd = quote_body_range_disagreement_series(bars, win=QCSHWHFSCLA_WIN)
    mask_d = np.isfinite(Hser) & np.isfinite(qbrd) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_d)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QBRD samples")
    if float(np.max(np.abs(Hser[mask_d] - qbrd[mask_d]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QBRD")
    if float(np.mean(np.abs(Hser[mask_d] - qbrd[mask_d]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QBRD by >=1e-3 on synthetic")
    ipp = np.full(n, np.nan, dtype=np.float64)
    side = np.sign(np.asarray(bars["close"], dtype=np.float64) - np.asarray(bars["open"], dtype=np.float64))
    vol_i = np.asarray(bars["tick_volume"], dtype=np.float64)
    for i in range(warm, n):
        sv = side[i - QCSHWHFSCLA_WIN + 1 : i + 1] * vol_i[i - QCSHWHFSCLA_WIN + 1 : i + 1]
        den = float(np.sum(vol_i[i - QCSHWHFSCLA_WIN + 1 : i + 1]))
        ipp[i] = 0.0 if den <= SIG_FLOOR else float(np.sum(sv)) / den
    mask_i = np.isfinite(Hser) & np.isfinite(ipp) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_i)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs IPP samples")
    if float(np.mean(np.abs(Hser[mask_i] - ipp[mask_i]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from IPP by >=1e-3 on synthetic")
    qpcc = quote_prior_close_containment_series(bars, win=QCSHWHFSCLA_WIN)
    mask_c = np.isfinite(Hser) & np.isfinite(qpcc) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_c)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QPCC samples")
    if float(np.max(np.abs(Hser[mask_c] - qpcc[mask_c]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QPCC")
    if float(np.mean(np.abs(Hser[mask_c] - qpcc[mask_c]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QPCC by >=1e-3 on synthetic")
    qrcvs = quote_range_change_volume_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_v = np.isfinite(Hser) & np.isfinite(qrcvs) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_v)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QRCVS samples")
    if float(np.max(np.abs(Hser[mask_v] - qrcvs[mask_v]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QRCVS")
    if float(np.mean(np.abs(Hser[mask_v] - qrcvs[mask_v]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QRCVS by >=1e-3 on synthetic")
    qpros = quote_prior_range_occupation_skew_series(bars, win=QCSHWHFSCLA_WIN)
    mask_p = np.isfinite(Hser) & np.isfinite(qpros) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_p)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QPROS samples")
    if float(np.max(np.abs(Hser[mask_p] - qpros[mask_p]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QPROS")
    if float(np.mean(np.abs(Hser[mask_p] - qpros[mask_p]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QPROS by >=1e-3 on synthetic")
    qrbe = quote_range_boundary_extension_asymmetry_series(bars, win=QCSHWHFSCLA_WIN)
    mask_e = np.isfinite(Hser) & np.isfinite(qrbe) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_e)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QRBE samples")
    if float(np.max(np.abs(Hser[mask_e] - qrbe[mask_e]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QRBE")
    if float(np.mean(np.abs(Hser[mask_e] - qrbe[mask_e]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QRBE by >=1e-3 on synthetic")
    ovd = np.full(n, np.nan, dtype=np.float64)
    high_o = np.asarray(bars["high"], dtype=np.float64)
    low_o = np.asarray(bars["low"], dtype=np.float64)
    ov = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        avg = 0.5 * ((float(high_o[i - 1]) - float(low_o[i - 1])) + (float(high_o[i]) - float(low_o[i])))
        if avg <= SIG_FLOOR:
            ov[i] = 0.0
            continue
        overlap = min(float(high_o[i - 1]), float(high_o[i])) - max(float(low_o[i - 1]), float(low_o[i]))
        ov[i] = max(0.0, overlap) / avg
    for i in range(warm, n):
        ovd[i] = float(np.mean(ov[i - QCSHWHFSCLA_WIN + 1 : i + 1]))
    mask_o = np.isfinite(Hser) & np.isfinite(ovd) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_o)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs OVD samples")
    if float(np.max(np.abs(Hser[mask_o] - ovd[mask_o]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to OVD")
    if float(np.mean(np.abs(Hser[mask_o] - ovd[mask_o]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from OVD by >=1e-3 on synthetic")
    rvol = np.full(n, np.nan, dtype=np.float64)
    rng_v = np.asarray(bars["high"], dtype=np.float64) - np.asarray(bars["low"], dtype=np.float64)
    vol_v = np.asarray(bars["tick_volume"], dtype=np.float64)
    for i in range(warm, n):
        rr = rng_v[i - QCSHWHFSCLA_WIN + 1 : i + 1]
        vv = vol_v[i - QCSHWHFSCLA_WIN + 1 : i + 1]
        if float(np.std(rr)) < 1e-12 or float(np.std(vv)) < 1e-12:
            rvol[i] = 0.0
        else:
            rvol[i] = float(np.corrcoef(rr, vv)[0, 1])
    mask_r = np.isfinite(Hser) & np.isfinite(rvol) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_r)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs range-vol corr samples")
    if float(np.max(np.abs(Hser[mask_r] - rvol[mask_r]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to range-vol corr")
    if float(np.mean(np.abs(Hser[mask_r] - rvol[mask_r]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from range-vol corr by >=1e-3 on synthetic")
    qebvs = quote_extreme_bar_volume_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_e = np.isfinite(Hser) & np.isfinite(qebvs) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_e)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QEBVS samples")
    if float(np.mean(np.abs(Hser[mask_e] - qebvs[mask_e]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QEBVS by >=1e-3 on synthetic")
    relvb = relative_volume_burst_series(bars, short=6, long=QCSHWHFSCLA_WIN)
    mask_b = np.isfinite(Hser) & np.isfinite(relvb) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_b)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs RELVB samples")
    if float(np.mean(np.abs(Hser[mask_b] - relvb[mask_b]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from RELVB by >=1e-3 on synthetic")
    uvac = unsigned_volume_autocorr_rho(bars, win=QCSHWHFSCLA_WIN)
    mask_u = np.isfinite(Hser) & np.isfinite(uvac) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_u)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs UVAC samples")
    if float(np.mean(np.abs(Hser[mask_u] - uvac[mask_u]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from UVAC by >=1e-3 on synthetic")
    uvac_corr = float(np.corrcoef(Hser[mask_u], uvac[mask_u])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qobvs = quote_overlap_bar_volume_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_q = np.isfinite(Hser) & np.isfinite(qobvs) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_q)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QOBVS samples")
    if float(np.mean(np.abs(Hser[mask_q] - qobvs[mask_q]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QOBVS by >=1e-3 on synthetic")
    qvps = quote_volume_peak_spacing_series(bars, win=QCSHWHFSCLA_WIN)
    mask_p = np.isfinite(Hser) & np.isfinite(qvps) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_p)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVPS samples")
    if float(np.mean(np.abs(Hser[mask_p] - qvps[mask_p]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVPS by >=1e-3 on synthetic")
    qvrs = quote_volume_rise_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_v = np.isfinite(Hser) & np.isfinite(qvrs) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_v)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVRS samples")
    if float(np.mean(np.abs(Hser[mask_v] - qvrs[mask_v]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVRS by >=1e-3 on synthetic")
    qrcvs = quote_range_change_volume_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_c = np.isfinite(Hser) & np.isfinite(qrcvs) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_c)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QRCVS samples")
    if float(np.mean(np.abs(Hser[mask_c] - qrcvs[mask_c]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QRCVS by >=1e-3 on synthetic")
    rngac = range_autocorr_rho(bars, win=QCSHWHFSCLA_WIN)
    mask_g = np.isfinite(Hser) & np.isfinite(rngac) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_g)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs RNGAC samples")
    if float(np.mean(np.abs(Hser[mask_g] - rngac[mask_g]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from RNGAC by >=1e-3 on synthetic")
    qlrs = quote_late_range_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_l = np.isfinite(Hser) & np.isfinite(qlrs) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_l)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QLRS samples")
    if float(np.mean(np.abs(Hser[mask_l] - qlrs[mask_l]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QLRS by >=0.20 on synthetic")
    qlrs_corr = float(np.corrcoef(Hser[mask_l], qlrs[mask_l])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    if float(np.mean(np.abs(Hser[mask_v] - qvrs[mask_v]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVRS by >=0.20 on synthetic")
    if float(np.mean(np.abs(Hser[mask_g] - rngac[mask_g]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from RNGAC by >=0.20 on synthetic")
    rng_corr = float(np.corrcoef(Hser[mask_g], rngac[mask_g])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qrsr = quote_range_step_ratio_series(bars, win=QCSHWHFSCLA_WIN)
    mask_s = np.isfinite(Hser) & np.isfinite(qrsr) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_s)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QRSR samples")
    if float(np.mean(np.abs(Hser[mask_s] - qrsr[mask_s]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QRSR by >=0.20 on synthetic")
    qcipb = quote_close_in_prior_body_series(bars, win=QCSHWHFSCLA_WIN)
    mask_cb = np.isfinite(Hser) & np.isfinite(qcipb) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_cb)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCIPB samples")
    if float(np.mean(np.abs(Hser[mask_cb] - qcipb[mask_cb]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCIPB by >=0.20 on synthetic")
    qocsd = quote_open_close_step_disagreement_series(bars, win=QCSHWHFSCLA_WIN)
    mask_sd = np.isfinite(Hser) & np.isfinite(qocsd) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_sd)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QOCSD samples")
    if float(np.mean(np.abs(Hser[mask_sd] - qocsd[mask_sd]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QOCSD by >=0.20 on synthetic")
    qvtc = quote_volume_time_centroid_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qvtc = np.isfinite(Hser) & np.isfinite(qvtc) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qvtc)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVTC samples")
    if float(np.mean(np.abs(Hser[mask_qvtc] - qvtc[mask_qvtc]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVTC by >=0.20 on synthetic")
    qvtc_corr = float(np.corrcoef(Hser[mask_qvtc], qvtc[mask_qvtc])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qvcur = quote_volume_curvature_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qvcur = np.isfinite(Hser) & np.isfinite(qvcur) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qvcur)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVCUR samples")
    if float(np.max(np.abs(Hser[mask_qvcur] - qvcur[mask_qvcur]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QVCUR")
    if float(np.mean(np.abs(Hser[mask_qvcur] - qvcur[mask_qvcur]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVCUR by >=0.20 on synthetic")
    qvcur_corr = float(np.corrcoef(Hser[mask_qvcur], qvcur[mask_qvcur])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qartc = quote_absolute_return_time_centroid_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qartc = np.isfinite(Hser) & np.isfinite(qartc) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qartc)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QARTC samples")
    if float(np.mean(np.abs(Hser[mask_qartc] - qartc[mask_qartc]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QARTC by >=0.20 on synthetic")
    qartc_corr = float(np.corrcoef(Hser[mask_qartc], qartc[mask_qartc])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qebvs_peer = quote_extreme_bar_volume_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qebvs = np.isfinite(Hser) & np.isfinite(qebvs_peer) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qebvs)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QEBVS samples")
    if float(np.mean(np.abs(Hser[mask_qebvs] - qebvs_peer[mask_qebvs]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QEBVS by >=0.20 on synthetic")
    qebvs_corr = float(np.corrcoef(Hser[mask_qebvs], qebvs_peer[mask_qebvs])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    uvrc = unsigned_volume_abs_return_crosscorr_rho(bars, win=QCSHWHFSCLA_WIN)
    mask_uvrc = np.isfinite(Hser) & np.isfinite(uvrc) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_uvrc)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs UVRC samples")
    if float(np.mean(np.abs(Hser[mask_uvrc] - uvrc[mask_uvrc]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from UVRC by >=0.20 on synthetic")
    uvrc_corr = float(np.corrcoef(Hser[mask_uvrc], uvrc[mask_uvrc])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qhvars = quote_high_volume_absolute_return_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qhvars = np.isfinite(Hser) & np.isfinite(qhvars) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qhvars)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QHVARS samples")
    if float(np.mean(np.abs(Hser[mask_qhvars] - qhvars[mask_qhvars]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QHVARS by >=0.20 on synthetic")
    qhvars_corr = float(np.corrcoef(Hser[mask_qhvars], qhvars[mask_qhvars])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qvps_peer = quote_volume_peak_spacing_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qvps = np.isfinite(Hser) & np.isfinite(qvps_peer) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qvps)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVPS samples")
    if float(np.mean(np.abs(Hser[mask_qvps] - qvps_peer[mask_qvps]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVPS by >=0.20 on synthetic")
    qvps_corr = float(np.corrcoef(Hser[mask_qvps], qvps_peer[mask_qvps])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qcsl = quote_cross_symbol_lead_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qcsl = np.isfinite(Hser) & np.isfinite(qcsl) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qcsl)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSL samples")
    if float(np.mean(np.abs(Hser[mask_qcsl] - qcsl[mask_qcsl]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSL by >=0.20 on synthetic")
    qcsl_corr = float(np.corrcoef(Hser[mask_qcsl], qcsl[mask_qcsl])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qcsp = quote_cross_symbol_participation_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qcsp = np.isfinite(Hser) & np.isfinite(qcsp) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qcsp)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSP samples")
    if float(np.mean(np.abs(Hser[mask_qcsp] - qcsp[mask_qcsp]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSP by >=0.20 on synthetic")
    qcsp_corr = float(np.corrcoef(Hser[mask_qcsp], qcsp[mask_qcsp])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    uvrc = unsigned_volume_return_crosscorr_rho(bars, win=QCSHWHFSCLA_WIN)
    mask_uvrc = np.isfinite(Hser) & np.isfinite(uvrc) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_uvrc)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs UVRC samples")
    if float(np.mean(np.abs(Hser[mask_uvrc] - uvrc[mask_uvrc]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from UVRC by >=0.20 on synthetic")
    uvrc_corr = float(np.corrcoef(Hser[mask_uvrc], uvrc[mask_uvrc])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qpvcr = quote_peer_volume_conditioned_return_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qpvcr = np.isfinite(Hser) & np.isfinite(qpvcr) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qpvcr)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QPVCR samples")
    if float(np.mean(np.abs(Hser[mask_qpvcr] - qpvcr[mask_qpvcr]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QPVCR by >=0.20 on synthetic")
    qpvcr_corr = float(np.corrcoef(Hser[mask_qpvcr], qpvcr[mask_qpvcr])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qcsfg = quote_cross_symbol_signed_flow_gap_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qcsfg = np.isfinite(Hser) & np.isfinite(qcsfg) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qcsfg)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSFG samples")
    if float(np.mean(np.abs(Hser[mask_qcsfg] - qcsfg[mask_qcsfg]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSFG by >=0.20 on synthetic")
    qcsfg_corr = float(np.corrcoef(Hser[mask_qcsfg], qcsfg[mask_qcsfg])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qcsrd = quote_cross_symbol_range_dominance_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qcsrd = np.isfinite(Hser) & np.isfinite(qcsrd) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qcsrd)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSRD samples")
    if float(np.mean(np.abs(Hser[mask_qcsrd] - qcsrd[mask_qcsrd]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSRD by >=0.20 on synthetic")
    qcsrd_corr = float(np.corrcoef(Hser[mask_qcsrd], qcsrd[mask_qcsrd])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qcsra = quote_cross_symbol_range_step_agreement_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qcsra = np.isfinite(Hser) & np.isfinite(qcsra) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qcsra)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSRA samples")
    if float(np.mean(np.abs(Hser[mask_qcsra] - qcsra[mask_qcsra]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSRA by >=0.20 on synthetic")
    qcsra_corr = float(np.corrcoef(Hser[mask_qcsra], qcsra[mask_qcsra])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qvrrc = quote_volume_rise_range_contraction_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qvrrc = np.isfinite(Hser) & np.isfinite(qvrrc) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qvrrc)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVRRC samples")
    if float(np.mean(np.abs(Hser[mask_qvrrc] - qvrrc[mask_qvrrc]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVRRC by >=0.20 on synthetic")
    qvrrc_corr = float(np.corrcoef(Hser[mask_qvrrc], qvrrc[mask_qvrrc])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qrcpvc = quote_range_change_per_volume_change_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qrcpvc = np.isfinite(Hser) & np.isfinite(qrcpvc) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qrcpvc)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QRCPVC samples")
    if float(np.mean(np.abs(Hser[mask_qrcpvc] - qrcpvc[mask_qrcpvc]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QRCPVC by >=0.20 on synthetic")
    qrcpvc_corr = float(np.corrcoef(Hser[mask_qrcpvc], qrcpvc[mask_qrcpvc])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qvdrg = quote_volume_direction_range_gap_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qvdrg = np.isfinite(Hser) & np.isfinite(qvdrg) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qvdrg)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVDRG samples")
    if float(np.mean(np.abs(Hser[mask_qvdrg] - qvdrg[mask_qvdrg]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVDRG by >=0.20 on synthetic")
    qvdrg_corr = float(np.corrcoef(Hser[mask_qvdrg], qvdrg[mask_qvdrg])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qrdrvg = quote_range_direction_volume_gap_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qrdrvg = np.isfinite(Hser) & np.isfinite(qrdrvg) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qrdrvg)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QRDRVG samples")
    if float(np.mean(np.abs(Hser[mask_qrdrvg] - qrdrvg[mask_qrdrvg]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QRDRVG by >=0.20 on synthetic")
    qrdrvg_corr = float(np.corrcoef(Hser[mask_qrdrvg], qrdrvg[mask_qrdrvg])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qprpvs = quote_post_range_peak_volume_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qprpvs = np.isfinite(Hser) & np.isfinite(qprpvs) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qprpvs)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QPRPVS samples")
    if float(np.mean(np.abs(Hser[mask_qprpvs] - qprpvs[mask_qprpvs]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QPRPVS by >=0.20 on synthetic")
    qprpvs_corr = float(np.corrcoef(Hser[mask_qprpvs], qprpvs[mask_qprpvs])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qvrs_delay = quote_volume_rise_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qvrs_d = np.isfinite(Hser) & np.isfinite(qvrs_delay) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qvrs_d)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVRS samples")
    qvrs_corr = float(np.corrcoef(Hser[mask_qvrs_d], qvrs_delay[mask_qvrs_d])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qvrrc_delay = quote_volume_rise_range_contraction_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qvrrc_d = np.isfinite(Hser) & np.isfinite(qvrrc_delay) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qvrrc_d)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVRRC samples")
    qvrrc_corr = float(np.corrcoef(Hser[mask_qvrrc_d], qvrrc_delay[mask_qvrrc_d])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qvrb = quote_volume_recovery_bars_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qvrb = np.isfinite(Hser) & np.isfinite(qvrb) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qvrb)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVRB samples")
    qvrb_corr = float(np.corrcoef(Hser[mask_qvrb], qvrb[mask_qvrb])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qcdvg = quote_close_direction_volume_gap_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qcdvg = np.isfinite(Hser) & np.isfinite(qcdvg) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qcdvg)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCDVG samples")
    if float(np.mean(np.abs(Hser[mask_qcdvg] - qcdvg[mask_qcdvg]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCDVG by >=0.20 on synthetic")
    qcdvg_corr = float(np.corrcoef(Hser[mask_qcdvg], qcdvg[mask_qcdvg])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qvrred = quote_volume_rise_range_expansion_delay_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qvrred = np.isfinite(Hser) & np.isfinite(qvrred) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qvrred)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVRRED samples")
    qvrred_corr = float(np.corrcoef(Hser[mask_qvrred], qvrred[mask_qvrred])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qrre = quote_range_reentry_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qrre = np.isfinite(Hser) & np.isfinite(qrre) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qrre)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QRRE samples")
    qrre_corr = float(np.corrcoef(Hser[mask_qrre], qrre[mask_qrre])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qreft = quote_range_expansion_follow_through_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qreft = np.isfinite(Hser) & np.isfinite(qreft) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qreft)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QREFT samples")
    if float(np.mean(np.abs(Hser[mask_qreft] - qreft[mask_qreft]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QREFT by >=0.20 on synthetic")
    qreft_corr = float(np.corrcoef(Hser[mask_qreft], qreft[mask_qreft])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    ovd_peer = np.full(n, np.nan, dtype=np.float64)
    high_g = np.asarray(bars["high"], dtype=np.float64)
    low_g = np.asarray(bars["low"], dtype=np.float64)
    ov_g = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        avg = 0.5 * ((float(high_g[i - 1]) - float(low_g[i - 1])) + (float(high_g[i]) - float(low_g[i])))
        if avg <= SIG_FLOOR:
            ov_g[i] = 0.0
            continue
        overlap_g = min(float(high_g[i - 1]), float(high_g[i])) - max(float(low_g[i - 1]), float(low_g[i]))
        ov_g[i] = max(0.0, overlap_g) / avg
    for i in range(warm, n):
        ovd_peer[i] = float(np.mean(ov_g[i - QCSHWHFSCLA_WIN + 1 : i + 1]))
    mask_ovd = np.isfinite(Hser) & np.isfinite(ovd_peer) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_ovd)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs OVD samples")
    if float(np.mean(np.abs(Hser[mask_ovd] - ovd_peer[mask_ovd]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from OVD by >=1e-3 on synthetic")
    ovd_corr = float(np.corrcoef(Hser[mask_ovd], ovd_peer[mask_ovd])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qregb = quote_range_expansion_giveback_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qregb = np.isfinite(Hser) & np.isfinite(qregb) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qregb)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QREGB samples")
    if float(np.mean(np.abs(Hser[mask_qregb] - qregb[mask_qregb]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QREGB by >=0.20 on synthetic")
    qregb_corr = float(np.corrcoef(Hser[mask_qregb], qregb[mask_qregb])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qrcvs_gap = quote_range_change_volume_share_series(bars, win=QCSHWHFSCLA_WIN)
    mask_share = np.isfinite(Hser) & np.isfinite(qrcvs_gap) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_share)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QRCVS samples")
    qrcvs_corr = float(np.corrcoef(Hser[mask_share], qrcvs_gap[mask_share])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    rvolc = range_vol_crosscorr_rho(bars, win=QCSHWHFSCLA_WIN)
    mask_rvolc = np.isfinite(Hser) & np.isfinite(rvolc) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_rvolc)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs RVOLC samples")
    rvolc_corr = float(np.corrcoef(Hser[mask_rvolc], rvolc[mask_rvolc])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    relvb = relative_volume_burst_series(bars, short=6, long=QCSHWHFSCLA_WIN)
    mask_rel = np.isfinite(Hser) & np.isfinite(relvb) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_rel)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs RELVB samples")
    if float(np.mean(np.abs(Hser[mask_rel] - relvb[mask_rel]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from RELVB by >=0.20 on synthetic")
    rel_corr = float(np.corrcoef(Hser[mask_rel], relvb[mask_rel])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    rac = np.full(n, np.nan, dtype=np.float64)
    traded_ret = np.full(n, np.nan, dtype=np.float64)
    close_a = np.asarray(bars["close"], dtype=np.float64)
    for i in range(1, n):
        c0 = float(close_a[i - 1]); c1 = float(close_a[i])
        if c0 > 0.0 and c1 > 0.0:
            traded_ret[i] = c1 / c0 - 1.0
    for i in range(warm, n):
        a = traded_ret[i - QCSHWHFSCLA_WIN : i]
        b = traded_ret[i - QCSHWHFSCLA_WIN + 1 : i + 1]
        if float(np.std(a)) < 1e-12 or float(np.std(b)) < 1e-12:
            rac[i] = 0.0
        else:
            rac[i] = float(np.corrcoef(a, b)[0, 1])
    mask_ac = np.isfinite(Hser) & np.isfinite(rac) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_ac)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs return autocorr samples")
    if float(np.mean(np.abs(Hser[mask_ac] - rac[mask_ac]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from return autocorr by >=0.20 on synthetic")
    rac_corr = float(np.corrcoef(Hser[mask_ac], rac[mask_ac])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qesi = quote_extreme_step_imbalance_series(bars, win=QCSHWHFSCLA_WIN)
    mask_qesi = np.isfinite(Hser) & np.isfinite(qesi) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_qesi)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QESI samples")
    if float(np.mean(np.abs(Hser[mask_qesi] - qesi[mask_qesi]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QESI by >=0.20 on synthetic")
    qesi_corr = float(np.corrcoef(Hser[mask_qesi], qesi[mask_qesi])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qvrs_corr = float(np.corrcoef(Hser[mask_v], qvrs[mask_v])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    if float(np.mean(np.abs(Hser[mask_p] - qvps[mask_p]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVPS by >=0.20 on synthetic")
    qvps_corr = float(np.corrcoef(Hser[mask_p], qvps[mask_p])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qcipb_corr = float(np.corrcoef(Hser[mask_cb], qcipb[mask_cb])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qpcc = quote_prior_close_containment_series(bars, win=QCSHWHFSCLA_WIN)
    mask_pcc = np.isfinite(Hser) & np.isfinite(qpcc) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_pcc)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QPCC samples")
    if float(np.mean(np.abs(Hser[mask_pcc] - qpcc[mask_pcc]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from QPCC by >=0.20 on synthetic")
    qvrb = quote_volume_recovery_bars_series(bars, win=QCSHWHFSCLA_WIN)
    mask_r = np.isfinite(Hser) & np.isfinite(qvrb) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_r)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QVRB samples")
    if float(np.mean(np.abs(Hser[mask_r] - qvrb[mask_r]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QVRB by >=1e-3 on synthetic")
    ovd = np.full(n, np.nan, dtype=np.float64)
    high_o = np.asarray(bars["high"], dtype=np.float64)
    low_o = np.asarray(bars["low"], dtype=np.float64)
    ov = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        avg = 0.5 * ((float(high_o[i - 1]) - float(low_o[i - 1])) + (float(high_o[i]) - float(low_o[i])))
        if avg <= SIG_FLOOR:
            ov[i] = 0.0
            continue
        overlap_sz = min(float(high_o[i - 1]), float(high_o[i])) - max(float(low_o[i - 1]), float(low_o[i]))
        ov[i] = max(0.0, overlap_sz) / avg
    for i in range(warm, n):
        ovd[i] = float(np.mean(ov[i - QCSHWHFSCLA_WIN + 1 : i + 1]))
    mask_o = np.isfinite(Hser) & np.isfinite(ovd) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_o)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs OVD samples")
    if float(np.mean(np.abs(Hser[mask_o] - ovd[mask_o]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from OVD by >=1e-3 on synthetic")
    qcshwhfscla_z, qcshwhfscla_level = compute_qcshwhfscla_z_level(bars, 24)
    if not np.any(np.isfinite(qcshwhfscla_level)):
        raise RuntimeError("qcshwhfscla_level must produce finite values")
    if not np.any(np.isfinite(qcshwhfscla_z)):
        raise RuntimeError("qcshwhfscla_z must produce finite values")
    if float(np.nanstd(qcshwhfscla_z[np.isfinite(qcshwhfscla_z)])) < 1e-9:
        raise RuntimeError("qcshwhfscla_z must vary")
    qbct = quote_body_center_travel_series(bars, win=QCSHWHFSCLA_WIN)
    mask_b = np.isfinite(Hser) & np.isfinite(qbct) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_b)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QBCT samples")
    if float(np.max(np.abs(Hser[mask_b] - qbct[mask_b]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QBCT")
    if float(np.mean(np.abs(Hser[mask_b] - qbct[mask_b]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QBCT by >=1e-3 on synthetic")
    qbct_corr = float(np.corrcoef(Hser[mask_b], qbct[mask_b])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    qcpt = quote_close_path_tortuosity_series(bars, win=QCSHWHFSCLA_WIN)
    mask_q = np.isfinite(Hser) & np.isfinite(qcpt) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_q)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCPT samples")
    if float(np.max(np.abs(Hser[mask_q] - qcpt[mask_q]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QCPT")
    if float(np.mean(np.abs(Hser[mask_q] - qcpt[mask_q]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCPT by >=1e-3 on synthetic")
    qcsc = quote_close_step_concentration_series(bars, win=QCSHWHFSCLA_WIN)
    mask_c = np.isfinite(Hser) & np.isfinite(qcsc) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_c)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QCSC samples")
    if float(np.max(np.abs(Hser[mask_c] - qcsc[mask_c]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QCSC")
    if float(np.mean(np.abs(Hser[mask_c] - qcsc[mask_c]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QCSC by >=1e-3 on synthetic")
    wki = np.full(n, np.nan, dtype=np.float64)
    open_w = np.asarray(bars["open"], dtype=np.float64)
    close_w = np.asarray(bars["close"], dtype=np.float64)
    high_w = np.asarray(bars["high"], dtype=np.float64)
    low_w = np.asarray(bars["low"], dtype=np.float64)
    wstep = np.zeros(n, dtype=np.float64)
    for i in range(n):
        span = float(high_w[i] - low_w[i])
        if span <= SIG_FLOOR:
            span = SIG_FLOOR
        up_w = float(high_w[i]) - max(float(open_w[i]), float(close_w[i]))
        dn_w = min(float(open_w[i]), float(close_w[i])) - float(low_w[i])
        wstep[i] = (up_w - dn_w) / span
    for i in range(warm, n):
        wki[i] = float(np.mean(wstep[i - QCSHWHFSCLA_WIN + 1 : i + 1]))
    mask_k = np.isfinite(Hser) & np.isfinite(wki) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_k)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs WKI samples")
    if float(np.max(np.abs(Hser[mask_k] - wki[mask_k]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to WKI")
    if float(np.mean(np.abs(Hser[mask_k] - wki[mask_k]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from WKI by >=1e-3 on synthetic")
    wki_corr = float(np.corrcoef(Hser[mask_k], wki[mask_k])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    vconc = np.full(n, np.nan, dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    for i in range(warm, n):
        sv = float(np.sum(np.maximum(vol[i - QCSHWHFSCLA_WIN + 1 : i + 1], 0.0)))
        if sv <= SIG_FLOOR:
            vconc[i] = 1.0 / float(QCSHWHFSCLA_WIN)
            continue
        h = 0.0
        for j in range(QCSHWHFSCLA_WIN):
            w = max(float(vol[i - QCSHWHFSCLA_WIN + 1 + j]), 0.0) / sv
            h += w * w
        vconc[i] = h
    mask_v = np.isfinite(Hser) & np.isfinite(vconc) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_v)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs VCONC samples")
    if float(np.max(np.abs(Hser[mask_v] - vconc[mask_v]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to VCONC")
    if float(np.mean(np.abs(Hser[mask_v] - vconc[mask_v]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from VCONC by >=1e-3 on synthetic")
    sign = np.zeros(n, dtype=np.float64)
    flip = np.zeros(n, dtype=np.float64)
    close_s = np.asarray(bars["close"], dtype=np.float64)
    for i in range(1, n):
        dlt = float(close_s[i] - close_s[i - 1])
        sign[i] = 1.0 if dlt > 0.0 else (-1.0 if dlt < 0.0 else 0.0)
    for i in range(2, n):
        if sign[i] != 0.0 and sign[i - 1] != 0.0 and sign[i] != sign[i - 1]:
            flip[i] = 1.0
    scr = np.full(n, np.nan, dtype=np.float64)
    for i in range(warm, n):
        scr[i] = float(np.mean(flip[i - QCSHWHFSCLA_WIN + 1 : i + 1]))
    mask_s = np.isfinite(Hser) & np.isfinite(scr) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_s)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs sign-change samples")
    if float(np.max(np.abs(Hser[mask_s] - scr[mask_s]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to close-sign-change rate")
    if float(np.mean(np.abs(Hser[mask_s] - scr[mask_s]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from close-sign-change rate by >=1e-3 on synthetic")
    rep = np.full(n, np.nan, dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    for i in range(warm, n):
        rng = 0.0
        for j in range(QCSHWHFSCLA_WIN):
            rng += max(float(high[i - QCSHWHFSCLA_WIN + 1 + j] - low[i - QCSHWHFSCLA_WIN + 1 + j]), 0.0)
        net = abs(float(close[i]) - float(close[i - QCSHWHFSCLA_WIN]))
        rep[i] = net / rng if rng > SIG_FLOOR else 0.0
    mask_r = np.isfinite(Hser) & np.isfinite(rep) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_r)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs REP samples")
    if float(np.max(np.abs(Hser[mask_r] - rep[mask_r]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to REP")
    if float(np.mean(np.abs(Hser[mask_r] - rep[mask_r]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from REP by >=1e-3 on synthetic")
    wick = np.full(n, np.nan, dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    wstep = np.zeros(n, dtype=np.float64)
    for i in range(n):
        span = float(high[i] - low[i])
        if span <= SIG_FLOOR:
            span = SIG_FLOOR
        up = float(high[i]) - max(float(open_[i]), float(close[i]))
        dn = min(float(open_[i]), float(close[i])) - float(low[i])
        wstep[i] = (up + dn) / span
    for i in range(warm, n):
        wick[i] = float(np.mean(wstep[i - QCSHWHFSCLA_WIN + 1 : i + 1]))
    mask_w = np.isfinite(Hser) & np.isfinite(wick) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_w)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs wick-share samples")
    if float(np.max(np.abs(Hser[mask_w] - wick[mask_w]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to wick share")
    if float(np.mean(np.abs(Hser[mask_w] - wick[mask_w]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from wick share by >=1e-3 on synthetic")
    qrre = quote_range_reentry_series(bars, win=QCSHWHFSCLA_WIN)
    mask_e = np.isfinite(Hser) & np.isfinite(qrre) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_e)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QRRE samples")
    if float(np.max(np.abs(Hser[mask_e] - qrre[mask_e]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QRRE")
    if float(np.mean(np.abs(Hser[mask_e] - qrre[mask_e]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QRRE by >=1e-3 on synthetic")
    from a6research.quote_oc_path_entropy_proxy_shock_htf_strats_v1 import (
        quote_oc_path_entropy_series,
    )
    qocp = quote_oc_path_entropy_series(bars, win=QCSHWHFSCLA_WIN)
    mask_p = np.isfinite(Hser) & np.isfinite(qocp) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_p)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QOCP samples")
    if float(np.max(np.abs(Hser[mask_p] - qocp[mask_p]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QOCP")
    if float(np.mean(np.abs(Hser[mask_p] - qocp[mask_p]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QOCP by >=1e-3 on synthetic")
    loc = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        span = float(bars["high"][i] - bars["low"][i])
        if span <= SIG_FLOOR:
            span = SIG_FLOOR
        loc[i] = (float(bars["close"][i]) - float(bars["low"][i])) / span
    cld = np.full(n, np.nan, dtype=np.float64)
    for i in range(warm, n):
        acc = 0.0
        for j in range(win := QCSHWHFSCLA_WIN):
            k = i - QCSHWHFSCLA_WIN + 1 + j
            if k <= 0 or not (np.isfinite(loc[k]) and np.isfinite(loc[k - 1])):
                continue
            acc += abs(float(loc[k]) - float(loc[k - 1]))
        cld[i] = acc / float(QCSHWHFSCLA_WIN)
    mask_l = np.isfinite(Hser) & np.isfinite(cld) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_l)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs close-location-drift samples")
    if float(np.max(np.abs(Hser[mask_l] - cld[mask_l]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to close-location drift")
    if float(np.mean(np.abs(Hser[mask_l] - cld[mask_l]))) < 0.20:
        raise RuntimeError("QCSHWHFSCLA must diverge from close-location drift by >=0.20 on synthetic")
    cld_corr = float(np.corrcoef(Hser[mask_l], cld[mask_l])[0, 1])
    # Correlation cut stays withdrawn. Standing neighbor gate is mean abs.
    mqd = np.full(n, np.nan, dtype=np.float64)
    mid = 0.5 * (np.asarray(bars["high"], dtype=np.float64) + np.asarray(bars["low"], dtype=np.float64))
    step_m = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        den = abs(float(mid[i - 1]))
        if den <= SIG_FLOOR:
            den = SIG_FLOOR
        step_m[i] = (float(mid[i]) - float(mid[i - 1])) / den
    for i in range(warm, n):
        mqd[i] = float(np.mean(step_m[i - QCSHWHFSCLA_WIN + 1 : i + 1]))
    mask_d = np.isfinite(Hser) & np.isfinite(mqd) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_d)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs MQD samples")
    if float(np.max(np.abs(Hser[mask_d] - mqd[mask_d]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to MQD")
    if float(np.mean(np.abs(Hser[mask_d] - mqd[mask_d]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from MQD by >=1e-3 on synthetic")
    qocmte = quote_oc_mid_touch_entropy_series(bars, win=QCSHWHFSCLA_WIN)
    mask_m = np.isfinite(Hser) & np.isfinite(qocmte) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_m)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QOCMTE samples")
    if float(np.max(np.abs(Hser[mask_m] - qocmte[mask_m]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QOCMTE")
    if float(np.mean(np.abs(Hser[mask_m] - qocmte[mask_m]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QOCMTE by >=1e-3 on synthetic")
    from a6research.quote_range_touch_entropy_proxy_shock_htf_strats_v1 import (
        quote_range_touch_entropy_series,
    )
    qrte = quote_range_touch_entropy_series(bars, win=QCSHWHFSCLA_WIN)
    mask_r = np.isfinite(Hser) & np.isfinite(qrte) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_r)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QRTE samples")
    if float(np.max(np.abs(Hser[mask_r] - qrte[mask_r]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QRTE")
    if float(np.mean(np.abs(Hser[mask_r] - qrte[mask_r]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QRTE by >=1e-3 on synthetic")
    qoate = quote_ohlc_average_touch_entropy_series(bars, win=QCSHWHFSCLA_WIN)
    mask_a = np.isfinite(Hser) & np.isfinite(qoate) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_a)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QOATE samples")
    if float(np.max(np.abs(Hser[mask_a] - qoate[mask_a]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QOATE")
    if float(np.mean(np.abs(Hser[mask_a] - qoate[mask_a]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QOATE by >=1e-3 on synthetic")
    qwote = quote_weighted_open_touch_entropy_series(bars, win=QCSHWHFSCLA_WIN)
    mask_o = np.isfinite(Hser) & np.isfinite(qwote) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_o)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QWOTE samples")
    if float(np.max(np.abs(Hser[mask_o] - qwote[mask_o]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QWOTE")
    if float(np.mean(np.abs(Hser[mask_o] - qwote[mask_o]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QWOTE by >=1e-3 on synthetic")
    qwcte = quote_weighted_close_touch_entropy_series(bars, win=QCSHWHFSCLA_WIN)
    mask_c = np.isfinite(Hser) & np.isfinite(qwcte) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_c)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QWCTE samples")
    if float(np.max(np.abs(Hser[mask_c] - qwcte[mask_c]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QWCTE")
    if float(np.mean(np.abs(Hser[mask_c] - qwcte[mask_c]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QWCTE by >=1e-3 on synthetic")
    qtte = quote_typical_touch_entropy_series(bars, win=QCSHWHFSCLA_WIN)
    mask_q = np.isfinite(Hser) & np.isfinite(qtte) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_q)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QTTE samples")
    if float(np.max(np.abs(Hser[mask_q] - qtte[mask_q]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QTTE")
    if float(np.mean(np.abs(Hser[mask_q] - qtte[mask_q]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QTTE by >=1e-3 on synthetic")
    qwte = quote_wick_touch_entropy_series(bars, win=QCSHWHFSCLA_WIN)
    mask_w = np.isfinite(Hser) & np.isfinite(qwte) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_w)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QWTE samples")
    if float(np.max(np.abs(Hser[mask_w] - qwte[mask_w]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QWTE")
    if float(np.mean(np.abs(Hser[mask_w] - qwte[mask_w]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QWTE by >=1e-3 on synthetic")
    qbte = quote_body_touch_entropy_series(bars, win=QCSHWHFSCLA_WIN)
    mask_b = np.isfinite(Hser) & np.isfinite(qbte) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_b)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QBTE samples")
    if float(np.max(np.abs(Hser[mask_b] - qbte[mask_b]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QBTE")
    if float(np.mean(np.abs(Hser[mask_b] - qbte[mask_b]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QBTE by >=1e-3 on synthetic")
    qmte = quote_mid_touch_entropy_series(bars, win=QCSHWHFSCLA_WIN)
    mask_t = np.isfinite(Hser) & np.isfinite(qmte) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask_t)) < 20:
        raise RuntimeError("need overlapping QCSHWHFSCLA vs QMTE samples")
    if float(np.max(np.abs(Hser[mask_t] - qmte[mask_t]))) < 1e-9:
        raise RuntimeError("QCSHWHFSCLA path must not be identical to QMTE")
    if float(np.mean(np.abs(Hser[mask_t] - qmte[mask_t]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QMTE by >=1e-3 on synthetic")
    qme = quote_microstructure_entropy_series(bars, win=QCSHWHFSCLA_WIN)
    mask_m = np.isfinite(Hser) & np.isfinite(qme) & (np.arange(n) >= warm)
    if float(np.mean(np.abs(Hser[mask_m] - qme[mask_m]))) < 1e-3:
        raise RuntimeError("QCSHWHFSCLA must diverge from QME by >=1e-3 on synthetic")
    if not is_qcshwhfscla_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |qcshwhfscla_z|>=Z_HI and level>=QCSHWHFSCLA_FLOOR")
    if is_qcshwhfscla_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny qcshwhfscla_level must not arm (floor gate)")
    if is_qcshwhfscla_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |qcshwhfscla_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(qcshwhfscla_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend qcshwhfscla_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend qcshwhfscla_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |qcshwhfscla_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(QCSHWHFSCLA_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("qcshwhfscla_floor must stay locked at 1e-5")
    if QCSHWHFSCLA_WIN != 24:
        raise RuntimeError("QCSHWHFSCLA_WIN must stay locked at 24")
    if MODE_NAMES != ("QcshwhfsclaFail", "QcshwhfsclaClear", "QcshwhfsclaBoth"):
        raise RuntimeError("modes must stay QcshwhfsclaFail/QcshwhfsclaClear/QcshwhfsclaBoth")



def strat_quote_close_step_half_window_half_fourth_sign_change_location_agree_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Qcshwhfscla Clear / Fail under |qcshwhfscla_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "QcshwhfsclaBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    qcshwhfscla_min = int(params.get("eom_min_bars") or qcshwhfscla_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    qcshwhfscla_floor = float(params.get("qcshwhfscla_floor", QCSHWHFSCLA_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if qcshwhfscla_min < 1:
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
    qcshwhfscla_z, qcshwhfscla_level = compute_qcshwhfscla_z_level(bars, look)

    def _safe_sim(entry_e: int, side: int, entry_px: float, stop_dist: float, take_dist: float):
        # Harden vs IndexError seen on BVOLC Both cells (short/edge bars).
        if side == 0 or entry_e < 0 or entry_e + 1 >= n:
            return None
        try:
            return _simulate_exits(
                bars,
                entry_e,
                side,
                entry_px,
                float(stop_dist),
                float(take_dist),
                time_stop,
                n - 1,
            )
        except (IndexError, ValueError):
            return None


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

    for e in range(start, max(start, n - 2)):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        iz = float(qcshwhfscla_z[e]) if np.isfinite(qcshwhfscla_z[e]) else float("nan")
        al = float(qcshwhfscla_level[e]) if np.isfinite(qcshwhfscla_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_qcshwhfscla_arm(iz, al, z_hi, qcshwhfscla_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= qcshwhfscla_min and d != 0 and np.isfinite(iz):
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

        if mode in ("QcshwhfsclaClear", "QcshwhfsclaBoth") and not collapse_pending:
            side = clear_confirm_side(iz, locked_z, locked_dir, ext_z)
            if side != 0:
                stop_dist = max(atr_mult * a, injected, 1e-12)
                take_dist = stop_dist * rr
                sim = _safe_sim(e, side, c, stop_dist, take_dist)
                if sim is None:
                    continue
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

        if mode in ("QcshwhfsclaFail", "QcshwhfsclaBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "QcshwhfsclaBoth":
                    side = fade_confirm_side(locked_dir)
                    if side != 0:
                        stop_dist = max(atr_mult * a, injected, 1e-12)
                        take_dist = stop_dist * rr
                        sim = _safe_sim(e, side, c, stop_dist, take_dist)
                        if sim is None:
                            continue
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

            if mode == "QcshwhfsclaFail" and collapse_pending:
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
                    sim = _safe_sim(e, side, c, stop_dist, take_dist)
                    if sim is None:
                        continue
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


def register_quote_close_step_half_window_half_fourth_sign_change_location_agree_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_quote_close_step_half_window_half_fourth_sign_change_location_agree_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"quote_close_step_half_window_half_fourth_sign_change_location_agree_proxy_shock_htf": strat_quote_close_step_half_window_half_fourth_sign_change_location_agree_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "QCSHWHFSCLA_FLOOR",
    "QCSHWHFSCLA_WIN",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "QCSHWHFSCLA_MIN_H1",
    "QCSHWHFSCLA_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "signed_volume_burst_series",
    "relative_volume_burst_series",
    "gap_vol_crosscorr_rho",
    "close_loc_vol_crosscorr_rho",
    "body_vol_crosscorr_rho",
    "wick_vol_crosscorr_rho",
    "range_vol_crosscorr_rho",
    "unsigned_range_abs_return_crosscorr_rho",
    "signed_range_return_crosscorr_rho",
    "mid_range_crosscorr_rho",
    "range_autocorr_rho",
    "return_autocorr_rho",
    "abs_return_autocorr_rho",
    "unsigned_volume_abs_return_crosscorr_rho",
    "volume_concentration_series",
    "volume_entropy_series",
    "tick_arrival_intensity_series",
    "trade_arrival_intensity_proxy_series",
    "quote_volatility_series",
    "mid_quote_jump_intensity_series",
    "midquote_drift_series",
    "trade_sign_autocorr_rho_simple",
    "lot_size_clustering_series",
    "lot_impact_series",
    "trade_size_cv_series",
    "effective_spread_change_series",
    "effective_spread_level_series",
    "quote_revision_asymmetry_series",
    "quote_revision_intensity_series",
    "cancel_replace_ratio_series",
    "cancel_to_trade_share_series",
    "quote_absolute_step_change_size_persistence_series",
    "quote_close_dominant_harmonic_share_series",
    "quote_close_dominant_bin_location_series",
    "quote_close_half_window_bin_agree_series",
    "quote_close_step_half_window_bin_agree_series",
    "quote_close_step_half_window_centroid_bin_agree_series",
    "quote_close_step_half_window_up_count_agree_series",
    "quote_close_step_half_window_largest_step_side_agree_series",
    "quote_close_step_half_window_displacement_sign_agree_series",
    "quote_close_step_half_window_last_step_size_agree_series",
    "quote_close_step_half_window_absolute_last_step_size_agree_series",
    "quote_close_step_half_window_tercile_agree_series",
    "quote_close_step_half_window_mid_size_agree_series",
    "quote_close_step_half_window_second_last_size_agree_series",
    "quote_close_step_half_window_last_two_absolute_size_agree_series",
    "quote_close_step_half_window_open_end_size_agree_series",
    "quote_close_step_half_window_fourth_last_size_agree_series",
    "quote_close_step_half_window_open_end_magnitude_agree_series",
    "quote_close_step_half_window_last_step_change_magnitude_agree_series",
    "quote_close_step_half_window_second_last_change_magnitude_agree_series",
    "quote_close_step_half_window_mid_change_magnitude_agree_series",
    "quote_close_step_half_window_mid_to_last_change_magnitude_agree_series",
    "quote_close_step_half_window_fourth_last_change_magnitude_agree_series",
    "quote_close_step_half_window_third_last_change_magnitude_agree_series",
    "quote_close_step_half_window_second_step_magnitude_agree_series",
    "quote_close_step_half_window_half_size_turn_count_agree_series",
    "quote_close_step_half_window_half_smallest_step_location_agree_series",
    "quote_close_step_half_window_half_second_smallest_step_location_agree_series",
    "quote_close_step_half_window_half_fourth_sign_change_location_agree_series",
    "quote_close_step_half_window_half_third_sign_change_location_agree_series",
    "quote_close_step_half_window_half_third_up_step_location_agree_series",
    "quote_close_step_half_window_half_second_down_step_location_agree_series",
    "quote_close_step_half_window_half_second_up_step_location_agree_series",
    "quote_close_step_half_window_half_down_step_span_agree_series",
    "quote_close_step_half_window_half_up_step_span_agree_series",
    "quote_close_step_half_window_half_first_up_step_location_agree_series",
    "quote_close_step_half_window_half_up_count_agree_series",
    "quote_close_step_half_window_half_sign_change_count_agree_series",
    "quote_close_step_half_window_half_fifth_smallest_step_location_agree_series",
    "quote_close_step_half_window_half_fourth_smallest_step_location_agree_series",
    "quote_close_step_half_window_half_third_smallest_step_location_agree_series",
    "quote_close_step_half_window_sign_change_agree_series",
    "quote_absolute_step_change_size_rise_share_series",
    "quote_range_expansion_giveback_series",
    "quote_range_expansion_follow_through_series",
    "quote_volume_rise_range_expansion_delay_series",
    "quote_post_range_peak_volume_share_series",
    "quote_close_direction_volume_gap_series",
    "quote_range_direction_volume_gap_series",
    "quote_volume_direction_range_gap_series",
    "quote_open_close_step_disagreement_series",
    "quote_close_in_prior_body_series",
    "quote_range_step_ratio_series",
    "quote_late_range_share_series",
    "quote_volume_rise_share_series",
    "quote_volume_peak_spacing_series",
    "quote_overlap_bar_volume_share_series",
    "quote_volume_recovery_bars_series",
    "quote_extreme_bar_volume_share_series",
    "quote_body_range_lag_corr_series",
    "quote_volume_hour_resultant_series",
    "quote_volume_skew_series",
    "quote_volume_per_range_series",
    "quote_body_range_disagreement_series",
    "quote_body_center_travel_series",
    "quote_range_reentry_series",
    "quote_oc_mid_touch_entropy_series",
    "quote_ohlc_average_touch_entropy_series",
    "quote_weighted_open_touch_entropy_series",
    "quote_weighted_close_touch_entropy_series",
    "quote_typical_touch_entropy_series",
    "quote_wick_touch_entropy_series",
    "quote_body_touch_entropy_series",
    "quote_mid_touch_entropy_series",
    "quote_open_touch_entropy_series",
    "quote_close_touch_entropy_series",
    "quote_range_touch_entropy_series",
    "quote_oc_path_entropy_series",
    "quote_hl_sequence_entropy_series",
    "quote_close_open_entropy_series",
    "quote_body_range_entropy_series",
    "quote_wick_asymmetry_entropy_series",
    "quote_range_position_entropy_series",
    "quote_side_hit_entropy_series",
    "quote_update_type_entropy_series",
    "quote_microstructure_entropy_series",
    "quote_gap_fill_asymmetry_series",
    "quote_staleness_skew_series",
    "opening_gap_session_series",
    "quote_age_dispersion_series",
    "quote_refresh_intensity_series",
    "quote_lifetime_skew_series",
    "quote_update_clustering_series",
    "quote_touch_asymmetry_series",
    "bid_ask_recovery_lag_series",
    "spread_recovery_skew_series",
    "quote_resilience_asymmetry_series",
    "mid_reversion_half_life_series",
    "meanrev_stat_z_series",
    "quote_flicker_rate_series",
    "cancel_burst_asymmetry_series",
    "quote_pull_intensity_series",
    "visible_depth_thinning_series",
    "hidden_liquidity_reveal_series",
    "resting_liquidity_skew_series",
    "queue_position_decay_series",
    "wick_imbalance_series",
    "depth_replenish_speed_series",
    "depth_replenish_rebound_series",
    "assert_quote_close_step_half_window_half_fourth_sign_change_location_agree_proxy_shock_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "set_lead_peer",
    "LEAD_PEER",
    "clear_panel_cache",
    "set_ref_bars",
    "set_panel_bars",
    "align_ref_closes",
    "align_ref_volumes",
    "align_ref_high",
    "align_ref_low",
    "quote_peer_volume_conditioned_return_series",
    "quote_cross_symbol_signed_flow_gap_series",
    "quote_cross_symbol_range_dominance_series",
    "quote_cross_symbol_range_step_agreement_series",
    "quote_volume_rise_range_contraction_share_series",
    "quote_cross_symbol_lead_series",
    "quote_cross_symbol_participation_share_series",
    "align_panel_closes",
    "log_returns",
    "rolling_mean",
    "rolling_median",
    "rolling_std",
    "rolling_sum",
    "rolling_zscore",
    "compute_qcshwhfscla_z_level",
    "is_qcshwhfscla_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_quote_close_step_half_window_half_fourth_sign_change_location_agree_proxy_shock_htf_runners",
    "strat_quote_close_step_half_window_half_fourth_sign_change_location_agree_proxy_shock_htf",
]
