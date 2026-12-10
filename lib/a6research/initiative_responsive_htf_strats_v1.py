"""
RESEARCH_ONLY — Thick-edge candidate: Dalton Initiative / Responsive HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ spike-day-htf — Spike = *late body lock* ∧ late one-sided spike beyond body →
      reject → FADE AGAINST into prior *intraday body*. THIS FAMILY = prior-day mid
      as *value* proxy ∧ extension beyond that value → Initiative WITH *or*
      Responsive FADE (auction activity type — not a day-type label).
  - ≠ double-distribution / trend-day / normal-variation / normal-day / neutral-day
      — those are MP *day-type* classifications; THIS FAMILY is activity-type.
  - ≠ open-auction / open-rejection-reverse / open-test-drive / open-drive
  - ≠ range-extension-htf — RE arms on any ≥min_dev beyond *IB*; no prior-day value mid.
  - ≠ excess-reclaim / halfback / single-prints / IB-reclaim / poor-high-low /
      hvn-lvn / vah-val / poc / vwap-reclaim — profile *level* reclaim; not activity type.
  - ≠ opening-gap family — OPENING_GAP_PAUSE
  - ≠ session-range asia / london / ny break — SESSION_RANGE_PAUSE
  - ≠ ipda / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block (name lock)
  - MP_DAYTYPE_PAUSE honored — no day-type restart

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Prior UTC-day high/low → value_mid = (prev_hi + prev_lo) / 2 (locked at day roll).
    Not POC (no volume mode); not VWAP; not IB first-bar; not halfback of *today*.
  - After ready_min bars from form: one-sided extension of developing day H/L beyond
    value_mid ≥ MIN_EXT·ATR ∧ opp ≤ MAX_OPP → arm (arm_side, value_mid).
  - Within retest_max from arm, first touch of value_mid ±band:
      * IrInit → Initiative WITH (away from value; polarity = arm_side)
      * IrResp → Responsive FADE (toward value; polarity = −arm_side)
      * IrBoth → both activity types allowed (Init or Resp on separate touches /
        same touch uses Init if close still on extension side of mid else Resp)
  - Invalidate: UTC-day roll; retest_max expiry; opposite side grows > MAX_OPP.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("IrInit", "IrResp", "IrBoth")
# Frozen geometry (≠ post-hoc knob pick; ≠ Spike late-body fade; ≠ DD/TD/NV day-type;
# ≠ RE beyond-IB; ≠ IB-reclaim; ≠ POC/VWAP/VAH/VAL/HVN/LVN; ≠ halfback; ≠ excess;
# ≠ OD/OTD/ORR/OA; ≠ gap; ≠ ORB).
MIN_EXT_ATR = 0.70
MAX_OPP_EXT_ATR = 0.35
TOUCH_BAND_ATR = 0.10
READY_MIN_H1 = 4
READY_MIN_H4 = 2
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
            "initiative_responsive_htf: call bind_wave2_helpers() after bootstrap()"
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


def compute_prior_value_and_day(
    bars: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Prior UTC-day mid (value proxy) + developing day H/L + ready + bars_from_form.

    Returns (value_mid, day_hi, day_lo, ready, bars_from_form, has_prior).
    value_mid is NaN until a completed prior UTC day exists.
    ready[i]=1 when prior value locked and bar i is past the formation bar.
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "initiative_responsive_htf: bind_wave2_helpers() required before "
            "compute_prior_value_and_day"
        )
    n = len(bars)
    value_mid = np.full(n, np.nan, dtype=np.float64)
    day_hi = np.full(n, np.nan, dtype=np.float64)
    day_lo = np.full(n, np.nan, dtype=np.float64)
    ready = np.zeros(n, dtype=np.float64)
    bars_from_form = np.zeros(n, dtype=np.int64)
    has_prior = np.zeros(n, dtype=np.float64)
    if n == 0:
        return value_mid, day_hi, day_lo, ready, bars_from_form, has_prior
    high = bars["high"]
    low = bars["low"]
    times = bars["time"]
    last_day: Optional[str] = None
    form_i = -1
    cur_dhi = float("nan")
    cur_dlo = float("nan")
    cur_value = float("nan")
    # Accumulate completed day extremes for next day's value
    prev_dhi = float("nan")
    prev_dlo = float("nan")
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        h = float(high[i])
        lo = float(low[i])
        if day != last_day:
            # Seal prior day into value for the new day
            if (
                last_day is not None
                and np.isfinite(cur_dhi)
                and np.isfinite(cur_dlo)
                and cur_dhi >= cur_dlo
            ):
                prev_dhi = cur_dhi
                prev_dlo = cur_dlo
            last_day = day
            form_i = i
            if np.isfinite(h) and np.isfinite(lo):
                cur_dhi = max(h, lo)
                cur_dlo = min(h, lo)
            else:
                cur_dhi = float("nan")
                cur_dlo = float("nan")
            if (
                np.isfinite(prev_dhi)
                and np.isfinite(prev_dlo)
                and prev_dhi >= prev_dlo
            ):
                cur_value = 0.5 * (float(prev_dhi) + float(prev_dlo))
            else:
                cur_value = float("nan")
            value_mid[i] = cur_value
            day_hi[i] = cur_dhi
            day_lo[i] = cur_dlo
            ready[i] = 0.0
            bars_from_form[i] = 0
            has_prior[i] = 1.0 if np.isfinite(cur_value) else 0.0
            continue
        if np.isfinite(h) and np.isfinite(lo):
            cur_dhi = max(cur_dhi, h) if np.isfinite(cur_dhi) else max(h, lo)
            cur_dlo = min(cur_dlo, lo) if np.isfinite(cur_dlo) else min(h, lo)
        value_mid[i] = cur_value
        day_hi[i] = cur_dhi
        day_lo[i] = cur_dlo
        ready[i] = 1.0 if i > form_i else 0.0
        bars_from_form[i] = i - form_i
        has_prior[i] = 1.0 if np.isfinite(cur_value) else 0.0
    return value_mid, day_hi, day_lo, ready, bars_from_form, has_prior


def sided_ext_from_value(
    day_high: float,
    day_low: float,
    value_mid: float,
) -> Tuple[float, float]:
    """Return (up_ext, dn_ext) of developing day H/L beyond prior-day value mid."""
    if not (
        np.isfinite(day_high)
        and np.isfinite(day_low)
        and np.isfinite(value_mid)
        and day_high >= day_low
    ):
        return float("nan"), float("nan")
    up = max(0.0, float(day_high) - float(value_mid))
    dn = max(0.0, float(value_mid) - float(day_low))
    return up, dn


def initiative_responsive_arm(
    day_high: float,
    day_low: float,
    value_mid: float,
    min_ext_atr: float,
    max_opp_ext_atr: float,
    atr: float,
) -> int:
    """
    One-sided extension beyond prior-day value mid → arm_side ∈ {+1,−1,0}.

    +1 = auction above value (up extension dominant); −1 = below value.
    """
    if not (
        np.isfinite(min_ext_atr)
        and np.isfinite(max_opp_ext_atr)
        and np.isfinite(atr)
        and atr > 0
        and min_ext_atr > 0
        and max_opp_ext_atr >= 0
        and np.isfinite(value_mid)
    ):
        return 0
    up, dn = sided_ext_from_value(day_high, day_low, value_mid)
    if not (np.isfinite(up) and np.isfinite(dn)):
        return 0
    min_e = float(min_ext_atr) * float(atr)
    max_opp = float(max_opp_ext_atr) * float(atr)
    if up > dn:
        if up < min_e:
            return 0
        if dn > max_opp:
            return 0
        return 1
    if dn > up:
        if dn < min_e:
            return 0
        if up > max_opp:
            return 0
        return -1
    return 0


def opposite_broke_max(
    day_high: float,
    day_low: float,
    value_mid: float,
    arm_side: int,
    max_opp_ext_atr: float,
    atr: float,
) -> bool:
    """True when the non-dominant extension side grows beyond max_opp after arm."""
    if arm_side not in (-1, 1):
        return True
    if not (
        np.isfinite(max_opp_ext_atr)
        and np.isfinite(atr)
        and atr > 0
        and max_opp_ext_atr >= 0
        and np.isfinite(value_mid)
    ):
        return True
    up, dn = sided_ext_from_value(day_high, day_low, value_mid)
    if not (np.isfinite(up) and np.isfinite(dn)):
        return True
    lim = float(max_opp_ext_atr) * float(atr)
    if arm_side == 1:
        return dn > lim
    return up > lim


def touches_level_band(
    high: float,
    low: float,
    level: float,
    band: float,
) -> bool:
    """True when bar range intersects [level − band, level + band]."""
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(level)
        and np.isfinite(band)
        and band >= 0
    ):
        return False
    z_lo = float(level) - float(band)
    z_hi = float(level) + float(band)
    if high < z_lo or low > z_hi:
        return False
    return True


def activity_trade_side(
    high: float,
    low: float,
    close: float,
    value_mid: float,
    arm_side: int,
    band: float,
    mode: str,
) -> int:
    """
    On value_mid±band touch: map mode → trade polarity.

    IrInit → WITH arm_side (Initiative: buy above / sell below value).
    IrResp → −arm_side (Responsive: sell above / buy below value).
    IrBoth → Init if close still on extension side of mid else Resp.
    """
    if arm_side not in (-1, 1):
        return 0
    if mode not in MODE_NAMES:
        return 0
    if not touches_level_band(high, low, value_mid, band):
        return 0
    if mode == "IrInit":
        return int(arm_side)
    if mode == "IrResp":
        return int(-arm_side)
    # IrBoth: close still on extension side → Initiative; else Responsive
    if not np.isfinite(close):
        return 0
    if arm_side == 1:
        if float(close) >= float(value_mid):
            return 1  # still above → Initiative long
        return -1  # crossed back → Responsive short (fade toward / through value)
    # arm_side == -1
    if float(close) <= float(value_mid):
        return -1  # still below → Initiative short
    return 1  # crossed back → Responsive long


def assert_initiative_responsive_htf_geometry() -> None:
    """Prior-day mid + one-sided ext → Init WITH / Resp FADE; ≠ Spike / DD / RE / IB."""
    # Up ext: value=100; day_hi=101.5; atr=2 → up=1.5 ≥ 0.70·2=1.4; opp=0
    side = initiative_responsive_arm(101.5, 100.0, 100.0, 0.70, 0.35, 2.0)
    if side != 1:
        raise RuntimeError("one-sided up extension must arm")
    side = initiative_responsive_arm(100.0, 98.5, 100.0, 0.70, 0.35, 2.0)
    if side != -1:
        raise RuntimeError("one-sided dn extension must arm")
    side = initiative_responsive_arm(100.5, 100.0, 100.0, 0.70, 0.35, 2.0)
    if side != 0:
        raise RuntimeError("small extension must not arm")
    side = initiative_responsive_arm(101.5, 98.5, 100.0, 0.70, 0.35, 2.0)
    if side != 0:
        raise RuntimeError("dual extension must not arm")
    # Activity polarity
    if activity_trade_side(100.1, 99.9, 100.05, 100.0, 1, 0.2, "IrInit") != 1:
        raise RuntimeError("IrInit up-arm must go long (WITH)")
    if activity_trade_side(100.1, 99.9, 100.05, 100.0, 1, 0.2, "IrResp") != -1:
        raise RuntimeError("IrResp up-arm must go short (FADE)")
    if activity_trade_side(100.1, 99.9, 100.05, 100.0, 1, 0.2, "IrBoth") != 1:
        raise RuntimeError("IrBoth with close≥mid must Initiative long")
    if activity_trade_side(100.1, 99.9, 99.9, 100.0, 1, 0.2, "IrBoth") != -1:
        raise RuntimeError("IrBoth with close<mid must Responsive short")
    if activity_trade_side(99.9, 99.7, 99.8, 100.0, -1, 0.2, "IrInit") != -1:
        raise RuntimeError("IrInit dn-arm must go short (WITH)")
    if activity_trade_side(99.9, 99.7, 99.8, 100.0, -1, 0.2, "IrResp") != 1:
        raise RuntimeError("IrResp dn-arm must go long (FADE)")
    if activity_trade_side(103.0, 102.5, 102.8, 100.0, 1, 0.2, "IrInit") != 0:
        raise RuntimeError("must ignore non-mid touch")
    if abs(MIN_EXT_ATR - 0.70) > 1e-12:
        raise RuntimeError("min_ext must stay locked at 0.70 ATR")
    if abs(MAX_OPP_EXT_ATR - 0.35) > 1e-12:
        raise RuntimeError("max_opp_ext must stay locked at 0.35 ATR")
    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if READY_MIN_H1 != 4 or READY_MIN_H4 != 2:
        raise RuntimeError("ready_min must stay locked at H1=4 / H4=2")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    dtype = np.dtype(
        [
            ("time", "i8"),
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "i8"),
            ("spread", "i4"),
            ("real_volume", "i8"),
        ]
    )
    # Day0 builds prior H/L 102/98 → mid=100; Day1 extends above then touches mid.
    t0 = int(datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc).timestamp())
    rows = []
    for k in range(0, 6):
        rows.append((t0 + k * 3600, 100.0, 102.0, 98.0, 100.0, 10, 0, 0))
    t1 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    # form bar
    rows.append((t1, 100.0, 100.2, 99.8, 100.0, 10, 0, 0))
    # bars 1–3 develop
    for k in range(1, 4):
        rows.append((t1 + k * 3600, 100.0, 100.3 + 0.1 * k, 99.7, 100.1, 10, 0, 0))
    # bar 4: up extension beyond mid (ready_min=4)
    rows.append((t1 + 4 * 3600, 100.2, 101.6, 100.0, 101.4, 10, 0, 0))
    # bar 5: touch mid for entry
    rows.append((t1 + 5 * 3600, 100.5, 100.6, 99.9, 100.1, 10, 0, 0))
    bars = np.array(rows, dtype=dtype)

    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        vmid, dhi, dlo, ready, bff, has_p = compute_prior_value_and_day(bars)
        # First bar of day1 (index 6)
        if float(has_p[6]) < 0.5:
            raise RuntimeError("day1 must have prior value")
        if abs(float(vmid[6]) - 100.0) > 1e-9:
            raise RuntimeError(f"prior mid expected 100, got {vmid[6]}")
        if float(ready[6]) != 0.0:
            raise RuntimeError("formation bar must not be ready")
        if float(ready[7]) != 1.0:
            raise RuntimeError("bar after formation must be ready")
        if int(bff[10]) != 4:
            raise RuntimeError(f"bars_from_form@4 wrong: {bff[10]}")
        side = initiative_responsive_arm(
            float(dhi[10]), float(dlo[10]), float(vmid[10]), 0.70, 0.35, 2.0
        )
        if side != 1:
            raise RuntimeError("fixture extension bar must arm up at atr=2")
        if activity_trade_side(
            float(bars["high"][11]),
            float(bars["low"][11]),
            float(bars["close"][11]),
            float(vmid[11]),
            1,
            0.2,
            "IrInit",
        ) != 1:
            raise RuntimeError("fixture touch must Initiative long")
    finally:
        _ymd_utc = prev_ymd

    forbidden = [
        False,  # calendar seasonality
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
        False,  # nyog_year
        False,  # overnight_gap_continuation_immediate
        False,  # mitigation_block
        False,  # opening_gap_family
        False,  # vwap_reclaim
        False,  # poc_reclaim
        False,  # vah_val_reclaim
        False,  # hvn_lvn_reclaim
        False,  # initial_balance_reclaim
        False,  # single_prints_reclaim
        False,  # halfback_reclaim
        False,  # excess_reclaim
        False,  # range_extension
        False,  # open_drive
        False,  # open_test_drive
        False,  # open_rejection_reverse
        False,  # open_auction
        False,  # neutral_day
        False,  # normal_day
        False,  # normal_variation
        False,  # trend_day
        False,  # double_distribution
        False,  # spike_day
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_initiative_responsive_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Dalton Initiative/Responsive vs prior-day value mid (non day-type)."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "IrBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    ready_min = int(params.get("ready_min_bars") or READY_MIN_H1)
    min_ext = float(params.get("min_ext_atr", MIN_EXT_ATR))
    max_opp = float(params.get("max_opp_ext_atr", MAX_OPP_EXT_ATR))
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if ready_min < 1:
        raise ValueError("ready_min_bars>=1 required")
    if min_ext <= 0:
        raise ValueError("min_ext_atr must be > 0")
    if max_opp < 0:
        raise ValueError("max_opp_ext_atr must be >= 0")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    vmid_arr, day_hi_arr, day_lo_arr, ready_arr, bff_arr, has_p_arr = (
        compute_prior_value_and_day(bars)
    )
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Arm: (arm_i, value_mid, arm_side, arm_day)
    narm: Optional[Tuple[int, float, int, str]] = None
    skip_day: Optional[str] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        vmid = float(vmid_arr[e])
        dhi = float(day_hi_arr[e])
        dlo = float(day_lo_arr[e])
        bff = int(bff_arr[e])
        is_ready = float(ready_arr[e]) >= 0.5
        has_prior = float(has_p_arr[e]) >= 0.5
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(vmid)
            and np.isfinite(dhi)
            and np.isfinite(dlo)
            and a > 0
            and c > 0
            and dhi >= dlo
            and is_ready
            and has_prior
        ):
            continue

        if skip_day is not None and day != skip_day:
            skip_day = None

        if narm is not None:
            arm_i, _vm, _side, arm_day = narm
            if day != arm_day:
                narm = None
            elif e - arm_i > retest_max:
                narm = None

        if narm is not None and day == narm[3]:
            if opposite_broke_max(dhi, dlo, narm[1], narm[2], max_opp, a):
                narm = None
                skip_day = day

        entered = False
        if narm is not None and day != last_day:
            arm_i, value_mid, arm_side, arm_day = narm
            if day == arm_day and e > arm_i:
                band = float(touch_band_atr) * a
                trade_side = activity_trade_side(
                    h, lo, c, value_mid, arm_side, band, mode
                )
                if trade_side != 0:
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
                            reason="INITIATIVE_RESPONSIVE_HTF",
                        )
                    )
                    last_day = day
                    narm = None
                    entered = True

        if entered:
            continue

        # Arm after ready_min (do not enter on arm bar)
        if (
            narm is None
            and skip_day != day
            and bff >= ready_min
        ):
            side = initiative_responsive_arm(
                dhi, dlo, vmid, min_ext, max_opp, a
            )
            if side != 0:
                narm = (e, float(vmid), int(side), day)
            continue
    return _dedup(trades)


def register_initiative_responsive_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_initiative_responsive_htf_runners requires w2 module or prior bind"
        )
    runners = {"initiative_responsive_htf": strat_initiative_responsive_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_EXT_ATR",
    "MAX_OPP_EXT_ATR",
    "TOUCH_BAND_ATR",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_initiative_responsive_htf_geometry",
    "bind_wave2_helpers",
    "compute_prior_value_and_day",
    "sided_ext_from_value",
    "initiative_responsive_arm",
    "opposite_broke_max",
    "activity_trade_side",
    "touches_level_band",
    "register_initiative_responsive_htf_runners",
    "strat_initiative_responsive_htf",
]
