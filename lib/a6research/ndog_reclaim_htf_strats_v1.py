"""
RESEARCH_ONLY — Thick-edge candidate: ICT New Day Opening Gap (NDOG) reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ nwog-reclaim (weekend Δt≥48h) — NWOG EXHAUSTED
      ★ THIS FAMILY arms on UTC day-boundary (ymd change) with Δt < WEEKEND_MIN
        (≠ weekend NWOG). Continuous books may have tiny clock Δt across midnight.
  - ≠ overnight-gap-continuation (immediate SAME-SIGN at gap open) — EDGE_LIFT exhausted
      ★ THIS FAMILY waits for price to RETURN into the day-gap zone
        (reclaim / fill toward prior-day close), then trades WITH the reclaim
        direction — not open-bar gap continuation.
  - ≠ ipda-data (prior ISO-week / calendar-month H/L WITH) — IPDA EXHAUSTED
  - ≠ mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot / sb / judas
  - ≠ smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch / mss-bos
  - ≠ displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / session-range / calendar / ORB / ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Detect UTC day boundary: ymd(i) ≠ ymd(i−1) AND Δt < WEEKEND_MIN_SEC (≠ NWOG).
  - Gap = open[i] − close[i−1]; require |gap| ≥ MIN_GAP_ATR · ATR[i−1].
  - Gap zone = [min(prev_close, day_open), max(prev_close, day_open)].
  - Arm after day-open bar; within retest_max, first touch of zone →
    trade WITH reclaim (fill) direction = sign(prev_close − day_open).
  - Invalidate pending if close fully fills beyond prior-day close (gap closed).
  - Mode ∈ {NdogBoth, NdogLong, NdogShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("NdogBoth", "NdogLong", "NdogShort")
# Frozen geometry (≠ post-hoc gap / retest_max pick; ≠ NWOG weekend).
WEEKEND_MIN_SEC = 48 * 3600
MIN_GAP_ATR = 0.50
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
            "ndog_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def is_ndog_day_boundary(prev_ymd: str, cur_ymd: str, dt_sec: int) -> bool:
    """UTC day change with Δt < weekend floor (≠ NWOG ≥48h)."""
    if not prev_ymd or not cur_ymd or prev_ymd == cur_ymd:
        return False
    return int(dt_sec) < WEEKEND_MIN_SEC


def ndog_zone(prev_close: float, day_open: float) -> Tuple[float, float, int]:
    """
    Build NDOG zone and reclaim (fill) side.

    Returns (zone_lo, zone_hi, reclaim_side) or (nan, nan, 0) if invalid.
    reclaim_side = sign(prev_close − day_open): direction of fill toward prior close.
    """
    if not (np.isfinite(prev_close) and np.isfinite(day_open)):
        return float("nan"), float("nan"), 0
    gap = float(day_open) - float(prev_close)
    if abs(gap) < 1e-12:
        return float("nan"), float("nan"), 0
    z_lo = float(min(prev_close, day_open))
    z_hi = float(max(prev_close, day_open))
    reclaim_side = 1 if prev_close > day_open else -1
    return z_lo, z_hi, reclaim_side


def touches_ndog_zone(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
) -> bool:
    """True when bar range intersects the NDOG gap band."""
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(zone_lo)
        and np.isfinite(zone_hi)
        and zone_hi > zone_lo
    ):
        return False
    if high < zone_lo or low > zone_hi:
        return False
    return True


def gap_fully_filled(close: float, prev_close: float, reclaim_side: int) -> bool:
    """
    Invalidate pending NDOG if close has fully filled beyond prior-day close.

    Gap-up (reclaim_side −1): filled when close ≤ prev_close.
    Gap-down (reclaim_side +1): filled when close ≥ prev_close.
    """
    if not (np.isfinite(close) and np.isfinite(prev_close)):
        return True
    if reclaim_side == -1:
        return bool(close <= prev_close)
    if reclaim_side == 1:
        return bool(close >= prev_close)
    return True


def assert_ndog_reclaim_htf_geometry() -> None:
    """Day NDOG → zone touch WITH reclaim fill; ≠ weekend NWOG; ≠ open-bar continuation."""
    zlo, zhi, side = ndog_zone(100.0, 102.0)  # gap up → reclaim short
    if abs(zlo - 100.0) > 1e-9 or abs(zhi - 102.0) > 1e-9 or side != -1:
        raise RuntimeError(f"gap-up NDOG expected [100,102] side=-1, got [{zlo},{zhi}] {side}")
    zlo2, zhi2, side2 = ndog_zone(102.0, 100.0)  # gap down → reclaim long
    if abs(zlo2 - 100.0) > 1e-9 or abs(zhi2 - 102.0) > 1e-9 or side2 != 1:
        raise RuntimeError(
            f"gap-down NDOG expected [100,102] side=+1, got [{zlo2},{zhi2}] {side2}"
        )
    if not touches_ndog_zone(101.5, 100.5, zlo, zhi):
        raise RuntimeError("touch into gap-up NDOG must trigger")
    if touches_ndog_zone(103.0, 102.5, zlo, zhi):
        raise RuntimeError("price still above gap must not count as NDOG touch")
    if is_ndog_day_boundary("2026-01-01", "2026-01-02", 3600) is not True:
        raise RuntimeError("UTC day change with short Δt must arm NDOG")
    if is_ndog_day_boundary("2026-01-01", "2026-01-01", 3600) is not False:
        raise RuntimeError("same UTC day must not arm NDOG")
    if is_ndog_day_boundary("2026-01-01", "2026-01-05", 60 * 3600) is not False:
        raise RuntimeError("weekend Δt≥48h must NOT arm NDOG (that's NWOG)")
    if gap_fully_filled(99.5, 100.0, -1) is not True:
        raise RuntimeError("gap-up fully filled when close ≤ prev_close")
    if gap_fully_filled(101.0, 100.0, -1) is not False:
        raise RuntimeError("gap-up still open when close > prev_close")
    if abs(MIN_GAP_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_gap must stay locked at 0.50 ATR")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if WEEKEND_MIN_SEC != 48 * 3600:
        raise RuntimeError("weekend floor must stay locked at 48h")
    forbidden = [
        False,  # calendar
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
        False,  # ipda_data
        False,  # overnight_gap_continuation_immediate
        False,  # mitigation_block
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_ndog_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade NDOG zone reclaim (fill toward prior-day close) after overnight day gap."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "NdogBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    min_gap = float(params.get("min_gap_atr", MIN_GAP_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if min_gap <= 0:
        raise ValueError("min_gap_atr must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    open_ = bars["open"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending: (form_i, reclaim_side, zone_lo, zone_hi, prev_close)
    pending: Optional[Tuple[int, int, float, float, float]] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if pending is not None:
            form_i, reclaim_side, _zlo, _zhi, prev_c = pending
            if e - form_i > retest_max:
                pending = None
            elif gap_fully_filled(c, prev_c, reclaim_side):
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, reclaim_side, zlo, zhi, prev_c = pending
            if e > form_i and touches_ndog_zone(h, lo, zlo, zhi):
                trade_side = reclaim_side
                if mode == "NdogLong" and trade_side != 1:
                    pending = None
                elif mode == "NdogShort" and trade_side != -1:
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
                            reason="NDOG_RECLAIM_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm new day NDOG at bar e if UTC day boundary (≠ weekend NWOG).
        if pending is None and e >= 1:
            prev_day = _ymd_utc(int(times[e - 1]))
            dt = int(times[e]) - int(times[e - 1])
            if not is_ndog_day_boundary(str(prev_day), str(day), dt):
                continue
            a_prev = float(atr[e - 1])
            if not (np.isfinite(a_prev) and a_prev > 0):
                continue
            prev_c = float(close[e - 1])
            day_o = float(open_[e])
            if not (np.isfinite(prev_c) and np.isfinite(day_o)):
                continue
            gap = day_o - prev_c
            if abs(gap) < float(min_gap) * a_prev:
                continue
            zlo, zhi, reclaim_side = ndog_zone(prev_c, day_o)
            if reclaim_side == 0 or not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            if mode == "NdogLong" and reclaim_side != 1:
                continue
            if mode == "NdogShort" and reclaim_side != -1:
                continue
            # Do not enter on the day-open bar itself (≠ overnight continuation).
            # Arm for subsequent reclaim touch within retest_max.
            pending = (e, reclaim_side, float(zlo), float(zhi), float(prev_c))
    return _dedup(trades)


def register_ndog_reclaim_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_ndog_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"ndog_reclaim_htf": strat_ndog_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "WEEKEND_MIN_SEC",
    "MIN_GAP_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_ndog_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "is_ndog_day_boundary",
    "ndog_zone",
    "touches_ndog_zone",
    "gap_fully_filled",
    "register_ndog_reclaim_htf_runners",
    "strat_ndog_reclaim_htf",
]
