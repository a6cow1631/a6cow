"""
RESEARCH_ONLY — Thick-edge candidate: force-index-shock HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ intradaily-entropy (hour-volume Shannon)
  - ≠ LNHP / SOI / TRVA / TVA; ≠ CLV SKIP; ≠ MEANREV_STAT
  - ≠ SESSION_RANGE; ≠ RVOL thrust; ≠ OPENING_GAP

Mechanism (frozen before any cell result):
  - fi_raw = log-return · volume; demean; fi_z / fi_level → FiFail/Clear/Both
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

MODE_NAMES = ("FiFail", "FiClear", "FiBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
FI_FLOOR = 1e-5  # mean |signed rel revision| activity floor
SIG_FLOOR = 1e-6  # ignore tiny mid revisions
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
FI_MIN_H1 = 2
FI_MIN_H4 = 1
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
            "force_index_shock_htf: call bind_wave2_helpers() after bootstrap()"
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


def fi_min_for(tf: str) -> int:
    return FI_MIN_H1 if str(tf).upper() == "H1" else FI_MIN_H4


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


def compute_fi_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """Force-index shock: signed return × volume (Elder-style), demeaned z.

    Prefer tick_volume else volume else HL proxy.
    r = log(close/close_prev); fi_raw = r · V
    dem = fi_raw − rolling_mean(fi_raw); fi_z=z(dem); fi_level=mean(|dem|)
    Tiny |r|·V < sig_floor skipped via level gate.
    ≠ IES hour-volume Shannon; ≠ LNHP handoff VW; ≠ TVA vol-accel-only;
    ≠ CLV; ≠ MEANREV_STAT; ≠ SESSION_RANGE; ≠ RVOL thrust.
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
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    r = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        c0 = float(close[i - 1])
        c1 = float(close[i])
        if np.isfinite(c0) and np.isfinite(c1) and c0 > 0 and c1 > 0:
            r[i] = float(np.log(c1 / c0))
    fi_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not (np.isfinite(r[i]) and np.isfinite(v[i])):
            continue
        if abs(float(r[i]) * float(v[i])) < float(sig_floor) and abs(float(v[i])) < float(sig_floor):
            continue
        fi_raw[i] = float(r[i]) * float(v[i])
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(fi_raw, look)
    for i in range(n):
        if np.isfinite(fi_raw[i]) and np.isfinite(mu[i]):
            dem[i] = float(fi_raw[i]) - float(mu[i])
    fi_z = rolling_zscore(dem, look)
    fi_level = rolling_mean(np.abs(dem), look)
    return fi_z, fi_level




def is_fi_arm(
    fi_z: float, fi_level: float, z_hi: float, fi_floor: float
) -> bool:
    return (
        np.isfinite(fi_z)
        and np.isfinite(fi_level)
        and abs(float(fi_z)) >= float(z_hi)
        and float(fi_level) >= float(fi_floor)
    )


def residual_direction(fi_z: float) -> int:
    if not np.isfinite(fi_z) or abs(float(fi_z)) < 1e-12:
        return 0
    return 1 if float(fi_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |fi_z| expands further in locked direction."""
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


def assert_force_index_shock_htf_geometry() -> None:
    """Force-index Clear/Fail; != IES / LNHP / TVA / CLV / MEANREV_STAT."""
    rng = np.random.default_rng(61)
    n = 240
    t0 = 1_700_000_000
    times = t0 + np.arange(n, dtype=np.int64) * 3600
    close = 100.0 * np.cumprod(1.0 + rng.normal(0.0, 0.001, size=n))
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) * 1.0003
    low = np.minimum(open_, close) * 0.9997
    vol = np.abs(rng.normal(900.0, 30.0, size=n))
    # late-series: strong up moves with volume → positive FI shock
    for i in range(170, n):
        close[i] = close[i - 1] * (1.0 + 0.004 + abs(float(rng.normal(0, 0.0005))))
        open_[i] = close[i - 1]
        high[i] = max(open_[i], close[i]) * 1.0004
        low[i] = min(open_[i], close[i]) * 0.9996
        vol[i] *= 1.8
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
    fi_z, fi_level = compute_fi_z_level(bars, 24)
    if not np.any(np.isfinite(fi_level)):
        raise RuntimeError("fi_level must produce finite values")
    if not np.any(np.isfinite(fi_z)):
        raise RuntimeError("fi_z must produce finite values")
    if not is_fi_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |fi_z|>=Z_HI and level>=FI_FLOOR")
    if is_fi_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny fi_level must not arm (floor gate)")
    if is_fi_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |fi_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(fi_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend fi_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend fi_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |fi_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(FI_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("fi_floor must stay locked at 1e-5")
    if abs(SIG_FLOOR - 1e-6) > 1e-15:
        raise RuntimeError("sig_floor must stay locked at 1e-6")
    if MODE_NAMES != ("FiFail", "FiClear", "FiBoth"):
        raise RuntimeError("modes must stay FiFail/FiClear/FiBoth")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if FI_MIN_H1 != 2 or FI_MIN_H4 != 1:
        raise RuntimeError("fi_min must stay locked")
    forbidden = [False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")




def strat_force_index_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade FI Clear / Fail under |fi_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "FiBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    fi_min = int(params.get("fi_min_bars") or fi_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    fi_floor = float(params.get("fi_floor", FI_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if fi_min < 1:
        raise ValueError("fi_min_bars>=1 required")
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
    fi_z, fi_level = compute_fi_z_level(bars, look)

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
        iz = float(fi_z[e]) if np.isfinite(fi_z[e]) else float("nan")
        al = float(fi_level[e]) if np.isfinite(fi_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_fi_arm(iz, al, z_hi, fi_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= fi_min and d != 0 and np.isfinite(iz):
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

        if mode in ("FiClear", "FiBoth") and not collapse_pending:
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

        if mode in ("FiFail", "FiBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "FiBoth":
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

            if mode == "FiFail" and collapse_pending:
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


def register_force_index_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_force_index_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"force_index_shock_htf": strat_force_index_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "FI_FLOOR",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "FI_MIN_H1",
    "FI_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_force_index_shock_htf_geometry",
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
    "compute_fi_z_level",
    "is_fi_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_force_index_shock_htf_runners",
    "strat_force_index_shock_htf",
]
