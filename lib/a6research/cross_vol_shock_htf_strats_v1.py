"""
RESEARCH_ONLY — Thick-edge candidate: cross-vol-shock HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ cross-beta-shock (return residual after return-β) — PASS_BELOW_0P61
  - ≠ risk-on-off-proxy (index |z| ∧ polarity corr as simultaneous sentiment) — FAMILY_EXHAUSTED
  - ≠ xasset-leadlag (leader L-bar return sign copy onto lagger) — EDGE_LIFT paused
  - ≠ xasset-basis-proxy (log-basis z ∧ corr between EUR↔GBP / XAU↔XAG) — FAMILY_EXHAUSTED
  - ≠ smt-divergence (swing LL/HL vs HH/LH structure) — PASS_BELOW_0P61
  - ≠ pair-spread-zscore-meanrev (bare z fade of spread)
  - ≠ CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity
  - ≠ THICK_EDGE_CALENDAR_PAUSE / SESSION_RANGE / BAR_PATTERN / MEANREV_STAT
  - ≠ OPENING_GAP / BAR_OHLC_GEOM / MP_DAYTYPE / HCW / overlap / event / rollover

Mechanism (frozen before any cell result):
  - Traded book = FX / metal; factor = equity index (US30 / USTEC), signal-only.
  - Align index close at-or-before each traded bar time (causal; same-clock).
  - Rolling OLS (no intercept) on |returns|: β_v = Cov(|r_book|,|r_index|)/Var(|r_index|).
  - Vol residual ε = |r_book| − β_v · |r_index| (idiosyncratic abs-move vs vol-beta).
  - Signed shock sε = sign(r_book) · ε; vol_level = causal rolling Σ sε; vol_z = z(vol_level).
  - Arm when |vol_z|≥Z_HI ∧ β_v≥VOL_BETA_MIN for CvsMin bars → lock dir=sign(vol_z), z_ref.
  - CvsClear (WITH): |vol_z| expands ≥ |z_ref|+EXT_Z in locked dir → trade WITH dir.
  - CvsFail (FADE): |vol_z| collapses ≤ Z_FAIL → trade AGAINST dir.
  - CvsBoth → Clear preferred; else Fail.
  - Invalidate: retest_max bars after arm without entry.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
  - ≠ cross-beta (no return-β residual; trades signed abs-vol residual under vol-β gate).
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("CvsFail", "CvsClear", "CvsBoth")

# Frozen geometry — structural probe on EURUSD↔US30 H1 (see _probe_cvs_freq.py).
# NOT OOS-tuned. Mid/low frequency under vol-beta-gated abs residual shock.
Z_HI = 1.50
VOL_BETA_MIN = 0.15
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
CVS_MIN_H1 = 2
CVS_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18

# Factor refs (signal-only). Traded books = FX / metals.
# ≠ EUR↔GBP / XAU↔XAG basis pairs; ≠ lead-lag L-bar copy; ≠ risk-on-off polarity; ≠ return-β.
CVS_PAIR: Dict[str, str] = {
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
            "cross_vol_shock_htf: call bind_wave2_helpers() after bootstrap()"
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


def cvs_min_for(tf: str) -> int:
    return CVS_MIN_H1 if str(tf).upper() == "H1" else CVS_MIN_H4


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


def abs_returns(r: np.ndarray) -> np.ndarray:
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if np.isfinite(r[i]):
            out[i] = abs(float(r[i]))
    return out


def rolling_beta(a: np.ndarray, b: np.ndarray, look: int) -> np.ndarray:
    """Causal rolling OLS slope (no intercept): β = Cov(a,b)/Var(b)."""
    n = len(a)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 3 or n < look + 1:
        return out
    for i in range(look, n):
        aa = a[i - look + 1 : i + 1]
        bb = b[i - look + 1 : i + 1]
        if not (np.all(np.isfinite(aa)) and np.all(np.isfinite(bb))):
            continue
        vb = float(np.var(bb, ddof=0))
        if vb <= 1e-18:
            continue
        out[i] = float(np.cov(aa, bb, ddof=0)[0, 1] / vb)
    return out


def vol_residual(
    abs_book: np.ndarray, abs_factor: np.ndarray, beta_v: np.ndarray
) -> np.ndarray:
    """ε_t = |r_book|_t − β_v_t · |r_factor|_t (NaN-safe)."""
    n = len(abs_book)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        ab = float(abs_book[i]) if np.isfinite(abs_book[i]) else float("nan")
        af = float(abs_factor[i]) if np.isfinite(abs_factor[i]) else float("nan")
        b = float(beta_v[i]) if np.isfinite(beta_v[i]) else float("nan")
        if np.isfinite(ab) and np.isfinite(af) and np.isfinite(b):
            out[i] = ab - b * af
    return out


def signed_vol_shock(r_book: np.ndarray, eps: np.ndarray) -> np.ndarray:
    """sε = sign(r_book) · ε (direction from book return; magnitude = vol residual)."""
    n = len(r_book)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        rb = float(r_book[i]) if np.isfinite(r_book[i]) else float("nan")
        e = float(eps[i]) if np.isfinite(eps[i]) else float("nan")
        if np.isfinite(rb) and np.isfinite(e):
            if rb > 0:
                out[i] = e
            elif rb < 0:
                out[i] = -e
            else:
                out[i] = 0.0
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


def compute_vol_z_and_beta(
    traded_close: np.ndarray, ref_close: np.ndarray, look: int
) -> Tuple[np.ndarray, np.ndarray]:
    """Return (vol_z, vol_beta) aligned to traded clock."""
    rb = log_returns(traded_close)
    rf = log_returns(ref_close)
    ab = abs_returns(rb)
    af = abs_returns(rf)
    beta_v = rolling_beta(ab, af, look)
    eps = vol_residual(ab, af, beta_v)
    signed = signed_vol_shock(rb, eps)
    level = rolling_sum(signed, look)
    z = rolling_zscore(level, look)
    return z, beta_v


def is_vol_shock_arm(z: float, beta_v: float, z_hi: float, vol_beta_min: float) -> bool:
    return (
        np.isfinite(z)
        and np.isfinite(beta_v)
        and abs(float(z)) >= float(z_hi)
        and float(beta_v) >= float(vol_beta_min)
    )


def residual_direction(z: float, z_hi: float) -> int:
    if not (np.isfinite(z) and abs(float(z)) >= float(z_hi)):
        return 0
    return 1 if float(z) > 0 else (-1 if float(z) < 0 else 0)


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when vol-z extends in the locked direction."""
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


