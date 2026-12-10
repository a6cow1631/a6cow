"""
RESEARCH_ONLY — Thick-edge candidate: displacement-leg reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ breaker-block-retest (failed-OB flip retest) — breaker FAMILY_EXHAUSTED
  - ≠ order-block-mitigation (OB first-touch mitigation continuation) — OB FAMILY_EXHAUSTED
  - ≠ fvg-imbalance-fill (3-candle FVG first-touch fill fade) — FVG PASS_BELOW_0P61
  - ≠ liquidity-sweep-reclaim (wick Donchian sweep then close reclaim fade) — LSR EXHAUSTED
  - ≠ failed-breakout-fade (close-BO then fail-through fade) — FBF FAMILY_EXHAUSTED
  - ≠ breakout-retest continuation (BO then retest reclaim continue) — BO-retest EXHAUSTED
  - ≠ Kaufman ER momentum-quality continuation (MQ FAMILY_EXHAUSTED)
  - ≠ kpss / adf / half-life / hurst / VR / RACF meanrev-stat (MEANREV_STAT_PAUSE)
  - ≠ bar-range (WR7 / NR7 / outside / inside / vol-compression) — BAR_PATTERN_PAUSE
  - ≠ atr-expansion / vol-regime-gate / session-orb / asia|london|ny-range
  - ≠ session-overlap / turn-of-month / weekday / holiday — CALENDAR_PAUSE
  - ≠ overnight-gap / W33 M5 FAILFADE product core / Donchian immediate-entry
  - ≠ EMA / carry / residual / ultrashort / xs-mom / pullback-to-MA reclaim

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Displacement LEG over fixed LEG_LEN bars ending at form bar:
      bullish: (close[form]−leg_lo) ≥ MIN_DISP_ATR·ATR ∧ close[form] > open[leg_start]
        → mid = 0.5·(leg_lo+leg_hi); impulse=+1
      bearish: (leg_hi−close[form]) ≥ MIN_DISP_ATR·ATR ∧ close[form] < open[leg_start]
        → mid; impulse=−1
  - Within pull_max after form: price must pull into equilibrium (bull: low≤mid; bear: high≥mid).
  - Within reclaim_max after the pull bar: CLOSE reclaims through mid in impulse direction
      (bull: close>mid → long; bear: close<mid → short). Continuation of the leg — not fade.
  - Mode ∈ {LegBoth, LegLong, LegShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ breaker flip; ≠ OB mitigation; ≠ FVG fill-fade; ≠ LSR; ≠ failed-BO-fade;
    ≠ BO-retest continuation; ≠ MQ ER; ≠ meanrev-stat; ≠ calendar; ≠ session-range;
    ≠ bar-pattern; ≠ W33 FAILFADE retune.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("LegBoth", "LegLong", "LegShort")
# Frozen windows / displacement floor (≠ post-hoc pull_max / reclaim_max / min_disp / leg_len pick).
LEG_LEN = 3
PULL_MAX_H1 = 48
PULL_MAX_H4 = 18
RECLAIM_MAX_H1 = 48
RECLAIM_MAX_H4 = 18
MIN_DISP_ATR = 0.75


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
            "displacement_leg_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def detect_displacement_leg(
    open_start: float,
    high_win: np.ndarray,
    low_win: np.ndarray,
    close_form: float,
    atr: float,
    min_disp_atr: float,
) -> Tuple[int, float, float, float]:
    """
    Detect a LEG_LEN-bar displacement ending at form.

    Returns (impulse_side, leg_lo, leg_hi, mid):
      +1 = bullish leg; −1 = bearish leg; 0 = none
    """
    if not (
        np.isfinite(open_start)
        and np.isfinite(close_form)
        and np.isfinite(atr)
        and atr > 0
        and open_start > 0
        and close_form > 0
        and len(high_win) >= 1
        and len(low_win) == len(high_win)
        and np.all(np.isfinite(high_win))
        and np.all(np.isfinite(low_win))
    ):
        return 0, float("nan"), float("nan"), float("nan")
    leg_lo = float(np.min(low_win))
    leg_hi = float(np.max(high_win))
    if not (leg_hi > leg_lo):
        return 0, float("nan"), float("nan"), float("nan")
    floor = float(min_disp_atr) * float(atr)
    mid = 0.5 * (leg_lo + leg_hi)
    if close_form > open_start and (close_form - leg_lo) >= floor:
        return 1, leg_lo, leg_hi, mid
    if close_form < open_start and (leg_hi - close_form) >= floor:
        return -1, leg_lo, leg_hi, mid
    return 0, float("nan"), float("nan"), float("nan")


def pulls_into_mid(
    impulse: int,
    high: float,
    low: float,
    mid: float,
) -> bool:
    """True when bar first retraces into leg equilibrium from the impulse side."""
    if not (
        impulse in (1, -1)
        and np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(mid)
    ):
        return False
    if impulse == 1:
        return low <= mid
    return high >= mid


def reclaim_side_from_close(
    impulse: int,
    close: float,
    mid: float,
) -> int:
    """
    After pullback, close reclaim through mid in impulse direction.
      bullish: close > mid → +1; bearish: close < mid → −1; else 0
    """
    if not (
        impulse in (1, -1)
        and np.isfinite(close)
        and np.isfinite(mid)
    ):
        return 0
    if impulse == 1 and close > mid:
        return 1
    if impulse == -1 and close < mid:
        return -1
    return 0


def assert_displacement_leg_reclaim_htf_geometry() -> None:
    """Leg arms; pull into mid; reclaim continues impulse; tiny disp rejected."""
    highs = np.asarray([100.0, 100.8, 101.5], dtype=np.float64)
    lows = np.asarray([99.5, 100.1, 100.6], dtype=np.float64)
    impulse, zlo, zhi, mid = detect_displacement_leg(
        99.8, highs, lows, 101.4, 1.0, MIN_DISP_ATR
    )
    if impulse != 1:
        raise RuntimeError(f"synthetic bullish leg must be +1, got {impulse}")
    if abs(zlo - 99.5) > 1e-9 or abs(zhi - 101.5) > 1e-9:
        raise RuntimeError(f"bullish leg range expected [99.5,101.5], got [{zlo},{zhi}]")
    expect_mid = 0.5 * (99.5 + 101.5)
    if abs(mid - expect_mid) > 1e-9:
        raise RuntimeError(f"mid expected {expect_mid}, got {mid}")
    if not pulls_into_mid(impulse, 100.9, 100.4, mid):
        raise RuntimeError("bullish pull into mid (low≤mid) must arm")
    # low still above mid → no pull
    if pulls_into_mid(impulse, 101.2, mid + 0.05, mid):
        raise RuntimeError("low above mid must not count as pull")
    rs = reclaim_side_from_close(impulse, mid + 0.1, mid)
    if rs != 1:
        raise RuntimeError(f"bullish reclaim close>mid must be +1, got {rs}")
    no_rc = reclaim_side_from_close(impulse, mid - 0.1, mid)
    if no_rc != 0:
        raise RuntimeError("close still below mid must not reclaim bullish leg")
    tiny_h = np.asarray([100.0, 100.2, 100.3], dtype=np.float64)
    tiny_l = np.asarray([99.9, 100.0, 100.1], dtype=np.float64)
    tiny, _, _, _ = detect_displacement_leg(
        100.0, tiny_h, tiny_l, 100.25, 1.0, MIN_DISP_ATR
    )
    if tiny != 0:
        raise RuntimeError("disp < MIN_DISP_ATR must not count as leg")
    # Bearish
    bh = np.asarray([101.5, 100.8, 100.0], dtype=np.float64)
    bl = np.asarray([100.6, 100.1, 99.5], dtype=np.float64)
    impulse_dn, _, _, mid2 = detect_displacement_leg(
        101.2, bh, bl, 99.6, 1.0, MIN_DISP_ATR
    )
    if impulse_dn != -1:
        raise RuntimeError(f"synthetic bearish leg must be -1, got {impulse_dn}")
    if not pulls_into_mid(impulse_dn, mid2 + 0.05, 99.8, mid2):
        raise RuntimeError("bearish pull into mid (high≥mid) must arm")
    rs_dn = reclaim_side_from_close(impulse_dn, mid2 - 0.1, mid2)
    if rs_dn != -1:
        raise RuntimeError(f"bearish reclaim close<mid must be -1, got {rs_dn}")
    if LEG_LEN != 3:
        raise RuntimeError("leg_len must stay locked at 3")
    if PULL_MAX_H1 != 48 or PULL_MAX_H4 != 18:
        raise RuntimeError("pull_max must stay locked at H1=48 / H4=18")
    if RECLAIM_MAX_H1 != 48 or RECLAIM_MAX_H4 != 18:
        raise RuntimeError("reclaim_max must stay locked at H1=48 / H4=18")
    if abs(MIN_DISP_ATR - 0.75) > 1e-12:
        raise RuntimeError("min_disp must stay locked at 0.75 ATR")
    calendar_gate = False
    session_range_gate = False
    bar_pattern_gate = False
    meanrev_stat_gate = False
    mq_er_gate = False
    bo_retest_cont = False
    failed_bo_fade = False
    liquidity_sweep_reclaim = False
    fvg_fill_fade = False
    ob_mitigation_cont = False
    breaker_retest = False
    if (
        calendar_gate
        or session_range_gate
        or bar_pattern_gate
        or meanrev_stat_gate
        or mq_er_gate
        or bo_retest_cont
        or failed_bo_fade
        or liquidity_sweep_reclaim
        or fvg_fill_fade
        or ob_mitigation_cont
        or breaker_retest
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "meanrev-stat / MQ-ER / BO-retest-continuation / failed-BO-fade / "
            "liquidity-sweep-reclaim / FVG-fill-fade / OB-mitigation-continuation / "
            "breaker-retest gates"
        )


def strat_displacement_leg_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade mid reclaim of a displacement leg after pullback (impulse continuation)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "LegBoth")
    pull_max = int(params.get("pull_max") or PULL_MAX_H1)
    reclaim_max = int(params.get("reclaim_max") or RECLAIM_MAX_H1)
    leg_len = int(params.get("leg_len") or LEG_LEN)
    if pull_max < 1 or reclaim_max < 1 or leg_len < 2:
        raise ValueError("pull_max, reclaim_max must be >=1 and leg_len >=2")
    min_disp = float(params.get("min_disp_atr", MIN_DISP_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    open_ = bars["open"]
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending leg awaiting pull: (form_i, impulse, mid)
    pending_leg: Optional[Tuple[int, int, float]] = None
    # Armed after pull, awaiting reclaim: (pull_i, impulse, mid)
    pending_pull: Optional[Tuple[int, int, float]] = None
    start = max(atr_len, leg_len) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        # Expire stale windows.
        if pending_leg is not None:
            form_i, _imp, _mid = pending_leg
            if e - form_i > pull_max:
                pending_leg = None
        if pending_pull is not None:
            pull_i, _imp, _mid = pending_pull
            if e - pull_i > reclaim_max:
                pending_pull = None

        entered = False
        # Reclaim entry after pullback (continuation = impulse side).
        if pending_pull is not None and day != last_day:
            pull_i, impulse, mid = pending_pull
            if e > pull_i:
                trade_side = reclaim_side_from_close(impulse, c, mid)
                if trade_side != 0:
                    if mode == "LegLong" and trade_side != 1:
                        pending_pull = None
                    elif mode == "LegShort" and trade_side != -1:
                        pending_pull = None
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
                                reason="DISPLACEMENT_LEG_RECLAIM_HTF",
                            )
                        )
                        last_day = day
                        pending_pull = None
                        pending_leg = None
                        entered = True

        if entered:
            continue

        # Arm pull when price first touches mid from impulse side.
        if pending_pull is None and pending_leg is not None:
            form_i, impulse, mid = pending_leg
            if e > form_i and pulls_into_mid(impulse, h, lo, mid):
                pending_pull = (e, impulse, float(mid))
                pending_leg = None

        # Detect new displacement leg only when nothing pending.
        if pending_leg is None and pending_pull is None:
            form = e - 1
            start_i = form - leg_len + 1
            if start_i < 0:
                continue
            a_form = float(atr[form])
            if not (np.isfinite(a_form) and a_form > 0):
                continue
            high_win = np.asarray(high[start_i : form + 1], dtype=np.float64)
            low_win = np.asarray(low[start_i : form + 1], dtype=np.float64)
            impulse, _zlo, _zhi, mid = detect_displacement_leg(
                float(open_[start_i]),
                high_win,
                low_win,
                float(close[form]),
                a_form,
                min_disp,
            )
            if impulse == 0:
                continue
            if mode == "LegLong" and impulse != 1:
                continue
            if mode == "LegShort" and impulse != -1:
                continue
            if not np.isfinite(mid):
                continue
            pending_leg = (form, impulse, float(mid))
    return _dedup(trades)


def register_displacement_leg_reclaim_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_displacement_leg_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"displacement_leg_reclaim_htf": strat_displacement_leg_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "LEG_LEN",
    "PULL_MAX_H1",
    "PULL_MAX_H4",
    "RECLAIM_MAX_H1",
    "RECLAIM_MAX_H4",
    "MIN_DISP_ATR",
    "assert_displacement_leg_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "detect_displacement_leg",
    "pulls_into_mid",
    "reclaim_side_from_close",
    "register_displacement_leg_reclaim_htf_runners",
    "strat_displacement_leg_reclaim_htf",
]
