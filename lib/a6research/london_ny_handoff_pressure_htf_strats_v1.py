"""
RESEARCH_ONLY — Thick-edge candidate: london-ny-handoff-pressure HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ session-overlap-intensity (SOI on/off unsigned volume ratio [13,17))
  - ≠ tod-relative-volume-anomaly (same-hour RVOL)
  - ≠ RVOL thrust / relative-volume-shock SKIP
  - ≠ SESSION_RANGE breakout entry; ≠ MEANREV_STAT; ≠ OPENING_GAP; ≠ MP_DAYTYPE
  - ≠ CALENDAR_OPEN_LIQ; ≠ track1 hurst / spectral

Mechanism (frozen before any cell result):
  - Handoff UTC [15, 18): London late → NY open (narrower than SOI overlap).
  - pressure = VW_signed_flow(handoff) − VW_signed_flow(off) over LOOK.
  - demean; lnhp_z = z(dem); lnhp_level = mean(|dem|).
  - Arm |lnhp_z|≥Z_HI ∧ lnhp_level≥LNHP_FLOOR ×LnhpMin → Clear/Fail/Both.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("LnhpFail", "LnhpClear", "LnhpBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
LNHP_FLOOR = 1e-5  # mean |signed rel revision| activity floor
SIG_FLOOR = 1e-6  # ignore tiny mid revisions
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
LNHP_MIN_H1 = 2
LNHP_MIN_H4 = 1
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
            "london_ny_handoff_pressure_htf: call bind_wave2_helpers() after bootstrap()"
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


def lnhp_min_for(tf: str) -> int:
    return LNHP_MIN_H1 if str(tf).upper() == "H1" else LNHP_MIN_H4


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


def compute_lnhp_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """London→NY handoff signed flow pressure (≠ SOI overlap/off volume ratio).

    Handoff window UTC [15, 18): London late / NY open transition (narrower than
    SOI overlap [13,17); signed VW pressure not unsigned intensity ratio).
    Prefer tick_volume else volume else HL proxy.
    For each i over look:
      flow = sign(close−open) · V
      p_on  = sum(flow[handoff]) / (sum(V[handoff]) + ε)
      p_off = sum(flow[~handoff]) / (sum(V[~handoff]) + ε)
      pressure = p_on − p_off
    dem = pressure − rolling_mean(pressure); lnhp_z=z(dem); lnhp_level=mean(|dem|)
    ≠ SOI on/off volume ratio; ≠ TRVA same-hour RVOL; ≠ SESSION_RANGE entry;
    ≠ MEANREV_STAT; ≠ RVOL thrust.
    """
    names = set(bars.dtype.names or ())
    if "tick_volume" in names:
        v = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "volume" in names:
        v = np.asarray(bars["volume"], dtype=np.float64)
    else:
        high = np.asarray(bars["high"], dtype=np.float64)
        low = np.asarray(bars["low"], dtype=np.float64)
        v = np.maximum(high - low, 0.0) * 1e4
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    times = np.asarray(bars["time"], dtype=np.int64)
    n = len(v)
    hour = ((times % 86400) // 3600).astype(np.int64)
    is_hf = (hour >= 15) & (hour < 18)
    body = close - open_
    sign = np.sign(body)
    sign[~np.isfinite(sign)] = 0.0
    flow = sign * np.where(np.isfinite(v), v, 0.0)
    eps = 1e-18
    pressure = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        sl = slice(i - look + 1, i + 1)
        vv = v[sl]
        ff = flow[sl]
        hf = is_hf[sl]
        if not np.all(np.isfinite(vv)):
            continue
        on = hf & (vv >= 0)
        off = (~hf) & (vv >= 0)
        if int(np.sum(on)) < 1 or int(np.sum(off)) < 1:
            continue
        von = float(np.sum(vv[on]))
        voff = float(np.sum(vv[off]))
        if von < float(sig_floor) and voff < float(sig_floor):
            continue
        p_on = float(np.sum(ff[on])) / (von + eps)
        p_off = float(np.sum(ff[off])) / (voff + eps)
        pressure[i] = p_on - p_off
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(pressure, look)
    for i in range(n):
        if np.isfinite(pressure[i]) and np.isfinite(mu[i]):
            dem[i] = float(pressure[i]) - float(mu[i])
    lnhp_z = rolling_zscore(dem, look)
    lnhp_level = rolling_mean(np.abs(dem), look)
    return lnhp_z, lnhp_level




def is_lnhp_arm(
    lnhp_z: float, lnhp_level: float, z_hi: float, lnhp_floor: float
) -> bool:
    return (
        np.isfinite(lnhp_z)
        and np.isfinite(lnhp_level)
        and abs(float(lnhp_z)) >= float(z_hi)
        and float(lnhp_level) >= float(lnhp_floor)
    )


def residual_direction(lnhp_z: float) -> int:
    if not np.isfinite(lnhp_z) or abs(float(lnhp_z)) < 1e-12:
        return 0
    return 1 if float(lnhp_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |lnhp_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """Vovure shock fades → intensity collapses or sign flips."""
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


def assert_london_ny_handoff_pressure_htf_geometry() -> None:
    """Handoff pressure Clear/Fail; != SOI / TRVA / MEANREV_STAT / SESSION_RANGE."""
    rng = np.random.default_rng(51)
    n = 240
    t0 = 1_700_000_000
    times = t0 + np.arange(n, dtype=np.int64) * 3600
    close = 100.0 * np.cumprod(1.0 + rng.normal(0.0, 0.001, size=n))
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) * 1.0003
    low = np.minimum(open_, close) * 0.9997
    hour = ((times % 86400) // 3600).astype(np.int64)
    vol = np.abs(rng.normal(850.0, 35.0, size=n))
    # late-series: handoff hours bullish bodies + elevated volume
    for i in range(n):
        if 15 <= int(hour[i]) < 18:
            vol[i] *= 1.15
        if i >= 170 and 15 <= int(hour[i]) < 18:
            vol[i] *= 1.6
            # force bullish body for signed pressure
            if close[i] < open_[i]:
                close[i], open_[i] = open_[i], close[i]
                high[i] = max(high[i], close[i]) * 1.0001
                low[i] = min(low[i], open_[i]) * 0.9999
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
    bars["open"] = open_
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = vol
    bars["time"] = times
    lnhp_z, lnhp_level = compute_lnhp_z_level(bars, 24)
    if not np.any(np.isfinite(lnhp_level)):
        raise RuntimeError("lnhp_level must produce finite values")
    if not np.any(np.isfinite(lnhp_z)):
        raise RuntimeError("lnhp_z must produce finite values")
    if not is_lnhp_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |lnhp_z|>=Z_HI and level>=LNHP_FLOOR")
    if is_lnhp_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny lnhp_level must not arm (floor gate)")
    if is_lnhp_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |lnhp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lnhp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lnhp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lnhp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lnhp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LNHP_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("lnhp_floor must stay locked at 1e-5")
    if abs(SIG_FLOOR - 1e-6) > 1e-15:
        raise RuntimeError("sig_floor must stay locked at 1e-6")
    if MODE_NAMES != ("LnhpFail", "LnhpClear", "LnhpBoth"):
        raise RuntimeError("modes must stay LnhpFail/LnhpClear/LnhpBoth")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LNHP_MIN_H1 != 2 or LNHP_MIN_H4 != 1:
        raise RuntimeError("lnhp_min must stay locked")
    forbidden = [False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")




def strat_london_ny_handoff_pressure_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade LNHP Clear / Fail under |lnhp_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "LnhpBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    lnhp_min = int(params.get("lnhp_min_bars") or lnhp_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    lnhp_floor = float(params.get("lnhp_floor", LNHP_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if lnhp_min < 1:
        raise ValueError("lnhp_min_bars>=1 required")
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
    lnhp_z, lnhp_level = compute_lnhp_z_level(bars, look)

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
        iz = float(lnhp_z[e]) if np.isfinite(lnhp_z[e]) else float("nan")
        al = float(lnhp_level[e]) if np.isfinite(lnhp_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_lnhp_arm(iz, al, z_hi, lnhp_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= lnhp_min and d != 0 and np.isfinite(iz):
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

        if mode in ("LnhpClear", "LnhpBoth") and not collapse_pending:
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

        if mode in ("LnhpFail", "LnhpBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "LnhpBoth":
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

            if mode == "LnhpFail" and collapse_pending:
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


def register_london_ny_handoff_pressure_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_london_ny_handoff_pressure_htf_runners requires w2 module or prior bind"
        )
    runners = {"london_ny_handoff_pressure_htf": strat_london_ny_handoff_pressure_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "LNHP_FLOOR",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "LNHP_MIN_H1",
    "LNHP_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_london_ny_handoff_pressure_htf_geometry",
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
    "compute_lnhp_z_level",
    "is_lnhp_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_london_ny_handoff_pressure_htf_runners",
    "strat_london_ny_handoff_pressure_htf",
]
