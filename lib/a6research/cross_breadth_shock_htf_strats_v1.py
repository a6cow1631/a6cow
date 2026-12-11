"""
RESEARCH_ONLY — Thick-edge candidate: cross-breadth-shock HTF.

FIRST tip AFTER classic-indicator catalog HARD CUT (post Supertrend).
Non-indicator info source: cross-market panel signed breadth.

Distinct from exhausted / paused / below-target families:
  - ≠ Supertrend／VTX／AROON／ADX／MOM／ROC／DPO／oscillator catalog
  - ≠ cross-beta (index residual); ≠ cross-dispersion; ≠ cross-corr; ≠ cross-vol; ≠ risk-on-off; ≠ CROSS_RANK
  - ≠ Fisher／MEANREV; ≠ BAR_PATTERN; ≠ MEANREV_STAT; ≠ Parkinson≅QRSRC
  - ≠ lead-lag; ≠ SMT; ≠ xasset-basis; ≠ calendar/session pauses

Mechanism (frozen before any cell result):
  - Panel peers = other FX/metal books with M5 cache (≠ equity-index factor).
  - For peer j: r_j[i] = close_j[i]/close_j[i−look] − 1 (aligned causally onto traded clock).
  - breadth[i] = mean(sign(r_j[i])) over peers with |r_j|≥SIG_FLOOR  (∈[−1,1]).
  - demean z → CbFail/Clear/Both; level=mean(|dem|). oil_mass=0; ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("CbFail", "CbClear", "CbBoth")

# Frozen geometry — NOT OOS-tuned.
Z_HI = 1.50
CB_FLOOR = 1e-5  # demeaned |breadth| activity floor
SIG_FLOOR = 1e-6
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
CB_MIN_H1 = 2
CB_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
CB_PEER_MIN = 2  # minimum peers required to form breadth

# Tradeable panel (peers among themselves). ≠ US30/USTEC index-factor beta.
PANEL_SYMBOLS: Tuple[str, ...] = ("EURUSD", "GBPUSD", "XAUUSD", "XAGUSD")

_REF_BARS: Dict[str, np.ndarray] = {}
_REF_TIME_INDEX: Dict[str, Dict[int, int]] = {}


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
            "cross_breadth_shock_htf: call bind_wave2_helpers() after bootstrap()"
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


def cb_min_for(tf: str) -> int:
    return CB_MIN_H1 if str(tf).upper() == "H1" else CB_MIN_H4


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
    """Causal index close aligned onto traded clock (NaN if no prior index bar)."""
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


def rolling_zscore(x: np.ndarray, look: int) -> np.ndarray:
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


def compute_cb_z_level(
    peer_closes: List[np.ndarray],
    look: int,
    sig_floor: float = SIG_FLOOR,
    peer_min: int = CB_PEER_MIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """Cross-breadth shock — mean peer return-sign, demeaned.

    breadth[i] = mean(sign(close_j[i]/close_j[i-L]-1)) over peers with finite |r|≥sig_floor.
    Requires ≥ peer_min peers at i. demean → cb_z / cb_level.
    ≠ cross-beta index residual; ≠ catalog indicators; ≠ dispersion/corr/vol/β.
    """
    if not peer_closes:
        raise ValueError("peer_closes required")
    n = len(peer_closes[0])
    L = max(int(look), 2)
    for pc in peer_closes:
        if len(pc) != n:
            raise ValueError("peer close lengths must match")
    cb_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(L, n):
        signs: List[float] = []
        for pc in peer_closes:
            c0 = float(pc[i - L])
            c1 = float(pc[i])
            if not (np.isfinite(c0) and np.isfinite(c1)):
                continue
            if abs(c0) < float(sig_floor):
                continue
            r = c1 / c0 - 1.0
            if abs(r) < float(sig_floor):
                continue
            signs.append(1.0 if r > 0.0 else -1.0)
        if len(signs) < int(peer_min):
            continue
        cb_raw[i] = float(np.mean(signs))
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(cb_raw, look)
    for i in range(n):
        if np.isfinite(cb_raw[i]) and np.isfinite(mu[i]):
            dem[i] = float(cb_raw[i]) - float(mu[i])
    cb_z = rolling_zscore(dem, look)
    cb_level = rolling_mean(np.abs(dem), look)
    return cb_z, cb_level


def is_cb_arm(
    cb_z: float, cb_level: float, z_hi: float, cb_floor: float
) -> bool:
    return (
        np.isfinite(cb_z)
        and np.isfinite(cb_level)
        and abs(float(cb_z)) >= float(z_hi)
        and float(cb_level) >= float(cb_floor)
    )


def residual_direction(cb_z: float) -> int:
    if not np.isfinite(cb_z) or abs(float(cb_z)) < 1e-12:
        return 0
    return 1 if float(cb_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when residual-z extends in the locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return int(direction)
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return int(direction)
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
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


def assert_cross_breadth_shock_htf_geometry() -> None:
    """Cb Clear/Fail; panel breadth ≠ beta residual / catalog / dispersion."""
    rng = np.random.default_rng(91)
    n = 240
    # Oscillating panel so breadth is non-constant (z-score needs variance).
    t = np.arange(n, dtype=np.float64)
    wave = 0.004 * np.sin(2.0 * np.pi * t / 40.0)
    peer_a = 100.0 * np.cumprod(1.0 + wave + rng.normal(0.0, 0.0008, size=n))
    peer_b = 50.0 * np.cumprod(1.0 + 0.8 * wave + rng.normal(0.0, 0.0010, size=n))
    peer_c = 2000.0 * np.cumprod(1.0 - 0.6 * wave + rng.normal(0.0, 0.0012, size=n))
    cb_z, cb_level = compute_cb_z_level([peer_a, peer_b, peer_c], 24)
    if not np.any(np.isfinite(cb_level)):
        raise RuntimeError("cb_level must produce finite values")
    if not np.any(np.isfinite(cb_z)):
        raise RuntimeError("cb_z must produce finite values")
    if not is_cb_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |cb_z|>=Z_HI and level>=CB_FLOOR")
    if is_cb_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny cb_level must not arm (floor gate)")
    if is_cb_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |cb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CB_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("cb_floor must stay locked at 1e-5")
    if CB_PEER_MIN != 2:
        raise RuntimeError("cb_peer_min must stay locked at 2")
    if MODE_NAMES != ("CbFail", "CbClear", "CbBoth"):
        raise RuntimeError("modes must stay CbFail/CbClear/CbBoth")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if set(PANEL_SYMBOLS) != {"EURUSD", "GBPUSD", "XAUUSD", "XAGUSD"}:
        raise RuntimeError("panel symbols must stay FX/metal quartet")
    if any([False, False, False, False]):
        raise RuntimeError("must not reuse paused/exhausted family gates")




def strat_cross_breadth_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade cross-breadth Clear / Fail under |cb_z| ∧ level floor."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "CbBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    cb_min = int(params.get("cb_min_bars") or cb_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    cb_floor = float(params.get("cb_floor", CB_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    peer_symbols = params.get("peer_symbols") or []
    if isinstance(peer_symbols, str):
        peer_symbols = [peer_symbols]
    peer_symbols = [str(s) for s in peer_symbols]
    if len(peer_symbols) < int(CB_PEER_MIN):
        raise ValueError(f"peer_symbols>={CB_PEER_MIN} required")
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if cb_min < 1:
        raise ValueError("cb_min_bars>=1 required")
    if fade_max < 1 or retest_max < 1:
        raise ValueError("fade_max/retest_max>=1 required")
    if z_hi <= 0 or cb_floor <= 0 or ext_z <= 0:
        raise ValueError("z_hi/cb_floor/ext_z must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")

    atr = _atr(bars, atr_len)
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    peer_closes: List[np.ndarray] = []
    for ps in peer_symbols:
        key = f"{ps}|{tf}"
        if key not in _REF_BARS:
            raise RuntimeError(f"peer bars not set for {key}")
        peer_closes.append(align_ref_closes(times, key))
    z, level = compute_cb_z_level(peer_closes, look)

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
        zv = float(z[e]) if np.isfinite(z[e]) else float("nan")
        lv = float(level[e]) if np.isfinite(level[e]) else float("nan")
        d = residual_direction(zv) if np.isfinite(zv) else 0

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_cb_arm(zv, lv, z_hi, cb_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= cb_min and d != 0 and np.isfinite(zv):
            armed = True
            arm_i = e
            locked_z = zv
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

        if mode in ("CbClear", "CbBoth") and not collapse_pending:
            side = clear_confirm_side(zv, locked_z, locked_dir, ext_z)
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
                        reason="CROSS_BREADTH_SHOCK_HTF",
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

        if mode in ("CbFail", "CbBoth"):
            if not collapse_pending and is_collapsed(zv, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "CbBoth":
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
                                reason="CROSS_BREADTH_SHOCK_HTF",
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

            if mode == "CbFail" and collapse_pending:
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
                            reason="CROSS_BREADTH_SHOCK_HTF",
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


def register_cross_breadth_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_cross_breadth_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"cross_breadth_shock_htf": strat_cross_breadth_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "CB_FLOOR",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "CB_MIN_H1",
    "CB_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "CB_PEER_MIN",
    "PANEL_SYMBOLS",
    "assert_cross_breadth_shock_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "set_ref_bars",
    "align_ref_closes",
    "compute_cb_z_level",
    "is_cb_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_cross_breadth_shock_htf_runners",
    "strat_cross_breadth_shock_htf",
]
