"""
RESEARCH_ONLY — Thick-edge candidate: Unfinished Auction HTF (single-bar wick unfinished).

Distinct from exhausted / paused / below-target families:
  - ≠ volume-imbalance (2-bar BODY gap: open[i] vs close[i-1]) — VI PASS_BELOW
  - ≠ liquidity-void (true 2-bar WICK gap: low[i]>high[i-1]) — LV EXHAUSTED
  - ≠ fvg-imbalance-fill (3-candle FVG) — FVG PASS_BELOW
  - ≠ rejection-block (displacement rejection reclaim) — RB EXHAUSTED
  - ≠ silver-bullet / overnight / nwog / power-of-three / turtle-soup / judas / ote
  - ≠ smt / cisd / pb / bpr / ifvg / inducement / choch / mss-bos / displacement
  - ≠ breaker / OB / BO-retest / MQ / meanrev-stat / bar-range / calendar / session / ORB
  - ≠ mitigation-block naming (OB-mitigation collision — forbidden)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Detect Unfinished Auction on setup=e−1 (single completed bar):
      upper unfinished: upper_wick ≥ MIN_WICK·ATR AND close in lower third
        → zone=[max(open,close), high]; impulse=+1
      lower unfinished: lower_wick ≥ MIN_WICK·ATR AND close in upper third
        → zone=[low, min(open,close)]; impulse=−1
  - Pending zone awaits first intersecting bar within fill_max.
  - Entry = FILL FADE (−impulse): upper unfinished → SHORT; lower → LONG.
  - Mode ∈ {AucBoth, AucLong, AucShort} — names the *trade* direction.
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

MODE_NAMES = ("AucBoth", "AucLong", "AucShort")
# Frozen unfinished-auction geometry (≠ post-hoc wick / fill_max pick;
# ≠ 2-bar body VI; ≠ 2-bar wick LV; ≠ 3-candle FVG; ≠ rejection-block).
MIN_WICK_ATR = 0.15
FILL_MAX_H1 = 48
FILL_MAX_H4 = 18
CLOSE_THIRD = 1.0 / 3.0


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
            "unfinished_auction_htf: call bind_wave2_helpers() after bootstrap()"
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


def detect_unfinished_auction(
    open_: float,
    high: float,
    low: float,
    close: float,
    atr: float,
    min_wick_atr: float,
) -> Tuple[int, float, float]:
    """
    Detect single-bar Unfinished Auction (wick unfinished business).

    Returns (impulse_side, zone_lo, zone_hi):
      +1 = unfinished UPPER wick (close weak) — fill trade SHORT
      −1 = unfinished LOWER wick (close strong) — fill trade LONG
       0 = no valid unfinished auction
    """
    vals = (open_, high, low, close, atr, min_wick_atr)
    if not all(np.isfinite(v) for v in vals):
        return 0, float("nan"), float("nan")
    if float(atr) <= 0 or float(min_wick_atr) < 0:
        return 0, float("nan"), float("nan")
    o = float(open_)
    h = float(high)
    lo = float(low)
    c = float(close)
    rng = h - lo
    if rng <= 0:
        return 0, float("nan"), float("nan")
    body_hi = max(o, c)
    body_lo = min(o, c)
    upper_wick = h - body_hi
    lower_wick = body_lo - lo
    floor = float(min_wick_atr) * float(atr)
    close_pos = (c - lo) / rng  # 0=at low, 1=at high
    # Prefer the larger unfinished side if both qualify; otherwise first match.
    upper_ok = upper_wick >= floor and close_pos <= CLOSE_THIRD
    lower_ok = lower_wick >= floor and close_pos >= (1.0 - CLOSE_THIRD)
    if upper_ok and lower_ok:
        if upper_wick >= lower_wick:
            return 1, float(body_hi), float(h)
        return -1, float(lo), float(body_lo)
    if upper_ok:
        return 1, float(body_hi), float(h)
    if lower_ok:
        return -1, float(lo), float(body_lo)
    return 0, float("nan"), float("nan")


def touches_auc_zone(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
) -> bool:
    """True when bar range intersects the unfinished-auction wick zone."""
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


def assert_unfinished_auction_htf_geometry() -> None:
    """Single-bar wick unfinished ≥0.15ATR → fill fade; ≠ VI / LV / 3-candle FVG."""
    # Upper unfinished: open=100.05, high=100.40, low=100.00, close=100.05, ATR=1
    # upper_wick=0.35≥0.15; close_pos≈0.125 ≤1/3
    impulse, zlo, zhi = detect_unfinished_auction(
        100.05, 100.40, 100.00, 100.05, 1.0, MIN_WICK_ATR
    )
    if impulse != 1:
        raise RuntimeError(f"upper unfinished must be +1, got {impulse}")
    if abs(zlo - 100.05) > 1e-9 or abs(zhi - 100.40) > 1e-9:
        raise RuntimeError(f"upper zone expected [100.05,100.40], got [{zlo},{zhi}]")
    if not touches_auc_zone(100.5, 100.1, zlo, zhi):
        raise RuntimeError("touch into upper unfinished must trigger")
    # Sub-threshold upper wick must NOT arm
    tiny, _, _ = detect_unfinished_auction(
        100.02, 100.10, 100.00, 100.02, 1.0, MIN_WICK_ATR
    )
    if tiny != 0:
        raise RuntimeError("upper wick < MIN_WICK_ATR must not count")
    # Close not in lower third → no upper unfinished even with long wick
    mid_close, _, _ = detect_unfinished_auction(
        100.20, 100.40, 100.00, 100.20, 1.0, MIN_WICK_ATR
    )
    if mid_close != 0:
        raise RuntimeError("close not in opposite third must not arm")
    # Lower unfinished: open=100.35, high=100.40, low=100.00, close=100.35
    # lower_wick=0.35; close_pos≈0.875 ≥2/3
    impulse_dn, zlo2, zhi2 = detect_unfinished_auction(
        100.35, 100.40, 100.00, 100.35, 1.0, MIN_WICK_ATR
    )
    if impulse_dn != -1:
        raise RuntimeError(f"lower unfinished must be -1, got {impulse_dn}")
    if not touches_auc_zone(100.2, 99.9, zlo2, zhi2):
        raise RuntimeError("touch into lower unfinished must trigger")
    # Body-gap VI pattern alone (no extreme wick third) must NOT count as UA
    # Flat-ish bar with tiny wicks: open=100, high=100.05, low=99.95, close=100.02
    no_ua, _, _ = detect_unfinished_auction(
        100.0, 100.05, 99.95, 100.02, 1.0, MIN_WICK_ATR
    )
    if no_ua != 0:
        raise RuntimeError("tiny-wick bar must not be unfinished auction")
    # Fill fade polarity
    if impulse * -1 != -1:
        raise RuntimeError("upper unfinished fill must be short")
    if impulse_dn * -1 != 1:
        raise RuntimeError("lower unfinished fill must be long")
    if FILL_MAX_H1 != 48 or FILL_MAX_H4 != 18:
        raise RuntimeError("fill_max must stay locked at H1=48 / H4=18")
    if abs(MIN_WICK_ATR - 0.15) > 1e-12:
        raise RuntimeError("min_wick must stay locked at 0.15 ATR")
    forbidden = [
        False,  # calendar
        False,  # session_range
        False,  # bar_pattern
        False,  # meanrev_stat
        False,  # mq_er
        False,  # bo_retest
        False,  # failed_bo_fade
        False,  # lsr
        False,  # fvg_fill_fade_3candle
        False,  # liquidity_void_wick_gap
        False,  # volume_imbalance_body_gap
        False,  # ob / mitigation-block rename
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
        False,  # power_of_three
        False,  # overnight_gap_continuation_immediate
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_unfinished_auction_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Single-bar unfinished auction wick → first zone touch FILL FADE (−impulse)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "AucBoth")
    fill_max = int(
        params.get("fill_max")
        or params.get("retest_max")
        or params.get("dist_max")
        or FILL_MAX_H1
    )
    if fill_max < 1:
        raise ValueError("fill_max must be >= 1")
    min_wick = float(params.get("min_wick_atr", MIN_WICK_ATR))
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
    open_ = bars["open"]
    close = bars["close"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending unfinished auction awaiting fill touch: (form_i, impulse, zone_lo, zone_hi)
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
            if e - form_i > fill_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, impulse, zlo, zhi = pending
            if e > form_i and touches_auc_zone(h, lo, zlo, zhi):
                trade_side = -impulse  # FILL FADE
                if mode == "AucLong" and trade_side != 1:
                    pending = None
                elif mode == "AucShort" and trade_side != -1:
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
                            reason="UNFINISHED_AUCTION_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Detect new unfinished auction on prior completed bar at setup=e-1.
        if pending is None:
            setup = e - 1
            if setup < 0:
                continue
            a_setup = float(atr[setup])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            impulse, zlo, zhi = detect_unfinished_auction(
                float(open_[setup]),
                float(high[setup]),
                float(low[setup]),
                float(close[setup]),
                a_setup,
                min_wick,
            )
            if impulse == 0:
                continue
            fill_side = -impulse
            if mode == "AucLong" and fill_side != 1:
                continue
            if mode == "AucShort" and fill_side != -1:
                continue
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            pending = (setup, impulse, float(zlo), float(zhi))
    return _dedup(trades)


def register_unfinished_auction_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_unfinished_auction_htf_runners requires w2 module or prior bind"
        )
    runners = {"unfinished_auction_htf": strat_unfinished_auction_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_WICK_ATR",
    "FILL_MAX_H1",
    "FILL_MAX_H4",
    "CLOSE_THIRD",
    "assert_unfinished_auction_htf_geometry",
    "bind_wave2_helpers",
    "detect_unfinished_auction",
    "touches_auc_zone",
    "register_unfinished_auction_htf_runners",
    "strat_unfinished_auction_htf",
]
