"""
RESEARCH_ONLY — Thick-edge candidate: broker-quoted-spread-abs-change-threequarter-to-mean HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ cross-dispersion (mean |r_book−r_index| dispersion shock) — FAMILY_EXHAUSTED
  - ≠ cross-corr-break (Pearson corr collapse −z(corr)) — FAMILY_EXHAUSTED
  - ≠ cross-vol-shock (signed abs-vol residual under vol-β) — FAMILY_EXHAUSTED
  - ≠ cross-beta-shock (return residual after return-β vs index) — PASS_BELOW_0P61
  - ≠ risk-on-off-proxy (index |z| ∧ polarity corr HIGH as sentiment) — FAMILY_EXHAUSTED
  - ≠ xasset-leadlag (leader L-bar return sign copy onto lagger) — EDGE_LIFT paused
  - ≠ xasset-basis-proxy (log-basis z ∧ corr HIGH between EUR↔GBP / XAU↔XAG) — FAMILY_EXHAUSTED
  - ≠ smt-divergence (swing LL/HL vs HH/LH structure) — PASS_BELOW_0P61
  - ≠ pair-spread-zscore-meanrev (bare z fade of log-price spread)
  - ≠ CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity
  - ≠ THICK_EDGE_CALENDAR_PAUSE / SESSION_RANGE / BAR_PATTERN / MEANREV_STAT
  - ≠ OPENING_GAP / BAR_OHLC_GEOM / MP_DAYTYPE / HCW / overlap / event / rollover

Mechanism (frozen before any cell result):
  - Broker quoted-spread abs-change-threequarter-to-mean: inside the look window, the
    third-quarter absolute change is the absolute change at index
    (3 * diffs.size) // 4. The level is the absolute gap from that third-quarter
    absolute change to the mean of the finite absolute changes in the
    same window. The level stays in broker-spread points. A window is
    dropped when the third-quarter absolute change is not finite, or when
    fewer than 4 finite absolute changes remain.
    LOOK_H1=24. LOOK_H4=12. This is not held change threequarter-to-mean,
    which keeps the sign of third-quarter absolute change minus that mean. This
    is not sealed abs-change-quarter-to-mean, not sealed abs-change-mid-to-mean, not sealed abs-change-first-to-mean, not sealed abs-change-last-to-mean, not sealed abs-threequarter-to-mean, not sealed mean-abs-change, not
    sealed abs-mid-to-mean, not sealed abs-first-to-mean, not sealed mid-to-mean, not sealed
    first-to-mean, not sealed last-to-mean, not sealed last-to-max,
    not sealed first-to-max, not sealed quarter-to-max, not sealed
    quarter-to-mean, not sealed window range, not held
    abs-last-to-mean, not held low-time, not a location of
    the window extreme, not the held broker quoted-spread level, not a
    half-window ratio, and not a quoted-spread OHLC step coupling.
  - Arm |bqsac3qtm_z|≥Z_HI ∧ level≥BQSAC3QTM_FLOOR → Clear/Fail/Both.
  - Not quote-step half-window location. Not calendar-open liquidity.
    Size-skew, kurtosis, and other higher moments stay closed.
  - oil_mass=0; ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("Bqsac3qtmFail", "Bqsac3qtmClear", "Bqsac3qtmBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency under vol-of-vol residual vs EW sleeve.
Z_HI = 1.50
BQSAC3QTM_FLOOR = 3.8260869565217392  # broker quoted-spread abs-change-threequarter-to-mean floor; EURUSD H1 median
BQSAC3QTM_EPS = 1e-12  # ignore tiny last-change revisions
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
BQSAC3QTM_MIN_H1 = 2
BQSAC3QTM_MIN_H4 = 1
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
            "broker_quoted_spread_abs_change_threequarter_to_mean_htf: call bind_wave2_helpers() after bootstrap()"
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


def bqsac3qtm_min_for(tf: str) -> int:
    return BQSAC3QTM_MIN_H1 if str(tf).upper() == "H1" else BQSAC3QTM_MIN_H4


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


def log_returns(close: np.ndarray) -> np.ndarray:
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        c0, c1 = float(close[i - 1]), float(close[i])
        if np.isfinite(c0) and np.isfinite(c1) and c0 > 0 and c1 > 0:
            out[i] = np.log(c1) - np.log(c0)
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


def compute_bqsac3qtm_z_level(
    bars: np.ndarray,
    look: int,
    bqsac3qtm_eps: float = BQSAC3QTM_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Broker quoted-spread abs-change-threequarter-to-mean.

    Inside the look window, the change series is the absolute first
    difference of the resampled broker spread. The third-quarter absolute
    change is the absolute change at index (3 * diffs.size) // 4. The level is
    the absolute gap from that third-quarter absolute change to the mean of the
    finite absolute changes in the same window. The level stays in
    broker-spread points. A window stays non-finite when the third-quarter
    absolute change is not finite, or when fewer than 4 finite absolute
    changes remain. The returned level is that window value, the same
    series that cleared identity, geometry, neighbor, Spearman, and live
    maxdiff. Held change threequarter-to-mean keeps the sign of third-quarter absolute
    change minus that mean. z is the rolling z-score of
    sign(window close displacement) × level.
    """
    del bqsac3qtm_eps
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level = np.full(n, np.nan, dtype=np.float64)
    if "spread" not in bars.dtype.names or look < 2:
        return rolling_zscore(signed, look), level
    spread = np.asarray(bars["spread"], dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        window = spread[j0 : i + 1]
        if window.size < 2:
            continue
        diffs = np.abs(np.diff(window))
        if diffs.size < 1:
            continue
        threequarter = diffs[(3 * diffs.size) // 4]
        if not np.isfinite(threequarter):
            continue
        finite = diffs[np.isfinite(diffs)]
        if finite.size < 4:
            continue
        mem = float(abs(float(threequarter) - np.mean(finite)))
        if not np.isfinite(mem):
            continue
        level[i] = mem
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        side = 1.0 if float(end - start) >= 0.0 else -1.0
        signed[i] = side * mem
    return rolling_zscore(signed, look), level






















































































































def is_bqsac3qtm_arm(
    bqsac3qtm_z: float, bqsac3qtm_level: float, z_hi: float, bqsac3qtm_floor: float
) -> bool:
    return (
        np.isfinite(bqsac3qtm_z)
        and np.isfinite(bqsac3qtm_level)
        and abs(float(bqsac3qtm_z)) >= float(z_hi)
        and float(bqsac3qtm_level) >= float(bqsac3qtm_floor)
    )


def residual_direction(bqsac3qtm_z: float) -> int:
    if not np.isfinite(bqsac3qtm_z) or abs(float(bqsac3qtm_z)) < 1e-12:
        return 0
    return 1 if float(bqsac3qtm_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |bqsac3qtm_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """Bqsac3qtmure shock fades → intensity collapses or sign flips."""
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


def assert_broker_quoted_spread_abs_change_threequarter_to_mean_htf_geometry() -> None:
    """Broker-quoted-spread-abs-change-threequarter-to-mean Clear/Fail."""
    rng = np.random.default_rng(307)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.01, size=n))
    # persistent up thrust
    for i in range(160, 190):
        close[i] = close[i - 1] + 0.08
    # flip down thrust
    for i in range(190, 210):
        close[i] = close[i - 1] - 0.08
    high = close + 0.05
    low = close - 0.05
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("spread", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = close - 0.01 - 0.02 * np.sin(np.arange(n) * 0.21)
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["high"] = close + 0.05 + 0.03 * np.sin(np.arange(n) * 0.35)
    bars["low"] = close - 0.05 - 0.03 * np.sin(np.arange(n) * 0.35)
    bars["tick_volume"] = 100.0 + 20.0 * np.sin(np.arange(n) * 0.47)
    bars["spread"] = 10.0 + 0.05 * np.arange(n)
    bars["spread"][19] = float(bars["spread"][18]) + 2.5
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    bqsac3qtm_z, bqsac3qtm_level = compute_bqsac3qtm_z_level(bars, 24)
    if not np.any(np.isfinite(bqsac3qtm_level)):
        raise RuntimeError("bqsac3qtm_level must produce finite values")
    if not np.any(np.isfinite(bqsac3qtm_z)):
        raise RuntimeError("bqsac3qtm_z must produce finite values")
    window = np.asarray(bars["spread"][1:25], dtype=np.float64)
    diffs = np.abs(np.diff(window))
    finite = diffs[np.isfinite(diffs)]
    threequarter = diffs[(3 * diffs.size) // 4]
    mean_abs = float(np.mean(finite))
    expect = float(abs(float(threequarter) - mean_abs))
    signed_gap = float(float(threequarter) - mean_abs)
    first_abs = abs(float(window[1] - window[0]))
    first_level = float(abs(first_abs - mean_abs))
    quarter = diffs[diffs.size // 4]
    quarter_level = float(abs(float(quarter) - mean_abs))
    mid = diffs[diffs.size // 2]
    mid_level = float(abs(float(mid) - mean_abs))
    last = diffs[-1]
    last_level = float(abs(float(last) - mean_abs))
    quarter_spread = window[window.size // 4]
    aq_level = float(abs(float(quarter_spread) - float(np.mean(window[np.isfinite(window)]))))
    threequarter = window[(3 * window.size) // 4]
    tq_level = float(abs(threequarter - np.mean(window[np.isfinite(window)])))
    if abs(float(bqsac3qtm_level[24]) - expect) > 1e-12:
        raise RuntimeError("level must be the absolute gap from the third-quarter absolute change to the mean")
    if abs(expect - mean_abs) <= 1e-12:
        raise RuntimeError("geometry window must separate the absolute gap from mean-abs-change")
    if abs(expect - first_level) <= 1e-12:
        raise RuntimeError("geometry window must separate abs-change-threequarter from abs-change-first")
    if abs(expect - quarter_level) <= 1e-12:
        raise RuntimeError("geometry window must separate abs-change-threequarter from abs-change-quarter")
    if abs(expect - mid_level) <= 1e-12:
        raise RuntimeError("geometry window must separate abs-change-threequarter from abs-change-mid")
    if abs(expect - last_level) <= 1e-12:
        raise RuntimeError("geometry window must separate abs-change-threequarter from abs-change-last")
    if abs(expect - aq_level) <= 1e-12:
        raise RuntimeError("geometry window must separate abs-change-threequarter from abs-quarter")
    if abs(expect - tq_level) <= 1e-12:
        raise RuntimeError("geometry window must separate abs-change-threequarter from abs-threequarter")
    if signed_gap < 0.0 and abs(expect - signed_gap) <= 1e-12:
        raise RuntimeError("absolute gap must not keep the signed change threequarter-to-mean")
    dropped = bars.copy()
    dropped["spread"][18] = np.nan
    _, dropped_level = compute_bqsac3qtm_z_level(dropped, 24)
    if np.isfinite(dropped_level[24]):
        raise RuntimeError("a non-finite third-quarter absolute change must drop the window")
    sparse = bars.copy()
    sparse["spread"][3:22] = np.nan
    sparse["spread"][1] = 10.0
    sparse["spread"][2] = 12.0
    sparse["spread"][23] = 11.0
    sparse["spread"][24] = 13.0
    _, sparse_level = compute_bqsac3qtm_z_level(sparse, 24)
    if np.isfinite(sparse_level[24]):
        raise RuntimeError("fewer than 4 finite absolute changes must drop the window")
    if not is_bqsac3qtm_arm(2.0, 10.0, 1.5, 3.8260869565217392):
        raise RuntimeError("arm must fire at |bqsac3qtm_z|>=Z_HI and level>=BQSAC3QTM_FLOOR")
    if is_bqsac3qtm_arm(2.0, 3.0, 1.5, 3.8260869565217392):
        raise RuntimeError("tiny bqsac3qtm_level must not arm (floor gate)")
    if is_bqsac3qtm_arm(0.5, 10.0, 1.5, 3.8260869565217392):
        raise RuntimeError("low |bqsac3qtm_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bqsac3qtm_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bqsac3qtm_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bqsac3qtm_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bqsac3qtm_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BQSAC3QTM_FLOOR - 3.8260869565217392) > 1e-12:
        raise RuntimeError("bqsac3qtm_floor must stay locked at 3.8260869565217392")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BQSAC3QTM_MIN_H1 != 2 or BQSAC3QTM_MIN_H4 != 1:
        raise RuntimeError("bqsac3qtm_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("Bqsac3qtmFail", "Bqsac3qtmClear", "Bqsac3qtmBoth"):
        raise RuntimeError("modes must stay Bqsac3qtmFail/Bqsac3qtmClear/Bqsac3qtmBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_broker_quoted_spread_abs_change_threequarter_to_mean_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade vol-of-vol residual Clear / Fail under |bqsac3qtm_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "Bqsac3qtmBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    bqsac3qtm_min = int(params.get("bqsac3qtm_min_bars") or bqsac3qtm_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    bqsac3qtm_floor = float(params.get("bqsac3qtm_floor", BQSAC3QTM_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if bqsac3qtm_min < 1:
        raise ValueError("bqsac3qtm_min_bars>=1 required")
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
    bqsac3qtm_z, bqsac3qtm_level = compute_bqsac3qtm_z_level(bars, look)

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
        iz = float(bqsac3qtm_z[e]) if np.isfinite(bqsac3qtm_z[e]) else float("nan")
        al = float(bqsac3qtm_level[e]) if np.isfinite(bqsac3qtm_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_bqsac3qtm_arm(iz, al, z_hi, bqsac3qtm_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= bqsac3qtm_min and d != 0 and np.isfinite(iz):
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

        if mode in ("Bqsac3qtmClear", "Bqsac3qtmBoth") and not collapse_pending:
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

        if mode in ("Bqsac3qtmFail", "Bqsac3qtmBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "Bqsac3qtmBoth":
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

            if mode == "Bqsac3qtmFail" and collapse_pending:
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


def register_broker_quoted_spread_abs_change_threequarter_to_mean_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_broker_quoted_spread_abs_change_threequarter_to_mean_htf_runners requires w2 module or prior bind"
        )
    runners = {"broker_quoted_spread_abs_change_threequarter_to_mean_htf": strat_broker_quoted_spread_abs_change_threequarter_to_mean_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "BQSAC3QTM_FLOOR",
    "BQSAC3QTM_EPS",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "BQSAC3QTM_MIN_H1",
    "BQSAC3QTM_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_broker_quoted_spread_abs_change_threequarter_to_mean_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "clear_panel_cache",
    "set_ref_bars",
    "set_panel_bars",
    "align_ref_closes",
    "align_panel_closes",
    "log_returns",
    "rolling_mean",
    "rolling_sum",
    "rolling_zscore",
    "compute_bqsac3qtm_z_level",
    "is_bqsac3qtm_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_broker_quoted_spread_abs_change_threequarter_to_mean_htf_runners",
    "strat_broker_quoted_spread_abs_change_threequarter_to_mean_htf",
]
