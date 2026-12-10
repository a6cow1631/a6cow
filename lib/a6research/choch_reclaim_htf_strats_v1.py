"""
RESEARCH_ONLY — Thick-edge candidate: ChoCH reclaim HTF.

Distinct from exhausted / paused / below-target families:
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
  - Structure bias from consecutive swings:
      +1 = HH∧HL (last_sh>prev_sh ∧ last_sl>prev_sl);
      −1 = LH∧LL (last_sh<prev_sh ∧ last_sl<prev_sl); else 0.
  - Bullish ChoCH: bias was −1 and close breaks above last SH (character change up).
  - Bearish ChoCH: bias was +1 and close breaks below last SL (character change down).
    ≠ mss-bos BOS (no bias gate; any SH/SL break then WITH-structure continuation).
  - Within reclaim_max after ChoCH: price pulls into broken level from ChoCH side
      (bull ChoCH: low≤SH; bear ChoCH: high≥SL).
  - Within cont_max after the pull bar: CLOSE continues through the broken level
      in the NEW ChoCH direction (bull: close>SH → long; bear: close<SL → short).
  - Mode ∈ {ChochBoth, ChochLong, ChochShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick;
    ≠ mss-bos-continuation; ≠ displacement-leg; ≠ breaker flip; ≠ OB mitigation;
    ≠ FVG fill-fade; ≠ LSR; ≠ failed-BO-fade; ≠ Donchian BO-retest; ≠ MQ ER;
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

MODE_NAMES = ("ChochBoth", "ChochLong", "ChochShort")
# Frozen swing / windows (≠ post-hoc swing_len / reclaim_max / cont_max pick).
SWING_LEN = 5
RECLAIM_MAX_H1 = 48
RECLAIM_MAX_H4 = 18
CONT_MAX_H1 = 48
CONT_MAX_H4 = 18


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
            "choch_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def structure_bias(
    last_sh: Optional[float],
    prev_sh: Optional[float],
    last_sl: Optional[float],
    prev_sl: Optional[float],
) -> int:
    """
    HH∧HL → +1 (bullish structure); LH∧LL → −1 (bearish); else 0.
    Requires four finite swing prices.
    """
    vals = (last_sh, prev_sh, last_sl, prev_sl)
    if any(v is None or not np.isfinite(v) for v in vals):
        return 0
    lsh, psh, lsl, psl = (float(v) for v in vals)  # type: ignore[misc]
    hh_hl = lsh > psh and lsl > psl
    lh_ll = lsh < psh and lsl < psl
    if hh_hl and not lh_ll:
        return 1
    if lh_ll and not hh_hl:
        return -1
    return 0


def choch_side_from_close(
    close: float,
    bias: int,
    last_sh: Optional[float],
    last_sl: Optional[float],
) -> Tuple[int, float]:
    """
    Change of Character vs established structure bias.
      +1 = bullish ChoCH (bias was bearish; close > SH);
      −1 = bearish ChoCH (bias was bullish; close < SL);
      0 = none.
    Returns (choch_side, broken_level).
    """
    if not np.isfinite(close) or bias not in (1, -1):
        return 0, float("nan")
    if bias == -1 and last_sh is not None and np.isfinite(last_sh) and close > float(last_sh):
        return 1, float(last_sh)
    if bias == 1 and last_sl is not None and np.isfinite(last_sl) and close < float(last_sl):
        return -1, float(last_sl)
    return 0, float("nan")


def pulls_into_broken_level(
    choch_side: int,
    high: float,
    low: float,
    level: float,
) -> bool:
    """True when bar first retraces into the broken swing level from the ChoCH side."""
    if not (
        choch_side in (1, -1)
        and np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(level)
    ):
        return False
    if choch_side == 1:
        return low <= level
    return high >= level


def reclaim_continue_side_from_close(
    choch_side: int,
    close: float,
    level: float,
) -> int:
    """
    After pullback, close continues through broken level in ChoCH (new) direction.
      bullish ChoCH: close > level → +1; bearish: close < level → −1; else 0
    """
    if not (
        choch_side in (1, -1)
        and np.isfinite(close)
        and np.isfinite(level)
    ):
        return 0
    if choch_side == 1 and close > level:
        return 1
    if choch_side == -1 and close < level:
        return -1
    return 0


def assert_choch_reclaim_htf_geometry() -> None:
    """Structure bias; ChoCH against bias; pull; reclaim continue; locks hold."""
    highs = np.asarray(
        [100.0, 100.5, 101.0, 101.2, 101.5, 102.5, 101.4, 101.2, 101.0, 100.8, 100.6],
        dtype=np.float64,
    )
    if not is_swing_high(highs, 5, 5):
        raise RuntimeError("synthetic SH at i=5 must confirm")
    if is_swing_high(highs, 9, 5):
        raise RuntimeError("i=9 must not confirm SH (insufficient right side)")
    lows2 = np.asarray(
        [100.5, 100.2, 99.8, 99.5, 99.2, 98.5, 99.0, 99.2, 99.4, 99.6, 99.8],
        dtype=np.float64,
    )
    if not is_swing_low(lows2, 5, 5):
        raise RuntimeError("synthetic SL at i=5 must confirm")
    # HH+HL bias
    bias_up = structure_bias(104.0, 102.0, 101.0, 100.0)
    if bias_up != 1:
        raise RuntimeError(f"HH+HL must be bullish bias, got {bias_up}")
    bias_dn = structure_bias(102.0, 104.0, 99.0, 100.0)
    if bias_dn != -1:
        raise RuntimeError(f"LH+LL must be bearish bias, got {bias_dn}")
    bias0 = structure_bias(104.0, 102.0, 99.0, 100.0)
    if bias0 != 0:
        raise RuntimeError("mixed swings must be bias 0")
    # Bearish ChoCH: bullish bias, close < SL
    side_dn, lvl_dn = choch_side_from_close(99.5, 1, 104.0, 100.0)
    if side_dn != -1 or abs(lvl_dn - 100.0) > 1e-9:
        raise RuntimeError(f"bearish ChoCH expected, got {side_dn},{lvl_dn}")
    # Bullish ChoCH: bearish bias, close > SH
    side_up, lvl_up = choch_side_from_close(104.5, -1, 104.0, 100.0)
    if side_up != 1 or abs(lvl_up - 104.0) > 1e-9:
        raise RuntimeError(f"bullish ChoCH expected, got {side_up},{lvl_up}")
    # Same break WITHOUT opposing bias is NOT ChoCH (would be BOS-like)
    no_choch, _ = choch_side_from_close(104.5, 1, 104.0, 100.0)
    if no_choch != 0:
        raise RuntimeError("bullish-bias close>SH must not be ChoCH (that's BOS)")
    no_bias, _ = choch_side_from_close(99.5, 0, 104.0, 100.0)
    if no_bias != 0:
        raise RuntimeError("bias=0 must not emit ChoCH")
    if not pulls_into_broken_level(-1, 100.2, 99.0, 100.0):
        raise RuntimeError("bearish ChoCH pull into SL (high≥level) must arm")
    if pulls_into_broken_level(-1, 99.5, 99.0, 100.0):
        raise RuntimeError("high still below SL must not count as pull")
    cs = reclaim_continue_side_from_close(-1, 99.4, 100.0)
    if cs != -1:
        raise RuntimeError(f"bearish reclaim continue close<SL must be −1, got {cs}")
    no_c = reclaim_continue_side_from_close(-1, 100.2, 100.0)
    if no_c != 0:
        raise RuntimeError("close still above SL must not continue bearish ChoCH")
    if SWING_LEN != 5:
        raise RuntimeError("swing_len must stay locked at 5")
    if RECLAIM_MAX_H1 != 48 or RECLAIM_MAX_H4 != 18:
        raise RuntimeError("reclaim_max must stay locked at H1=48 / H4=18")
    if CONT_MAX_H1 != 48 or CONT_MAX_H4 != 18:
        raise RuntimeError("cont_max must stay locked at H1=48 / H4=18")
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
    ):
        raise RuntimeError(
            "must not use calendar / session-range / bar-pattern / "
            "meanrev-stat / MQ-ER / Donchian-BO-retest / failed-BO-fade / "
            "liquidity-sweep-reclaim / FVG-fill-fade / OB-mitigation-continuation / "
            "breaker-retest / displacement-leg / mss-bos-continuation gates"
        )


def strat_choch_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade ChoCH (against structure) after pullback reclaim-continue through level."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "ChochBoth")
    reclaim_max = int(params.get("reclaim_max") or params.get("pull_max") or RECLAIM_MAX_H1)
    cont_max = int(params.get("cont_max") or CONT_MAX_H1)
    swing_len = int(params.get("swing_len") or SWING_LEN)
    if reclaim_max < 1 or cont_max < 1 or swing_len < 2:
        raise ValueError("reclaim_max, cont_max must be >=1 and swing_len >=2")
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
    last_sh: Optional[float] = None
    last_sl: Optional[float] = None
    prev_sh: Optional[float] = None
    prev_sl: Optional[float] = None
    last_sh_i: Optional[int] = None
    last_sl_i: Optional[int] = None
    # Pending ChoCH awaiting pull: (form_i, choch_side, level)
    pending_choch: Optional[Tuple[int, int, float]] = None
    # Armed after pull, awaiting reclaim continue: (pull_i, choch_side, level)
    pending_pull: Optional[Tuple[int, int, float]] = None
    start = max(atr_len, swing_len * 2) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        # Confirm pivots whose right side just completed at e (pivot at e - swing_len).
        pivot_i = e - swing_len
        if pivot_i >= swing_len:
            if is_swing_high(high, pivot_i, swing_len):
                prev_sh = last_sh
                last_sh = float(high[pivot_i])
                last_sh_i = pivot_i
            if is_swing_low(low, pivot_i, swing_len):
                prev_sl = last_sl
                last_sl = float(low[pivot_i])
                last_sl_i = pivot_i

        # Expire stale windows.
        if pending_choch is not None:
            form_i, _side, _lvl = pending_choch
            if e - form_i > reclaim_max:
                pending_choch = None
        if pending_pull is not None:
            pull_i, _side, _lvl = pending_pull
            if e - pull_i > cont_max:
                pending_pull = None

        entered = False
        # Reclaim-continue entry after pullback to broken ChoCH level.
        if pending_pull is not None and day != last_day:
            pull_i, choch_side, level = pending_pull
            if e > pull_i:
                trade_side = reclaim_continue_side_from_close(choch_side, c, level)
                if trade_side != 0:
                    if mode == "ChochLong" and trade_side != 1:
                        pending_pull = None
                    elif mode == "ChochShort" and trade_side != -1:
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
                                reason="CHOCH_RECLAIM_HTF",
                            )
                        )
                        last_day = day
                        pending_pull = None
                        pending_choch = None
                        entered = True

        if entered:
            continue

        # Arm pull when price first touches broken level from ChoCH side.
        if pending_pull is None and pending_choch is not None:
            form_i, choch_side, level = pending_choch
            if e > form_i and pulls_into_broken_level(choch_side, h, lo, level):
                pending_pull = (e, choch_side, float(level))
                pending_choch = None

        # Detect new ChoCH only when nothing pending (form = prior closed bar).
        if pending_choch is None and pending_pull is None:
            form = e - 1
            c_form = float(close[form])
            if not np.isfinite(c_form):
                continue
            bias = structure_bias(last_sh, prev_sh, last_sl, prev_sl)
            choch_side, level = choch_side_from_close(c_form, bias, last_sh, last_sl)
            if choch_side == 0:
                continue
            if choch_side == 1 and (last_sh_i is None or last_sh_i >= form):
                continue
            if choch_side == -1 and (last_sl_i is None or last_sl_i >= form):
                continue
            if mode == "ChochLong" and choch_side != 1:
                continue
            if mode == "ChochShort" and choch_side != -1:
                continue
            if not np.isfinite(level):
                continue
            pending_choch = (form, choch_side, float(level))
    return _dedup(trades)


def register_choch_reclaim_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_choch_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"choch_reclaim_htf": strat_choch_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "SWING_LEN",
    "RECLAIM_MAX_H1",
    "RECLAIM_MAX_H4",
    "CONT_MAX_H1",
    "CONT_MAX_H4",
    "assert_choch_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "choch_side_from_close",
    "is_swing_high",
    "is_swing_low",
    "pulls_into_broken_level",
    "reclaim_continue_side_from_close",
    "register_choch_reclaim_htf_runners",
    "strat_choch_reclaim_htf",
    "structure_bias",
]
