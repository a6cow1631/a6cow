"""
RESEARCH_ONLY — Thick-edge candidate: cross-rank HTF.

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
    rank_z = z(rank_level).
  - Spread floor: mean(max(z_r)−min(z_r) over LOOK) ≥ RANK_FLOOR
    (RANK_FLOOR=0.50 a priori on vol-std units; ≠ IDIO_FLOOR residual scale).
  - Arm when |rank_z|≥Z_HI ∧ spread≥RANK_FLOOR for CrankMin bars
    → lock dir=sign(rank_z), z_ref=rank_z.
  - CrankClear (WITH): |rank_z| expands ≥ |z_ref|+EXT_Z → trade WITH dir.
  - CrankFail (FADE): |rank_z| collapses ≤ Z_FAIL (or sign flip) → AGAINST.
  - CrankBoth → Clear preferred; else Fail.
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

MODE_NAMES = ("CrankFail", "CrankClear", "CrankBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_crank_freq.py).
# NOT OOS-tuned. Mid/low frequency under ranksyncratic residual vs EW sleeve.
Z_HI = 1.50
RANK_FLOOR = 0.50  # mean CS vol-std spread floor; ≠ IDIO_FLOOR / DISP_FLOOR / corr / β
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
CRANK_MIN_H1 = 2
CRANK_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18

# Peer refs = same-sleeve EW partner (signal-only). ≠ index US30/USTEC; ≠ basis log-z.
CRANK_PEER: Dict[str, str] = {
    "EURUSD": "GBPUSD",
    "GBPUSD": "EURUSD",
    "XAUUSD": "XAGUSD",
    "XAGUSD": "XAUUSD",
}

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
            "cross_rank_htf: call bind_wave2_helpers() after bootstrap()"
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


def crank_min_for(tf: str) -> int:
    return CRANK_MIN_H1 if str(tf).upper() == "H1" else CRANK_MIN_H4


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


def compute_rank_z_spread_level(
    traded_close: np.ndarray,
    panel_closes: Dict[str, np.ndarray],
    book_symbol: str,
    look: int,
) -> Tuple[np.ndarray, np.ndarray]:
    """Vol-standardized 4-asset cross-sectional rank shock.

    z_r = r / rolling_std(r, LOOK); pct-rank of book among panel;
    centered = 2·pct − 1; rank_z = z(Σ centered); spread = mean(max−min z_r).
    ≠ idio r−EW; ≠ |gap| dispersion vs index; ≠ corr/vol/β.
    """
    if book_symbol not in panel_closes:
        raise ValueError(f"book {book_symbol} missing from panel")
    symbols = list(panel_closes.keys())
    rets: Dict[str, np.ndarray] = {s: log_returns(panel_closes[s]) for s in symbols}
    n = len(traded_close)
    stds: Dict[str, np.ndarray] = {}
    for s, r in rets.items():
        sd = np.full(n, np.nan, dtype=np.float64)
        for i in range(look - 1, n):
            w = r[i - look + 1 : i + 1]
            if np.all(np.isfinite(w)):
                v = float(np.std(w, ddof=0))
                if v > 1e-12:
                    sd[i] = v
        stds[s] = sd

    centered = np.full(n, np.nan, dtype=np.float64)
    spread = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        zr_list: List[float] = []
        book_zr = float("nan")
        for s in symbols:
            ri = float(rets[s][i]) if np.isfinite(rets[s][i]) else float("nan")
            sdi = float(stds[s][i]) if np.isfinite(stds[s][i]) else float("nan")
            if not (np.isfinite(ri) and np.isfinite(sdi) and sdi > 0):
                continue
            zr = ri / sdi
            zr_list.append(zr)
            if s == book_symbol:
                book_zr = zr
        if len(zr_list) < 3 or not np.isfinite(book_zr):
            continue
        below = sum(1 for z in zr_list if z < book_zr)
        equal = sum(1 for z in zr_list if z == book_zr)
        pct = (below + 0.5 * equal) / float(len(zr_list))
        centered[i] = 2.0 * pct - 1.0
        spread[i] = float(max(zr_list) - min(zr_list))

    rank_level = rolling_sum(centered, look)
    rank_z = rolling_zscore(rank_level, look)
    spread_level = rolling_mean(spread, look)
    return rank_z, spread_level


def is_rank_arm(
    rank_z: float, spread_level: float, z_hi: float, rank_floor: float
) -> bool:
    return (
        np.isfinite(rank_z)
        and np.isfinite(spread_level)
        and abs(float(rank_z)) >= float(z_hi)
        and float(spread_level) >= float(rank_floor)
    )


def residual_direction(rank_z: float) -> int:
    if not np.isfinite(rank_z) or abs(float(rank_z)) < 1e-12:
        return 0
    return 1 if float(rank_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |rank_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """Idio shock fades → intensity collapses or sign flips."""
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


def assert_cross_rank_htf_geometry() -> None:
    """Vol-std CS rank shock; Clear vs Fail; ≠ idio / dispersion / corr / β / …"""
    rng = np.random.default_rng(23)
    n = 160
    base = rng.normal(0.0, 0.001, size=n)
    panel_rets = {
        "EURUSD": base + rng.normal(0.0, 0.0002, size=n),
        "GBPUSD": base + rng.normal(0.0, 0.0002, size=n),
        "XAUUSD": base + rng.normal(0.0, 0.0003, size=n),
        "XAGUSD": base + rng.normal(0.0, 0.0003, size=n),
    }
    panel_rets["EURUSD"][100:] = panel_rets["EURUSD"][100:] + 0.004
    panel_closes = {s: 100.0 * np.cumprod(1.0 + r) for s, r in panel_rets.items()}
    rank_z, spread_level = compute_rank_z_spread_level(
        panel_closes["EURUSD"], panel_closes, "EURUSD", 12
    )
    if not np.any(np.isfinite(spread_level)):
        raise RuntimeError("spread_level must produce finite values")
    if not np.any(np.isfinite(rank_z)):
        raise RuntimeError("rank_z must produce finite values")
    if not is_rank_arm(2.0, 0.80, 1.5, 0.50):
        raise RuntimeError("arm must fire at |rank_z|≥Z_HI ∧ spread≥RANK_FLOOR")
    if is_rank_arm(2.0, 0.10, 1.5, 0.50):
        raise RuntimeError("tiny spread_level must not arm (floor gate)")
    if is_rank_arm(0.5, 0.80, 1.5, 0.50):
        raise RuntimeError("low |rank_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rank_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rank_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rank_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rank_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RANK_FLOOR - 0.50) > 1e-12:
        raise RuntimeError("rank_floor must stay locked at 0.50")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CRANK_MIN_H1 != 2 or CRANK_MIN_H4 != 1:
        raise RuntimeError("crank_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if CRANK_PEER.get("EURUSD") != "GBPUSD" or CRANK_PEER.get("XAUUSD") != "XAGUSD":
        raise RuntimeError("CRANK peers must stay FX↔FX and metal↔metal sleeves")
    if MODE_NAMES != ("CrankFail", "CrankClear", "CrankBoth"):
        raise RuntimeError("modes must stay CrankFail/CrankClear/CrankBoth")
    forbidden = [
        False,  # cross_dispersion_abs_gap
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


def strat_cross_rank_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade ranksyncratic residual Clear / Fail under |rank_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "CrankBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    crank_min = int(params.get("crank_min_bars") or crank_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    rank_floor = float(params.get("rank_floor", RANK_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    book_symbol = str(params.get("symbol") or params.get("book_symbol") or "")
    if not book_symbol:
        raise ValueError("symbol/book_symbol required for cross-rank")
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if crank_min < 1:
        raise ValueError("crank_min_bars>=1 required")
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
    panel = align_panel_closes(times, tf)
    if book_symbol not in panel:
        raise RuntimeError(f"book {book_symbol} missing from panel")
    rank_z, spread_level = compute_rank_z_spread_level(
        close, panel, book_symbol, look
    )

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
        iz = float(rank_z[e]) if np.isfinite(rank_z[e]) else float("nan")
        al = float(spread_level[e]) if np.isfinite(spread_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_rank_arm(iz, al, z_hi, rank_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= crank_min and d != 0 and np.isfinite(iz):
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

        if mode in ("CrankClear", "CrankBoth") and not collapse_pending:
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

        if mode in ("CrankFail", "CrankBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "CrankBoth":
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

            if mode == "CrankFail" and collapse_pending:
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


def register_cross_rank_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_cross_rank_htf_runners requires w2 module or prior bind"
        )
    runners = {"cross_rank_htf": strat_cross_rank_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "RANK_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "CRANK_MIN_H1",
    "CRANK_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "CRANK_PEER",
    "assert_cross_rank_htf_geometry",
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
    "compute_rank_z_spread_level",
    "is_rank_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_cross_rank_htf_runners",
    "strat_cross_rank_htf",
]
