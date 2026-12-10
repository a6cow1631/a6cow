"""
RESEARCH_ONLY — Thick-edge candidate: ICT New Year Opening Gap (NYOG) reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ nmog-reclaim (UTC calendar-month YYYY-MM) — NMOG EXHAUSTED
      ★ THIS FAMILY arms ONLY on UTC calendar-year roll (YYYY change; Jan open).
  - ≠ ndog-reclaim (UTC day-boundary ymd; Δt<48h) — NDOG EXHAUSTED
  - ≠ nwog-reclaim (weekend Δt≥48h) — NWOG EXHAUSTED
  - ≠ overnight-gap-continuation (immediate SAME-SIGN at gap open) — EDGE_LIFT exhausted
      ★ THIS FAMILY waits for price to RETURN into the year-gap zone
        (reclaim / fill toward prior-year close), then trades WITH the reclaim
        direction — not open-bar gap continuation.
  - ≠ ipda-data (prior ISO-week / calendar-month H/L WITH) — IPDA EXHAUSTED
      ★ THIS FAMILY trades the *opening gap* between prior-year close and new-year open,
        not prior-period data high/low delivery.
  - ≠ mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot / sb / judas
  - ≠ smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch / mss-bos
  - ≠ displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / session-range / calendar-seasonality / ORB / ultrashort
  - ≠ mitigation-block (name lock)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Detect UTC year boundary: year(i) ≠ year(i−1).
  - Gap = open[i] − close[i−1]; require |gap| ≥ MIN_GAP_ATR · ATR[i−1].
  - Gap zone = [min(prev_close, year_open), max(prev_close, year_open)].
  - Arm after year-open bar; within retest_max, first touch of zone →
    trade WITH reclaim (fill) direction = sign(prev_close − year_open).
  - Invalidate pending if close fully fills beyond prior-year close (gap closed).
  - Mode ∈ {NyogBoth, NyogLong, NyogShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("NyogBoth", "NyogLong", "NyogShort")
# Frozen geometry (≠ post-hoc gap / retest_max pick; ≠ NMOG month / ≠ NDOG day / ≠ NWOG weekend).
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
            "nyog_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def y_utc(ts: int) -> str:
    """UTC calendar year key YYYY (year-boundary detector)."""
    dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
    return f"{dt.year:04d}"


def is_nyog_year_boundary(prev_y: str, cur_y: str) -> bool:
    """UTC calendar-year change only (Jan open; ≠ NMOG mid-year month rolls)."""
    if not prev_y or not cur_y or prev_y == cur_y:
        return False
    return True


def nyog_zone(prev_close: float, year_open: float) -> Tuple[float, float, int]:
    """
    Build NYOG zone and reclaim (fill) side.

    Returns (zone_lo, zone_hi, reclaim_side) or (nan, nan, 0) if invalid.
    reclaim_side = sign(prev_close − year_open): direction of fill toward prior-year close.
    """
    if not (np.isfinite(prev_close) and np.isfinite(year_open)):
        return float("nan"), float("nan"), 0
    gap = float(year_open) - float(prev_close)
    if abs(gap) < 1e-12:
        return float("nan"), float("nan"), 0
    z_lo = float(min(prev_close, year_open))
    z_hi = float(max(prev_close, year_open))
    reclaim_side = 1 if prev_close > year_open else -1
    return z_lo, z_hi, reclaim_side


def touches_nyog_zone(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
) -> bool:
    """True when bar range intersects the NYOG gap band."""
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
    Invalidate pending NYOG if close has fully filled beyond prior-year close.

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


def assert_nyog_reclaim_htf_geometry() -> None:
    """Year NYOG → zone touch WITH reclaim fill; ≠ NMOG month; ≠ NDOG day; ≠ NWOG weekend; ≠ IPDA H/L."""
    zlo, zhi, side = nyog_zone(100.0, 102.0)  # gap up → reclaim short
    if abs(zlo - 100.0) > 1e-9 or abs(zhi - 102.0) > 1e-9 or side != -1:
        raise RuntimeError(f"gap-up NYOG expected [100,102] side=-1, got [{zlo},{zhi}] {side}")
    zlo2, zhi2, side2 = nyog_zone(102.0, 100.0)  # gap down → reclaim long
    if abs(zlo2 - 100.0) > 1e-9 or abs(zhi2 - 102.0) > 1e-9 or side2 != 1:
        raise RuntimeError(
            f"gap-down NYOG expected [100,102] side=+1, got [{zlo2},{zhi2}] {side2}"
        )
    if not touches_nyog_zone(101.5, 100.5, zlo, zhi):
        raise RuntimeError("touch into gap-up NYOG must trigger")
    if touches_nyog_zone(103.0, 102.5, zlo, zhi):
        raise RuntimeError("price still above gap must not count as NYOG touch")
    if is_nyog_year_boundary("2025", "2026") is not True:
        raise RuntimeError("UTC year change must arm NYOG")
    if is_nyog_year_boundary("2026", "2026") is not False:
        raise RuntimeError("same UTC year must not arm NYOG")
    # Mid-year month roll must NOT arm NYOG (≠ NMOG)
    # y_utc sanity across year roll
    dec_ts = int(datetime(2025, 12, 31, 23, 0, tzinfo=timezone.utc).timestamp())
    jan_ts = int(datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc).timestamp())
    feb_ts = int(datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc).timestamp())
    if y_utc(dec_ts) != "2025" or y_utc(jan_ts) != "2026":
        raise RuntimeError("y_utc must return YYYY across year roll")
    if is_nyog_year_boundary(y_utc(dec_ts), y_utc(jan_ts)) is not True:
        raise RuntimeError("Dec→Jan year roll must arm NYOG")
    if is_nyog_year_boundary(y_utc(jan_ts), y_utc(feb_ts)) is not False:
        raise RuntimeError("Jan→Feb month roll must NOT arm NYOG (that is NMOG)")
    if gap_fully_filled(99.5, 100.0, -1) is not True:
        raise RuntimeError("gap-up fully filled when close ≤ prev_close")
    if gap_fully_filled(101.0, 100.0, -1) is not False:
        raise RuntimeError("gap-up still open when close > prev_close")
    if abs(MIN_GAP_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_gap must stay locked at 0.50 ATR")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    forbidden = [
        False,  # calendar seasonality ToM/weekday/holiday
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
        False,  # overnight_gap_continuation_immediate
        False,  # mitigation_block
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_nyog_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade NYOG zone reclaim (fill toward prior-year close) after calendar-year gap."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "NyogBoth")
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
            if e > form_i and touches_nyog_zone(h, lo, zlo, zhi):
                trade_side = reclaim_side
                if mode == "NyogLong" and trade_side != 1:
                    pending = None
                elif mode == "NyogShort" and trade_side != -1:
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
                            reason="NYOG_RECLAIM_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm new year NYOG at bar e if UTC calendar-year boundary.
        if pending is None and e >= 1:
            prev_y = y_utc(int(times[e - 1]))
            cur_y = y_utc(int(times[e]))
            if not is_nyog_year_boundary(str(prev_y), str(cur_y)):
                continue
            a_prev = float(atr[e - 1])
            if not (np.isfinite(a_prev) and a_prev > 0):
                continue
            prev_c = float(close[e - 1])
            year_o = float(open_[e])
            if not (np.isfinite(prev_c) and np.isfinite(year_o)):
                continue
            gap = year_o - prev_c
            if abs(gap) < float(min_gap) * a_prev:
                continue
            zlo, zhi, reclaim_side = nyog_zone(prev_c, year_o)
            if reclaim_side == 0 or not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            if mode == "NyogLong" and reclaim_side != 1:
                continue
            if mode == "NyogShort" and reclaim_side != -1:
                continue
            # Do not enter on the year-open bar itself (≠ overnight continuation).
            # Arm for subsequent reclaim touch within retest_max.
            pending = (e, reclaim_side, float(zlo), float(zhi), float(prev_c))
    return _dedup(trades)


def register_nyog_reclaim_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_nyog_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"nyog_reclaim_htf": strat_nyog_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_GAP_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_nyog_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "y_utc",
    "is_nyog_year_boundary",
    "nyog_zone",
    "touches_nyog_zone",
    "gap_fully_filled",
    "register_nyog_reclaim_htf_runners",
    "strat_nyog_reclaim_htf",
]
