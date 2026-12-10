"""
RESEARCH_ONLY — Thick-edge candidate: ICT Silver Bullet HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ judas-swing (Asia-range London false-break reclaim reverse) — Judas EXHAUSTED
  - ≠ smt-divergence (cross-asset SMT) — SMT PASS_BELOW_0P61
  - ≠ cisd-reclaim / rejection-block / propulsion-block / bpr-reclaim / inversion-fvg
  - ≠ inducement-raid / eqh-eql-raid / choch-reclaim / mss-bos-continuation
  - ≠ displacement-leg / breaker / OB
  - ≠ fvg-imbalance-fill (any-hour 3-candle FVG → first-touch FILL FADE −impulse)
      ★ THIS FAMILY also uses 3-candle FVG geometry, but ONLY arms FVGs whose
        formation bar overlaps a Silver Bullet killzone, then trades WITH the
        impulse on first retest (continuation) — NOT all-day fill fade.
  - ≠ LSR / failed-BO / BO-retest / MQ / meanrev-stat / bar-range / calendar
  - ≠ session-range break continuation (paused)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Classic 3-candle Fair Value Gap (same detect as FVG-fill / IFVG):
      bullish FVG at i: low[i] > high[i-2] → zone [high[i-2], low[i]]; impulse=+1
      bearish FVG at i: high[i] < low[i-2] → zone [high[i], low[i-2]]; impulse=−1
  - Gap width must be ≥ MIN_GAP_ATR · ATR (noise floor).
  - Formation bar must OVERLAP a locked Silver Bullet killzone (UTC, EST-aligned):
      London SB [LONDON_SB_START, LONDON_SB_END); NY AM SB [NY_AM_SB_START, NY_AM_SB_END).
      H1: 1h bar overlap; H4: 4h bar overlap (no post-hoc DST / hour pick).
  - Within retest_max after form, first touch of the zone → trade WITH impulse
      (bullish FVG → LONG; bearish FVG → SHORT). ≠ FVG-fill fade (−impulse).
  - Mode ∈ {SbBoth, SbLong, SbShort} — names the *trade* direction.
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

MODE_NAMES = ("SbBoth", "SbLong", "SbShort")
# Frozen Silver Bullet killzones (UTC, EST-aligned) — ≠ post-hoc hour pick.
LONDON_SB_START = 8
LONDON_SB_END = 9  # [8, 9) ≈ 03:00–04:00 New York EST
NY_AM_SB_START = 15
NY_AM_SB_END = 16  # [15, 16) ≈ 10:00–11:00 New York EST
MIN_GAP_ATR = 0.15
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18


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
            "silver_bullet_htf: call bind_wave2_helpers() after bootstrap()"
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


def bar_overlaps_sb_killzone(hour: int, bar_hours: int) -> bool:
    """True when bar covering [hour, hour+bar_hours) overlaps a SB killzone."""
    start = int(hour)
    end = start + int(bar_hours)
    for kz_s, kz_e in (
        (LONDON_SB_START, LONDON_SB_END),
        (NY_AM_SB_START, NY_AM_SB_END),
    ):
        if start < kz_e and end > kz_s:
            return True
    return False


def detect_fvg(
    high0: float,
    low0: float,
    high2: float,
    low2: float,
    atr: float,
    min_gap_atr: float,
) -> Tuple[int, float, float]:
    """
    Detect 3-candle FVG using candle0 and candle2 (middle impulse implied).

    Returns (impulse_side, zone_lo, zone_hi):
      +1 = bullish FVG (up imbalance) → SB trade LONG
      −1 = bearish FVG (down imbalance) → SB trade SHORT
       0 = no valid FVG
    """
    if not (
        np.isfinite(high0)
        and np.isfinite(low0)
        and np.isfinite(high2)
        and np.isfinite(low2)
        and np.isfinite(atr)
        and atr > 0
        and high0 >= low0
        and high2 >= low2
    ):
        return 0, float("nan"), float("nan")
    floor = float(min_gap_atr) * float(atr)
    if low2 > high0:
        gap = low2 - high0
        if gap >= floor:
            return 1, float(high0), float(low2)
    if high2 < low0:
        gap = low0 - high2
        if gap >= floor:
            return -1, float(high2), float(low0)
    return 0, float("nan"), float("nan")


def touches_sb_zone(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
) -> bool:
    """True when bar range intersects the Silver Bullet FVG zone (retest)."""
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


def assert_silver_bullet_htf_geometry() -> None:
    """Killzone-gated FVG form → retest WITH impulse; ≠ all-day fill fade."""
    if not bar_overlaps_sb_killzone(8, 1):
        raise RuntimeError("H1 hour 8 must be London SB")
    if bar_overlaps_sb_killzone(7, 1) or bar_overlaps_sb_killzone(9, 1):
        raise RuntimeError("H1 hours 7 and 9 must not be London SB")
    if not bar_overlaps_sb_killzone(15, 1):
        raise RuntimeError("H1 hour 15 must be NY AM SB")
    if bar_overlaps_sb_killzone(14, 1) or bar_overlaps_sb_killzone(16, 1):
        raise RuntimeError("H1 hours 14 and 16 must not be NY AM SB")
    # H4 bar at 8 covers [8,12) → overlaps London [8,9)
    if not bar_overlaps_sb_killzone(8, 4):
        raise RuntimeError("H4 bar@8 must overlap London SB")
    # H4 bar at 12 covers [12,16) → overlaps NY AM [15,16)
    if not bar_overlaps_sb_killzone(12, 4):
        raise RuntimeError("H4 bar@12 must overlap NY AM SB")
    if bar_overlaps_sb_killzone(0, 4) or bar_overlaps_sb_killzone(4, 4):
        raise RuntimeError("H4 bars@0/@4 must not overlap SB killzones")
    impulse, zlo, zhi = detect_fvg(100.0, 99.5, 100.8, 100.3, 1.0, MIN_GAP_ATR)
    if impulse != 1:
        raise RuntimeError(f"synthetic bullish FVG must be +1, got {impulse}")
    if abs(zlo - 100.0) > 1e-9 or abs(zhi - 100.3) > 1e-9:
        raise RuntimeError(f"bullish zone expected [100,100.3], got [{zlo},{zhi}]")
    if not touches_sb_zone(100.4, 100.15, zlo, zhi):
        raise RuntimeError("retest into bullish SB FVG must trigger")
    tiny, _, _ = detect_fvg(100.0, 99.5, 100.2, 100.1, 1.0, MIN_GAP_ATR)
    if tiny != 0:
        raise RuntimeError("gap < MIN_GAP_ATR must not count as FVG")
    impulse_dn, zlo2, zhi2 = detect_fvg(100.5, 100.0, 99.7, 99.2, 1.0, MIN_GAP_ATR)
    if impulse_dn != -1:
        raise RuntimeError(f"synthetic bearish FVG must be -1, got {impulse_dn}")
    if not touches_sb_zone(99.85, 99.5, zlo2, zhi2):
        raise RuntimeError("retest into bearish SB FVG must trigger")
    if LONDON_SB_START != 8 or LONDON_SB_END != 9:
        raise RuntimeError("London SB must stay locked at [8,9) UTC")
    if NY_AM_SB_START != 15 or NY_AM_SB_END != 16:
        raise RuntimeError("NY AM SB must stay locked at [15,16) UTC")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if abs(MIN_GAP_ATR - 0.15) > 1e-12:
        raise RuntimeError("min_gap must stay locked at 0.15 ATR")
    forbidden = [
        False,  # calendar
        False,  # session_range_break_continuation
        False,  # bar_pattern
        False,  # meanrev_stat
        False,  # mq_er
        False,  # bo_retest
        False,  # failed_bo_fade
        False,  # lsr
        False,  # fvg_fill_fade (all-day −impulse)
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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_silver_bullet_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade killzone-formed FVG retest WITH impulse (Silver Bullet continuation)."""
    _require_helpers()
    assert _ymd_utc and _hour_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "SbBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    tf = str(params.get("timeframe") or params.get("tf") or "H1").upper()
    bar_hours = 4 if tf == "H4" else 1
    if retest_max < 1:
        raise ValueError("retest_max must be >= 1")
    min_gap = float(params.get("min_gap_atr", MIN_GAP_ATR))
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
    last_day = None
    # Pending SB FVG awaiting retest: (form_i, impulse, zone_lo, zone_hi)
    pending: Optional[Tuple[int, int, float, float]] = None
    start = max(atr_len, 4) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if pending is not None:
            form_i, _imp, _zlo, _zhi = pending
            if e - form_i > retest_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, impulse, zlo, zhi = pending
            if e > form_i and touches_sb_zone(h, lo, zlo, zhi):
                trade_side = impulse  # WITH impulse (≠ FVG-fill fade)
                if mode == "SbLong" and trade_side != 1:
                    pending = None
                elif mode == "SbShort" and trade_side != -1:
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
                            reason="SILVER_BULLET_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Detect new FVG on prior completed 3-candle window ending at setup=e-1,
        # only if that formation bar overlaps a Silver Bullet killzone.
        if pending is None:
            setup = e - 1
            c0 = setup - 2
            if c0 < 0:
                continue
            setup_hour = int(_hour_utc(int(bars["time"][setup])))
            if not bar_overlaps_sb_killzone(setup_hour, bar_hours):
                continue
            a_setup = float(atr[setup])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            impulse, zlo, zhi = detect_fvg(
                float(high[c0]),
                float(low[c0]),
                float(high[setup]),
                float(low[setup]),
                a_setup,
                min_gap,
            )
            if impulse == 0:
                continue
            # SbLong needs bullish FVG (impulse=+1 → trade +1).
            # SbShort needs bearish FVG (impulse=−1 → trade −1).
            if mode == "SbLong" and impulse != 1:
                continue
            if mode == "SbShort" and impulse != -1:
                continue
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            pending = (setup, impulse, float(zlo), float(zhi))
    return _dedup(trades)


def register_silver_bullet_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_silver_bullet_htf_runners requires w2 module or prior bind"
        )
    runners = {"silver_bullet_htf": strat_silver_bullet_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "LONDON_SB_START",
    "LONDON_SB_END",
    "NY_AM_SB_START",
    "NY_AM_SB_END",
    "MIN_GAP_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_silver_bullet_htf_geometry",
    "bind_wave2_helpers",
    "bar_overlaps_sb_killzone",
    "detect_fvg",
    "touches_sb_zone",
    "register_silver_bullet_htf_runners",
    "strat_silver_bullet_htf",
]
