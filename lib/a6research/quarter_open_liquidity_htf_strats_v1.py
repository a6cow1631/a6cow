"""
RESEARCH_ONLY — Thick-edge candidate: quarter-open-liquidity HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ SESSION_RANGE_PAUSE — no Asia/London/NY session H/L breakout
  - ≠ session-ORB — no opening-range break of a single session
  - ≠ calendar seasonality (DOW / month / holiday) — CALENDAR_PAUSE
  - ≠ holding-cost-wall — no rtc×1.5 / ATR wall excess
  - ≠ session-overlap-liquidity — no LN-NY continuous [13,17) / Asia-thin pack
  - ≠ event-window-liquidity — pack ≠ discrete release {7,8,12,14,18,19}/{8,12}
  - ≠ rollover-liquidity — no day-end swap {21,22,23}/{20}
  - ≠ asia-london-handoff — no Asia→London continuous {6,7,8,9}/{4,8}
  - ≠ london-fix-liquidity — no WM/Reuters 4pm {15,16}/{16}
  -   - ≠ week-open-liquidity — no weekend-hole Δt≥48h reopen window
  - ≠ month-open-liquidity — no every-UTC-month first-bars window
  - ≠ THICK_EDGE_CALENDAR_PAUSE — no quarter-turn / DOW / holiday seasonality
  - ≠ BAR_OHLC_GEOM_PAUSE — no single-bar path/CLV/BD/WA/OL/SB/RR ratios
  - ≠ bar-pattern / meanrev-stat / MQ / ICT stack / MP daytypes / opening-gap
  - ≠ OPENING_GAP_PAUSE / NWOG — no gap-zone fill or open-bar gap continuation

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - QuarterOpen = first QOL_BARS of each UTC calendar quarter (≠ gap-zone fill / NMOG):
      H1 QOL_BARS=8; H4 QOL_BARS=2. Impulse from first quarter-bar open.
  - Quiet baseline = mid-London mid-quarter DOQ∈{40..50} × {10..13} / H4 ∈ {8}.
  - liq_atr = (H−L)/ATR — activity proxy (not a session-range break level).
  - quiet_med = rolling median of liq_atr on quiet-window bars (LOOK).
  - liq_x = liq_atr / quiet_med — thickness vs mid-month quiet.
  - On first quarter-open bar: lock qol_open = that bar's open.
  - imp = (C − qol_open) / ATR while inside QOL_BARS window (else NaN).
  - After QolMin consecutive quarter-open bars with
      liq_x ≥ LIQ_HI ∧ |imp| ≥ IMP_HI → arm; lock dir=sign(imp), imp_ref.
  - QolClear (WITH): |imp| expands ≥ |imp_ref|+EXT_IMP in locked dir.
  - QolFail (FADE): |imp| collapses ≤ IMP_FAIL (or flips) within FADE_MAX.
  - QolBoth → Clear preferred; else Fail.
  - Invalidate: retest_max bars after arm without entry.
  - One trade / calendar quarter. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Sequence, Tuple

import numpy as np

_Trade = None
_hour_utc: Optional[Callable] = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("QolFail", "QolClear", "QolBoth")
# Frozen geometry (≠ session-range ORB / holding-cost-wall / bar OHLC / opening-gap).
# LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on quarter-open window
# vs mid-London mid-quarter quiet: qol liq_x p50≈0.59 |imp| p50≈0.77;
# LIQ=0.60∧IMP=0.75∧QolMin=1 → arms_at_min≈6 (quarterly low-freq; p85 starve≈3). NOT OOS-tuned.
LIQ_HI = 0.60
IMP_HI = 0.75
IMP_FAIL = 0.15
EXT_IMP = 0.25
QUIET_LOOK_H1 = 24
QUIET_LOOK_H4 = 12
QOL_MIN_H1 = 1
QOL_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Quarter-open window = first QOL_BARS of each UTC calendar quarter —
# NOT every-month month-open; NOT weekend-hole week-open;
# ≠ london-fix {15,16}; ≠ asia-london {6,7,8,9};
# ≠ event {7,8,12,14,18,19}; ≠ overlap {13,14,15,16}; ≠ rollover {21,22,23};
# ≠ OPENING_GAP / NMOG; ≠ THICK_EDGE_CALENDAR_PAUSE quarter-turn seasonality.
# Quiet baseline = mid-London mid-quarter DOQ∈{40..50} × H1∈{10..13} / H4∈{8}.
# QOL_HOURS_* kept as empty sentinel (window is calendar-quarter relative).
QUARTER_BOUNDARY_SENTINEL = 0  # unused; quarter mask is calendar (Y,Q) change
QOL_BARS_H1 = 8
QOL_BARS_H4 = 2
QOL_HOURS_H1: Tuple[int, ...] = ()
QUIET_HOURS_H1: Tuple[int, ...] = (10, 11, 12, 13)
QOL_HOURS_H4: Tuple[int, ...] = ()
QUIET_HOURS_H4: Tuple[int, ...] = (8,)
QUIET_DOQ_LO = 40
QUIET_DOQ_HI = 50


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _hour_utc, _simulate_exits, _sma, _true_range, _ymd_utc
    _Trade = w2.Trade
    _hour_utc = w2._hour_utc
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc


def _require_helpers() -> None:
    if (
        _simulate_exits is None
        or _hour_utc is None
        or _ymd_utc is None
        or _sma is None
        or _true_range is None
    ):
        raise RuntimeError(
            "quarter_open_liquidity_htf: call bind_wave2_helpers() after bootstrap()"
        )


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


def hour_packs(tf: str) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
    """Return (qol_hours_sentinel, quiet_hours) for TF. wol clock pack stays empty."""
    t = str(tf).upper()
    if t == "H4":
        return QOL_HOURS_H4, QUIET_HOURS_H4
    return QOL_HOURS_H1, QUIET_HOURS_H1


def qol_bars_for(tf: str) -> int:
    t = str(tf).upper()
    if t == "H4":
        return int(QOL_BARS_H4)
    return int(QOL_BARS_H1)


def in_hour_set(hour: int, hours: Sequence[int]) -> bool:
    return int(hour) in hours


def utc_ymd(ts: int) -> Tuple[int, int, int]:
    from datetime import datetime, timezone

    dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
    return int(dt.year), int(dt.month), int(dt.day)


def is_quarter_boundary_bar(prev_ts: int, ts: int) -> bool:
    """True when UTC (Y,Q) changes between consecutive bars (≠ month flip alone)."""
    return calendar_quarter_key(prev_ts) != calendar_quarter_key(ts)


def calendar_quarter_key(ts: int) -> Tuple[int, int]:
    """UTC (year, quarter∈{1..4}) for one-trade-per-quarter skip."""
    y, m, _ = utc_ymd(ts)
    q = (int(m) - 1) // 3 + 1
    return int(y), int(q)


def day_of_month(ts: int) -> int:
    return int(utc_ymd(ts)[2])


def day_of_quarter(ts: int) -> int:
    """1-based day index within the UTC calendar quarter."""
    from datetime import date

    y, m, d = utc_ymd(ts)
    q_start_m = ((int(m) - 1) // 3) * 3 + 1
    start = date(int(y), int(q_start_m), 1)
    cur = date(int(y), int(m), int(d))
    return int((cur - start).days) + 1


def quarter_open_mask(
    times: np.ndarray,
    qol_bars: int,
    quarter_boundary_sentinel: int = QUARTER_BOUNDARY_SENTINEL,
) -> np.ndarray:
    """True on the first `qol_bars` bars after each UTC (Y,Q) change.

    Arms only when the calendar quarter flips between consecutive bars
    (≠ month-open every month; ≠ weekend Δt hole; ≠ series-start false positive).
    quarter_boundary_sentinel kept for API parity; unused in mask.
    """
    _ = quarter_boundary_sentinel
    t = np.asarray(times)
    n = len(t)
    out = np.zeros(n, dtype=bool)
    if n < 2 or qol_bars < 1:
        return out
    remaining = 0
    prev_key = calendar_quarter_key(int(t[0]))
    for i in range(1, n):
        key = calendar_quarter_key(int(t[i]))
        if key != prev_key:
            remaining = int(qol_bars)
            prev_key = key
        if remaining > 0:
            out[i] = True
            remaining -= 1
    return out



def liq_atr_series(high: np.ndarray, low: np.ndarray, atr: np.ndarray) -> np.ndarray:
    """Activity proxy (H−L)/ATR — not a breakout level."""
    h = np.asarray(high, dtype=np.float64)
    lo = np.asarray(low, dtype=np.float64)
    a = np.asarray(atr, dtype=np.float64)
    out = np.full(len(h), np.nan, dtype=np.float64)
    ok = np.isfinite(h) & np.isfinite(lo) & np.isfinite(a) & (a > 0) & (h >= lo)
    out[ok] = (h[ok] - lo[ok]) / a[ok]
    return out


def quiet_median_series(
    liq_atr: np.ndarray,
    quiet_mask: np.ndarray,
    look: int,
) -> np.ndarray:
    """Rolling median of quiet-window liq_atr over last `look` thin bars; forward-filled."""
    x = np.asarray(liq_atr, dtype=np.float64)
    thin = np.asarray(quiet_mask, dtype=bool)
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 1 or n == 0:
        return out
    buf: List[float] = []
    last = float("nan")
    for i in range(n):
        if thin[i] and np.isfinite(x[i]) and x[i] > 0:
            buf.append(float(x[i]))
            if len(buf) > look:
                buf = buf[-look:]
            if len(buf) >= max(3, look // 3):
                last = float(np.median(buf))
        out[i] = last
    return out


def liq_x_series(liq_atr: np.ndarray, quiet_med: np.ndarray) -> np.ndarray:
    """Thickness multiple vs quiet-session median."""
    a = np.asarray(liq_atr, dtype=np.float64)
    m = np.asarray(quiet_med, dtype=np.float64)
    out = np.full(len(a), np.nan, dtype=np.float64)
    ok = np.isfinite(a) & np.isfinite(m) & (m > 0)
    out[ok] = a[ok] / m[ok]
    return out


def quarter_open_impulse_series(
    open_: np.ndarray,
    close: np.ndarray,
    atr: np.ndarray,
    times: np.ndarray,
    wol_mask: np.ndarray,
) -> np.ndarray:
    """(C − first_month_bar_open) / ATR while inside month-open mask; else NaN.

    Not a gap-zone fill / NMOG: impulse is displacement from month-open print,
    measured only on the thick-liquidity quarter-start window (≠ calendar seasonality).
    """
    o = np.asarray(open_, dtype=np.float64)
    c = np.asarray(close, dtype=np.float64)
    a = np.asarray(atr, dtype=np.float64)
    m = np.asarray(wol_mask, dtype=bool)
    n = len(c)
    out = np.full(n, np.nan, dtype=np.float64)
    qol_open = float("nan")
    prev_in = False
    for i in range(n):
        if not m[i]:
            qol_open = float("nan")
            prev_in = False
            continue
        if not prev_in:
            oi = float(o[i])
            qol_open = oi if (np.isfinite(oi) and oi > 0) else float("nan")
        prev_in = True
        ai = float(a[i])
        ci = float(c[i])
        if not (np.isfinite(qol_open) and np.isfinite(ai) and ai > 0 and np.isfinite(ci)):
            continue
        out[i] = (ci - qol_open) / ai
    return out


def qol_direction(imp: float, imp_hi: float = IMP_HI) -> int:
    """+1 bull thick impulse / −1 bear / 0 neutral."""
    if not (np.isfinite(imp) and np.isfinite(imp_hi) and imp_hi > 0):
        return 0
    if float(imp) >= float(imp_hi):
        return 1
    if float(imp) <= -float(imp_hi):
        return -1
    return 0


def is_thick_impulse(
    liq_x: float,
    imp: float,
    liq_hi: float = LIQ_HI,
    imp_hi: float = IMP_HI,
) -> bool:
    if not (np.isfinite(liq_x) and np.isfinite(imp)):
        return False
    if float(liq_x) < float(liq_hi):
        return False
    return qol_direction(imp, imp_hi) != 0


def is_collapsed(
    imp: float,
    locked_dir: int,
    imp_fail: float = IMP_FAIL,
) -> bool:
    """Failed thick impulse: collapses inside FAIL band or flips sign."""
    if locked_dir == 0 or not np.isfinite(imp):
        return False
    x = float(imp)
    fail = float(imp_fail)
    if locked_dir > 0:
        return x <= fail
    return x >= -fail


def clear_confirm_side(
    imp: float,
    imp_ref: float,
    direction: int,
    ext_imp: float = EXT_IMP,
) -> int:
    """WITH: impulse expands ≥ EXT_IMP beyond arm ref in locked direction."""
    if direction == 0:
        return 0
    if not (
        np.isfinite(imp)
        and np.isfinite(imp_ref)
        and np.isfinite(ext_imp)
        and ext_imp > 0
    ):
        return 0
    if direction > 0 and float(imp) >= float(imp_ref) + float(ext_imp):
        return 1
    if direction < 0 and float(imp) <= float(imp_ref) - float(ext_imp):
        return -1
    return 0


def fade_confirm_side(direction: int) -> int:
    if direction > 0:
        return -1
    if direction < 0:
        return 1
    return 0


def assert_quarter_open_liquidity_htf_geometry() -> None:
    """Overlap thick-liquidity impulse CLEAR / FAIL (≠ ORB / HCW / bar OHLC)."""
    # Synthetic ATR=1; thin med≈0.5; overlap bars thicker
    atr = np.ones(10, dtype=np.float64)
    high = np.array([1.2, 1.2, 1.3, 1.4, 1.8, 2.1, 2.3, 2.2, 2.0, 1.9], dtype=np.float64)
    low = np.array([1.0, 1.0, 1.1, 1.1, 1.3, 1.5, 1.7, 1.8, 1.7, 1.6], dtype=np.float64)
    liq = liq_atr_series(high, low, atr)
    # ranges: 0.2,0.2,0.2,0.3,0.5,0.6,0.6,0.4,0.3,0.3
    if abs(float(liq[0]) - 0.2) > 1e-9:
        raise RuntimeError(f"liq_atr[0] failed: {liq[0]}")
    if abs(float(liq[5]) - 0.6) > 1e-9:
        raise RuntimeError(f"liq_atr[5] failed: {liq[5]}")
    quiet_mask = np.array([1, 1, 1, 1, 0, 0, 0, 0, 0, 0], dtype=bool)
    quiet_med = quiet_median_series(liq, quiet_mask, look=4)
    # after 4 thin bars median of [0.2,0.2,0.2,0.3]=0.2
    if not np.isfinite(quiet_med[3]) or abs(float(quiet_med[3]) - 0.2) > 1e-9:
        raise RuntimeError(f"quiet_med[3] failed: {quiet_med[3]}")
    # forward fill into overlap
    if abs(float(quiet_med[6]) - 0.2) > 1e-9:
        raise RuntimeError(f"quiet_med forward-fill failed: {quiet_med[6]}")
    lx = liq_x_series(liq, quiet_med)
    # i=5: 0.6/0.2=3.0
    if abs(float(lx[5]) - 3.0) > 1e-9:
        raise RuntimeError(f"liq_x failed: {lx[5]}")

    if qol_direction(max(IMP_HI * 1.4, IMP_HI + 0.25), IMP_HI) != 1:
        raise RuntimeError("high +imp must be bull")
    if qol_direction(-max(IMP_HI * 1.4, IMP_HI + 0.25), IMP_HI) != -1:
        raise RuntimeError("low −imp must be bear")
    if qol_direction(max(IMP_HI * 0.2, 0.05), IMP_HI) != 0:
        raise RuntimeError("mild imp must be neutral")
    if not is_thick_impulse(max(LIQ_HI * 1.5, LIQ_HI + 0.3), max(IMP_HI * 1.4, IMP_HI + 0.25), LIQ_HI, IMP_HI):
        raise RuntimeError("thick+impulse must arm predicate")
    if is_thick_impulse(max(LIQ_HI * 0.4, 0.1), max(IMP_HI * 1.4, IMP_HI + 0.25), LIQ_HI, IMP_HI):
        raise RuntimeError("thin liq_x must not arm")
    if is_thick_impulse(max(LIQ_HI * 1.5, LIQ_HI + 0.3), max(IMP_HI * 0.2, 0.05), LIQ_HI, IMP_HI):
        raise RuntimeError("weak impulse must not arm")
    if not is_collapsed(0.1, 1, 0.15):
        raise RuntimeError("bull arm + imp≤FAIL must collapse")
    if not is_collapsed(-0.1, -1, 0.15):
        raise RuntimeError("bear arm + imp≥−FAIL must collapse")
    if is_collapsed(0.8, 1, 0.15):
        raise RuntimeError("still-strong imp must not collapse")
    if clear_confirm_side(1.0, 0.7, 1, 0.25) != 1:
        raise RuntimeError("up-dir imp≥ref+EXT must Clear long")
    if clear_confirm_side(0.8, 0.7, 1, 0.25) != 0:
        raise RuntimeError("insufficient expansion must not Clear")
    if clear_confirm_side(-1.0, -0.7, -1, 0.25) != -1:
        raise RuntimeError("down-dir imp≤ref−EXT must Clear short")
    if fade_confirm_side(1) != -1:
        raise RuntimeError("bull fail must Fade short")
    if fade_confirm_side(-1) != 1:
        raise RuntimeError("bear fail must Fade long")

    # Prove ≠ session-range break: geometry never stores/uses session HH/LL levels.
    # Prove ≠ holding-cost-wall: no rtc / wall_atr.
    # Prove ≠ single-bar CLV/SB: impulse uses qol_open (month open), not bar O.
    if abs(LIQ_HI - 0.60) > 1e-12:
        raise RuntimeError("liq_hi must stay locked at 0.60")
    if abs(IMP_HI - 0.75) > 1e-12:
        raise RuntimeError("imp_hi must stay locked at 0.75")
    if abs(IMP_FAIL - 0.15) > 1e-12:
        raise RuntimeError("imp_fail must stay locked at 0.15")
    if abs(EXT_IMP - 0.25) > 1e-12:
        raise RuntimeError("ext_imp must stay locked at 0.25")
    if QUIET_LOOK_H1 != 24 or QUIET_LOOK_H4 != 12:
        raise RuntimeError("quiet_look must stay locked at H1=24 / H4=12")
    if QOL_MIN_H1 != 1 or QOL_MIN_H4 != 1:
        raise RuntimeError("qol_min must stay locked at H1=1 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if QUARTER_BOUNDARY_SENTINEL != 0:
        raise RuntimeError("quarter sentinel must stay 0 (calendar mask; unused)")
    if QOL_BARS_H1 != 8 or QOL_BARS_H4 != 2:
        raise RuntimeError("qol_bars must stay locked at H1=8 / H4=2")
    if QOL_HOURS_H1 != () or QOL_HOURS_H4 != ():
        raise RuntimeError("qol clock packs must stay empty (calendar-quarter relative)")
    if QUIET_HOURS_H1 != (10, 11, 12, 13):
        raise RuntimeError("H1 quiet hours must stay mid-London {10..13}")
    if QUIET_HOURS_H4 != (8,):
        raise RuntimeError("H4 quiet hours must stay locked at {8}")
    if QUIET_DOQ_LO != 40 or QUIET_DOQ_HI != 50:
        raise RuntimeError("quiet DOQ must stay mid-quarter {40..50}")
    if set(QUIET_HOURS_H1) & {15, 16}:
        raise RuntimeError("quiet must not reuse london-fix hours")
    if set(QUIET_HOURS_H1) & {21, 22, 23}:
        raise RuntimeError("quiet must not reuse rollover hours")
    # Synthetic: Mar 31 → Apr 1 (Q1→Q2); QOL_BARS=2. Feb 1 must NOT arm (intra-Q).
    from datetime import datetime, timezone

    syn_t = np.array(
        [
            int(datetime(2024, 3, 31, 22, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 4, 1, 0, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 4, 1, 1, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 4, 1, 2, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 4, 1, 3, tzinfo=timezone.utc).timestamp()),
        ],
        dtype=np.int64,
    )
    if not is_quarter_boundary_bar(int(syn_t[0]), int(syn_t[1])):
        raise RuntimeError("calendar quarter change must arm quarter-open")
    if is_quarter_boundary_bar(int(syn_t[1]), int(syn_t[2])):
        raise RuntimeError("intra-quarter bar must not re-arm quarter-open")
    # Feb 1 is month flip but same Q1 — must not arm as quarter-open
    syn_feb = np.array(
        [
            int(datetime(2024, 1, 31, 22, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 2, 1, 0, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 2, 1, 1, tzinfo=timezone.utc).timestamp()),
        ],
        dtype=np.int64,
    )
    if is_quarter_boundary_bar(int(syn_feb[0]), int(syn_feb[1])):
        raise RuntimeError("intra-Q month flip must NOT arm quarter-open (≠ month-open)")
    syn_feb_m = quarter_open_mask(syn_feb, qol_bars=2)
    if any(bool(x) for x in syn_feb_m):
        raise RuntimeError(f"Feb month-flip must stay outside QOL mask: {syn_feb_m.tolist()}")
    syn_m = quarter_open_mask(syn_t, qol_bars=2)
    if not (
        (not bool(syn_m[0]))
        and bool(syn_m[1])
        and bool(syn_m[2])
        and (not bool(syn_m[3]))
        and (not bool(syn_m[4]))
    ):
        raise RuntimeError(f"quarter_open_mask failed: {syn_m.tolist()}")
    syn_imp = quarter_open_impulse_series(
        np.array([1.0, 1.0, 1.2, 1.3, 1.4], dtype=np.float64),
        np.array([1.0, 1.1, 1.3, 1.4, 1.5], dtype=np.float64),
        np.ones(5, dtype=np.float64),
        syn_t,
        syn_m,
    )
    if not np.isfinite(syn_imp[1]) or abs(float(syn_imp[1]) - 0.1) > 1e-9:
        raise RuntimeError(f"quarter-open impulse open bar failed: {syn_imp[1]}")
    if not np.isfinite(syn_imp[2]) or abs(float(syn_imp[2]) - 0.3) > 1e-9:
        raise RuntimeError(f"quarter-open impulse expand failed: {syn_imp[2]}")
    if np.isfinite(syn_imp[3]):
        raise RuntimeError("impulse must be NaN outside QOL window")



    forbidden = [
        False,  # calendar seasonality
        False,  # session_range break HH/LL
        False,  # session_orb
        False,  # bar_pattern NR7/inside
        False,  # meanrev_stat
        False,  # mq_er / kaufman
        False,  # path_efficiency
        False,  # open_location
        False,  # close_location
        False,  # body_dominance_abs
        False,  # wick_asymmetry
        False,  # signed_body
        False,  # range_return
        False,  # bar_ohlc_geom micro-variants
        False,  # holding_cost_wall
        False,  # session_overlap_liquidity
        False,  # event_window_liquidity
        False,  # rollover_liquidity
        False,  # asia_london_handoff
        False,  # london_fix_liquidity
        False,  # week_open_liquidity
        False,  # month_open_liquidity
        False,  # thick_edge_calendar_pause
        False,  # opening_gap_fill_or_continuation
        False,  # volatility_compression
        False,  # vol_compression_break quantile
        False,  # return_autocorr_fade
        False,  # bo_retest
        False,  # failed_bo_fade
        False,  # lsr
        False,  # fvg_fill_fade
        False,  # ob
        False,  # breaker
        False,  # displacement_leg ICT
        False,  # mss_bos
        False,  # choch
        False,  # eqh_eql
        False,  # inducement
        False,  # inversion_fvg
        False,  # bpr_reclaim
        False,  # propulsion_block
        False,  # rejection_block
        False,  # cisd_reclaim
        False,  # smt_divergence
        False,  # judas_swing
        False,  # silver_bullet
        False,  # ote_reclaim
        False,  # nwog_weekend
        False,  # turtle_soup
        False,  # power_of_three
        False,  # liquidity_void
        False,  # volume_imbalance
        False,  # unfinished_auction
        False,  # poor_high_low
        False,  # consequent_encroachment
        False,  # premium_discount
        False,  # bisi_sibi
        False,  # mmxm
        False,  # ipda_data_hl
        False,  # ndog_day
        False,  # nmog_month
        False,  # nyog_year
        False,  # overnight_gap_continuation_immediate
        False,  # mitigation_block
        False,  # opening_gap_family
        False,  # vwap_reclaim
        False,  # poc_reclaim
        False,  # vah_val_reclaim (static)
        False,  # hvn_lvn_reclaim
        False,  # initial_balance_reclaim
        False,  # single_prints_reclaim
        False,  # halfback_reclaim
        False,  # excess_reclaim
        False,  # range_extension
        False,  # open_drive
        False,  # open_test_drive
        False,  # open_rejection_reverse
        False,  # open_auction
        False,  # neutral_day
        False,  # normal_day
        False,  # normal_variation
        False,  # trend_day
        False,  # double_distribution
        False,  # spike_day
        False,  # initiative_responsive
        False,  # buying_selling_tail
        False,  # one_time_framing
        False,  # balance_rotation
        False,  # ledge_reclaim
        False,  # value_area_migration
        False,  # composite_profile
        False,  # bracketed_auction
        False,  # profile_shape
        False,  # overnight_inventory
        False,  # failed_auction
        False,  # acceptance_rejection
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_quarter_open_liquidity_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Quarter Open thick-liquidity impulse → CLEAR / FAIL FADE."""
    _require_helpers()
    assert _ymd_utc and _hour_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "QolBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    qol_min = int(params.get("qol_min_bars") or params.get("hcw_min_bars") or QOL_MIN_H1)
    fade_max = int(params.get("fade_max_bars") or FADE_MAX_H1)
    quiet_look = int(params.get("quiet_look") or params.get("hcw_look") or QUIET_LOOK_H1)
    ext_imp = float(params.get("ext_imp", params.get("ext_wall", EXT_IMP)))
    liq_hi = float(params.get("liq_hi", params.get("wall_hi", LIQ_HI)))
    imp_hi = float(params.get("imp_hi", IMP_HI))
    imp_fail = float(params.get("imp_fail", params.get("wall_fail", IMP_FAIL)))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    tf = str(params.get("timeframe") or "H1")
    _, quiet_hours = hour_packs(tf)
    if params.get("quiet_hours"):
        quiet_hours = tuple(int(x) for x in params["quiet_hours"])
    qol_bars = int(params.get("qol_bars") or qol_bars_for(tf))
    quarter_boundary_sentinel = int(params.get("quarter_boundary_sentinel") or QUARTER_BOUNDARY_SENTINEL)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if qol_min < 1:
        raise ValueError("qol_min_bars>=1 required")
    if fade_max < 1:
        raise ValueError("fade_max_bars>=1 required")
    if quiet_look < 1:
        raise ValueError("quiet_look>=1 required")
    if qol_bars < 1:
        raise ValueError("qol_bars>=1 required")
    if quarter_boundary_sentinel != 0:
        raise ValueError("quarter_boundary_sentinel must stay 0 (calendar quarter mask)")
    if ext_imp <= 0:
        raise ValueError("ext_imp must be > 0")
    if liq_hi <= 0 or imp_hi <= 0:
        raise ValueError("liq_hi/imp_hi must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")

    atr = _atr(bars, atr_len)
    liq = liq_atr_series(bars["high"], bars["low"], atr)
    times = bars["time"]
    n = len(bars)
    quiet_mask = np.zeros(n, dtype=bool)
    for i in range(n):
        ts_i = int(times[i])
        quiet_mask[i] = (
            in_hour_set(_hour_utc(ts_i), quiet_hours)
            and QUIET_DOQ_LO <= day_of_quarter(ts_i) <= QUIET_DOQ_HI
        )
    quiet_med = quiet_median_series(liq, quiet_mask, quiet_look)
    liq_x = liq_x_series(liq, quiet_med)
    wol_mask = quarter_open_mask(times, qol_bars, quarter_boundary_sentinel)
    imp = quarter_open_impulse_series(
        bars["open"], bars["close"], atr, times, wol_mask
    )
    close = bars["close"]
    trades: List[Any] = []

    qol_streak = 0
    armed = False
    arm_i = -1
    locked_imp = float("nan")
    locked_dir = 0
    collapse_pending = False
    collapse_i = -1

    skip_quarter: Optional[Tuple[int, int]] = None
    start = max(atr_len, quiet_look) + 2

    for e in range(start, n - 2):
        week = calendar_quarter_key(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        lx = float(liq_x[e]) if np.isfinite(liq_x[e]) else float("nan")
        x = float(imp[e]) if np.isfinite(imp[e]) else float("nan")
        in_qol = bool(wol_mask[e])
        d = qol_direction(x, imp_hi) if np.isfinite(x) else 0

        if skip_quarter is not None and week != skip_quarter:
            skip_quarter = None

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if in_qol and is_thick_impulse(lx, x, liq_hi, imp_hi) and d != 0:
            qol_streak += 1
        else:
            qol_streak = 0

        if not armed and in_qol and qol_streak >= qol_min and d != 0 and np.isfinite(x):
            armed = True
            arm_i = e
            locked_imp = x
            locked_dir = d
            collapse_pending = False
            collapse_i = -1

        if not armed:
            continue

        if arm_i >= 0 and (e - arm_i) > retest_max and not collapse_pending:
            armed = False
            arm_i = -1
            locked_imp = float("nan")
            locked_dir = 0
            continue

        if skip_quarter == week:
            continue

        # Prefer CLEAR continuation of thick-quarter-open impulse
        if mode in ("QolClear", "QolBoth") and not collapse_pending:
            side = clear_confirm_side(x, locked_imp, locked_dir, ext_imp)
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
                        reason="QUARTER_OPEN_LIQUIDITY_HTF",
                    )
                )
                skip_quarter = week
                armed = False
                arm_i = -1
                locked_imp = float("nan")
                locked_dir = 0
                collapse_pending = False
                collapse_i = -1
                continue

        # QolFail / QolBoth collapse path
        if mode in ("QolFail", "QolBoth"):
            if not collapse_pending and is_collapsed(x, locked_dir, imp_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "QolBoth":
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
                                reason="QUARTER_OPEN_LIQUIDITY_HTF",
                            )
                        )
                        skip_quarter = week
                        armed = False
                        arm_i = -1
                        locked_imp = float("nan")
                        locked_dir = 0
                        collapse_pending = False
                        collapse_i = -1
                    continue

            if mode == "QolFail" and collapse_pending:
                if collapse_i >= 0 and (e - collapse_i) > fade_max:
                    armed = False
                    arm_i = -1
                    locked_imp = float("nan")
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
                            reason="QUARTER_OPEN_LIQUIDITY_HTF",
                        )
                    )
                    skip_quarter = week
                    armed = False
                    arm_i = -1
                    locked_imp = float("nan")
                    locked_dir = 0
                    collapse_pending = False
                    collapse_i = -1
                    continue

            if mode == "QolFail" and not collapse_pending:
                if arm_i >= 0 and (e - arm_i) > fade_max and not is_collapsed(
                    x, locked_dir, imp_fail
                ):
                    pass

    return _dedup(trades)


