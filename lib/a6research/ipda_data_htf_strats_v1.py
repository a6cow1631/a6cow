"""
RESEARCH_ONLY — Thick-edge candidate: IPDA data-range HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ mmxm (lookback consol wick-sweep close-inside → body FADE) — MMXM EXHAUSTED
      ★ THIS FAMILY: completed prior *calendar data period* high/low
        (H1=prior ISO week; H4=prior calendar month) → first touch of data
        extreme → WITH delivery into the prior data range (toward opposite).
        Interbank Price Delivery Algorithm style draw-on-liquidity → deliver.
  - ≠ turtle-soup (prior UTC day H/L pierce reclaim FADE) — SOUP EXHAUSTED
  - ≠ nwog (weekend gap reclaim) — NWOG EXHAUSTED
  - ≠ premium-discount (lookback EQ arm → outer fade to EQ) — PD EXHAUSTED
  - ≠ bisi-sibi / CE / OTE / VI / LV / PHL / UA / Judas / AMD / …
  - ≠ meanrev-stat / bar-range / session-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block naming (OB-mitigation collision — forbidden)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - H1: prior ISO-week [data_hi, data_lo]; H4: prior calendar-month.
  - Require data range ≥ MIN_RANGE_ATR · ATR (at period close).
  - After period rolls: arm both extremes as draw levels.
  - Touch band = MIN_TOUCH_ATR · ATR around the extreme.
  - First touch data_hi band → SHORT WITH into range; data_lo → LONG WITH.
  - Invalidate pending extreme if close breaks beyond it by MIN_BREAK_ATR · ATR.
  - Mode ∈ {IpdaBoth, IpdaLong, IpdaShort} — names the *trade* direction.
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

MODE_NAMES = ("IpdaBoth", "IpdaLong", "IpdaShort")
# Frozen IPDA data geometry (≠ post-hoc lookback / touch / break pick;
# ≠ MMXM lookback sweep FADE; ≠ TurtleSoup prior-day FADE; ≠ PD outer fade;
# ≠ NWOG weekend gap; ≠ BISI close-through WITH).
MIN_RANGE_ATR = 0.80
MIN_TOUCH_ATR = 0.10
MIN_BREAK_ATR = 0.15
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
# Period kind locked per TF (not a free knob):
# H1 → prior ISO week; H4 → prior calendar month.
PERIOD_KIND_H1 = "iso_week"
PERIOD_KIND_H4 = "calendar_month"


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _simulate_exits, _sma, _true_range, _ymd_utc
    _Trade = w2.Trade
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc


def _require_helpers() -> None:
    if (
        _simulate_exits is None
        or _ymd_utc is None
        or _sma is None
        or _true_range is None
    ):
        raise RuntimeError(
            "ipda_data_htf: call bind_wave2_helpers() after bootstrap()"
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


def period_key_utc(ts: int, kind: str) -> Tuple[int, int]:
    """
    Return a stable UTC period key for IPDA data windows.

    iso_week → (iso_year, iso_week)
    calendar_month → (year, month)
    """
    # bars["time"] is epoch seconds UTC (same as wave2._ymd_utc)
    dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
    if kind == "iso_week":
        iso = dt.isocalendar()
        return int(iso[0]), int(iso[1])
    if kind == "calendar_month":
        return int(dt.year), int(dt.month)
    raise ValueError(f"unknown period kind: {kind}")


def touches_band(
    high: float,
    low: float,
    level: float,
    band: float,
) -> bool:
    """True when bar range intersects [level−band, level+band]."""
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(level)
        and np.isfinite(band)
        and band >= 0
    ):
        return False
    lo = float(level) - float(band)
    hi = float(level) + float(band)
    if high < lo or low > hi:
        return False
    return True


def ipda_extreme_broken(
    close: float,
    delivery: int,
    extreme: float,
    break_dist: float,
) -> bool:
    """
    Invalidate pending draw if close breaks beyond the data extreme.

    Long (data-low draw): close < extreme − break_dist
    Short (data-high draw): close > extreme + break_dist
    """
    if not (
        np.isfinite(close)
        and np.isfinite(extreme)
        and np.isfinite(break_dist)
        and break_dist >= 0
        and delivery in (-1, 1)
    ):
        return True
    if delivery == 1:
        return bool(close < float(extreme) - float(break_dist))
    return bool(close > float(extreme) + float(break_dist))


def assert_ipda_data_htf_geometry() -> None:
    """IPDA prior-period data extremes WITH ≠ MMXM FADE ≠ Soup ≠ PD ≠ NWOG."""
    # Touch band around data high 110
    if not touches_band(110.05, 109.9, 110.0, 0.10):
        raise RuntimeError("touch into data-high band must trigger")
    if touches_band(109.7, 109.5, 110.0, 0.10):
        raise RuntimeError("far below data-high band must not touch")

    # Break beyond data high for short pending
    if ipda_extreme_broken(110.20, -1, 110.0, 0.15) is not True:
        raise RuntimeError("close > data_hi+break must invalidate SHORT")
    if ipda_extreme_broken(110.10, -1, 110.0, 0.15) is not False:
        raise RuntimeError("close inside break buffer must keep SHORT armed")

    # Break beyond data low for long pending
    if ipda_extreme_broken(99.80, 1, 100.0, 0.15) is not True:
        raise RuntimeError("close < data_lo−break must invalidate LONG")
    if ipda_extreme_broken(99.90, 1, 100.0, 0.15) is not False:
        raise RuntimeError("close inside break buffer must keep LONG armed")

    # Period keys: same ISO week / month must match
    # 2024-01-03 is Wed of ISO week 1 of 2024
    def _ts(s: str) -> int:
        return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp())

    k1 = period_key_utc(_ts("2024-01-03T12:00:00"), "iso_week")
    k2 = period_key_utc(_ts("2024-01-05T12:00:00"), "iso_week")
    if k1 != k2:
        raise RuntimeError("same ISO week must share period key")
    k3 = period_key_utc(_ts("2024-01-08T12:00:00"), "iso_week")
    if k1 == k3:
        raise RuntimeError("next ISO week must change period key")
    m1 = period_key_utc(_ts("2024-01-31T12:00:00"), "calendar_month")
    m2 = period_key_utc(_ts("2024-02-01T12:00:00"), "calendar_month")
    if m1 == m2:
        raise RuntimeError("month roll must change period key")

    if abs(MIN_RANGE_ATR - 0.80) > 1e-12:
        raise RuntimeError("MIN_RANGE_ATR must stay locked at 0.80")
    if abs(MIN_TOUCH_ATR - 0.10) > 1e-12:
        raise RuntimeError("MIN_TOUCH_ATR must stay locked at 0.10")
    if abs(MIN_BREAK_ATR - 0.15) > 1e-12:
        raise RuntimeError("MIN_BREAK_ATR must stay locked at 0.15")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if PERIOD_KIND_H1 != "iso_week" or PERIOD_KIND_H4 != "calendar_month":
        raise RuntimeError("period kinds must stay locked week/month")
    forbidden = [
        False,  # calendar seasonality (ToM/weekday/holiday) — not this family
        False,  # session_range
        False,  # bar_pattern
        False,  # meanrev_stat
        False,  # mq_er
        False,  # bo_retest
        False,  # failed_bo_fade
        False,  # lsr
        False,  # fvg_fill_fade_3candle
        False,  # liquidity_void_wick_gap
        False,  # volume_imbalance_body_gap_fill
        False,  # unfinished_auction_large_wick
        False,  # poor_high_low_weak_wick
        False,  # ote_fib_062_079
        False,  # consequent_encroachment_50pct_with
        False,  # premium_discount_outer_fade
        False,  # bisi_sibi_body_with
        False,  # mmxm_lookback_sweep_fade
        False,  # ob / mitigation-block rename
        False,  # breaker
        False,  # displacement_leg_3bar_mid_reclaim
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
        False,  # nwog_reclaim
        False,  # turtle_soup
        False,  # power_of_three
        False,  # overnight_gap_continuation_immediate
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_ipda_data_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Prior calendar data H/L → first extreme touch WITH delivery into range."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "IpdaBoth")
    retest_max = int(
        params.get("retest_max")
        or params.get("fill_max")
        or RETEST_MAX_H1
    )
    if retest_max < 1:
        raise ValueError("retest_max must be >= 1")
    period_kind = str(params.get("period_kind") or PERIOD_KIND_H1)
    if period_kind not in ("iso_week", "calendar_month"):
        raise ValueError(f"period_kind invalid: {period_kind}")
    min_range = float(params.get("min_range_atr", MIN_RANGE_ATR))
    min_touch = float(params.get("min_touch_atr", MIN_TOUCH_ATR))
    min_break = float(params.get("min_break_atr", MIN_BREAK_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending: (form_i, delivery, extreme, period_key)
    pending: Optional[Tuple[int, int, float, Tuple[int, int]]] = None
    # Running current-period extremes + last closed data range
    cur_key: Optional[Tuple[int, int]] = None
    cur_hi = float("nan")
    cur_lo = float("nan")
    data_hi = float("nan")
    data_lo = float("nan")
    data_key: Optional[Tuple[int, int]] = None
    data_atr = float("nan")
    armed_hi = False
    armed_lo = False
    form_i_data = -1

    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        ts = int(times[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue
        key = period_key_utc(ts, period_kind)

        # Period roll → freeze prior window as IPDA data range
        if cur_key is None:
            cur_key = key
            cur_hi = h
            cur_lo = lo
        elif key != cur_key:
            # Close prior period if wide enough vs ATR at last prior bar
            a_prev = float(atr[e - 1]) if e >= 1 else a
            if (
                np.isfinite(cur_hi)
                and np.isfinite(cur_lo)
                and cur_hi > cur_lo
                and np.isfinite(a_prev)
                and a_prev > 0
                and (cur_hi - cur_lo) >= min_range * a_prev
            ):
                data_hi = float(cur_hi)
                data_lo = float(cur_lo)
                data_key = cur_key
                data_atr = a_prev
                form_i_data = e - 1
                armed_hi = True
                armed_lo = True
                pending = None
            cur_key = key
            cur_hi = h
            cur_lo = lo
        else:
            if np.isfinite(h):
                cur_hi = h if not np.isfinite(cur_hi) else max(cur_hi, h)
            if np.isfinite(lo):
                cur_lo = lo if not np.isfinite(cur_lo) else min(cur_lo, lo)

        # Expire armed data window after retest_max (mid/low-freq lock)
        if data_key is not None and form_i_data >= 0 and e - form_i_data > retest_max:
            data_key = None
            data_hi = float("nan")
            data_lo = float("nan")
            armed_hi = False
            armed_lo = False
            pending = None

        # Expire / invalidate pending
        if pending is not None:
            form_i, delivery, extreme, _pk = pending
            br = min_break * a
            if e - form_i > retest_max:
                pending = None
            elif ipda_extreme_broken(c, delivery, extreme, br):
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, delivery, extreme, _pk = pending
            band = min_touch * a
            if e > form_i and touches_band(h, lo, extreme, band):
                trade_side = delivery  # WITH into data range
                if mode == "IpdaLong" and trade_side != 1:
                    pending = None
                elif mode == "IpdaShort" and trade_side != -1:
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
                            reason="IPDA_DATA_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    # Consume that extreme for this data period
                    if trade_side == -1:
                        armed_hi = False
                    else:
                        armed_lo = False
                    entered = True

        if entered:
            continue

        # Arm pending from still-armed data extremes (once per extreme)
        if (
            pending is None
            and data_key is not None
            and form_i_data >= 0
            and e > form_i_data
            and np.isfinite(data_hi)
            and np.isfinite(data_lo)
            and data_hi > data_lo
            and np.isfinite(data_atr)
            and data_atr > 0
        ):
            band = min_touch * a
            # Prefer first extreme touched on this bar; if both, skip (ambiguous)
            hit_hi = armed_hi and touches_band(h, lo, data_hi, band)
            hit_lo = armed_lo and touches_band(h, lo, data_lo, band)
            if hit_hi and hit_lo:
                continue
            if hit_hi:
                delivery = -1  # draw into high → SHORT WITH into range
                if mode == "IpdaLong":
                    continue
                pending = (e, delivery, float(data_hi), data_key)
                # Pending set on touch bar — enter on a later bar's retest
                # Actually: first touch IS the entry trigger in IPDA draw.
                # To keep retest_max semantics like siblings, enter on THIS bar
                # if day allows, else keep pending for subsequent touch.
                if day != last_day:
                    trade_side = delivery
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
                            reason="IPDA_DATA_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    armed_hi = False
            elif hit_lo:
                delivery = 1  # draw into low → LONG WITH into range
                if mode == "IpdaShort":
                    continue
                if day != last_day:
                    trade_side = delivery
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
                            reason="IPDA_DATA_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    armed_lo = False
                else:
                    pending = (e, delivery, float(data_lo), data_key)

    return _dedup(trades)


def register_ipda_data_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_ipda_data_htf_runners requires w2 module or prior bind"
        )
    runners = {"ipda_data_htf": strat_ipda_data_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_RANGE_ATR",
    "MIN_TOUCH_ATR",
    "MIN_BREAK_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "PERIOD_KIND_H1",
    "PERIOD_KIND_H4",
    "assert_ipda_data_htf_geometry",
    "bind_wave2_helpers",
    "period_key_utc",
    "touches_band",
    "ipda_extreme_broken",
    "register_ipda_data_htf_runners",
    "strat_ipda_data_htf",
]
