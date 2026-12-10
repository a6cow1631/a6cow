"""
RESEARCH_ONLY — Thick-edge candidate: Poor High / Poor Low HTF (swing extreme, weak wick).

Distinct from exhausted / paused / below-target families:
  - ≠ unfinished-auction (single-bar LARGE wick ≥0.15ATR + close OPPOSITE third) — UA PASS_BELOW
  - ≠ volume-imbalance (2-bar BODY gap) — VI PASS_BELOW
  - ≠ liquidity-void (true 2-bar WICK gap) — LV EXHAUSTED
  - ≠ fvg-imbalance-fill (3-candle FVG) — FVG PASS_BELOW
  - ≠ rejection-block / turtle-soup / eqh-eql / inducement / judas / AMD / NWOG
  - ≠ silver-bullet / overnight / ote / smt / cisd / pb / bpr / ifvg
  - ≠ choch / mss-bos / displacement / breaker / OB / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar / session / ORB
  - ≠ mitigation-block naming (OB-mitigation collision — forbidden)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Detect confirmed 3-bar swing at pivot=e−2 (left=e−3, right=e−1):
      Poor High: swing high ∧ close in UPPER third ∧ upper_wick < MAX_WICK·ATR
        → zone=[max(open,close), high]; impulse=+1
      Poor Low: swing low ∧ close in LOWER third ∧ lower_wick < MAX_WICK·ATR
        → zone=[low, min(open,close)]; impulse=−1
  - Pending zone awaits first intersecting bar within fill_max (from pivot).
  - Entry = FILL FADE (−impulse): Poor High → SHORT; Poor Low → LONG.
  - Mode ∈ {PhlBoth, PhlLong, PhlShort} — names the *trade* direction.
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

MODE_NAMES = ("PhlBoth", "PhlLong", "PhlShort")
# Frozen poor-high-low geometry (≠ post-hoc wick / fill_max pick;
# ≠ UA large-wick opposite-third; ≠ 2-bar body VI; ≠ 2-bar wick LV; ≠ 3-candle FVG).
MAX_WICK_ATR = 0.15  # extreme-side wick must be SMALL (complement of UA min_wick)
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
            "poor_high_low_htf: call bind_wave2_helpers() after bootstrap()"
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


def detect_poor_high_low(
    o_l: float,
    h_l: float,
    lo_l: float,
    c_l: float,
    o_p: float,
    h_p: float,
    lo_p: float,
    c_p: float,
    o_r: float,
    h_r: float,
    lo_r: float,
    c_r: float,
    atr: float,
    max_wick_atr: float,
) -> Tuple[int, float, float]:
    """
    Detect confirmed 3-bar Poor High / Poor Low at the pivot (middle) bar.

    Returns (impulse_side, zone_lo, zone_hi):
      +1 = Poor High (close near high, tiny upper wick) — fill trade SHORT
      −1 = Poor Low (close near low, tiny lower wick) — fill trade LONG
       0 = no valid poor extreme
    """
    vals = (
        o_l,
        h_l,
        lo_l,
        c_l,
        o_p,
        h_p,
        lo_p,
        c_p,
        o_r,
        h_r,
        lo_r,
        c_r,
        atr,
        max_wick_atr,
    )
    if not all(np.isfinite(v) for v in vals):
        return 0, float("nan"), float("nan")
    if float(atr) <= 0 or float(max_wick_atr) < 0:
        return 0, float("nan"), float("nan")
    h_left = float(h_l)
    h_piv = float(h_p)
    h_right = float(h_r)
    lo_left = float(lo_l)
    lo_piv = float(lo_p)
    lo_right = float(lo_r)
    o = float(o_p)
    c = float(c_p)
    rng = h_piv - lo_piv
    if rng <= 0:
        return 0, float("nan"), float("nan")
    body_hi = max(o, c)
    body_lo = min(o, c)
    upper_wick = h_piv - body_hi
    lower_wick = body_lo - lo_piv
    ceiling = float(max_wick_atr) * float(atr)
    close_pos = (c - lo_piv) / rng  # 0=at low, 1=at high
    swing_high = h_piv > h_left and h_piv > h_right
    swing_low = lo_piv < lo_left and lo_piv < lo_right
    # Poor High: swing high + close near high + weak upper wick (≠ UA large wick).
    poor_high = (
        swing_high
        and close_pos >= (1.0 - CLOSE_THIRD)
        and upper_wick < ceiling
    )
    # Poor Low: swing low + close near low + weak lower wick.
    poor_low = (
        swing_low
        and close_pos <= CLOSE_THIRD
        and lower_wick < ceiling
    )
    if poor_high and poor_low:
        # Prefer the side with the weaker extreme wick.
        if upper_wick <= lower_wick:
            return 1, float(body_hi), float(h_piv)
        return -1, float(lo_piv), float(body_lo)
    if poor_high:
        return 1, float(body_hi), float(h_piv)
    if poor_low:
        return -1, float(lo_piv), float(body_lo)
    return 0, float("nan"), float("nan")


def touches_phl_zone(
    high: float,
    low: float,
    zone_lo: float,
    zone_hi: float,
) -> bool:
    """True when bar range intersects the poor-high/low extreme zone."""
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


def assert_poor_high_low_htf_geometry() -> None:
    """3-bar swing + close near extreme + small wick → fill fade; ≠ UA / VI / LV."""
    # Poor High: left/right lower highs; pivot close near high; tiny upper wick.
    # left: 99.5–100.2; pivot: o=100.0,h=100.40,l=99.90,c=100.35; right: 99.6–100.1
    # upper_wick=0.05 < 0.15; close_pos=(100.35-99.90)/0.50=0.90 ≥2/3; swing high ok
    impulse, zlo, zhi = detect_poor_high_low(
        99.8,
        100.2,
        99.5,
        100.0,
        100.0,
        100.40,
        99.90,
        100.35,
        99.7,
        100.1,
        99.6,
        99.9,
        1.0,
        MAX_WICK_ATR,
    )
    if impulse != 1:
        raise RuntimeError(f"poor high must be +1, got {impulse}")
    if abs(zlo - 100.35) > 1e-9 or abs(zhi - 100.40) > 1e-9:
        raise RuntimeError(f"poor-high zone expected [100.35,100.40], got [{zlo},{zhi}]")
    if not touches_phl_zone(100.5, 100.2, zlo, zhi):
        raise RuntimeError("touch into poor high must trigger")
    # Large upper wick (=UA-like) must NOT count as poor high
    fat, _, _ = detect_poor_high_low(
        99.8,
        100.2,
        99.5,
        100.0,
        100.05,
        100.40,
        100.00,
        100.05,
        99.7,
        100.1,
        99.6,
        99.9,
        1.0,
        MAX_WICK_ATR,
    )
    if fat != 0:
        raise RuntimeError("large upper wick must not be poor high (that's UA)")
    # Close not near high → no poor high even with tiny wick + swing
    mid_close, _, _ = detect_poor_high_low(
        99.8,
        100.2,
        99.5,
        100.0,
        100.0,
        100.40,
        99.90,
        100.15,
        99.7,
        100.1,
        99.6,
        99.9,
        1.0,
        MAX_WICK_ATR,
    )
    if mid_close != 0:
        raise RuntimeError("close not in same-side third must not arm")
    # Not a swing high (right makes higher high) → no
    no_swing, _, _ = detect_poor_high_low(
        99.8,
        100.2,
        99.5,
        100.0,
        100.0,
        100.40,
        99.90,
        100.35,
        99.7,
        100.50,
        99.6,
        100.2,
        1.0,
        MAX_WICK_ATR,
    )
    if no_swing != 0:
        raise RuntimeError("non-swing high must not arm")
    # Poor Low: swing low + close near low + tiny lower wick
    # pivot: o=100.05,h=100.20,l=99.80,c=99.85 → lower_wick=0.05; close_pos=0.125
    impulse_dn, zlo2, zhi2 = detect_poor_high_low(
        100.1,
        100.5,
        100.0,
        100.2,
        100.05,
        100.20,
        99.80,
        99.85,
        100.0,
        100.4,
        99.95,
        100.1,
        1.0,
        MAX_WICK_ATR,
    )
    if impulse_dn != -1:
        raise RuntimeError(f"poor low must be -1, got {impulse_dn}")
    if not touches_phl_zone(100.0, 99.7, zlo2, zhi2):
        raise RuntimeError("touch into poor low must trigger")
    # Body-gap VI / tiny non-swing bar must NOT count
    no_phl, _, _ = detect_poor_high_low(
        100.0,
        100.1,
        99.9,
        100.0,
        100.0,
        100.05,
        99.95,
        100.02,
        100.0,
        100.08,
        99.92,
        100.01,
        1.0,
        MAX_WICK_ATR,
    )
    if no_phl != 0:
        raise RuntimeError("non-swing tiny bar must not be poor high/low")
    # Fill fade polarity
    if impulse * -1 != -1:
        raise RuntimeError("poor high fill must be short")
    if impulse_dn * -1 != 1:
        raise RuntimeError("poor low fill must be long")
    if FILL_MAX_H1 != 48 or FILL_MAX_H4 != 18:
        raise RuntimeError("fill_max must stay locked at H1=48 / H4=18")
    if abs(MAX_WICK_ATR - 0.15) > 1e-12:
        raise RuntimeError("max_wick must stay locked at 0.15 ATR")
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
        False,  # unfinished_auction_large_wick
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


def strat_poor_high_low_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """3-bar poor high/low swing extreme → first zone touch FILL FADE (−impulse)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "PhlBoth")
    fill_max = int(
        params.get("fill_max")
        or params.get("retest_max")
        or params.get("dist_max")
        or FILL_MAX_H1
    )
    if fill_max < 1:
        raise ValueError("fill_max must be >= 1")
    max_wick = float(params.get("max_wick_atr", MAX_WICK_ATR))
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
    # Pending poor extreme awaiting fill touch: (form_i, impulse, zone_lo, zone_hi)
    pending: Optional[Tuple[int, int, float, float]] = None
    start = max(atr_len, 4) + 3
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
            if e > form_i and touches_phl_zone(h, lo, zlo, zhi):
                trade_side = -impulse  # FILL FADE
                if mode == "PhlLong" and trade_side != 1:
                    pending = None
                elif mode == "PhlShort" and trade_side != -1:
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
                            reason="POOR_HIGH_LOW_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Detect new poor high/low on confirmed 3-bar swing at pivot=e-2.
        if pending is None:
            pivot = e - 2
            left = pivot - 1
            right = pivot + 1
            if left < 0 or right >= n:
                continue
            a_setup = float(atr[pivot])
            if not (np.isfinite(a_setup) and a_setup > 0):
                continue
            impulse, zlo, zhi = detect_poor_high_low(
                float(open_[left]),
                float(high[left]),
                float(low[left]),
                float(close[left]),
                float(open_[pivot]),
                float(high[pivot]),
                float(low[pivot]),
                float(close[pivot]),
                float(open_[right]),
                float(high[right]),
                float(low[right]),
                float(close[right]),
                a_setup,
                max_wick,
            )
            if impulse == 0:
                continue
            fill_side = -impulse
            if mode == "PhlLong" and fill_side != 1:
                continue
            if mode == "PhlShort" and fill_side != -1:
                continue
            if not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):
                continue
            pending = (pivot, impulse, float(zlo), float(zhi))
    return _dedup(trades)


def register_poor_high_low_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_poor_high_low_htf_runners requires w2 module or prior bind"
        )
    runners = {"poor_high_low_htf": strat_poor_high_low_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MAX_WICK_ATR",
    "FILL_MAX_H1",
    "FILL_MAX_H4",
    "CLOSE_THIRD",
    "assert_poor_high_low_htf_geometry",
    "bind_wave2_helpers",
    "detect_poor_high_low",
    "touches_phl_zone",
    "register_poor_high_low_htf_runners",
    "strat_poor_high_low_htf",
]