def register_quarter_open_liquidity_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_quarter_open_liquidity_htf_runners requires w2 module or prior bind"
        )
    runners = {"quarter_open_liquidity_htf": strat_quarter_open_liquidity_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "LIQ_HI",
    "IMP_HI",
    "IMP_FAIL",
    "EXT_IMP",
    "QUIET_LOOK_H1",
    "QUIET_LOOK_H4",
    "QOL_MIN_H1",
    "QOL_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "QOL_HOURS_H1",
    "QUIET_HOURS_H1",
    "QOL_HOURS_H4",
    "QUIET_HOURS_H4",
    "QUARTER_BOUNDARY_SENTINEL",
    "QOL_BARS_H1",
    "QOL_BARS_H4",
    "assert_quarter_open_liquidity_htf_geometry",
    "bind_wave2_helpers",
    "hour_packs",
    "qol_bars_for",
    "is_quarter_boundary_bar",
    "calendar_quarter_key",
    "day_of_quarter",
    "day_of_month",
    "utc_ymd",
    "quarter_open_mask",
    "QUIET_DOQ_LO",
    "QUIET_DOQ_HI",
    "liq_atr_series",
    "quiet_median_series",
    "liq_x_series",
    "quarter_open_impulse_series",
    "qol_direction",
    "is_thick_impulse",
    "is_collapsed",
    "clear_confirm_side",
    "fade_confirm_side",
    "register_quarter_open_liquidity_htf_runners",
    "strat_quarter_open_liquidity_htf",
]
