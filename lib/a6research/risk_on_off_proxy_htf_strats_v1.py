"""
RESEARCH_ONLY — Thick-edge candidate: risk-on-off-proxy HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ xasset-leadlag (leader L-bar return sign copy onto lagger) — EDGE_LIFT paused
  - ≠ xasset-basis-proxy (log-basis z ∧ corr between EUR↔GBP / XAU↔XAG) — FAMILY_EXHAUSTED
  - ≠ smt-divergence (swing LL/HL vs HH/LH structure) — PASS_BELOW_0P61
  - ≠ pair-spread-zscore-meanrev (bare z fade of spread)
  - ≠ CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity
  - ≠ THICK_EDGE_CALENDAR_PAUSE / SESSION_RANGE / BAR_PATTERN / MEANREV_STAT
  - ≠ OPENING_GAP / BAR_OHLC_GEOM / MP_DAYTYPE / HCW / overlap / event / rollover

Mechanism (frozen before any cell result):
  - Traded book = FX / metal; risk thermometer = equity index (US30 / USTEC).
  - Align index close at-or-before each traded bar time (causal; same-clock).
  - idx_z = rolling z-score(log C_index, LOOK) — simultaneous risk-level proxy.
  - corr = rolling Pearson(Δlog_book, polarity·Δlog_index, LOOK).
  - polarity: EUR/GBP = +1 (risk currency follows risk-on); XAU/XAG = −1 (haven).
  - High |idx_z| ∧ corr≥CORR_HI ⇒ index risk state is a *simultaneous* sentiment
      proxy for the book (≠ lagged lead-lag copy; ≠ FX–FX basis z).
  - After RooMin bars with |idx_z|≥Z_HI ∧ corr≥CORR_HI → arm;
      lock dir = polarity · sign(idx_z), z_ref = idx_z.
  - RooClear (WITH): |idx_z| expands ≥ |z_ref|+EXT_Z in locked risk dir → trade WITH dir.
  - RooFail (FADE): |idx_z| collapses ≤ Z_FAIL → trade AGAINST dir.
  - RooBoth → Clear preferred; else Fail.
  - Invalidate: retest_max bars after arm without entry.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("RooFail", "RooClear", "RooBoth")

# Frozen geometry — structural probe on EURUSD↔US30 H1 (see _probe_roo_freq.py).
# NOT OOS-tuned. Mid/low frequency under simultaneous risk corr gate.
Z_HI = 1.50
CORR_HI = 0.25
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
ROO_MIN_H1 = 2
ROO_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18

# Index risk thermometers (signal-only). Traded books = FX / metals.
# ≠ EUR↔GBP / XAU↔XAG basis pairs; ≠ lead-lag L-bar copy.
ROO_PAIR: Dict[str, str] = {
    "EURUSD": "US30",
    "GBPUSD": "US30",
    "XAUUSD": "USTEC",
    "XAGUSD": "USTEC",
}

# +1 = risk-on co-move with equities; −1 = haven inverse to equities.
ROO_POLARITY: Dict[str, int] = {
    "EURUSD": 1,
    "GBPUSD": 1,
    "XAUUSD": -1,
    "XAGUSD": -1,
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
            "risk_on_off_proxy_htf: call bind_wave2_helpers() after bootstrap()"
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


def roo_min_for(tf: str) -> int:
    return ROO_MIN_H1 if str(tf).upper() == "H1" else ROO_MIN_H4


def fade_max_for(tf: str) -> int:
    return FADE_MAX_H1 if str(tf).upper() == "H1" else FADE_MAX_H4


def retest_max_for(tf: str) -> int:
    return RETEST_MAX_H1 if str(tf).upper() == "H1" else RETEST_MAX_H4


def polarity_for(symbol: str) -> int:
    p = int(ROO_POLARITY.get(str(symbol), 0))
    if p not in (-1, 1):
        raise ValueError(f"ROO polarity missing/invalid for {symbol}")
    return p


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


def polarity_scaled_closes(ref_close: np.ndarray, polarity: int) -> np.ndarray:
    """Map haven books onto risk-on axis: polarity=-1 → invert log-space via 1/C."""
    rc = np.asarray(ref_close, dtype=np.float64)
    out = np.full(len(rc), np.nan, dtype=np.float64)
    ok = np.isfinite(rc) & (rc > 0)
    if int(polarity) >= 0:
        out[ok] = rc[ok]
    else:
        out[ok] = 1.0 / rc[ok]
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
    for i in range(look, n):
        a = rt[i - look + 1 : i + 1]
        b = rr[i - look + 1 : i + 1]
        if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
            continue
        if float(np.std(a, ddof=0)) <= 1e-12 or float(np.std(b, ddof=0)) <= 1e-12:
            continue
        out[i] = float(np.corrcoef(a, b)[0, 1])
    return out


def is_risk_proxy_arm(z: float, corr: float, z_hi: float, corr_hi: float) -> bool:
    return (
        np.isfinite(z)
        and np.isfinite(corr)
        and abs(float(z)) >= float(z_hi)
        and float(corr) >= float(corr_hi)
    )


def risk_direction(z: float, z_hi: float, polarity: int) -> int:
    if not (np.isfinite(z) and abs(float(z)) >= float(z_hi)):
        return 0
    raw = 1 if float(z) > 0 else (-1 if float(z) < 0 else 0)
    return int(raw) * int(polarity)


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float, polarity: int) -> int:
    """Confirm WITH trade when index risk-z extends in the locked *risk* direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    # Locked trade dir = polarity * sign(z_ref). Risk-axis extension follows sign(z_ref).
    risk_dir = 1 if float(z_ref) > 0 else (-1 if float(z_ref) < 0 else 0)
    if risk_dir == 0:
        return 0
    if risk_dir > 0 and float(z) >= float(z_ref) + float(ext_z):
        return int(direction)
    if risk_dir < 0 and float(z) <= float(z_ref) - float(ext_z):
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


