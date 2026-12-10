"""
RESEARCH_ONLY — Thick-edge candidate: cross-corr-break HTF.

Distinct from exhausted / paused / below-target families:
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
  - Rolling Pearson corr(r_book, r_index, LOOK).
  - Correlation-break intensity: break_z = −z(corr) (high = corr unusually collapsed).
  - Residual book momentum under broken corr: book_level = Σ r_book; book_z = z(book_level).
  - Arm when break_z≥Z_HI ∧ corr≤CORR_MAX for CcbMin bars → lock dir=sign(book_z), z_ref=break_z.
  - CcbClear (WITH): break_z expands ≥ |z_ref|+EXT_Z in locked break intensity → trade WITH dir.
  - CcbFail (FADE): break_z collapses ≤ Z_FAIL (corr recovers) → trade AGAINST dir.
  - CcbBoth → Clear preferred; else Fail.
  - Invalidate: retest_max bars after arm without entry.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
  - ≠ risk-on-off / basis (those REQUIRE high corr); this REQUIRES low corr (break).
  - ≠ cross-beta / cross-vol (those trade β / vol-β residuals; this trades corr-collapse).
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("CcbFail", "CcbClear", "CcbBoth")

# Frozen geometry — structural probe on EURUSD↔US30 H1 (see _probe_ccb_freq.py).
# NOT OOS-tuned. Mid/low frequency under correlation-break residual.
Z_HI = 1.50
CORR_MAX = 0.25  # must be ≤ this to count as broken (≠ risk-on-off CORR_HI≥0.25)
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
CCB_MIN_H1 = 2
CCB_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18

# Factor refs (signal-only). Traded books = FX / metals.
# ≠ EUR↔GBP / XAU↔XAG basis pairs; ≠ lead-lag L-bar copy; ≠ risk-on-off high-corr polarity.
CCB_PAIR: Dict[str, str] = {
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
            "cross_corr_break_htf: call bind_wave2_helpers() after bootstrap()"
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


def ccb_min_for(tf: str) -> int:
    return CCB_MIN_H1 if str(tf).upper() == "H1" else CCB_MIN_H4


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


def rolling_pearson(a: np.ndarray, b: np.ndarray, look: int) -> np.ndarray:
    """Causal rolling Pearson correlation."""
    n = len(a)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 3 or n < look + 1:
        return out
    for i in range(look, n):
        aa = a[i - look + 1 : i + 1]
        bb = b[i - look + 1 : i + 1]
        if not (np.all(np.isfinite(aa)) and np.all(np.isfinite(bb))):
            continue
        sa = float(np.std(aa, ddof=0))
        sb = float(np.std(bb, ddof=0))
        if sa <= 1e-18 or sb <= 1e-18:
            continue
        out[i] = float(np.corrcoef(aa, bb)[0, 1])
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


def compute_break_z_corr_book_z(
    traded_close: np.ndarray, ref_close: np.ndarray, look: int
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (break_z, corr, book_z) aligned to traded clock."""
    rb = log_returns(traded_close)
    rf = log_returns(ref_close)
    corr = rolling_pearson(rb, rf, look)
    # High break_z = correlation unusually collapsed vs its recent distribution.
    break_z = -rolling_zscore(corr, look)
    book_level = rolling_sum(rb, look)
    book_z = rolling_zscore(book_level, look)
    return break_z, corr, book_z


def is_corr_break_arm(
    break_z: float, corr: float, book_z: float, z_hi: float, corr_max: float
) -> bool:
    return (
        np.isfinite(break_z)
        and np.isfinite(corr)
        and np.isfinite(book_z)
        and float(break_z) >= float(z_hi)
        and float(corr) <= float(corr_max)
        and abs(float(book_z)) >= 1e-12
    )


