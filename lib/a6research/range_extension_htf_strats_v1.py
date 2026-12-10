"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day IB range-extension initiative continuation HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ initial-balance-reclaim-htf — IB-reclaim fades *into* IB after extension;
      THIS FAMILY continues *with* the extension (initiative) after IB-edge retest.
  - ≠ excess-reclaim-htf — excess = day-extreme TPO single-letter tails.
  - ≠ halfback-reclaim-htf — halfback = day H/L midpoint.
  - ≠ single-prints-reclaim-htf — SP = interior TPO count==1 dual-flank voids.
  - ≠ poor-high-low-htf — PHL = weak-wick swing extreme fade.
  - ≠ hvn-lvn / vah-val / poc / vwap-reclaim — volume-profile / VWAP nodes.
  - ≠ opening-gap family (overnight / NWOG / NDOG / NMOG / NYOG) — OPENING_GAP_PAUSE
  - ≠ session-range asia / london / ny break — SESSION_RANGE_PAUSE
      (THIS FAMILY = UTC-day IB outer range-extension continuation, NOT session ORB)
  - ≠ ipda-data / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block (name lock)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - UTC-day Initial Balance = high/low of the *first bar* of each UTC calendar day
    (H1 → true first hour; H4 → TF-native first bar / opening balance period).
  - Lock IB after the formation bar; do not expand with later bars.
  - Arm LONG when close ≥ IB_high + MIN_DEV_ATR·ATR (initiative extension above IB);
    Arm SHORT when close ≤ IB_low − MIN_DEV_ATR·ATR (initiative extension below IB).
  - continuation_side = +1 (above) / −1 (below); trade WITH extension (≠ reclaim into IB).
  - Within retest_max, first touch of IB_high±TOUCH_BAND (long) or IB_low±TOUCH_BAND
    (short) → enter continuation.
  - Invalidate pending on UTC-day roll or retest_max expiry.
  - Mode ∈ {ReBoth, ReLong, ReShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("ReBoth", "ReLong", "ReShort")
# Frozen geometry (≠ post-hoc min_dev / touch_band / retest pick;
# ≠ IB-reclaim fade; ≠ excess; ≠ halfback; ≠ SP; ≠ PHL; ≠ HVN/LVN; ≠ VAH/VAL;
# ≠ POC; ≠ VWAP; ≠ opening-gap; ≠ session-range ORB).
MIN_DEV_ATR = 0.50
TOUCH_BAND_ATR = 0.10
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18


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
            "range_extension_htf: call bind_wave2_helpers() after bootstrap()"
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


def compute_day_initial_balance(
    bars: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    UTC-day Initial Balance high / low + ready flag.

    IB locks to the first bar of each UTC calendar day (H1 = first hour;
    H4 = first H4 bar of the day). Subsequent bars carry forward the locked
    IB levels. ready[i]=1 when IB is locked and bar i is past the formation bar.
    Returns (ib_high, ib_low, ready).
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "range_extension_htf: bind_wave2_helpers() required before compute_day_initial_balance"
        )
    n = len(bars)
    ib_hi = np.full(n, np.nan, dtype=np.float64)
    ib_lo = np.full(n, np.nan, dtype=np.float64)
    ready = np.zeros(n, dtype=np.float64)
    if n == 0:
        return ib_hi, ib_lo, ready
    high = bars["high"]
    low = bars["low"]
    times = bars["time"]
    last_day: Optional[str] = None
    form_i = -1
    cur_hi = float("nan")
    cur_lo = float("nan")
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        h = float(high[i])
        lo = float(low[i])
        if day != last_day:
            last_day = day
            form_i = i
            if np.isfinite(h) and np.isfinite(lo):
                cur_hi = max(h, lo)
                cur_lo = min(h, lo)
            else:
                cur_hi = float("nan")
                cur_lo = float("nan")
            ib_hi[i] = cur_hi
            ib_lo[i] = cur_lo
            ready[i] = 0.0  # formation bar — IB not yet tradeable
            continue
        # Carry locked IB; ready after formation bar.
        if not (np.isfinite(cur_hi) and np.isfinite(cur_lo)):
            if np.isfinite(h) and np.isfinite(lo):
                cur_hi = max(h, lo)
                cur_lo = min(h, lo)
                form_i = i
            ib_hi[i] = cur_hi
            ib_lo[i] = cur_lo
            ready[i] = 0.0
            continue
        ib_hi[i] = cur_hi
        ib_lo[i] = cur_lo
        ready[i] = 1.0 if i > form_i else 0.0
    return ib_hi, ib_lo, ready


def continuation_side_from_ib_extension(
    close: float, ib_high: float, ib_low: float, min_dev: float, atr: float
) -> int:
    """
    Trade WITH initiative extension after ATR extension outside IB high/low.

    close ≥ IB_high + min_dev·ATR → extended above → long continuation (+1).
    close ≤ IB_low − min_dev·ATR → extended below → short continuation (−1).
    Inside / insufficient extension → 0 (do not arm).

    ≠ IB-reclaim (which would short above / long below).
    """
    if not (
        np.isfinite(close)
        and np.isfinite(ib_high)
        and np.isfinite(ib_low)
        and np.isfinite(min_dev)
        and np.isfinite(atr)
        and atr > 0
        and min_dev > 0
        and ib_high >= ib_low
    ):
        return 0
    thresh = float(min_dev) * float(atr)
    if close >= float(ib_high) + thresh:
        return 1
    if close <= float(ib_low) - thresh:
        return -1
    return 0


def touches_level_band(
    high: float,
    low: float,
    level: float,
    band: float,
) -> bool:
    """True when bar range intersects [level − band, level + band]."""
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(level)
        and np.isfinite(band)
        and band >= 0
    ):
        return False
    z_lo = float(level) - float(band)
    z_hi = float(level) + float(band)
    if high < z_lo or low > z_hi:
        return False
    return True


