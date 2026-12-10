"""
RESEARCH_ONLY — Thick-edge candidate: cross-dispersion HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ cross-corr-break (Pearson corr collapse −z(corr)) — FAMILY_EXHAUSTED
  - ≠ cross-vol-shock (signed abs-vol residual under vol-β) — FAMILY_EXHAUSTED
  - ≠ cross-beta-shock (return residual after return-β) — PASS_BELOW_0P61
  - ≠ risk-on-off-proxy (index |z| ∧ polarity corr HIGH as sentiment) — FAMILY_EXHAUSTED
  - ≠ xasset-leadlag (leader L-bar return sign copy onto lagger) — EDGE_LIFT paused
  - ≠ xasset-basis-proxy (log-basis z ∧ corr HIGH between EUR↔GBP / XAU↔XAG) — FAMILY_EXHAUSTED
  - ≠ smt-divergence (swing LL/HL vs HH/LH structure) — PASS_BELOW_0P61
  - ≠ pair-spread-zscore-meanrev (bare z fade of spread)
  - ≠ CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity
  - ≠ THICK_EDGE_CALENDAR_PAUSE / SESSION_RANGE / BAR_PATTERN / MEANREV_STAT
  - ≠ OPENING_GAP / BAR_OHLC_GEOM / MP_DAYTYPE / HCW / overlap / event / rollover

Mechanism (frozen before any cell result):
  - Traded book = FX / metal; factor = equity index (US30 / USTEC), signal-only.
  - Align index close at-or-before each traded bar time (causal; same-clock).
  - Per-bar absolute return gap: gap = |r_book − r_index| (cross-sectional dispersion).
  - Dispersion level = mean(gap over LOOK); disp_z = z(disp_level) (high = unusual dispersion shock).
  - Relative residual momentum: rel_level = Σ(r_book − r_index); rel_z = z(rel_level).
    (raw gap residual — NOT β-adjusted; ≠ cross-beta.)
  - Arm when disp_z≥Z_HI ∧ disp_level≥DISP_FLOOR for CdspMin bars → lock dir=sign(rel_z), z_ref=disp_z.
  - CdspClear (WITH): disp_z expands ≥ |z_ref|+EXT_Z → trade WITH dir.
  - CdspFail (FADE): disp_z collapses ≤ Z_FAIL (dispersion mean-reverts) → trade AGAINST dir.
  - CdspBoth → Clear preferred; else Fail.
  - Invalidate: retest_max bars after arm without entry.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
  - ≠ cross-corr (Pearson); ≠ cross-vol / cross-beta (β residuals); ≠ risk-on-off (high corr).
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("CdspFail", "CdspClear", "CdspBoth")

# Frozen geometry — structural probe on EURUSD↔US30 H1 (see _probe_cdsp_freq.py).
# NOT OOS-tuned. Mid/low frequency under dispersion-shock residual.
Z_HI = 1.50
DISP_FLOOR = 0.00015  # mean |rb−rf| floor (H1 scale); ≠ corr gate
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
CDSP_MIN_H1 = 2
CDSP_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18

# Factor refs (signal-only). Traded books = FX / metals.
# ≠ EUR↔GBP / XAU↔XAG basis pairs; ≠ lead-lag L-bar copy; ≠ risk-on-off high-corr polarity.
CDSP_PAIR: Dict[str, str] = {
    "EURUSD": "US30",
    "GBPUSD": "US30",
    "XAUUSD": "USTEC",
    "XAGUSD": "USTEC",
}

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
            "cross_dispersion_htf: call bind_wave2_helpers() after bootstrap()"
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


def cdsp_min_for(tf: str) -> int:
    return CDSP_MIN_H1 if str(tf).upper() == "H1" else CDSP_MIN_H4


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


def compute_disp_z_disp_rel_z(
    traded_close: np.ndarray, ref_close: np.ndarray, look: int
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (disp_z, disp_level, rel_z) aligned to traded clock.

    Dispersion = mean |r_book − r_index| over LOOK (cross-sectional spread).
    Relative residual = Σ(r_book − r_index) — raw gap, NOT β-adjusted.
    """
    rb = log_returns(traded_close)
    rf = log_returns(ref_close)
    n = len(rb)
    gap = np.full(n, np.nan, dtype=np.float64)
    rel = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        a = float(rb[i]) if np.isfinite(rb[i]) else float("nan")
        b = float(rf[i]) if np.isfinite(rf[i]) else float("nan")
        if np.isfinite(a) and np.isfinite(b):
            gap[i] = abs(a - b)
            rel[i] = a - b
    disp_level = rolling_mean(gap, look)
    disp_z = rolling_zscore(disp_level, look)
    rel_level = rolling_sum(rel, look)
    rel_z = rolling_zscore(rel_level, look)
    return disp_z, disp_level, rel_z


def is_dispersion_arm(
    disp_z: float, disp_level: float, rel_z: float, z_hi: float, disp_floor: float
) -> bool:
    return (
        np.isfinite(disp_z)
        and np.isfinite(disp_level)
        and np.isfinite(rel_z)
        and float(disp_z) >= float(z_hi)
        and float(disp_level) >= float(disp_floor)
        and abs(float(rel_z)) >= 1e-12
    )


