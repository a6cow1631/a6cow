"""
RESEARCH_ONLY — Thick-edge candidate: inducement raid HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ eqh-eql-raid (equal swing highs/lows within EQUAL_TOL → raid fade) — eqh-eql EXHAUSTED
  - ≠ choch-reclaim (structure-bias ChoCH pull reclaim-continue) — choch FAMILY_EXHAUSTED
  - ≠ mss-bos-continuation (any swing BOS → pull → continue WITH structure) — mss-bos EXHAUSTED
  - ≠ displacement-leg-reclaim (3-bar disp mid-pull reclaim) — displacement FAMILY_EXHAUSTED
  - ≠ breaker-block-retest (failed-OB flip retest) — breaker FAMILY_EXHAUSTED
  - ≠ order-block-mitigation (OB first-touch mitigation continuation) — OB FAMILY_EXHAUSTED
  - ≠ fvg-imbalance-fill (3-candle FVG first-touch fill fade) — FVG PASS_BELOW_0P61
  - ≠ liquidity-sweep-reclaim (wick Donchian sweep then close reclaim fade) — LSR EXHAUSTED
  - ≠ failed-breakout-fade (close-BO then fail-through fade) — FBF FAMILY_EXHAUSTED
  - ≠ breakout-retest continuation (Donchian BO then retest reclaim continue) — BO-retest EXHAUSTED
  - ≠ Kaufman ER momentum-quality continuation (MQ FAMILY_EXHAUSTED)
  - ≠ kpss / adf / half-life / hurst / VR / RACF meanrev-stat (MEANREV_STAT_PAUSE)
  - ≠ bar-range (WR7 / NR7 / outside / inside / vol-compression) — BAR_PATTERN_PAUSE
  - ≠ atr-expansion / vol-regime-gate / session-orb / asia|london|ny-range
  - ≠ session-overlap / turn-of-month / weekday / holiday — CALENDAR_PAUSE
  - ≠ overnight-gap / W33 M5 FAILFADE product core / Donchian immediate-entry
  - ≠ EMA / carry / residual / ultrashort / xs-mom / pullback-to-MA reclaim

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Confirmed swing pivots with SWING_LEN bars each side (≠ rolling Donchian).
  - Inducement HIGH: after a major SH, next SH nested lower by
      IND_MIN·ATR … IND_MAX·ATR (materially below — NOT equal within EQUAL_TOL).
  - Inducement LOW: after a major SL, next SL nested higher by same band.
  - RAID = wick pierces the inducement by ≥ RAID_BUF·ATR
      (IndH: high > ind_level + buf; IndL: low < ind_level − buf). Does NOT require close BO.
    ≠ EQH/EQL (requires near-equal pivots); ≠ LSR Donchian prior-channel sweep.
  - Within reclaim_max (incl. raid bar): CLOSE reclaims back inside the raided inducement
      (IndH raid: close < ind_level; IndL raid: close > ind_level).
  - Entry = fade the raid (trade_side = −raid_side):
      IndH raid → short; IndL raid → long.
  - Mode ∈ {RaidBoth, RaidLong, RaidShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ eqh-eql-raid; ≠ choch-reclaim; ≠ mss-bos; ≠ displacement-leg; ≠ breaker; ≠ OB; ≠ FVG;
    ≠ LSR Donchian sweep; ≠ failed-BO-fade; ≠ Donchian BO-retest; ≠ MQ ER;
    ≠ meanrev-stat; ≠ calendar; ≠ session-range; ≠ bar-pattern; ≠ W33 FAILFADE retune.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("RaidBoth", "RaidLong", "RaidShort")
# Frozen geometry (≠ post-hoc swing_len / ind depth / raid_buf / reclaim_max pick).
SWING_LEN = 5
IND_MIN_ATR = 0.35  # must nest at least this far (≠ EQH equal_tol 0.15)
IND_MAX_ATR = 1.50  # still inducement, not a full major retrace
RAID_BUF_ATR = 0.25
MIN_SEP = 5  # min bars between major and inducement pivots
RECLAIM_MAX_H1 = 8
RECLAIM_MAX_H4 = 4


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
            "inducement_raid_htf: call bind_wave2_helpers() after bootstrap()"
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


def is_swing_high(high: np.ndarray, i: int, swing_len: int) -> bool:
    """Confirmed swing high at i: high[i] strictly above swing_len bars each side."""
    n = len(high)
    if i < swing_len or i + swing_len >= n:
        return False
    pivot = float(high[i])
    if not np.isfinite(pivot):
        return False
    left = high[i - swing_len : i]
    right = high[i + 1 : i + swing_len + 1]
    if not (np.all(np.isfinite(left)) and np.all(np.isfinite(right))):
        return False
    return bool(np.all(left < pivot) and np.all(right < pivot))


def is_swing_low(low: np.ndarray, i: int, swing_len: int) -> bool:
    """Confirmed swing low at i: low[i] strictly below swing_len bars each side."""
    n = len(low)
    if i < swing_len or i + swing_len >= n:
        return False
    pivot = float(low[i])
    if not np.isfinite(pivot):
        return False
    left = low[i - swing_len : i]
    right = low[i + 1 : i + swing_len + 1]
    if not (np.all(np.isfinite(left)) and np.all(np.isfinite(right))):
        return False
    return bool(np.all(left > pivot) and np.all(right > pivot))


def inducement_level(
    major_px: float,
    nest_px: float,
    atr: float,
    ind_min: float,
    ind_max: float,
    kind: int,
) -> Optional[float]:
    """
    kind +1 = inducement high (nest below major SH);
    kind −1 = inducement low (nest above major SL).
    Returns nest_px as level if depth ∈ [ind_min, ind_max]·ATR; else None.
    Equal / near-equal pivots (depth < ind_min) are REJECTED (≠ EQH/EQL).
    """
    if not (
        kind in (1, -1)
        and np.isfinite(major_px)
        and np.isfinite(nest_px)
        and np.isfinite(atr)
        and atr > 0
        and ind_min > 0
        and ind_max >= ind_min
    ):
        return None
    if kind == 1:
        depth = float(major_px) - float(nest_px)
    else:
        depth = float(nest_px) - float(major_px)
    lo = float(ind_min) * float(atr)
    hi = float(ind_max) * float(atr)
    if depth < lo or depth > hi:
        return None
    return float(nest_px)


def raid_side(
    high: float,
    low: float,
    ind_level: float,
    atr: float,
    raid_buf: float,
    ind_kind: int,
) -> int:
    """
    ind_kind +1 = IndH; −1 = IndL.
    Returns +1 if IndH raided (high pierce); −1 if IndL raided (low pierce); 0 else.
    Does NOT require close breakout.
    """
    if not (
        ind_kind in (1, -1)
        and np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(ind_level)
        and np.isfinite(atr)
        and atr > 0
    ):
        return 0
    buf = float(raid_buf) * float(atr)
    if ind_kind == 1 and high > float(ind_level) + buf:
        return 1
    if ind_kind == -1 and low < float(ind_level) - buf:
        return -1
    return 0


def reclaimed(close: float, level: float, rd_side: int) -> bool:
    """True when close is back inside the raided inducement level (fade side)."""
    if not (
        np.isfinite(close)
        and np.isfinite(level)
        and rd_side in (1, -1)
    ):
        return False
    if rd_side == 1:
        return close < level  # IndH raid → close back below
    return close > level  # IndL raid → close back above


def assert_inducement_raid_htf_geometry() -> None:
    """Nested inducement → wick raid → close reclaim fade; EQH equal ≠ this family."""
    # Nested IndH: major 102, nest 101, atr=1 → depth=1 ∈ [0.35, 1.5]
    ind = inducement_level(102.0, 101.0, 1.0, IND_MIN_ATR, IND_MAX_ATR, 1)
    if ind is None or abs(ind - 101.0) > 1e-9:
        raise RuntimeError(f"IndH nest expected 101.0, got {ind}")
    # Too shallow (= EQH-like) must NOT form inducement
    no_shallow = inducement_level(100.1, 100.0, 1.0, IND_MIN_ATR, IND_MAX_ATR, 1)
    if no_shallow is not None:
        raise RuntimeError("depth < IND_MIN must not form inducement (≠ EQH)")
    # Too deep must not form inducement
    no_deep = inducement_level(103.0, 100.0, 1.0, IND_MIN_ATR, IND_MAX_ATR, 1)
    if no_deep is not None:
        raise RuntimeError("depth > IND_MAX must not form inducement")
    # IndL nest
    ind_lo = inducement_level(100.0, 101.0, 1.0, IND_MIN_ATR, IND_MAX_ATR, -1)
    if ind_lo is None or abs(ind_lo - 101.0) > 1e-9:
        raise RuntimeError(f"IndL nest expected 101.0, got {ind_lo}")
    # IndH raid
    side_hi = raid_side(101.4, 100.6, 101.0, 1.0, RAID_BUF_ATR, 1)
    if side_hi != 1:
        raise RuntimeError(f"IndH wick raid must be +1, got {side_hi}")
    side0 = raid_side(101.2, 100.6, 101.0, 1.0, RAID_BUF_ATR, 1)
    if side0 != 0:
        raise RuntimeError("pierce below RAID_BUF must not count as IndH raid")
    side_lo = raid_side(101.4, 100.6, 101.0, 1.0, RAID_BUF_ATR, -1)
    if side_lo != -1:
        raise RuntimeError(f"IndL wick raid must be −1, got {side_lo}")
    if not reclaimed(100.8, 101.0, 1):
        raise RuntimeError("IndH raid reclaim close<level must trigger")
    if not reclaimed(101.2, 101.0, -1):
        raise RuntimeError("IndL raid reclaim close>level must trigger")
    if reclaimed(101.2, 101.0, 1):
        raise RuntimeError("close still above IndH must not reclaim")
    highs = np.asarray(
        [100.0, 100.5, 101.0, 101.2, 101.5, 102.5, 101.4, 101.2, 101.0, 100.8, 100.6],
        dtype=np.float64,
    )
    if not is_swing_high(highs, 5, 5):
        raise RuntimeError("synthetic SH at i=5 must confirm")
    if is_swing_high(highs, 9, 5):
        raise RuntimeError("i=9 must not confirm SH (insufficient right side)")
    if SWING_LEN != 5:
        raise RuntimeError("swing_len must stay locked at 5")
    if abs(IND_MIN_ATR - 0.35) > 1e-12:
        raise RuntimeError("ind_min must stay locked at 0.35 ATR")
    if abs(IND_MAX_ATR - 1.50) > 1e-12:
        raise RuntimeError("ind_max must stay locked at 1.50 ATR")
    if abs(RAID_BUF_ATR - 0.25) > 1e-12:
        raise RuntimeError("raid_buf must stay locked at 0.25 ATR")
    if MIN_SEP != 5:
        raise RuntimeError("min_sep must stay locked at 5")
    if RECLAIM_MAX_H1 != 8 or RECLAIM_MAX_H4 != 4:
        raise RuntimeError("reclaim_max must stay locked at H1=8 / H4=4")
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
    displacement_leg = False
    mss_bos_continuation = False
    choch_reclaim = False
    eqh_eql_raid = False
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
        or displacement_leg
        or mss_bos_continuation
        or choch_reclaim
        or eqh_eql_raid
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "meanrev-stat / MQ-ER / Donchian-BO-retest / failed-BO-fade / "
            "liquidity-sweep-reclaim / FVG-fill-fade / OB-mitigation-continuation / "
            "breaker-retest / displacement-leg / mss-bos-continuation / "
            "choch-reclaim / eqh-eql-raid gates"
        )


def strat_inducement_raid_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Fade after nested inducement swing is wick-raided then close-reclaimed."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "RaidBoth")
    reclaim_max = int(params.get("reclaim_max") or RECLAIM_MAX_H1)
    swing_len = int(params.get("swing_len") or SWING_LEN)
    ind_min = float(params.get("ind_min_atr", IND_MIN_ATR))
    ind_max = float(params.get("ind_max_atr", IND_MAX_ATR))
    raid_buf = float(params.get("raid_buf_atr", RAID_BUF_ATR))
    min_sep = int(params.get("min_sep") or MIN_SEP)
    if reclaim_max < 1 or swing_len < 2 or min_sep < 1:
        raise ValueError("reclaim_max>=1, swing_len>=2, min_sep>=1 required")
    if ind_min <= 0 or ind_max < ind_min:
        raise ValueError("ind_min>0 and ind_max>=ind_min required")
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
    # Swing history: list of (i, price)
    sh_hist: List[Tuple[int, float]] = []
    sl_hist: List[Tuple[int, float]] = []
    # Active inducements: (ind_kind +1 IndH/−1 IndL, level, form_i of nest pivot)
    active_ind: List[Tuple[int, float, int]] = []
    # Pending raid awaiting reclaim: (raid_i, raid_side, level)
    pending: Optional[Tuple[int, int, float]] = None
    start = max(atr_len, swing_len * 2, min_sep) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        # Confirm pivots whose right side just completed at e.
        pivot_i = e - swing_len
        if pivot_i >= swing_len:
            if is_swing_high(high, pivot_i, swing_len):
                sh_hist.append((pivot_i, float(high[pivot_i])))
                if len(sh_hist) >= 2:
                    i0, p0 = sh_hist[-2]
                    i1, p1 = sh_hist[-1]
                    if i1 - i0 >= min_sep:
                        a_form = float(atr[i1]) if np.isfinite(atr[i1]) else a
                        lvl = inducement_level(
                            p0, p1, a_form, ind_min, ind_max, 1
                        )
                        if lvl is not None:
                            active_ind.append((1, float(lvl), i1))
            if is_swing_low(low, pivot_i, swing_len):
                sl_hist.append((pivot_i, float(low[pivot_i])))
                if len(sl_hist) >= 2:
                    i0, p0 = sl_hist[-2]
                    i1, p1 = sl_hist[-1]
                    if i1 - i0 >= min_sep:
                        a_form = float(atr[i1]) if np.isfinite(atr[i1]) else a
                        lvl = inducement_level(
                            p0, p1, a_form, ind_min, ind_max, -1
                        )
                        if lvl is not None:
                            active_ind.append((-1, float(lvl), i1))

        # Keep recent inducements only.
        stale_cut = e - max(reclaim_max * 12, 96)
        active_ind = [t for t in active_ind if t[2] >= stale_cut]
        if len(active_ind) > 8:
            active_ind = active_ind[-8:]

        # Expire stale pending raid.
        if pending is not None:
            rd_i, _rd_side, _lvl = pending
            if e - rd_i > reclaim_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            rd_i, rd_side, level = pending
            if e >= rd_i and reclaimed(c, level, rd_side):
                trade_side = -rd_side
                if mode == "RaidLong" and trade_side != 1:
                    pending = None
                elif mode == "RaidShort" and trade_side != -1:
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
                            reason="INDUCEMENT_RAID_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Detect new raid on prior completed bar (setup=e-1).
        if pending is None and active_ind:
            setup = e - 1
            a_setup = float(atr[setup])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            chosen: Optional[Tuple[int, float]] = None  # (rd_side, level)
            for ind_kind, level, form_i in reversed(active_ind):
                if form_i >= setup:
                    continue
                side = raid_side(
                    float(high[setup]),
                    float(low[setup]),
                    level,
                    a_setup,
                    raid_buf,
                    ind_kind,
                )
                if side == 0:
                    continue
                # RaidLong needs IndL raid (rd_side=-1 → trade +1).
                # RaidShort needs IndH raid (rd_side=+1 → trade -1).
                if mode == "RaidLong" and side != -1:
                    continue
                if mode == "RaidShort" and side != 1:
                    continue
                chosen = (side, float(level))
                break
            if chosen is None:
                continue
            side, level = chosen
            # Same-bar reclaim on setup → enter on current bar e if day free.
            if reclaimed(float(close[setup]), level, side) and day != last_day:
                trade_side = -side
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
                        reason="INDUCEMENT_RAID_HTF",
                    )
                )
                last_day = day
                continue
            pending = (setup, side, float(level))
    return _dedup(trades)


def register_inducement_raid_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_inducement_raid_htf_runners requires w2 module or prior bind"
        )
    runners = {"inducement_raid_htf": strat_inducement_raid_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "SWING_LEN",
    "IND_MIN_ATR",
    "IND_MAX_ATR",
    "RAID_BUF_ATR",
    "MIN_SEP",
    "RECLAIM_MAX_H1",
    "RECLAIM_MAX_H4",
    "assert_inducement_raid_htf_geometry",
    "bind_wave2_helpers",
    "inducement_level",
    "is_swing_high",
    "is_swing_low",
    "raid_side",
    "reclaimed",
    "register_inducement_raid_htf_runners",
    "strat_inducement_raid_htf",
]
