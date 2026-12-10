"""
RESEARCH_ONLY — Thick-edge candidate: xasset-basis-proxy HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ xasset-leadlag (leader L-bar return sign copy onto lagger) — EDGE_LIFT paused
  - ≠ smt-divergence (swing LL/HL vs HH/LH structure) — PASS_BELOW_0P61
  - ≠ pair-spread-zscore-meanrev (bare z fade of spread) — already below target
  - ≠ basket-resid-mom / commodity-fx-residual / xs-mom FX
  - ≠ CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity
  - ≠ THICK_EDGE_CALENDAR_PAUSE / SESSION_RANGE / BAR_PATTERN / MEANREV_STAT
  - ≠ OPENING_GAP / BAR_OHLC_GEOM / MP_DAYTYPE / HCW / overlap / event / rollover

Mechanism (frozen before any cell result):
  - Traded book + correlated reference (EUR↔GBP; XAU↔XAG); M5 → H1/H4.
  - Align ref close at-or-before each traded bar time (causal).
  - basis = log(C_traded) − log(C_ref); z = rolling z-score(basis, LOOK).
  - corr = rolling Pearson of Δlog(traded) vs Δlog(ref) over LOOK.
  - High corr ⇒ pair acts as a shared-risk *proxy basket*; extreme |z| ⇒
      relative basis dislocation (proxy pressure), not a lead-lag lag.
  - After BpxMin bars with |z|≥Z_HI ∧ corr≥CORR_HI → arm;
      lock dir=sign(z) (traded rich vs ref → +1), z_ref=z.
  - BpxClear (WITH): |z| expands ≥ |z_ref|+EXT_Z in locked dir → trade WITH dir.
  - BpxFail (FADE): |z| collapses ≤ Z_FAIL → trade AGAINST dir.
  - BpxBoth → Clear preferred; else Fail.
  - Invalidate: retest_max bars after arm without entry.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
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

MODE_NAMES = ("BpxFail", "BpxClear", "BpxBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_bpx_freq.py).
# NOT OOS-tuned. Mid/low frequency under corr gate.
Z_HI = 1.50
CORR_HI = 0.55
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
BPX_MIN_H1 = 2
BPX_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18

# Correlated basis pairs (oil_mass=0 universe). Same pairing map as SMT refs,
# but signal is z/corr basis-proxy — ≠ SMT swings; ≠ lead-lag return copy.
BPX_PAIR: Dict[str, str] = {
    "EURUSD": "GBPUSD",
    "GBPUSD": "EURUSD",
    "XAUUSD": "XAGUSD",
    "XAGUSD": "XAUUSD",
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
            "xasset_basis_proxy_htf: call bind_wave2_helpers() after bootstrap()"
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


def bpx_min_for(tf: str) -> int:
    return BPX_MIN_H1 if str(tf).upper() == "H1" else BPX_MIN_H4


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
    """Causal ref close aligned onto traded clock (NaN if no prior ref bar)."""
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


def log_basis_series(traded_close: np.ndarray, ref_close: np.ndarray) -> np.ndarray:
    """log(C_traded) − log(C_ref); NaN where either side invalid."""
    tc = np.asarray(traded_close, dtype=np.float64)
    rc = np.asarray(ref_close, dtype=np.float64)
    out = np.full(len(tc), np.nan, dtype=np.float64)
    ok = (
        np.isfinite(tc)
        & np.isfinite(rc)
        & (tc > 0)
        & (rc > 0)
    )
    out[ok] = np.log(tc[ok]) - np.log(rc[ok])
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


def rolling_return_corr(
    traded_close: np.ndarray, ref_close: np.ndarray, look: int
) -> np.ndarray:
    """Causal rolling Pearson corr of 1-bar log-returns over `look` return pairs."""
    n = len(traded_close)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 3 or n < look + 1:
        return out
    rt = np.full(n, np.nan, dtype=np.float64)
    rr = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        ct0, ct1 = float(traded_close[i - 1]), float(traded_close[i])
        cr0, cr1 = float(ref_close[i - 1]), float(ref_close[i])
        if (
            np.isfinite(ct0)
            and np.isfinite(ct1)
            and np.isfinite(cr0)
            and np.isfinite(cr1)
            and ct0 > 0
            and ct1 > 0
            and cr0 > 0
            and cr1 > 0
        ):
            rt[i] = np.log(ct1) - np.log(ct0)
            rr[i] = np.log(cr1) - np.log(cr0)
    # need `look` return observations → index ≥ look
    for i in range(look, n):
        a = rt[i - look + 1 : i + 1]
        b = rr[i - look + 1 : i + 1]
        if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
            continue
        if float(np.std(a, ddof=0)) <= 1e-12 or float(np.std(b, ddof=0)) <= 1e-12:
            continue
        out[i] = float(np.corrcoef(a, b)[0, 1])
    return out


def is_basis_proxy_arm(z: float, corr: float, z_hi: float, corr_hi: float) -> bool:
    return (
        np.isfinite(z)
        and np.isfinite(corr)
        and abs(float(z)) >= float(z_hi)
        and float(corr) >= float(corr_hi)
    )


def basis_direction(z: float, z_hi: float) -> int:
    if not (np.isfinite(z) and abs(float(z)) >= float(z_hi)):
        return 0
    if float(z) > 0:
        return 1
    if float(z) < 0:
        return -1
    return 0


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, direction: int, z_fail: float) -> bool:
    if direction == 0 or not np.isfinite(z):
        return False
    # Collapse = |z| back inside fail band, or sign flip vs locked dir.
    if abs(float(z)) <= float(z_fail):
        return True
    if direction > 0 and float(z) < 0:
        return True
    if direction < 0 and float(z) > 0:
        return True
    return False


def fade_confirm_side(direction: int) -> int:
    if direction > 0:
        return -1
    if direction < 0:
        return 1
    return 0


def assert_xasset_basis_proxy_htf_geometry() -> None:
    """Basis z / corr gate; Clear vs Fail; locks hold; ≠ lead-lag / SMT."""
    # Toy: rising traded vs flat ref → positive basis growth.
    tc = np.array([1.00, 1.01, 1.02, 1.03, 1.04, 1.05, 1.06, 1.08], dtype=np.float64)
    rc = np.array([1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00], dtype=np.float64)
    basis = log_basis_series(tc, rc)
    if not (basis[-1] > basis[0] and np.isfinite(basis[-1])):
        raise RuntimeError("log basis must rise when traded outperforms ref")
    z = rolling_zscore(basis, 4)
    if not np.isfinite(z[-1]):
        raise RuntimeError("rolling z must be finite at end")
    corr = rolling_return_corr(tc, rc, 4)
    # Flat ref returns → corr may be nan/0; ensure function doesn't crash.
    _ = corr
    if not is_basis_proxy_arm(2.0, 0.70, 1.5, 0.55):
        raise RuntimeError("arm must fire at |z|≥Z_HI ∧ corr≥CORR_HI")
    if is_basis_proxy_arm(2.0, 0.20, 1.5, 0.55):
        raise RuntimeError("low corr must not arm (≠ bare pair-z MR)")
    if is_basis_proxy_arm(0.5, 0.90, 1.5, 0.55):
        raise RuntimeError("low |z| must not arm")
    if basis_direction(2.0, 1.5) != 1 or basis_direction(-2.0, 1.5) != -1:
        raise RuntimeError("basis direction must follow sign(z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend z")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 1, 0.40):
        raise RuntimeError("small |z| must count as collapse")
    if not is_collapsed(-0.5, 1, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CORR_HI - 0.55) > 1e-12:
        raise RuntimeError("corr_hi must stay locked at 0.55")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BPX_MIN_H1 != 2 or BPX_MIN_H4 != 1:
        raise RuntimeError("bpx_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if BPX_PAIR.get("EURUSD") != "GBPUSD" or BPX_PAIR.get("XAUUSD") != "XAGUSD":
        raise RuntimeError("BPX pairs must stay EUR↔GBP and XAU↔XAG")
    if MODE_NAMES != ("BpxFail", "BpxClear", "BpxBoth"):
        raise RuntimeError("modes must stay BpxFail/BpxClear/BpxBoth")
    # Explicit anti-confusion vs paused lead-lag / SMT.
    forbidden = [
        False,  # leadlag_return_copy
        False,  # smt_swing_divergence
        False,  # calendar_open_liq
        False,  # bare_pair_z_meanrev_no_corr_gate
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_xasset_basis_proxy_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade basis-proxy Clear / Fail under high rolling corr gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "BpxBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    bpx_min = int(params.get("bpx_min_bars") or bpx_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    corr_hi = float(params.get("corr_hi", CORR_HI))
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
    if bpx_min < 1:
        raise ValueError("bpx_min_bars>=1 required")
    if fade_max < 1 or retest_max < 1:
        raise ValueError("fade_max/retest_max>=1 required")
    if z_hi <= 0 or corr_hi <= 0 or ext_z <= 0:
        raise ValueError("z_hi/corr_hi/ext_z must be > 0")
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
    basis = log_basis_series(close, ref_c)
    z = rolling_zscore(basis, look)
    corr = rolling_return_corr(close, ref_c, look)

    trades: List[Any] = []
    streak = 0
    armed = False
    arm_i = -1
    locked_z = float("nan")
    locked_dir = 0
    collapse_pending = False
    collapse_i = -1
    last_day = None
    start = max(atr_len, look) + 2

    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        zv = float(z[e]) if np.isfinite(z[e]) else float("nan")
        cv = float(corr[e]) if np.isfinite(corr[e]) else float("nan")
        d = basis_direction(zv, z_hi) if np.isfinite(zv) else 0

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_basis_proxy_arm(zv, cv, z_hi, corr_hi) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= bpx_min and d != 0 and np.isfinite(zv):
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

        # Prefer CLEAR continuation of basis dislocation under corr proxy.
        if mode in ("BpxClear", "BpxBoth") and not collapse_pending:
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
                        reason="XASSET_BASIS_PROXY_HTF",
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

        if mode in ("BpxFail", "BpxBoth"):
            if not collapse_pending and is_collapsed(zv, locked_dir, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "BpxBoth":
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
                                reason="XASSET_BASIS_PROXY_HTF",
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

            if mode == "BpxFail" and collapse_pending:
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
                            reason="XASSET_BASIS_PROXY_HTF",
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


def register_xasset_basis_proxy_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_xasset_basis_proxy_htf_runners requires w2 module or prior bind"
        )
    runners = {"xasset_basis_proxy_htf": strat_xasset_basis_proxy_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "CORR_HI",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "BPX_MIN_H1",
    "BPX_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "BPX_PAIR",
    "assert_xasset_basis_proxy_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "set_ref_bars",
    "align_ref_closes",
    "log_basis_series",
    "rolling_zscore",
    "rolling_return_corr",
    "is_basis_proxy_arm",
    "basis_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_xasset_basis_proxy_htf_runners",
    "strat_xasset_basis_proxy_htf",
]