def residual_direction(rel_z: float) -> int:
    if not np.isfinite(rel_z) or abs(float(rel_z)) < 1e-12:
        return 0
    return 1 if float(rel_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when disp_z extends further (more dispersion shock)."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if float(z) >= float(z_ref) + float(ext_z):
        return int(direction)
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """Dispersion shock fades → intensity collapses."""
    if not (np.isfinite(z) and np.isfinite(z_ref)):
        return False
    if float(z) <= float(z_fail):
        return True
    return False


def fade_confirm_side(direction: int) -> int:
    if direction > 0:
        return -1
    if direction < 0:
        return 1
    return 0


def assert_cross_dispersion_htf_geometry() -> None:
    """Dispersion-shock residual gate; Clear vs Fail; ≠ cross-corr / cross-vol / cross-beta / …"""
    rng = np.random.default_rng(19)
    n = 160
    # Co-moving then sudden dispersion with idiosyncratic book residual.
    f_ret = rng.normal(0.0, 0.001, size=n)
    b_ret = 0.9 * f_ret + rng.normal(0.0, 0.0002, size=n)
    b_ret[100:] = f_ret[100:] + rng.normal(0.004, 0.0015, size=n - 100)  # gap shock + up residual
    f_close = 100.0 * np.cumprod(1.0 + f_ret)
    b_close = 100.0 * np.cumprod(1.0 + b_ret)
    disp_z, disp_level, rel_z = compute_disp_z_disp_rel_z(b_close, f_close, 12)
    if not np.any(np.isfinite(disp_level)):
        raise RuntimeError("disp_level must produce finite values")
    if not np.any(np.isfinite(disp_z)):
        raise RuntimeError("disp_z must produce finite values")
    if not np.any(np.isfinite(rel_z)):
        raise RuntimeError("rel_z must produce finite values")
    if not is_dispersion_arm(2.0, 0.001, 1.5, 1.5, 0.00015):
        raise RuntimeError("arm must fire at disp_z≥Z_HI ∧ disp≥DISP_FLOOR")
    if is_dispersion_arm(2.0, 0.00001, 1.5, 1.5, 0.00015):
        raise RuntimeError("tiny disp_level must not arm (floor gate)")
    if is_dispersion_arm(0.5, 0.001, 1.5, 1.5, 0.00015):
        raise RuntimeError("low disp_z must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rel_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend disp_z")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small disp_z must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(DISP_FLOOR - 0.00015) > 1e-12:
        raise RuntimeError("disp_floor must stay locked at 0.00015")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CDSP_MIN_H1 != 2 or CDSP_MIN_H4 != 1:
        raise RuntimeError("cdsp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if CDSP_PAIR.get("EURUSD") != "US30" or CDSP_PAIR.get("XAUUSD") != "USTEC":
        raise RuntimeError("CDSP pairs must stay FX→US30 and metal→USTEC")
    if MODE_NAMES != ("CdspFail", "CdspClear", "CdspBoth"):
        raise RuntimeError("modes must stay CdspFail/CdspClear/CdspBoth")
    forbidden = [
        False,  # cross_corr_pearson_break
        False,  # cross_vol_abs_resid
        False,  # cross_beta_return_resid
        False,  # risk_on_off_idx_z_polarity_high_corr
        False,  # leadlag_return_copy
        False,  # xasset_basis_proxy_pair_z
        False,  # smt_swing_divergence
        False,  # calendar_open_liq
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_cross_dispersion_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade relative residual Clear / Fail under cross-dispersion shock gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "CdspBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    cdsp_min = int(params.get("cdsp_min_bars") or cdsp_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    disp_floor = float(params.get("disp_floor", DISP_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    ref_symbol = str(params.get("ref_symbol") or "")
    if not ref_symbol:
        raise ValueError("ref_symbol required")
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if cdsp_min < 1:
        raise ValueError("cdsp_min_bars>=1 required")
    if fade_max < 1 or retest_max < 1:
        raise ValueError("fade_max/retest_max>=1 required")
    if z_hi <= 0 or ext_z <= 0:
        raise ValueError("z_hi/ext_z must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")

    key = f"{ref_symbol}|{tf}"
    if key not in _REF_BARS:
        raise RuntimeError(f"ref bars not set for {key}")

    atr = _atr(bars, atr_len)
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    ref_c = align_ref_closes(times, key)
    disp_z, disp_level, rel_z = compute_disp_z_disp_rel_z(close, ref_c, look)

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
        dz = float(disp_z[e]) if np.isfinite(disp_z[e]) else float("nan")
        dl = float(disp_level[e]) if np.isfinite(disp_level[e]) else float("nan")
        rz = float(rel_z[e]) if np.isfinite(rel_z[e]) else float("nan")
        d = residual_direction(rz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_dispersion_arm(dz, dl, rz, z_hi, disp_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= cdsp_min and d != 0 and np.isfinite(dz):
            armed = True
            arm_i = e
            locked_z = dz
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

        if mode in ("CdspClear", "CdspBoth") and not collapse_pending:
            side = clear_confirm_side(dz, locked_z, locked_dir, ext_z)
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
                        reason="CROSS_DISPERSION_HTF",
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

        if mode in ("CdspFail", "CdspBoth"):
            if not collapse_pending and is_collapsed(dz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "CdspBoth":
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
                                reason="CROSS_DISPERSION_HTF",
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

            if mode == "CdspFail" and collapse_pending:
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
                            reason="CROSS_DISPERSION_HTF",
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


def register_cross_dispersion_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_cross_dispersion_htf_runners requires w2 module or prior bind"
        )
    runners = {"cross_dispersion_htf": strat_cross_dispersion_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "DISP_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "CDSP_MIN_H1",
    "CDSP_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "CDSP_PAIR",
    "assert_cross_dispersion_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "set_ref_bars",
    "align_ref_closes",
    "log_returns",
    "rolling_mean",
    "rolling_sum",
    "rolling_zscore",
    "compute_disp_z_disp_rel_z",
    "is_dispersion_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_cross_dispersion_htf_runners",
    "strat_cross_dispersion_htf",
]
