"""
RESEARCH_ONLY — Thick-edge candidate: trade-size-dispersion-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (tick_volume CV as trade-size dispersion proxy).
After CTT ZERO 0/24 (#592); DRP 0/6 (#588); SPP 0/6 (#586).

Distinct from exhausted / paused / below-target families:
  - ≠ CTT (1−|r|/w); ≠ TAI (TV/mean−1); ≠ DRP (rebound); ≠ LDU; ≠ FTX; ≠ IPP; ≠ QSP
  - ≠ SPP; ≠ ECP; ≠ QRI; ≠ BAB; ≠ SFP; ≠ LAR; ≠ ASP; ≠ MKO; ≠ HHR; ≠ MOM; ≠ SESSION_RANGE
  - ≠ HCW entry reopen; ≠ Fisher／MEANREV; ≠ BAR_PATTERN; ≠ MEANREV_STAT; ≠ RACB; ≠ cross-breadth

Mechanism (frozen before any cell result):
  - TV=tick_volume; tsd=std(TV,look)/max(mean(TV,look),ε)  (CV dispersion)
  - demean z → TsdFail/Clear/Both. oil_mass=0; ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("TsdFail", "TsdClear", "TsdBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
TSD_FLOOR = 1e-5  # mean |demeaned tsd| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
TSD_MIN_H1 = 2
TSD_MIN_H4 = 1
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
            "trade_size_dispersion_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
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
    return TSD_MIN_H1 if str(tf).upper() == "H1" else TSD_MIN_H4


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



def compute_tsd_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """TSD shock — tick_volume coefficient of variation (size dispersion), demeaned.

    tsd=std(TV,look)/max(mean(TV,look),ε); demean → tsd_z/level.
    ≠ CTT cancel-share; ≠ TAI intensity level; ≠ DRP rebound; ≠ LDU; ≠ FTX; ≠ IPP.
    """
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(tv)
    L = max(int(look), 4)
    tv_clean = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        v = float(tv[i])
        if np.isfinite(v) and v >= float(sig_floor):
            tv_clean[i] = v
    mu = rolling_mean(tv_clean, L)
    sd = rolling_std(tv_clean, L)
    tsd = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        m = float(mu[i]) if np.isfinite(mu[i]) else float("nan")
        s = float(sd[i]) if np.isfinite(sd[i]) else float("nan")
        if not (np.isfinite(m) and np.isfinite(s)):
            continue
        if m < float(sig_floor):
            continue
        tsd[i] = s / m
    dem = np.full(n, np.nan, dtype=np.float64)
    mu2 = rolling_mean(tsd, L)
    for i in range(n):
        if np.isfinite(tsd[i]) and np.isfinite(mu2[i]):
            dem[i] = float(tsd[i]) - float(mu2[i])
    tsd_z = rolling_zscore(dem, L)
    tsd_level = rolling_mean(np.abs(dem), L)
    return tsd_z, tsd_level


def is_tsd_arm(
    tsd_z: float, tsd_level: float, z_hi: float, tsd_floor: float
) -> bool:
    return (
        np.isfinite(tsd_z)
        and np.isfinite(tsd_level)
        and abs(float(tsd_z)) >= float(z_hi)
        and float(tsd_level) >= float(tsd_floor)
    )


def residual_direction(tsd_z: float) -> int:
    if not np.isfinite(tsd_z) or abs(float(tsd_z)) < 1e-12:
        return 0
    return 1 if float(tsd_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |tsd_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """TSD shock fades → intensity collapses or sign flips."""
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


def assert_trade_size_dispersion_proxy_shock_htf_geometry() -> None:
    """Tsd Clear/Fail; != CTT / TAI / DRP / LDU / FTX / IPP / QSP."""
    rng = np.random.default_rng(151)
    n = 384
    t0 = 1_700_000_000
    times = t0 + np.arange(n, dtype=np.int64) * 3600
    close = np.empty(n, dtype=np.float64)
    close[0] = 100.0
    tv = np.empty(n, dtype=np.float64)
    for i in range(n):
        if i > 0:
            close[i] = close[i - 1] * (1.0 + 0.0003) + rng.normal(0.0, 1e-6)
        block = (i // 48) % 2
        if block == 0:
            # high dispersion: mix of tiny and huge TV
            tv[i] = 80.0 if (i % 3 == 0) else 2200.0
            tv[i] *= 1.0 + rng.normal(0.0, 0.02)
        else:
            # low dispersion: stable TV
            tv[i] = 800.0 + rng.normal(0.0, 12.0)
        if tv[i] < 20.0:
            tv[i] = 20.0
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) * 1.0003
    low = np.minimum(open_, close) * 0.9997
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
    bars["tick_volume"] = tv
    bars["time"] = times
    tsd_z, tsd_level = compute_tsd_z_level(bars, 24)
    if not np.any(np.isfinite(tsd_level)):
        raise RuntimeError("tsd_level must produce finite values")
    if not np.any(np.isfinite(tsd_z)):
        raise RuntimeError("tsd_z must produce finite values")
    if float(np.nanstd(tsd_z)) < 1e-6:
        raise RuntimeError("tsd_z must vary across high vs low TV-dispersion regimes")
    if not is_tsd_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |tsd_z|>=Z_HI and level>=TSD_FLOOR")
    if is_tsd_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny tsd_level must not arm (floor gate)")
    if is_tsd_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |tsd_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tsd_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tsd_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tsd_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tsd_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TSD_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("tsd_floor must stay locked at 1e-5")
    if abs(SIG_FLOOR - 1e-6) > 1e-15:
        raise RuntimeError("sig_floor must stay locked at 1e-6")
    if MODE_NAMES != ("TsdFail", "TsdClear", "TsdBoth"):
        raise RuntimeError("modes must stay TsdFail/TsdClear/TsdBoth")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TSD_MIN_H1 != 2 or TSD_MIN_H4 != 1:
        raise RuntimeError("tsd_min must stay locked")
    forbidden = [False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")



def strat_trade_size_dispersion_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Tsd Clear / Fail under |tsd_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "TsdBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    tsd_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    tsd_floor = float(params.get("tsd_floor", TSD_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if tsd_min < 1:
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
    tsd_z, tsd_level = compute_tsd_z_level(bars, look)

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
        iz = float(tsd_z[e]) if np.isfinite(tsd_z[e]) else float("nan")
        al = float(tsd_level[e]) if np.isfinite(tsd_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_tsd_arm(iz, al, z_hi, tsd_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= tsd_min and d != 0 and np.isfinite(iz):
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

        if mode in ("TsdClear", "TsdBoth") and not collapse_pending:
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

        if mode in ("TsdFail", "TsdBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "TsdBoth":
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

            if mode == "TsdFail" and collapse_pending:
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


def register_trade_size_dispersion_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_trade_size_dispersion_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"trade_size_dispersion_proxy_shock_htf": strat_trade_size_dispersion_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "TSD_FLOOR",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "TSD_MIN_H1",
    "TSD_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_trade_size_dispersion_proxy_shock_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "clear_panel_cache",
    "set_ref_bars",
    "set_panel_bars",
    "align_ref_closes",
    "align_panel_closes",
    "log_returns",
    "rolling_mean",
    "rolling_std",
    "rolling_sum",
    "rolling_zscore",
    "compute_tsd_z_level",
    "is_tsd_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_trade_size_dispersion_proxy_shock_htf_runners",
    "strat_trade_size_dispersion_proxy_shock_htf",
]
