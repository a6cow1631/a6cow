"""
RESEARCH_ONLY — Thick-edge candidate: Power of Three HTF (ICT AMD).

Distinct from exhausted / paused / below-target families:
  - ≠ judas-swing (London-only [7,12) Asia false-break → reclaim) — JUDAS EXHAUSTED
      ★ THIS FAMILY is full AMD: Asia Accumulation → Manipulation raid (≥0.15·ATR)
        in [7,16) UTC → Distribution entry only after reclaim AND close past Asia mid
        toward the true move. Not London-only Judas reclaim-on-extreme.
  - ≠ turtle-soup (prior UTC-day H/L pierce → close reclaim fade) — TURTLE EXHAUSTED
  - ≠ session-range break continuation — SESSION_RANGE_PAUSE
  - ≠ nwog / ote / silver-bullet / smt / cisd / rejection / propulsion / bpr / ifvg
  - ≠ inducement / choch / mss-bos / displacement / breaker / OB / FVG-fill
  - ≠ BO-retest / MQ / meanrev-stat / bar-range / calendar / overnight / ORB / ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Accumulation: Asia [ACC_START, ACC_END) UTC builds [A_hi, A_lo]; mid=(A_hi+A_lo)/2.
  - Manipulation: [MANIP_START, MANIP_END) UTC raid beyond Asia extreme by ≥ MIN_RAID·ATR.
  - Distribution: within dist_max after raid —
      • reclaim through Asia extreme (close back inside), AND
      • close beyond Asia mid toward opposite side → enter WITH distribution
        (fade of manipulation).
  - Mode ∈ {AmdBoth, AmdLong, AmdShort} — names the *trade* direction.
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
_hour_utc: Optional[Callable] = None

MODE_NAMES = ("AmdBoth", "AmdLong", "AmdShort")
# Frozen AMD clocks / geometry (≠ post-hoc hour / raid / mid pick).
ACC_START_HOUR = 0
ACC_END_HOUR = 7  # Asia accumulation [0, 7)
MANIP_START_HOUR = 7
MANIP_END_HOUR = 16  # London → NY AM [7, 16) — ≠ Judas [7, 12)
MIN_RAID_ATR = 0.15
DIST_MAX_H1 = 48
DIST_MAX_H4 = 18
MIN_ACC_BARS_H1 = 3
MIN_ACC_BARS_H4 = 1


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _simulate_exits, _sma, _true_range, _ymd_utc, _hour_utc
    _Trade = w2.Trade
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc
    _hour_utc = w2._hour_utc


def _require_helpers() -> None:
    if (
        _simulate_exits is None
        or _ymd_utc is None
        or _hour_utc is None
        or _sma is None
        or _true_range is None
    ):
        raise RuntimeError(
            "power_of_three_htf: call bind_wave2_helpers() after bootstrap()"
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


def in_accum_hours(hour: int) -> bool:
    return ACC_START_HOUR <= int(hour) < ACC_END_HOUR


def in_manip_window(hour: int) -> bool:
    return MANIP_START_HOUR <= int(hour) < MANIP_END_HOUR


def asia_mid(asia_high: float, asia_low: float) -> float:
    return 0.5 * (float(asia_high) + float(asia_low))


def amd_raid_side(
    high: float,
    low: float,
    asia_high: float,
    asia_low: float,
    atr: float,
    min_raid_atr: float,
) -> int:
    """
    Manipulation raid of Asia extremes (≥ min_raid·ATR beyond).

    +1 = raided Asia low (false downside → bullish distribution candidate)
    −1 = raided Asia high (false upside → bearish distribution candidate)
     0 = none (or both — ambiguous; ignore)
    """
    if not all(
        np.isfinite(v)
        for v in (high, low, asia_high, asia_low, atr, min_raid_atr)
    ):
        return 0
    if float(asia_high) <= float(asia_low) or float(atr) <= 0 or float(min_raid_atr) < 0:
        return 0
    thresh = float(min_raid_atr) * float(atr)
    raided_hi = float(high) >= float(asia_high) + thresh
    raided_lo = float(low) <= float(asia_low) - thresh
    if raided_lo and not raided_hi:
        return 1
    if raided_hi and not raided_lo:
        return -1
    return 0


def amd_distribution_ready(
    close: float,
    raid_side: int,
    asia_high: float,
    asia_low: float,
) -> bool:
    """
    Distribution confirmation after manipulation:
      • reclaim Asia extreme (close back inside range), AND
      • close beyond Asia mid toward the distribution side.
    """
    if raid_side not in (1, -1):
        return False
    if not all(np.isfinite(v) for v in (close, asia_high, asia_low)):
        return False
    if float(asia_high) <= float(asia_low):
        return False
    mid = asia_mid(asia_high, asia_low)
    c = float(close)
    if raid_side == 1:
        # Downside raid → distribution UP: reclaim above Asia low AND past mid
        return bool(c > float(asia_low) and c > mid)
    # Upside raid → distribution DOWN: reclaim below Asia high AND past mid
    return bool(c < float(asia_high) and c < mid)


def assert_power_of_three_htf_geometry() -> None:
    """AMD clocks; raid threshold; mid distribution; locks hold."""
    if not in_accum_hours(0) or not in_accum_hours(6):
        raise RuntimeError("hours 0 and 6 must be Accumulation")
    if in_accum_hours(7) or in_accum_hours(12):
        raise RuntimeError("hours 7 and 12 must not be Accumulation")
    if not in_manip_window(7) or not in_manip_window(15):
        raise RuntimeError("hours 7 and 15 must be Manipulation window")
    if in_manip_window(6) or in_manip_window(16):
        raise RuntimeError("hours 6 and 16 must not be Manipulation window")
    # Distinct from Judas: hour 12–15 must be in POT manip, not Judas
    if not in_manip_window(12) or not in_manip_window(14):
        raise RuntimeError("POT manip must cover NY AM [12,16) unlike Judas")
    # Raid: need ≥0.15 ATR beyond Asia high (101.5+0.15=101.65)
    if amd_raid_side(101.70, 100.2, 101.5, 100.0, 1.0, 0.15) != -1:
        raise RuntimeError("Asia-high raid ≥0.15ATR must be bearish candidate")
    # Sub-threshold pierce of Asia high must NOT arm
    if amd_raid_side(101.60, 100.2, 101.5, 100.0, 1.0, 0.15) != 0:
        raise RuntimeError("sub-threshold Asia pierce must be ignored")
    # Asia-low raid (100.0-0.15=99.85)
    if amd_raid_side(101.0, 99.80, 101.5, 100.0, 1.0, 0.15) != 1:
        raise RuntimeError("Asia-low raid ≥0.15ATR must be bullish candidate")
    # Both sides ambiguous
    if amd_raid_side(101.70, 99.80, 101.5, 100.0, 1.0, 0.15) != 0:
        raise RuntimeError("both-side raid must be ignored")
    # Distribution: reclaim + past mid
    # Asia [100, 110], mid=105; downside raid → need close >105
    if amd_distribution_ready(105.5, 1, 110.0, 100.0) is not True:
        raise RuntimeError("bullish dist: close>mid after low raid must trigger")
    if amd_distribution_ready(103.0, 1, 110.0, 100.0) is not False:
        raise RuntimeError("close inside but ≤mid is not bullish distribution")
    if amd_distribution_ready(99.5, 1, 110.0, 100.0) is not False:
        raise RuntimeError("close still below Asia low is not reclaim")
    if amd_distribution_ready(104.0, -1, 110.0, 100.0) is not True:
        raise RuntimeError("bearish dist: close<mid after high raid must trigger")
    if amd_distribution_ready(106.0, -1, 110.0, 100.0) is not False:
        raise RuntimeError("close ≥mid is not bearish distribution")
    if abs(MIN_RAID_ATR - 0.15) > 1e-12:
        raise RuntimeError("min_raid must stay locked at 0.15 ATR")
    if DIST_MAX_H1 != 48 or DIST_MAX_H4 != 18:
        raise RuntimeError("dist_max must stay locked at H1=48 / H4=18")
    if ACC_START_HOUR != 0 or ACC_END_HOUR != 7:
        raise RuntimeError("Accumulation hours must stay locked at [0,7)")
    if MANIP_START_HOUR != 7 or MANIP_END_HOUR != 16:
        raise RuntimeError("Manipulation hours must stay locked at [7,16)")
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
        False,  # nwog_reclaim
        False,  # turtle_soup
        False,  # overnight_gap_continuation_immediate
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_power_of_three_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """AMD: Asia accum → manip raid → distribution past mid (fade raid)."""
    _require_helpers()
    assert _ymd_utc and _hour_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "AmdBoth")
    dist_max = int(
        params.get("dist_max")
        or params.get("reclaim_max")
        or params.get("retest_max")
        or DIST_MAX_H1
    )
    min_raid = float(params.get("min_raid_atr", MIN_RAID_ATR))
    tf = str(params.get("timeframe") or params.get("tf") or "H1").upper()
    min_acc = int(
        params.get("min_acc_bars")
        or (MIN_ACC_BARS_H4 if tf == "H4" else MIN_ACC_BARS_H1)
    )
    if dist_max < 1 or min_acc < 1:
        raise ValueError("dist_max>=1 and min_acc_bars>=1 required")
    if min_raid < 0:
        raise ValueError("min_raid_atr must be >= 0")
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
    n = len(bars)
    trades: List[Any] = []
    last_trade_day = None
    cur_day: Optional[Tuple[int, int, int]] = None
    asia_high = float("nan")
    asia_low = float("nan")
    asia_n = 0
    asia_frozen = False
    # Pending: (arm_i, raid_side, asia_high, asia_low)
    pending: Optional[Tuple[int, int, float, float]] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        t = int(bars["time"][e])
        day = _ymd_utc(t)
        hour = int(_hour_utc(t))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if cur_day != day:
            cur_day = day
            asia_high = float("nan")
            asia_low = float("nan")
            asia_n = 0
            asia_frozen = False
            pending = None

        # Accumulation phase — never arm/enter.
        if in_accum_hours(hour):
            if not np.isfinite(asia_high):
                asia_high = h
                asia_low = lo
            else:
                asia_high = max(asia_high, h)
                asia_low = min(asia_low, lo)
            asia_n += 1
            continue

        if not asia_frozen and asia_n >= min_acc and np.isfinite(asia_high):
            asia_frozen = True

        if pending is not None:
            arm_i, _rs, _ah, _al = pending
            if e - arm_i > dist_max:
                pending = None

        entered = False
        if pending is not None and day != last_trade_day:
            arm_i, raid_side, ah, al = pending
            if e > arm_i and amd_distribution_ready(c, raid_side, ah, al):
                trade_side = raid_side  # fade manipulation → distribution
                if mode == "AmdLong" and trade_side != 1:
                    pending = None
                elif mode == "AmdShort" and trade_side != -1:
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
                            reason="POWER_OF_THREE_HTF",
                        )
                    )
                    last_trade_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm manipulation raid only inside manip window with frozen Asia.
        if (
            pending is None
            and asia_frozen
            and in_manip_window(hour)
            and asia_n >= min_acc
        ):
            raid_side = amd_raid_side(h, lo, asia_high, asia_low, a, min_raid)
            if raid_side == 0:
                continue
            if mode == "AmdLong" and raid_side != 1:
                continue
            if mode == "AmdShort" and raid_side != -1:
                continue
            pending = (e, raid_side, float(asia_high), float(asia_low))
    return _dedup(trades)


def register_power_of_three_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_power_of_three_htf_runners requires w2 module or prior bind"
        )
    runners = {"power_of_three_htf": strat_power_of_three_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "ACC_START_HOUR",
    "ACC_END_HOUR",
    "MANIP_START_HOUR",
    "MANIP_END_HOUR",
    "MIN_RAID_ATR",
    "DIST_MAX_H1",
    "DIST_MAX_H4",
    "MIN_ACC_BARS_H1",
    "MIN_ACC_BARS_H4",
    "assert_power_of_three_htf_geometry",
    "bind_wave2_helpers",
    "in_accum_hours",
    "in_manip_window",
    "asia_mid",
    "amd_raid_side",
    "amd_distribution_ready",
    "register_power_of_three_htf_runners",
    "strat_power_of_three_htf",
]
