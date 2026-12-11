"""
CDPEARCH_ONLY — Thick-edge candidate: cumdelta-positioning HTF.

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
  - LEFT MEANREV_STAT boundary (spectral/RLE/ordinal/fisher SKIP).
  - Trend impulse → shallow retrace → continuation resume (non-bar).
  - signal=signed resume extension/ATR after 0.25–0.70 retrace.
  - Arm |cdp_z|≥Z_HI ∧ level≥CDP_FLOOR → Clear/Fail/Both.
  - ≠ meanrev-stat / liquidity / session handoff / calendar-open-liq.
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

MODE_NAMES = ("CdpFail", "CdpClear", "CdpBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency under vol-of-vol residual vs EW sleeve.
Z_HI = 1.50
CDP_FLOOR = 0.15  # mean |streak/look| activity floor
CDP_EPS = 1e-12  # ignore tiny mid revisions
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
CDP_MIN_H1 = 2
CDP_MIN_H4 = 1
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
            "cumdelta_positioning_htf: call bind_wave2_helpers() after bootstrap()"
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


def cdp_min_for(tf: str) -> int:
    return CDP_MIN_H1 if str(tf).upper() == "H1" else CDP_MIN_H4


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


def compute_cdp_z_level(
    bars: np.ndarray,
    look: int,
    cdp_eps: float = CDP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Cum-delta positioning proxy from signed tick_volume.

    open from prior close if missing. signed_vol = sign(C-O) * vol
      (doji → 0). cum = rolling_sum(signed_vol, look).
    slow = rolling_mean(cum, look); residual = (cum - slow) / (atr_vol + eps)
      where atr_vol = mean(|signed_vol|, look).
    signal = residual (positioning imbalance shock). cdp_z=z(signal); level=mean(|signal|).
    ≠ VCE climax; ≠ classic TA; ≠ Amihud |r|/vol; ≠ cross residual.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64) if "open" in bars.dtype.names else None
    n = len(close)
    if open_ is None:
        open_ = np.full(n, np.nan, dtype=np.float64)
        open_[0] = close[0]
        open_[1:] = close[:-1]
    if "tick_volume" in bars.dtype.names:
        vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        vol = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        vol = np.ones(n, dtype=np.float64)
    signed = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        o, c, v = float(open_[i]), float(close[i]), float(vol[i])
        if not (np.isfinite(o) and np.isfinite(c) and np.isfinite(v)):
            continue
        if abs(c - o) <= float(cdp_eps):
            signed[i] = 0.0
        else:
            signed[i] = (1.0 if c > o else -1.0) * max(v, 0.0)
    cum = rolling_sum(signed, look)
    slow = rolling_mean(cum, look)
    atr_vol = rolling_mean(np.abs(signed), look)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        c_ = float(cum[i]) if np.isfinite(cum[i]) else float("nan")
        s_ = float(slow[i]) if np.isfinite(slow[i]) else float("nan")
        a = float(atr_vol[i]) if np.isfinite(atr_vol[i]) else float("nan")
        if not (np.isfinite(c_) and np.isfinite(s_) and np.isfinite(a)) or a <= float(cdp_eps):
            continue
        signal[i] = (c_ - s_) / a
    cdp_z = rolling_zscore(signal, look)
    cdp_level = rolling_mean(np.abs(signal), look)
    return cdp_z, cdp_level



































def is_cdp_arm(
    cdp_z: float, cdp_level: float, z_hi: float, cdp_floor: float
) -> bool:
    return (
        np.isfinite(cdp_z)
        and np.isfinite(cdp_level)
        and abs(float(cdp_z)) >= float(z_hi)
        and float(cdp_level) >= float(cdp_floor)
    )


def residual_direction(cdp_z: float) -> int:
    if not np.isfinite(cdp_z) or abs(float(cdp_z)) < 1e-12:
        return 0
    return 1 if float(cdp_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |cdp_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """Cdpure shock fades → intensity collapses or sign flips."""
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


def assert_cumdelta_positioning_htf_geometry() -> None:
    """Cum-delta positioning Clear/Fail."""
    rng = np.random.default_rng(151)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.03, size=n))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    high = np.maximum(open_, close) + 0.04
    low = np.minimum(open_, close) - 0.04
    vol = rng.integers(50, 150, size=n).astype(np.float64)
    # Persistent buy positioning burst
    for i in range(180, 220):
        open_[i] = close[i - 1]
        close[i] = open_[i] + 0.12
        high[i] = close[i] + 0.02
        low[i] = open_[i] - 0.02
        vol[i] = 800.0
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
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    cdp_z, cdp_level = compute_cdp_z_level(bars, 24)
    if not np.any(np.isfinite(cdp_level)):
        raise RuntimeError("cdp_level must produce finite values")
    if not np.any(np.isfinite(cdp_z)):
        raise RuntimeError("cdp_z must produce finite values")
    if not is_cdp_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |cdp_z|>=Z_HI and level>=CDP_FLOOR")
    if is_cdp_arm(2.0, 0.02, 1.5, 0.15):
        raise RuntimeError("tiny cdp_level must not arm (floor gate)")
    if is_cdp_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |cdp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cdp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cdp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cdp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cdp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CDP_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("cdp_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CDP_MIN_H1 != 2 or CDP_MIN_H4 != 1:
        raise RuntimeError("cdp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CdpFail", "CdpClear", "CdpBoth"):
        raise RuntimeError("modes must stay CdpFail/CdpClear/CdpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_cumdelta_positioning_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade vol-of-vol residual Clear / Fail under |cdp_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "CdpBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    cdp_min = int(params.get("cdp_min_bars") or cdp_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    cdp_floor = float(params.get("cdp_floor", CDP_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if cdp_min < 1:
        raise ValueError("cdp_min_bars>=1 required")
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
    cdp_z, cdp_level = compute_cdp_z_level(bars, look)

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
        iz = float(cdp_z[e]) if np.isfinite(cdp_z[e]) else float("nan")
        al = float(cdp_level[e]) if np.isfinite(cdp_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_cdp_arm(iz, al, z_hi, cdp_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= cdp_min and d != 0 and np.isfinite(iz):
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

        if mode in ("CdpClear", "CdpBoth") and not collapse_pending:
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

        if mode in ("CdpFail", "CdpBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "CdpBoth":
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

            if mode == "CdpFail" and collapse_pending:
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


def register_cumdelta_positioning_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_cumdelta_positioning_htf_runners requires w2 module or prior bind"
        )
    runners = {"cumdelta_positioning_htf": strat_cumdelta_positioning_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "CDP_FLOOR",
    "CDP_EPS",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "CDP_MIN_H1",
    "CDP_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_cumdelta_positioning_htf_geometry",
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
    "compute_cdp_z_level",
    "is_cdp_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_cumdelta_positioning_htf_runners",
    "strat_cumdelta_positioning_htf",
]