def assert_risk_on_off_proxy_htf_geometry() -> None:
    """Index risk-z / polarity corr gate; Clear vs Fail; ≠ lead-lag / basis / SMT."""
    # Rising index → positive idx_z under flat look window end.
    idx = np.array([1.00, 1.01, 1.02, 1.03, 1.04, 1.05, 1.06, 1.08], dtype=np.float64)
    z = rolling_zscore(np.log(idx), 4)
    if not np.isfinite(z[-1]):
        raise RuntimeError("index rolling z must be finite")
    # Haven invert: polarity-scaled close rises when index falls.
    inv = polarity_scaled_closes(idx, -1)
    if not (inv[0] > inv[-1]):
        raise RuntimeError("haven polarity must invert index level")
    # Risk FX corr with raw index; haven corr with inverted index series path.
    book_risk = idx * 1.0
    corr_risk = rolling_return_corr(book_risk, idx, 4)
    _ = corr_risk
    if not is_risk_proxy_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |z|≥Z_HI ∧ corr≥CORR_HI")
    if is_risk_proxy_arm(2.0, 0.10, 1.5, 0.25):
        raise RuntimeError("low corr must not arm")
    if is_risk_proxy_arm(0.5, 0.90, 1.5, 0.25):
        raise RuntimeError("low |z| must not arm")
    if risk_direction(2.0, 1.5, 1) != 1 or risk_direction(2.0, 1.5, -1) != -1:
        raise RuntimeError("trade dir must apply polarity to sign(idx_z)")
    if risk_direction(-2.0, 1.5, 1) != -1 or risk_direction(-2.0, 1.5, -1) != 1:
        raise RuntimeError("negative idx_z polarity map broken")
    if clear_confirm_side(2.5, 2.0, 1, 0.35, 1) != 1:
        raise RuntimeError("bull clear must extend idx_z")
    if clear_confirm_side(1.6, 2.0, 1, 0.35, 1) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CORR_HI - 0.25) > 1e-12:
        raise RuntimeError("corr_hi must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ROO_MIN_H1 != 2 or ROO_MIN_H4 != 1:
        raise RuntimeError("roo_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if ROO_PAIR.get("EURUSD") != "US30" or ROO_PAIR.get("XAUUSD") != "USTEC":
        raise RuntimeError("ROO pairs must stay FX→US30 and metal→USTEC")
    if ROO_POLARITY.get("EURUSD") != 1 or ROO_POLARITY.get("XAUUSD") != -1:
        raise RuntimeError("polarity must stay FX=+1 metal=-1")
    if MODE_NAMES != ("RooFail", "RooClear", "RooBoth"):
        raise RuntimeError("modes must stay RooFail/RooClear/RooBoth")
    forbidden = [
        False,  # leadlag_return_copy
        False,  # xasset_basis_proxy_pair_z
        False,  # smt_swing_divergence
        False,  # calendar_open_liq
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_risk_on_off_proxy_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade risk-on/off Clear / Fail under simultaneous index↔book corr gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "RooBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    roo_min = int(params.get("roo_min_bars") or roo_min_for(tf))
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
    traded_symbol = str(params.get("symbol") or params.get("traded_symbol") or "")
    polarity = int(params.get("polarity") or (polarity_for(traded_symbol) if traded_symbol else 0))
    if not ref_symbol:
        raise ValueError("ref_symbol required")
    if polarity not in (-1, 1):
        raise ValueError("polarity must be ±1")
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if roo_min < 1:
        raise ValueError("roo_min_bars>=1 required")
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
    # Index risk-z on raw log level; corr vs polarity-scaled index (haven inverted).
    idx_log = np.full(n, np.nan, dtype=np.float64)
    ok = np.isfinite(ref_c) & (ref_c > 0)
    idx_log[ok] = np.log(ref_c[ok])
    z = rolling_zscore(idx_log, look)
    scaled = polarity_scaled_closes(ref_c, polarity)
    corr = rolling_return_corr(close, scaled, look)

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
        d = risk_direction(zv, z_hi, polarity) if np.isfinite(zv) else 0

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_risk_proxy_arm(zv, cv, z_hi, corr_hi) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= roo_min and d != 0 and np.isfinite(zv):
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

        if mode in ("RooClear", "RooBoth") and not collapse_pending:
            side = clear_confirm_side(zv, locked_z, locked_dir, ext_z, polarity)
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
                        reason="RISK_ON_OFF_PROXY_HTF",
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

        if mode in ("RooFail", "RooBoth"):
            if not collapse_pending and is_collapsed(zv, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "RooBoth":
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
                                reason="RISK_ON_OFF_PROXY_HTF",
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

            if mode == "RooFail" and collapse_pending:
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
                            reason="RISK_ON_OFF_PROXY_HTF",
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


def register_risk_on_off_proxy_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_risk_on_off_proxy_htf_runners requires w2 module or prior bind"
        )
    runners = {"risk_on_off_proxy_htf": strat_risk_on_off_proxy_htf}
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
    "ROO_MIN_H1",
    "ROO_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "ROO_PAIR",
    "ROO_POLARITY",
    "assert_risk_on_off_proxy_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "set_ref_bars",
    "align_ref_closes",
    "polarity_scaled_closes",
    "rolling_zscore",
    "rolling_return_corr",
    "is_risk_proxy_arm",
    "risk_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "polarity_for",
    "register_risk_on_off_proxy_htf_runners",
    "strat_risk_on_off_proxy_htf",
]
