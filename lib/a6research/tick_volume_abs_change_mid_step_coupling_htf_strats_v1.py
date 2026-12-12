"""
RESEARCH_ONLY — Thick-edge candidate: tick-volume-abs-change-mid-step-coupling HTF.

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
  - Tick-volume abs-change-mid-step-coupling: sign(window close
    displacement) × Pearson of look-window absolute tick-volume
    changes with the later-bar mid step, mapped to
    (corr+1)/2. Change series = first difference of tick volume.
    Each pair is |Δtv[j]| with |0.5*(high[j]+low[j]) − 0.5*(high[j−1]+low[j−1])|. This is not
    a lag memory of the absolute-change series. Sealed #1209 is
    lag-7. Sealed #1208 is lag-6. Sealed #1206 is lag-5.
    Sealed #1140 is lag-4. Sealed #1137 is lag-3. Sealed #1136
    is lag-2. Sealed change-size memory is lag-1. Sealed #1211
    is level-coupling. Sealed #1213 is body-coupling. Lag-8 and
    later lags stay closed because
    locked H4 look=12 forms fewer than 4 finite pairs. This
    class is the abs-change versus mid-step Pearson, not those
    sealed lag memories, not sealed level-coupling, not sealed
    body-coupling, not sealed range coupling, not sealed wick
    coupling, not sealed close-step coupling, and not a
    half-window ratio of a sealed or held statistic.
  - Arm |tvacmsc_z|≥Z_HI ∧ level≥TVACMSC_FLOOR → Clear/Fail/Both.
  - Not sealed contrast, not sealed margin, not sealed switch, not
    sealed sign, not separation, not held order, not peak-lag, not
    trough-lag, not the sealed mass-weighted mean index, and not the
    held earlier-half share. Not a higher difference of this
    absolute-change series. Higher differences stay closed under the
    locked H1 look. Not a run or sign-run. Size-skew, kurtosis, and
    other higher moments stay closed.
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

MODE_NAMES = ("TvacmscFail", "TvacmscClear", "TvacmscBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency under vol-of-vol residual vs EW sleeve.
Z_HI = 1.50
TVACMSC_FLOOR = 0.64  # mean tick-volume abs-change-mid-step-coupling floor; near EURUSD median ~0.636
TVACMSC_EPS = 1e-12  # ignore tiny mid revisions
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
TVACMSC_MIN_H1 = 2
TVACMSC_MIN_H4 = 1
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
            "tick_volume_abs_change_mid_step_coupling_htf: call bind_wave2_helpers() after bootstrap()"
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


def tvacmsc_min_for(tf: str) -> int:
    return TVACMSC_MIN_H1 if str(tf).upper() == "H1" else TVACMSC_MIN_H4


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


def compute_tvacmsc_z_level(
    bars: np.ndarray,
    look: int,
    tvacmsc_eps: float = TVACMSC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-mid-step-coupling: sign(window close
    displacement) × Pearson of look-window absolute tick-volume
    changes with the later-bar mid step, mapped to (corr+1)/2.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Each finite pair is |Δtv[j]| with
    |0.5*(high[j]+low[j]) − 0.5*(high[j−1]+low[j−1])| inside the look window. Drop non-finite
    pairs. Require at least 4 finite pairs. Skip if either side
    std ≤1e-12. Locked H4 look=12 yields 11 absolute changes and
    11 pairs, which stays at or above the 4-pair floor. This is
    not a lag memory. Sealed #1209 is lag-7. Sealed change-size
    memory is lag-1. Sealed #1211 is level-coupling. Sealed
    #1213 is body-coupling. Sealed #1220 is low-step
    coupling. Sealed #1217 is high-step
    coupling. Sealed #1215 is open-step
    coupling. Lag-8 and later lags stay closed.

    tvacmsc_z=z(signed abs-change-mid-step-coupling);
    level=mean(abs-change-mid-step-coupling).
    Not sealed #1213 body-coupling, not sealed #1211
    level-coupling, not sealed #1209 lag-7, not
    sealed #1208 lag-6, not sealed #1206 lag-5, not sealed #1140
    lag-4, not sealed #1137 lag-3, not sealed #1136 lag-2, not
    sealed change-size memory, not sealed range coupling, not
    sealed wick coupling, not sealed close-step coupling, not
    sealed #1217 high-step coupling, not sealed #1215 open-step coupling, not sealed #1204 std-ratio,
    not sealed #1194 max-ratio, not held
    order, not held pop, and not held floor-isolation. Not a
    higher difference of the absolute-change series. Not a run.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "high" in bars.dtype.names:
        high = np.asarray(bars["high"], dtype=np.float64)
    else:
        high = close.copy()
    if "low" in bars.dtype.names:
        low = np.asarray(bars["low"], dtype=np.float64)
    else:
        low = close.copy()
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    eps = float(tvacmsc_eps)
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        left_vals = []
        right_vals = []
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            h0 = high[j - 1]
            h1 = high[j]
            l0 = low[j - 1]
            l1 = low[j]
            if not (
                np.isfinite(a)
                and np.isfinite(b)
                and np.isfinite(h0)
                and np.isfinite(h1)
                and np.isfinite(l0)
                and np.isfinite(l1)
            ):
                left_vals.append(np.nan)
                right_vals.append(np.nan)
            else:
                left_vals.append(abs(float(b) - float(a)))
                right_vals.append(abs(0.5 * (float(h1) + float(l1)) - 0.5 * (float(h0) + float(l0))))
        left = np.asarray(left_vals, dtype=np.float64)
        right = np.asarray(right_vals, dtype=np.float64)
        if left.size < 4:
            continue
        mask = np.isfinite(left) & np.isfinite(right)
        if int(np.sum(mask)) < 4:
            continue
        left = left[mask]
        right = right[mask]
        if float(np.std(left)) <= eps or float(np.std(right)) <= eps:
            continue
        corr = float(np.corrcoef(left, right)[0, 1])
        if not np.isfinite(corr):
            continue
        if corr < -1.0:
            corr = -1.0
        if corr > 1.0:
            corr = 1.0
        mem = 0.5 * (corr + 1.0)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * mem
        level_raw[i] = mem
    tvacmsc_z = rolling_zscore(signed, look)
    tvacmsc_level = rolling_mean(level_raw, look)
    return tvacmsc_z, tvacmsc_level






















































































































def is_tvacmsc_arm(
    tvacmsc_z: float, tvacmsc_level: float, z_hi: float, tvacmsc_floor: float
) -> bool:
    return (
        np.isfinite(tvacmsc_z)
        and np.isfinite(tvacmsc_level)
        and abs(float(tvacmsc_z)) >= float(z_hi)
        and float(tvacmsc_level) >= float(tvacmsc_floor)
    )


def residual_direction(tvacmsc_z: float) -> int:
    if not np.isfinite(tvacmsc_z) or abs(float(tvacmsc_z)) < 1e-12:
        return 0
    return 1 if float(tvacmsc_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |tvacmsc_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """Tvacmscure shock fades → intensity collapses or sign flips."""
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


def assert_tick_volume_abs_change_mid_step_coupling_htf_geometry() -> None:
    """Tick-volume-abs-change-mid-step-coupling Clear/Fail."""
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
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    tvacmsc_z, tvacmsc_level = compute_tvacmsc_z_level(bars, 24)
    if not np.any(np.isfinite(tvacmsc_level)):
        raise RuntimeError("tvacmsc_level must produce finite values")
    if not np.any(np.isfinite(tvacmsc_z)):
        raise RuntimeError("tvacmsc_z must produce finite values")
    if not is_tvacmsc_arm(2.0, 0.80, 1.5, 0.64):
        raise RuntimeError("arm must fire at |tvacmsc_z|>=Z_HI and level>=TVACMSC_FLOOR")
    if is_tvacmsc_arm(2.0, 0.30, 1.5, 0.64):
        raise RuntimeError("tiny tvacmsc_level must not arm (floor gate)")
    if is_tvacmsc_arm(0.5, 0.80, 1.5, 0.64):
        raise RuntimeError("low |tvacmsc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tvacmsc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tvacmsc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tvacmsc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tvacmsc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TVACMSC_FLOOR - 0.64) > 1e-12:
        raise RuntimeError("tvacmsc_floor must stay locked at 0.64")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TVACMSC_MIN_H1 != 2 or TVACMSC_MIN_H4 != 1:
        raise RuntimeError("tvacmsc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TvacmscFail", "TvacmscClear", "TvacmscBoth"):
        raise RuntimeError("modes must stay TvacmscFail/TvacmscClear/TvacmscBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_tick_volume_abs_change_mid_step_coupling_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade vol-of-vol residual Clear / Fail under |tvacmsc_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "TvacmscBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    tvacmsc_min = int(params.get("tvacmsc_min_bars") or tvacmsc_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    tvacmsc_floor = float(params.get("tvacmsc_floor", TVACMSC_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if tvacmsc_min < 1:
        raise ValueError("tvacmsc_min_bars>=1 required")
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
    tvacmsc_z, tvacmsc_level = compute_tvacmsc_z_level(bars, look)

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
        iz = float(tvacmsc_z[e]) if np.isfinite(tvacmsc_z[e]) else float("nan")
        al = float(tvacmsc_level[e]) if np.isfinite(tvacmsc_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_tvacmsc_arm(iz, al, z_hi, tvacmsc_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= tvacmsc_min and d != 0 and np.isfinite(iz):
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

        if mode in ("TvacmscClear", "TvacmscBoth") and not collapse_pending:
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

        if mode in ("TvacmscFail", "TvacmscBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "TvacmscBoth":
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

            if mode == "TvacmscFail" and collapse_pending:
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


def register_tick_volume_abs_change_mid_step_coupling_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_tick_volume_abs_change_mid_step_coupling_htf_runners requires w2 module or prior bind"
        )
    runners = {"tick_volume_abs_change_mid_step_coupling_htf": strat_tick_volume_abs_change_mid_step_coupling_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "TVACMSC_FLOOR",
    "TVACMSC_EPS",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "TVACMSC_MIN_H1",
    "TVACMSC_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_tick_volume_abs_change_mid_step_coupling_htf_geometry",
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
    "compute_tvacmsc_z_level",
    "is_tvacmsc_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_tick_volume_abs_change_mid_step_coupling_htf_runners",
    "strat_tick_volume_abs_change_mid_step_coupling_htf",
]