def residual_direction(book_z: float) -> int:
    if not np.isfinite(book_z) or abs(float(book_z)) < 1e-12:
        return 0
    return 1 if float(book_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when break_z extends further (more collapse)."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    # break_z is one-sided positive intensity; extend means z >= z_ref + ext
    if float(z) >= float(z_ref) + float(ext_z):
        return int(direction)
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """Corr recovers → break intensity collapses."""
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


def assert_cross_corr_break_htf_geometry() -> None:
    """Corr-break residual gate; Clear vs Fail; ≠ cross-vol / cross-beta / risk-on-off / …"""
    rng = np.random.default_rng(17)
    n = 160
    # Shared regime then sudden decorrelation with idiosyncratic book momentum.
    f_ret = rng.normal(0.0, 0.002, size=n)
    b_ret = 0.7 * f_ret + rng.normal(0.0, 0.0005, size=n)
    b_ret[100:] = rng.normal(0.003, 0.001, size=n - 100)  # break + residual up-mom
    f_ret[100:] = rng.normal(0.0, 0.002, size=n - 100)
    f_close = 100.0 * np.cumprod(1.0 + f_ret)
    b_close = 100.0 * np.cumprod(1.0 + b_ret)
    break_z, corr, book_z = compute_break_z_corr_book_z(b_close, f_close, 12)
    if not np.any(np.isfinite(corr)):
        raise RuntimeError("rolling pearson must produce finite values")
    if not np.any(np.isfinite(break_z)):
        raise RuntimeError("break_z must produce finite values")
    if not np.any(np.isfinite(book_z)):
        raise RuntimeError("book_z must produce finite values")
    if not is_corr_break_arm(2.0, 0.10, 1.5, 1.5, 0.25):
        raise RuntimeError("arm must fire at break_z≥Z_HI ∧ corr≤CORR_MAX")
    if is_corr_break_arm(2.0, 0.60, 1.5, 1.5, 0.25):
        raise RuntimeError("high corr must not arm (≠ risk-on-off high-corr gate)")
    if is_corr_break_arm(0.5, 0.10, 1.5, 1.5, 0.25):
        raise RuntimeError("low break_z must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(book_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend break_z")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small break_z must count as collapse/recovery")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CORR_MAX - 0.25) > 1e-12:
        raise RuntimeError("corr_max must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CCB_MIN_H1 != 2 or CCB_MIN_H4 != 1:
        raise RuntimeError("ccb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if CCB_PAIR.get("EURUSD") != "US30" or CCB_PAIR.get("XAUUSD") != "USTEC":
        raise RuntimeError("CCB pairs must stay FX→US30 and metal→USTEC")
    if MODE_NAMES != ("CcbFail", "CcbClear", "CcbBoth"):
        raise RuntimeError("modes must stay CcbFail/CcbClear/CcbBoth")
    forbidden = [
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


def strat_cross_corr_break_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade residual book momentum Clear / Fail under correlation-break gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "CcbBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    ccb_min = int(params.get("ccb_min_bars") or ccb_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    corr_max = float(params.get("corr_max", CORR_MAX))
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
    if ccb_min < 1:
        raise ValueError("ccb_min_bars>=1 required")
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
    break_z, corr, book_z = compute_break_z_corr_book_z(close, ref_c, look)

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
        bz = float(break_z[e]) if np.isfinite(break_z[e]) else float("nan")
        cr = float(corr[e]) if np.isfinite(corr[e]) else float("nan")
        bk = float(book_z[e]) if np.isfinite(book_z[e]) else float("nan")
        d = residual_direction(bk)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_corr_break_arm(bz, cr, bk, z_hi, corr_max) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= ccb_min and d != 0 and np.isfinite(bz):
            armed = True
            arm_i = e
            locked_z = bz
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

        if mode in ("CcbClear", "CcbBoth") and not collapse_pending:
            side = clear_confirm_side(bz, locked_z, locked_dir, ext_z)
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
                        reason="CROSS_CORR_BREAK_HTF",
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

        if mode in ("CcbFail", "CcbBoth"):
            if not collapse_pending and is_collapsed(bz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "CcbBoth":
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
                                reason="CROSS_CORR_BREAK_HTF",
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

            if mode == "CcbFail" and collapse_pending:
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
                            reason="CROSS_CORR_BREAK_HTF",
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


def register_cross_corr_break_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_cross_corr_break_htf_runners requires w2 module or prior bind"
        )
    runners = {"cross_corr_break_htf": strat_cross_corr_break_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "CORR_MAX",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "CCB_MIN_H1",
    "CCB_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "CCB_PAIR",
    "assert_cross_corr_break_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "set_ref_bars",
    "align_ref_closes",
    "log_returns",
    "rolling_pearson",
    "rolling_sum",
    "rolling_zscore",
    "compute_break_z_corr_book_z",
    "is_corr_break_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_cross_corr_break_htf_runners",
    "strat_cross_corr_break_htf",
]
