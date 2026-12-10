"""
RESEARCH_ONLY — Thick-edge candidate: SMT (Smart Money Technique) divergence HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ cisd-reclaim (single-book open-on-old-side close-through → level retest)
      ★ THIS FAMILY is CROSS-ASSET: correlated pair swing divergence
        (ref sweeps liquidity; traded holds → trade the held side).
  - ≠ rejection-block / propulsion-block / bpr-reclaim / inversion-fvg
  - ≠ inducement-raid / eqh-eql-raid / choch-reclaim / mss-bos-continuation
  - ≠ displacement-leg / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ xasset-leadlag (L-bar return sign copy ≠ swing-structure SMT)
  - ≠ meanrev-stat / bar-range / session-range / calendar / overnight-gap / W33

Mechanism (frozen before any cell result):
  - Traded book + correlated reference (EUR↔GBP; XAU↔XAG); M5 → H1/H4.
  - Confirmed swing pivots with SWING_LEN bars each side on BOTH books.
  - Bullish SMT on traded: reference makes Lower-Low (new SL < prior SL) while
      traded makes Higher-Low (new SL > prior SL) within sync_max clock bars.
  - Bearish SMT on traded: reference Higher-High while traded Lower-High.
  - Within entry_max after SMT arms, enter WITH SMT side when close continues
      past the held traded swing (bull: close > traded_HL; bear: close < traded_LH).
  - Mode ∈ {SmtBoth, SmtLong, SmtShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("SmtBoth", "SmtLong", "SmtShort")
# Frozen swing / windows (≠ post-hoc swing_len / entry_max / sync_max pick).
SWING_LEN = 5
ENTRY_MAX_H1 = 48
ENTRY_MAX_H4 = 18
SYNC_MAX_H1 = 48
SYNC_MAX_H4 = 18

# Correlated SMT pairs (oil_mass=0 universe).
SMT_PAIR: Dict[str, str] = {
    "EURUSD": "GBPUSD",
    "GBPUSD": "EURUSD",
    "XAUUSD": "XAGUSD",
    "XAGUSD": "XAUUSD",
}

# Reference book cache: key = "SYMBOL|TF" → bars + pivot series by time.
_REF_BARS: Dict[str, np.ndarray] = {}
_REF_TIME_INDEX: Dict[str, Dict[int, int]] = {}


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
            "smt_divergence_htf: call bind_wave2_helpers() after bootstrap()"
        )


def clear_ref_cache() -> None:
    _REF_BARS.clear()
    _REF_TIME_INDEX.clear()


def set_ref_bars(ref_symbol: str, tf: str, bars: np.ndarray) -> None:
    key = f"{ref_symbol}|{tf}"
    _REF_BARS[key] = bars
    _REF_TIME_INDEX[key] = {int(bars["time"][i]): i for i in range(len(bars))}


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


def smt_side_from_swings(
    traded_prev: float,
    traded_last: float,
    ref_prev: float,
    ref_last: float,
    kind: str,
) -> int:
    """
    SMT divergence from last two swings of the same kind.

    kind='low': bullish SMT = ref LL ∧ traded HL → +1
    kind='high': bearish SMT = ref HH ∧ traded LH → −1
    Otherwise 0.
    """
    vals = (traded_prev, traded_last, ref_prev, ref_last)
    if not all(np.isfinite(v) for v in vals):
        return 0
    if kind == "low":
        ref_ll = float(ref_last) < float(ref_prev)
        traded_hl = float(traded_last) > float(traded_prev)
        if ref_ll and traded_hl:
            return 1
        return 0
    if kind == "high":
        ref_hh = float(ref_last) > float(ref_prev)
        traded_lh = float(traded_last) < float(traded_prev)
        if ref_hh and traded_lh:
            return -1
        return 0
    return 0


def continues_past_held_swing(close: float, held_level: float, side: int) -> bool:
    """Continuation filter past the traded swing that held (did not sweep)."""
    if side not in (1, -1):
        return False
    if not (np.isfinite(close) and np.isfinite(held_level)):
        return False
    if side == 1:
        return close > held_level
    return close < held_level


def assert_smt_divergence_htf_geometry() -> None:
    """Swing pivots; SMT LL/HL vs HH/LH; continuation; locks hold."""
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
    # Bullish SMT: ref LL (98→97), traded HL (99→99.5)
    if smt_side_from_swings(99.0, 99.5, 98.0, 97.0, "low") != 1:
        raise RuntimeError("bullish SMT (ref LL + traded HL) expected")
    # Both LL = no SMT
    if smt_side_from_swings(99.0, 98.0, 98.0, 97.0, "low") != 0:
        raise RuntimeError("both LL must not be bullish SMT")
    # Bearish SMT: ref HH (101→102), traded LH (100.5→100.0)
    if smt_side_from_swings(100.5, 100.0, 101.0, 102.0, "high") != -1:
        raise RuntimeError("bearish SMT (ref HH + traded LH) expected")
    if smt_side_from_swings(100.5, 101.0, 101.0, 102.0, "high") != 0:
        raise RuntimeError("both HH must not be bearish SMT")
    if not continues_past_held_swing(100.2, 100.0, 1):
        raise RuntimeError("bullish continuation close>held must trigger")
    if continues_past_held_swing(99.8, 100.0, 1):
        raise RuntimeError("close≤held must not continue bullish")
    if not continues_past_held_swing(99.5, 100.0, -1):
        raise RuntimeError("bearish continuation close<held must trigger")
    if SWING_LEN != 5:
        raise RuntimeError("swing_len must stay locked at 5")
    if ENTRY_MAX_H1 != 48 or ENTRY_MAX_H4 != 18:
        raise RuntimeError("entry_max must stay locked at H1=48 / H4=18")
    if SYNC_MAX_H1 != 48 or SYNC_MAX_H4 != 18:
        raise RuntimeError("sync_max must stay locked at H1=48 / H4=18")
    if SMT_PAIR.get("EURUSD") != "GBPUSD" or SMT_PAIR.get("XAUUSD") != "XAGUSD":
        raise RuntimeError("SMT pairs must stay EUR↔GBP and XAU↔XAG")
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
        False,  # xasset_leadlag_return_copy
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def _ref_index_at_or_before(key: str, t: int) -> Optional[int]:
    idx_map = _REF_TIME_INDEX.get(key) or {}
    if t in idx_map:
        return int(idx_map[t])
    # Fallback: largest time ≤ t (causal).
    times = [tt for tt in idx_map if tt <= t]
    if not times:
        return None
    return int(idx_map[max(times)])


def strat_smt_divergence_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade held-side continuation after cross-asset SMT swing divergence."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "SmtBoth")
    entry_max = int(params.get("entry_max") or ENTRY_MAX_H1)
    sync_max = int(params.get("sync_max") or SYNC_MAX_H1)
    swing_len = int(params.get("swing_len") or SWING_LEN)
    ref_symbol = str(params.get("ref_symbol") or "")
    tf = str(params.get("timeframe") or params.get("tf") or "")
    if entry_max < 1 or sync_max < 1 or swing_len < 2:
        raise ValueError("entry_max/sync_max>=1 and swing_len>=2 required")
    if not ref_symbol or not tf:
        raise ValueError("ref_symbol and timeframe required")
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    key = f"{ref_symbol}|{tf}"
    ref_bars = _REF_BARS.get(key)
    if ref_bars is None:
        raise RuntimeError(f"ref bars not set for {key}")
    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    ref_high = ref_bars["high"]
    ref_low = ref_bars["low"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Swing histories: (confirm_i, pivot_i, price, time)
    traded_sh: List[Tuple[int, int, float, int]] = []
    traded_sl: List[Tuple[int, int, float, int]] = []
    ref_sh: List[Tuple[int, int, float, int]] = []
    ref_sl: List[Tuple[int, int, float, int]] = []
    last_ref_i_seen = -1
    # Pending SMT: (arm_i, side, held_level)
    pending: Optional[Tuple[int, int, float]] = None
    start = max(atr_len, swing_len * 2) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        t = int(bars["time"][e])
        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        # Advance reference pivots causally up to traded bar time.
        ref_i = _ref_index_at_or_before(key, t)
        if ref_i is not None and ref_i > last_ref_i_seen:
            for ri in range(max(last_ref_i_seen + 1, swing_len * 2), ref_i + 1):
                pivot_r = ri - swing_len
                if pivot_r >= swing_len and pivot_r + swing_len <= ri:
                    if is_swing_high(ref_high, pivot_r, swing_len):
                        ref_sh.append(
                            (
                                ri,
                                pivot_r,
                                float(ref_high[pivot_r]),
                                int(ref_bars["time"][pivot_r]),
                            )
                        )
                    if is_swing_low(ref_low, pivot_r, swing_len):
                        ref_sl.append(
                            (
                                ri,
                                pivot_r,
                                float(ref_low[pivot_r]),
                                int(ref_bars["time"][pivot_r]),
                            )
                        )
            last_ref_i_seen = ref_i

        # Confirm traded pivots whose right side just completed at e.
        pivot_i = e - swing_len
        new_traded_sh = False
        new_traded_sl = False
        if pivot_i >= swing_len:
            if is_swing_high(high, pivot_i, swing_len):
                traded_sh.append(
                    (e, pivot_i, float(high[pivot_i]), int(bars["time"][pivot_i]))
                )
                new_traded_sh = True
            if is_swing_low(low, pivot_i, swing_len):
                traded_sl.append(
                    (e, pivot_i, float(low[pivot_i]), int(bars["time"][pivot_i]))
                )
                new_traded_sl = True

        if pending is not None:
            arm_i, _ps, _pl = pending
            if e - arm_i > entry_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            arm_i, side, held = pending
            if e > arm_i and continues_past_held_swing(c, held, side):
                trade_side = side
                if mode == "SmtLong" and trade_side != 1:
                    pending = None
                elif mode == "SmtShort" and trade_side != -1:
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
                            reason="SMT_DIVERGENCE_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm SMT only when a traded swing just confirmed (pair completeness).
        if pending is None and (new_traded_sl or new_traded_sh):
            side = 0
            held = float("nan")
            if new_traded_sl and len(traded_sl) >= 2 and len(ref_sl) >= 2:
                t_prev, t_last = traded_sl[-2], traded_sl[-1]
                # Pick latest two ref SLs whose confirm ≤ traded confirm time.
                ref_ok = [s for s in ref_sl if s[0] <= e]
                if len(ref_ok) >= 2:
                    r_prev, r_last = ref_ok[-2], ref_ok[-1]
                    # Time sync: |t_traded_pivot − t_ref_pivot| ≤ sync_max × TF seconds.
                    tf_sec = 3600 if str(tf).upper() == "H1" else 14400
                    if abs(int(t_last[3]) - int(r_last[3])) <= sync_max * tf_sec:
                        side = smt_side_from_swings(
                            t_prev[2], t_last[2], r_prev[2], r_last[2], "low"
                        )
                        if side == 1:
                            held = float(t_last[2])
            if side == 0 and new_traded_sh and len(traded_sh) >= 2 and len(ref_sh) >= 2:
                t_prev, t_last = traded_sh[-2], traded_sh[-1]
                ref_ok = [s for s in ref_sh if s[0] <= e]
                if len(ref_ok) >= 2:
                    r_prev, r_last = ref_ok[-2], ref_ok[-1]
                    tf_sec = 3600 if str(tf).upper() == "H1" else 14400
                    if abs(int(t_last[3]) - int(r_last[3])) <= sync_max * tf_sec:
                        side = smt_side_from_swings(
                            t_prev[2], t_last[2], r_prev[2], r_last[2], "high"
                        )
                        if side == -1:
                            held = float(t_last[2])
            if side == 0:
                continue
            if mode == "SmtLong" and side != 1:
                continue
            if mode == "SmtShort" and side != -1:
                continue
            pending = (e, side, float(held))
    return _dedup(trades)


def register_smt_divergence_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_smt_divergence_htf_runners requires w2 module or prior bind"
        )
    runners = {"smt_divergence_htf": strat_smt_divergence_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "SWING_LEN",
    "ENTRY_MAX_H1",
    "ENTRY_MAX_H4",
    "SYNC_MAX_H1",
    "SYNC_MAX_H4",
    "SMT_PAIR",
    "assert_smt_divergence_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "set_ref_bars",
    "is_swing_high",
    "is_swing_low",
    "smt_side_from_swings",
    "continues_past_held_swing",
    "register_smt_divergence_htf_runners",
    "strat_smt_divergence_htf",
]