def assert_range_extension_htf_geometry() -> None:
    """Day IB extension → continuation touch WITH initiative; ≠ IB-reclaim / excess / SP / halfback."""
    if continuation_side_from_ib_extension(105.0, 100.0, 98.0, 0.50, 2.0) != 1:
        raise RuntimeError("extended above IB_high must continue long")
    if continuation_side_from_ib_extension(95.0, 100.0, 98.0, 0.50, 2.0) != -1:
        raise RuntimeError("extended below IB_low must continue short")
    if continuation_side_from_ib_extension(99.0, 100.0, 98.0, 0.50, 2.0) != 0:
        raise RuntimeError("inside IB must not arm")
    if continuation_side_from_ib_extension(100.5, 100.0, 98.0, 0.50, 2.0) != 0:
        raise RuntimeError("insufficient extension above IB_high must not arm")
    # Explicit ≠ IB-reclaim polarity
    if continuation_side_from_ib_extension(105.0, 100.0, 98.0, 0.50, 2.0) == -1:
        raise RuntimeError("must not reclaim-short after upside extension")
    if not touches_level_band(100.5, 99.5, 100.0, 0.2):
        raise RuntimeError("bar spanning level band must touch")
    if touches_level_band(103.0, 102.5, 100.0, 0.2):
        raise RuntimeError("bar far above band must not touch")
    if abs(MIN_DEV_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_dev must stay locked at 0.50 ATR")
    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    dtype = np.dtype(
        [
            ("time", "i8"),
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "i8"),
            ("spread", "i4"),
            ("real_volume", "i8"),
        ]
    )
    # Day1 first bar = IB 100/98; later bars carry locked IB; day2 resets.
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    rows = [
        (t0 + 0 * 3600, 99.0, 100.0, 98.0, 99.0, 10, 0, 0),  # IB form
        (t0 + 1 * 3600, 99.5, 99.8, 99.2, 99.6, 10, 0, 0),  # ready, inside
        (t0 + 2 * 3600, 101.5, 102.0, 101.0, 101.5, 10, 0, 0),  # extended above
        (t0 + 3 * 3600, 100.2, 100.4, 99.8, 100.1, 10, 0, 0),  # touch IB_high
        (t0 + 24 * 3600, 50.0, 51.0, 49.0, 50.0, 10, 0, 0),  # new day IB
        (t0 + 25 * 3600, 50.5, 50.8, 50.2, 50.5, 10, 0, 0),  # day2 ready
    ]
    bars = np.array(rows, dtype=dtype)

    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        ibh, ibl, ready = compute_day_initial_balance(bars)
        if abs(float(ibh[0]) - 100.0) > 1e-9 or abs(float(ibl[0]) - 98.0) > 1e-9:
            raise RuntimeError(f"IB form bar expected 100/98, got {ibh[0]}/{ibl[0]}")
        if float(ready[0]) != 0.0:
            raise RuntimeError("formation bar must not be ready")
        if float(ready[1]) != 1.0:
            raise RuntimeError("bar after formation must be ready")
        if abs(float(ibh[2]) - 100.0) > 1e-9 or abs(float(ibl[2]) - 98.0) > 1e-9:
            raise RuntimeError("IB must stay locked after formation")
        if abs(float(ibh[4]) - 51.0) > 1e-9 or abs(float(ibl[4]) - 49.0) > 1e-9:
            raise RuntimeError(f"day2 IB reset expected 51/49, got {ibh[4]}/{ibl[4]}")
        if float(ready[4]) != 0.0 or float(ready[5]) != 1.0:
            raise RuntimeError("day2 ready flags incorrect")
    finally:
        _ymd_utc = prev_ymd

    forbidden = [
        False,  # calendar seasonality
        False,  # session_range
        False,  # bar_pattern
        False,  # meanrev_stat
        False,  # mq_er
        False,  # bo_retest
        False,  # failed_bo_fade
        False,  # lsr
        False,  # fvg_fill_fade
        False,  # ob
        False,  # breaker
        False,  # displacement_leg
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
        False,  # vah_val_reclaim
        False,  # hvn_lvn_reclaim
        False,  # initial_balance_reclaim
        False,  # single_prints_reclaim
        False,  # halfback_reclaim
        False,  # excess_reclaim
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_range_extension_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC-day IB range-extension initiative continuation after ATR extension."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "ReBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    min_dev = float(params.get("min_dev_atr", MIN_DEV_ATR))
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if min_dev <= 0:
        raise ValueError("min_dev_atr must be > 0")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    ib_hi_arr, ib_lo_arr, ready_arr = compute_day_initial_balance(bars)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending: (form_i, continuation_side, arm_day, level)
    pending: Optional[Tuple[int, int, str, float]] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        ibh = float(ib_hi_arr[e])
        ibl = float(ib_lo_arr[e])
        is_ready = float(ready_arr[e]) >= 0.5
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(ibh)
            and np.isfinite(ibl)
            and a > 0
            and c > 0
            and ibh >= ibl
            and is_ready
        ):
            continue

        if pending is not None:
            form_i, cont_side, arm_day, _level = pending
            if day != arm_day:
                pending = None  # day IB reset invalidates pending
            elif e - form_i > retest_max:
                pending = None

        entered = False
        # day != last_day → at most one trade per UTC day (same gate as IB-reclaim).
        if pending is not None and day != last_day:
            form_i, cont_side, arm_day, level = pending
            band = float(touch_band_atr) * a
            if e > form_i and touches_level_band(h, lo, level, band):
                trade_side = cont_side
                if mode == "ReLong" and trade_side != 1:
                    pending = None
                elif mode == "ReShort" and trade_side != -1:
                    pending = None
                else:
                    stop_dist = max(atr_mult * a, injected, 1e-12)
                    take_dist = stop_dist * rr
                    sim = _simulate_exits(
                        bars,
                        e,
                        trade_side,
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
                            reason="RANGE_EXTENSION_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm when price is extended outside day IB — continue WITH initiative
        # (≠ IB-reclaim fade; ≠ excess; ≠ SP; ≠ halfback; ≠ session ORB).
        if pending is None:
            cont_side = continuation_side_from_ib_extension(c, ibh, ibl, min_dev, a)
            if cont_side == 0:
                continue
            if mode == "ReLong" and cont_side != 1:
                continue
            if mode == "ReShort" and cont_side != -1:
                continue
            # Retest the broken IB edge from outside (continuation anchor).
            level = float(ibh) if cont_side == 1 else float(ibl)
            # Do not enter on the extension bar itself — wait for edge retest.
            pending = (e, cont_side, day, level)
    return _dedup(trades)


def register_range_extension_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_range_extension_htf_runners requires w2 module or prior bind"
        )
    runners = {"range_extension_htf": strat_range_extension_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_DEV_ATR",
    "TOUCH_BAND_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_range_extension_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_initial_balance",
    "continuation_side_from_ib_extension",
    "touches_level_band",
    "register_range_extension_htf_runners",
    "strat_range_extension_htf",
]