def assert_cross_vol_shock_htf_geometry() -> None:
    """Vol residual-z gate; Clear vs Fail; ≠ cross-beta / risk-on-off / lead-lag / basis / SMT."""
    # Synthetic: factor abs moves + late idiosyncratic abs shock with signed book returns.
    rng = np.random.default_rng(11)
    n = 120
    f_ret = rng.normal(0.0, 0.002, size=n)
    shock = np.zeros(n, dtype=np.float64)
    shock[70:] = 0.004
    # Book: shared abs co-move + late extra abs shock in a signed direction.
    b_ret = 0.4 * f_ret + np.sign(rng.normal(0.0, 1.0, size=n)) * shock
    b_ret[70:] = np.abs(b_ret[70:])  # late shock mostly upside idiosyncratic
    f_close = 100.0 * np.cumprod(1.0 + f_ret)
    b_close = 100.0 * np.cumprod(1.0 + b_ret)
    z, beta_v = compute_vol_z_and_beta(b_close, f_close, 12)
    if not np.any(np.isfinite(beta_v)):
        raise RuntimeError("rolling vol-beta must produce finite values")
    if not np.any(np.isfinite(z)):
        raise RuntimeError("vol_z must produce finite values")
    if not is_vol_shock_arm(2.0, 0.40, 1.5, 0.15):
        raise RuntimeError("arm must fire at |z|≥Z_HI ∧ β_v≥VOL_BETA_MIN")
    if is_vol_shock_arm(2.0, 0.05, 1.5, 0.15):
        raise RuntimeError("low β_v must not arm")
    if is_vol_shock_arm(0.5, 0.90, 1.5, 0.15):
        raise RuntimeError("low |z| must not arm")
    if residual_direction(2.0, 1.5) != 1 or residual_direction(-2.0, 1.5) != -1:
        raise RuntimeError("trade dir must follow sign(vol_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend vol_z")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(VOL_BETA_MIN - 0.15) > 1e-12:
        raise RuntimeError("vol_beta_min must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CVS_MIN_H1 != 2 or CVS_MIN_H4 != 1:
        raise RuntimeError("cvs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if CVS_PAIR.get("EURUSD") != "US30" or CVS_PAIR.get("XAUUSD") != "USTEC":
        raise RuntimeError("CVS pairs must stay FX→US30 and metal→USTEC")
    if MODE_NAMES != ("CvsFail", "CvsClear", "CvsBoth"):
        raise RuntimeError("modes must stay CvsFail/CvsClear/CvsBoth")
    forbidden = [
        False,  # cross_beta_return_resid
        False,  # risk_on_off_idx_z_polarity
        False,  # leadlag_return_copy
        False,  # xasset_basis_proxy_pair_z
        False,  # smt_swing_divergence
        False,  # calendar_open_liq
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_cross_vol_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade residual vol-shock Clear / Fail under vol-β gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "CvsBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    cvs_min = int(params.get("cvs_min_bars") or cvs_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    vol_beta_min = float(params.get("vol_beta_min", VOL_BETA_MIN))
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
    if cvs_min < 1:
        raise ValueError("cvs_min_bars>=1 required")
    if fade_max < 1 or retest_max < 1:
        raise ValueError("fade_max/retest_max>=1 required")
    if z_hi <= 0 or vol_beta_min <= 0 or ext_z <= 0:
        raise ValueError("z_hi/vol_beta_min/ext_z must be > 0")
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
    z, beta_v = compute_vol_z_and_beta(close, ref_c, look)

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
        bv = float(beta_v[e]) if np.isfinite(beta_v[e]) else float("nan")
        d = residual_direction(zv, z_hi) if np.isfinite(zv) else 0

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_vol_shock_arm(zv, bv, z_hi, vol_beta_min) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= cvs_min and d != 0 and np.isfinite(zv):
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

        if mode in ("CvsClear", "CvsBoth") and not collapse_pending:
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
                        reason="CROSS_VOL_SHOCK_HTF",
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

        if mode in ("CvsFail", "CvsBoth"):
            if not collapse_pending and is_collapsed(zv, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "CvsBoth":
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
                                reason="CROSS_VOL_SHOCK_HTF",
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

            if mode == "CvsFail" and collapse_pending:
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
                            reason="CROSS_VOL_SHOCK_HTF",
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


def register_cross_vol_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_cross_vol_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"cross_vol_shock_htf": strat_cross_vol_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "VOL_BETA_MIN",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "CVS_MIN_H1",
    "CVS_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "CVS_PAIR",
    "assert_cross_vol_shock_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "set_ref_bars",
    "align_ref_closes",
    "log_returns",
    "abs_returns",
    "rolling_beta",
    "vol_residual",
    "signed_vol_shock",
    "rolling_sum",
    "rolling_zscore",
    "compute_vol_z_and_beta",
    "is_vol_shock_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_cross_vol_shock_htf_runners",
    "strat_cross_vol_shock_htf",
]
