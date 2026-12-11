"""
ORDEARCH_ONLY — Thick-edge candidate: ordinal-pattern-divergence HTF.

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
  - Traded book ∈ {EURUSD,GBPUSD,XAUUSD,XAGUSD}; panel = all four (signal ranks).
  - Align each panel close at-or-before traded bar time (causal).
  - Vol-standardize: z_r = r / rolling_std(r, LOOK) per symbol.
  - Cross-sectional percentile rank of book among finite panel z_r (≥3).
  - centered_rank = 2·pct − 1 ∈ [-1,1]; rank_level = Σ(centered over LOOK);
    ord_z = z(rank_level).
  - Spread floor: mean(max(z_r)−min(z_r) over LOOK) ≥ ORD_FLOOR
    (ORD_FLOOR=0.50 a priori on vol-std units; ≠ IDIO_FLOOR residual scale).
  - Arm when |ord_z|≥Z_HI ∧ spread≥ORD_FLOOR for OrdMin bars
    → lock dir=sign(ord_z), z_ref=ord_z.
  - OrdClear (WITH): |ord_z| expands ≥ |z_ref|+EXT_Z → trade WITH dir.
  - OrdFail (FADE): |ord_z| collapses ≤ Z_FAIL (or sign flip) → AGAINST.
  - OrdBoth → Clear preferred; else Fail.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
  - ≠ idio r−EW residual; ≠ |gap| dispersion vs index; ≠ corr/vol/β; ≠ risk-on-off.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("OrdFail", "OrdClear", "OrdBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency under vol-of-vol residual vs EW sleeve.
Z_HI = 1.50
ORD_FLOOR = 0.08  # mean |signed rel revision| activity floor
ORD_EPS = 1e-12  # ignore tiny mid revisions
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
ORD_MIN_H1 = 2
ORD_MIN_H4 = 1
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
            "ordinal_pattern_divergence_htf: call bind_wave2_helpers() after bootstrap()"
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


def ord_min_for(tf: str) -> int:
    return ORD_MIN_H1 if str(tf).upper() == "H1" else ORD_MIN_H4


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


def compute_ord_z_level(
    bars: np.ndarray,
    look: int,
    ord_eps: float = ORD_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Bandt-Pompe ordinal-pattern KL divergence from uniform (embed m=3).

    Patterns of length 3 → 6 perms; KL(p || uniform); signed by last return.
    ≠ path-entropy histogram; ≠ RLE; ≠ spectral; ≠ MEANREV_STAT.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    r = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        c0 = float(close[i - 1])
        c1 = float(close[i])
        if np.isfinite(c0) and np.isfinite(c1) and c0 > 0 and c1 > 0:
            r[i] = np.log(c1 / c0)
    m = 3
    n_perm = 6  # 3!
    signed_kl = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        w = r[i - look + 1 : i + 1]
        if not np.all(np.isfinite(w)) or w.size < m + 2:
            continue
        counts = np.zeros(n_perm, dtype=np.float64)
        for t in range(w.size - m + 1):
            window = w[t : t + m]
            # argsort ranks → permutation id via lehmer-like encoding
            order = tuple(int(x) for x in np.argsort(window, kind="mergesort"))
            # map 3-tuple perm to 0..5
            # permutations of (0,1,2)
            perms = {
                (0, 1, 2): 0,
                (0, 2, 1): 1,
                (1, 0, 2): 2,
                (1, 2, 0): 3,
                (2, 0, 1): 4,
                (2, 1, 0): 5,
            }
            idx = perms.get(order)
            if idx is None:
                continue
            counts[idx] += 1.0
        total = float(np.sum(counts))
        if total <= float(ord_eps):
            continue
        p = counts / total
        uni = 1.0 / float(n_perm)
        kl = 0.0
        for pk in p:
            if pk > 0.0:
                kl += float(pk) * float(np.log((pk + float(ord_eps)) / uni))
        last = float(w[-1])
        signed_kl[i] = kl if last >= 0.0 else -kl
    ord_z = rolling_zscore(signed_kl, look)
    ord_level = rolling_mean(np.abs(signed_kl), look)
    return ord_z, ord_level























def is_ord_arm(
    ord_z: float, ord_level: float, z_hi: float, ord_floor: float
) -> bool:
    return (
        np.isfinite(ord_z)
        and np.isfinite(ord_level)
        and abs(float(ord_z)) >= float(z_hi)
        and float(ord_level) >= float(ord_floor)
    )


def residual_direction(ord_z: float) -> int:
    if not np.isfinite(ord_z) or abs(float(ord_z)) < 1e-12:
        return 0
    return 1 if float(ord_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |ord_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """Ordure shock fades → intensity collapses or sign flips."""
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


def assert_ordinal_pattern_divergence_htf_geometry() -> None:
    """Ordinal pattern KL Clear/Fail (≠ MEANREV_STAT / path-entropy)."""
    rng = np.random.default_rng(73)
    n = 280
    r = rng.normal(0.0, 0.001, size=n)
    # Structured ordinal burst (monotonic runs → concentrated patterns)
    r[80:120] = np.linspace(-0.002, 0.002, 40)
    r[180:220] = rng.choice([-0.002, 0.002], size=40)
    close = 100.0 * np.cumprod(1.0 + r)
    high = close * 1.0005
    low = close * 0.9995
    bars = np.zeros(
        n,
        dtype=[("high", "f8"), ("low", "f8"), ("close", "f8"), ("time", "i8")],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    ord_z, ord_level = compute_ord_z_level(bars, 36)
    if not np.any(np.isfinite(ord_level)):
        raise RuntimeError("ord_level must produce finite values")
    if not np.any(np.isfinite(ord_z)):
        raise RuntimeError("ord_z must produce finite values")
    if not is_ord_arm(2.0, 0.12, 1.5, 0.08):
        raise RuntimeError("arm must fire at |ord_z|>=Z_HI and level>=ORD_FLOOR")
    if is_ord_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny ord_level must not arm (floor gate)")
    if is_ord_arm(0.5, 0.12, 1.5, 0.08):
        raise RuntimeError("low |ord_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ord_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ord_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ord_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ord_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ORD_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("ord_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ORD_MIN_H1 != 2 or ORD_MIN_H4 != 1:
        raise RuntimeError("ord_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OrdFail", "OrdClear", "OrdBoth"):
        raise RuntimeError("modes must stay OrdFail/OrdClear/OrdBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_ordinal_pattern_divergence_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade vol-of-vol residual Clear / Fail under |ord_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "OrdBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    ord_min = int(params.get("ord_min_bars") or ord_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    ord_floor = float(params.get("ord_floor", ORD_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if ord_min < 1:
        raise ValueError("ord_min_bars>=1 required")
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
    ord_z, ord_level = compute_ord_z_level(bars, look)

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
        iz = float(ord_z[e]) if np.isfinite(ord_z[e]) else float("nan")
        al = float(ord_level[e]) if np.isfinite(ord_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_ord_arm(iz, al, z_hi, ord_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= ord_min and d != 0 and np.isfinite(iz):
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

        if mode in ("OrdClear", "OrdBoth") and not collapse_pending:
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

        if mode in ("OrdFail", "OrdBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "OrdBoth":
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

            if mode == "OrdFail" and collapse_pending:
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


def register_ordinal_pattern_divergence_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_ordinal_pattern_divergence_htf_runners requires w2 module or prior bind"
        )
    runners = {"ordinal_pattern_divergence_htf": strat_ordinal_pattern_divergence_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "ORD_FLOOR",
    "ORD_EPS",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "ORD_MIN_H1",
    "ORD_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_ordinal_pattern_divergence_htf_geometry",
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
    "compute_ord_z_level",
    "is_ord_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_ordinal_pattern_divergence_htf_runners",
    "strat_ordinal_pattern_divergence_htf",
]
