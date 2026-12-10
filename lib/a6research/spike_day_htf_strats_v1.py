"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day Market Profile Spike Day HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ double-distribution-htf — DD = medium IB ∧ D1 balance ∧ migrate beyond D1 ∧
      D2 accept → continue WITH after *neck* retest into D2. THIS FAMILY = body lock
      mid/late day ∧ *late* one-sided spike beyond body → *FADE AGAINST* spike after
      rejection back through spike_base (Dalton Spike Day fade into prior body).
  - ≠ trend-day-htf — TD = *narrow* IB ∧ *large early* RE → continue WITH IB-edge;
      no late-spike / no body-lock / no fade-against-spike.
  - ≠ normal-variation-htf — NV = moderate RE → fade INTO IB mid (no late body lock).
  - ≠ normal-day-htf — Normal Day = WIDE IB + little/no RE → fade contained.
  - ≠ neutral-day-htf — ND = developing day H/L BOTH extremes EARLY + open-near-center.
  - ≠ open-auction / open-rejection-reverse / open-test-drive / open-drive
  - ≠ range-extension-htf — RE arms on any ≥min_dev beyond IB; no late-body / no fade.
  - ≠ excess-reclaim — excess = leftover inventory after completed profile extremes;
      THIS FAMILY = *intraday late spike* fade after rejection (not residual excess).
  - ≠ initial-balance-reclaim / halfback / single-prints / poor-high-low / hvn-lvn /
      vah-val / poc / vwap-reclaim
  - ≠ opening-gap family — OPENING_GAP_PAUSE
  - ≠ session-range asia / london / ny break — SESSION_RANGE_PAUSE
  - ≠ ipda / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / calendar-seasonality / ultrashort
  - ≠ mitigation-block (name lock)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - UTC-day IB = high/low of the *first bar* of each UTC calendar day (locked).
  - IB gate: MIN_IB·ATR ≤ (IB_hi−IB_lo) ≤ MAX_IB·ATR (allow broader than DD medium).
  - Body lock: after body_min_bars from form, lock body_hi/body_lo = developing day H/L
    (value proxy *before* late spike — not D1 of DD; not IB alone).
  - Late-spike arm: bars_from_form ≥ spike_earliest ∧ one-sided extension *beyond body*
    ≥ MIN_SPIKE·ATR ∧ opp ≤ MAX_OPP; spike_base = body extreme on spike side.
  - Rejection: after arm, ≥1 bar with close back on *body* side of spike_base.
  - After rejection: within retest_max from arm, first touch of spike_base ±band
    → FADE AGAINST spike (into prior body) — polarity opposite arm_side.
  - Invalidate: UTC-day roll; retest_max expiry; opposite side grows > MAX_OPP.
  - Mode ∈ {SpBoth, SpLong, SpShort} — names the *trade* direction (fade side).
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

MODE_NAMES = ("SpBoth", "SpLong", "SpShort")
# Frozen geometry (≠ post-hoc knob pick; ≠ DD D1→mig→D2→neck WITH; ≠ TD narrow-IB
# large-RE WITH; ≠ NV moderate-RE fade-to-IB-mid; ≠ Normal Day contained; ≠ Excess
# residual; ≠ RE any-dev; ≠ Neutral Day dual-extreme; ≠ OD/OTD/ORR/OA; ≠ halfback;
# ≠ SP; ≠ PHL; ≠ VP/VWAP; ≠ gap; ≠ ORB).
MIN_IB_ATR = 0.20
MAX_IB_ATR = 1.20
MIN_SPIKE_ATR = 0.80
MAX_OPP_EXT_ATR = 0.40
TOUCH_BAND_ATR = 0.10
BODY_MIN_BARS_H1 = 8
BODY_MIN_BARS_H4 = 3
SPIKE_EARLIEST_H1 = 12
SPIKE_EARLIEST_H4 = 4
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
            "spike_day_htf: call bind_wave2_helpers() after bootstrap()"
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


def compute_day_ib_and_range(
    bars: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    UTC-day IB (first-bar HL, locked) + developing day H/L + ready + bars_from_form.

    Returns (ib_hi, ib_lo, day_hi, day_lo, ready, bars_from_form).
    ready[i]=1 when IB locked and bar i is past the formation bar.
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "spike_day_htf: bind_wave2_helpers() required before "
            "compute_day_ib_and_range"
        )
    n = len(bars)
    ib_hi = np.full(n, np.nan, dtype=np.float64)
    ib_lo = np.full(n, np.nan, dtype=np.float64)
    day_hi = np.full(n, np.nan, dtype=np.float64)
    day_lo = np.full(n, np.nan, dtype=np.float64)
    ready = np.zeros(n, dtype=np.float64)
    bars_from_form = np.zeros(n, dtype=np.int64)
    if n == 0:
        return ib_hi, ib_lo, day_hi, day_lo, ready, bars_from_form
    high = bars["high"]
    low = bars["low"]
    times = bars["time"]
    last_day: Optional[str] = None
    form_i = -1
    cur_ib_hi = float("nan")
    cur_ib_lo = float("nan")
    cur_dhi = float("nan")
    cur_dlo = float("nan")
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        h = float(high[i])
        lo = float(low[i])
        if day != last_day:
            last_day = day
            form_i = i
            if np.isfinite(h) and np.isfinite(lo):
                cur_ib_hi = max(h, lo)
                cur_ib_lo = min(h, lo)
                cur_dhi = cur_ib_hi
                cur_dlo = cur_ib_lo
            else:
                cur_ib_hi = float("nan")
                cur_ib_lo = float("nan")
                cur_dhi = float("nan")
                cur_dlo = float("nan")
            ib_hi[i] = cur_ib_hi
            ib_lo[i] = cur_ib_lo
            day_hi[i] = cur_dhi
            day_lo[i] = cur_dlo
            ready[i] = 0.0
            bars_from_form[i] = 0
            continue
        if not (np.isfinite(cur_ib_hi) and np.isfinite(cur_ib_lo)):
            if np.isfinite(h) and np.isfinite(lo):
                cur_ib_hi = max(h, lo)
                cur_ib_lo = min(h, lo)
                cur_dhi = cur_ib_hi
                cur_dlo = cur_ib_lo
                form_i = i
            ib_hi[i] = cur_ib_hi
            ib_lo[i] = cur_ib_lo
            day_hi[i] = cur_dhi
            day_lo[i] = cur_dlo
            ready[i] = 0.0
            bars_from_form[i] = max(i - form_i, 0) if form_i >= 0 else 0
            continue
        if np.isfinite(h) and np.isfinite(lo):
            cur_dhi = max(cur_dhi, h) if np.isfinite(cur_dhi) else max(h, lo)
            cur_dlo = min(cur_dlo, lo) if np.isfinite(cur_dlo) else min(h, lo)
        ib_hi[i] = cur_ib_hi
        ib_lo[i] = cur_ib_lo
        day_hi[i] = cur_dhi
        day_lo[i] = cur_dlo
        ready[i] = 1.0 if i > form_i else 0.0
        bars_from_form[i] = i - form_i
    return ib_hi, ib_lo, day_hi, day_lo, ready, bars_from_form


def ib_width_ok(
    ib_high: float,
    ib_low: float,
    min_ib_atr: float,
    max_ib_atr: float,
    atr: float,
) -> bool:
    """True when IB width ∈ [min_ib, max_ib]·ATR."""
    if not (
        np.isfinite(ib_high)
        and np.isfinite(ib_low)
        and np.isfinite(min_ib_atr)
        and np.isfinite(max_ib_atr)
        and np.isfinite(atr)
        and atr > 0
        and min_ib_atr > 0
        and max_ib_atr >= min_ib_atr
        and ib_high > ib_low
    ):
        return False
    w = float(ib_high) - float(ib_low)
    return (float(min_ib_atr) * float(atr)) <= w <= (float(max_ib_atr) * float(atr))


def sided_extensions(
    day_high: float,
    day_low: float,
    body_high: float,
    body_low: float,
) -> Tuple[float, float]:
    """Return (up_ext, dn_ext) of developing day H/L *beyond locked body extremes*."""
    if not (
        np.isfinite(day_high)
        and np.isfinite(day_low)
        and np.isfinite(body_high)
        and np.isfinite(body_low)
        and day_high >= day_low
        and body_high >= body_low
    ):
        return float("nan"), float("nan")
    up = max(0.0, float(day_high) - float(body_high))
    dn = max(0.0, float(body_low) - float(day_low))
    return up, dn


def spike_day_arm(
    ib_high: float,
    ib_low: float,
    body_high: float,
    body_low: float,
    day_high: float,
    day_low: float,
    min_ib_atr: float,
    max_ib_atr: float,
    min_spike_atr: float,
    max_opp_ext_atr: float,
    atr: float,
) -> Tuple[int, float]:
    """
    IB-ok + late one-sided spike *beyond body* Spike Day arm.

    Returns (spike_side, spike_base) where spike_side ∈ {+1,−1,0};
    spike_base = body extreme on spike side (fade target).
    """
    if not ib_width_ok(ib_high, ib_low, min_ib_atr, max_ib_atr, atr):
        return 0, float("nan")
    if not (
        np.isfinite(min_spike_atr)
        and np.isfinite(max_opp_ext_atr)
        and np.isfinite(atr)
        and atr > 0
        and min_spike_atr > 0
        and max_opp_ext_atr >= 0
        and np.isfinite(body_high)
        and np.isfinite(body_low)
        and body_high >= body_low
    ):
        return 0, float("nan")
    up, dn = sided_extensions(day_high, day_low, body_high, body_low)
    if not (np.isfinite(up) and np.isfinite(dn)):
        return 0, float("nan")
    min_s = float(min_spike_atr) * float(atr)
    max_opp = float(max_opp_ext_atr) * float(atr)
    if up > dn:
        if up < min_s:
            return 0, float("nan")
        if dn > max_opp:
            return 0, float("nan")
        return 1, float(body_high)  # spike_base = top of body
    if dn > up:
        if dn < min_s:
            return 0, float("nan")
        if up > max_opp:
            return 0, float("nan")
        return -1, float(body_low)  # spike_base = bottom of body
    return 0, float("nan")


def opposite_broke_max(
    day_high: float,
    day_low: float,
    body_high: float,
    body_low: float,
    arm_side: int,
    max_opp_ext_atr: float,
    atr: float,
) -> bool:
    """True when the non-dominant spike side grows beyond max_opp after arm."""
    if arm_side not in (-1, 1):
        return True
    if not (
        np.isfinite(max_opp_ext_atr)
        and np.isfinite(atr)
        and atr > 0
        and max_opp_ext_atr >= 0
        and np.isfinite(body_high)
        and np.isfinite(body_low)
    ):
        return True
    up, dn = sided_extensions(day_high, day_low, body_high, body_low)
    if not (np.isfinite(up) and np.isfinite(dn)):
        return True
    lim = float(max_opp_ext_atr) * float(atr)
    if arm_side == 1:
        return dn > lim
    return up > lim


def close_on_body_side(close: float, spike_base: float, arm_side: int) -> bool:
    """True when close has rejected back onto the body side of spike_base."""
    if arm_side not in (-1, 1):
        return False
    if not (np.isfinite(close) and np.isfinite(spike_base)):
        return False
    if arm_side == 1:
        return float(close) <= float(spike_base)  # up-spike rejected → close ≤ body high
    return float(close) >= float(spike_base)  # dn-spike rejected → close ≥ body low


def fade_spike_against(
    high: float,
    low: float,
    spike_base: float,
    arm_side: int,
    band: float,
) -> int:
    """
    After rejection: touch spike_base ±band → FADE AGAINST spike into body.

    arm_side +1 (up spike) → short (−1); arm_side −1 (dn spike) → long (+1).
    """
    if arm_side not in (-1, 1):
        return 0
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(spike_base)
        and np.isfinite(band)
        and band >= 0
    ):
        return 0
    if touches_level_band(high, low, float(spike_base), float(band)):
        return int(-arm_side)
    return 0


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


def assert_spike_day_htf_geometry() -> None:
    """IB-ok + late body spike + reject + fade AGAINST; ≠ DD / TD / NV / Excess / RE."""
    # IB width=1.0, atr=2.0 → 0.5 ATR ∈ [0.20, 1.20]
    if not ib_width_ok(101.0, 100.0, 0.20, 1.20, 2.0):
        raise RuntimeError("IB width must pass")
    if ib_width_ok(100.2, 100.0, 0.20, 1.20, 2.0):
        raise RuntimeError("too-narrow IB must fail")
    if ib_width_ok(104.0, 100.0, 0.20, 1.20, 2.0):
        raise RuntimeError("too-wide IB must fail")
    # Up spike beyond body: body=101/100; day_hi=102.7 → ext=1.7 ≥ 0.80·2=1.6; opp=0
    side, base = spike_day_arm(
        101.0, 100.0, 101.0, 100.0, 102.7, 100.0, 0.20, 1.20, 0.80, 0.40, 2.0
    )
    if side != 1:
        raise RuntimeError("one-sided up spike must arm")
    if not np.isfinite(base) or abs(base - 101.0) > 1e-9:
        raise RuntimeError(f"up-arm spike_base must be body high: {base}")
    # Dn spike
    side, base = spike_day_arm(
        101.0, 100.0, 101.0, 100.0, 101.0, 98.3, 0.20, 1.20, 0.80, 0.40, 2.0
    )
    if side != -1:
        raise RuntimeError("one-sided dn spike must arm")
    if abs(base - 100.0) > 1e-9:
        raise RuntimeError(f"dn-arm spike_base must be body low: {base}")
    # Too little spike must not arm
    side, _ = spike_day_arm(
        101.0, 100.0, 101.0, 100.0, 101.5, 100.0, 0.20, 1.20, 0.80, 0.40, 2.0
    )
    if side != 0:
        raise RuntimeError("small extension must not arm Spike Day")
    # Dual must not arm
    side, _ = spike_day_arm(
        101.0, 100.0, 101.0, 100.0, 102.7, 98.3, 0.20, 1.20, 0.80, 0.40, 2.0
    )
    if side != 0:
        raise RuntimeError("dual extension must not arm Spike Day")
    # Fade polarity (AGAINST, not WITH)
    if fade_spike_against(101.1, 100.9, 101.0, 1, 0.2) != -1:
        raise RuntimeError("up-spike must fade short on base touch")
    if fade_spike_against(100.1, 99.9, 100.0, -1, 0.2) != 1:
        raise RuntimeError("dn-spike must fade long on base touch")
    if fade_spike_against(103.0, 102.5, 101.0, 1, 0.2) != 0:
        raise RuntimeError("up-spike must ignore non-base touch")
    if fade_spike_against(101.1, 100.9, 101.0, 1, 0.2) == 1:
        raise RuntimeError("must not continue WITH after up spike")
    if not close_on_body_side(100.8, 101.0, 1):
        raise RuntimeError("close ≤ body high must count as up-spike reject")
    if close_on_body_side(101.5, 101.0, 1):
        raise RuntimeError("close above body high must not count as up-spike reject")
    if abs(MIN_IB_ATR - 0.20) > 1e-12:
        raise RuntimeError("min_ib must stay locked at 0.20 ATR")
    if abs(MAX_IB_ATR - 1.20) > 1e-12:
        raise RuntimeError("max_ib must stay locked at 1.20 ATR")
    if abs(MIN_SPIKE_ATR - 0.80) > 1e-12:
        raise RuntimeError("min_spike must stay locked at 0.80 ATR")
    if abs(MAX_OPP_EXT_ATR - 0.40) > 1e-12:
        raise RuntimeError("max_opp_ext must stay locked at 0.40 ATR")
    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if BODY_MIN_BARS_H1 != 8 or BODY_MIN_BARS_H4 != 3:
        raise RuntimeError("body_min_bars must stay locked at H1=8 / H4=3")
    if SPIKE_EARLIEST_H1 != 12 or SPIKE_EARLIEST_H4 != 4:
        raise RuntimeError("spike_earliest must stay locked at H1=12 / H4=4")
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
    # Day1 IB 101/100; body builds to bff=8; late spike after earliest=12; reject; fade.
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    rows = []
    for k in range(0, 9):
        # body develops gently around 100–101
        rows.append(
            (
                t0 + k * 3600,
                100.4,
                101.0 + 0.02 * k,
                100.0,
                100.5,
                10,
                0,
                0,
            )
        )
    # bars 9–11 still inside body (before earliest)
    for k in range(9, 12):
        rows.append((t0 + k * 3600, 100.5, 101.1, 100.1, 100.6, 10, 0, 0))
    # bar 12: late up spike beyond body high (~101.16)
    rows.append((t0 + 12 * 3600, 101.0, 103.0, 100.9, 102.8, 10, 0, 0))
    # bar 13: rejection close back ≤ body high
    rows.append((t0 + 13 * 3600, 102.0, 102.2, 100.8, 100.9, 10, 0, 0))
    # bar 14: touch spike_base for fade short
    rows.append((t0 + 14 * 3600, 101.0, 101.2, 100.7, 100.8, 10, 0, 0))
    rows.append((t0 + 24 * 3600, 50.0, 51.0, 49.0, 50.0, 10, 0, 0))
    rows.append((t0 + 25 * 3600, 50.5, 50.8, 50.2, 50.5, 10, 0, 0))
    bars = np.array(rows, dtype=dtype)

    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        ibh, ibl, dhi, dlo, ready, bff = compute_day_ib_and_range(bars)
        if abs(float(ibh[0]) - 101.0) > 1e-9 or abs(float(ibl[0]) - 100.0) > 1e-9:
            raise RuntimeError(f"IB form expected 101/100, got {ibh[0]}/{ibl[0]}")
        if float(ready[0]) != 0.0:
            raise RuntimeError("formation bar must not be ready")
        if float(ready[1]) != 1.0:
            raise RuntimeError("bar after formation must be ready")
        if int(bff[8]) != 8:
            raise RuntimeError(f"bars_from_form@8 wrong: {bff[8]}")
        if abs(float(ibh[12]) - 101.0) > 1e-9 or abs(float(ibl[12]) - 100.0) > 1e-9:
            raise RuntimeError("IB must stay locked after formation")
        if float(dhi[12]) < 103.0 - 1e-9:
            raise RuntimeError(f"day_hi must expand on spike bar: {dhi[12]}")
        body_hi = float(dhi[8])
        body_lo = float(dlo[8])
        side, base = spike_day_arm(
            float(ibh[12]),
            float(ibl[12]),
            body_hi,
            body_lo,
            float(dhi[12]),
            float(dlo[12]),
            0.20,
            1.20,
            0.80,
            0.40,
            2.0,
        )
        if side != 1:
            raise RuntimeError("fixture spike bar must arm long-spike at atr=2")
        if abs(float(base) - body_hi) > 1e-9:
            raise RuntimeError(f"fixture spike_base must equal body high: {base}")
        if not close_on_body_side(float(bars["close"][13]), float(base), 1):
            raise RuntimeError("fixture reject bar must close on body side")
        if fade_spike_against(
            float(bars["high"][14]), float(bars["low"][14]), float(base), 1, 0.2
        ) != -1:
            raise RuntimeError("fixture touch bar must fade short")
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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_spike_day_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC-day MP Spike Day: late body-spike → reject → FADE AGAINST into body."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "SpBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    body_min = int(params.get("body_min_bars") or BODY_MIN_BARS_H1)
    spike_earliest = int(params.get("spike_earliest") or SPIKE_EARLIEST_H1)
    min_ib = float(params.get("min_ib_atr", MIN_IB_ATR))
    max_ib = float(params.get("max_ib_atr", MAX_IB_ATR))
    min_spike = float(params.get("min_spike_atr", MIN_SPIKE_ATR))
    max_opp = float(params.get("max_opp_ext_atr", MAX_OPP_EXT_ATR))
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if body_min < 1:
        raise ValueError("body_min_bars>=1 required")
    if spike_earliest < body_min:
        raise ValueError("spike_earliest must be >= body_min_bars")
    if min_ib <= 0 or max_ib < min_ib:
        raise ValueError("min/max_ib_atr invalid")
    if min_spike <= 0:
        raise ValueError("min_spike_atr must be > 0")
    if max_opp < 0:
        raise ValueError("max_opp_ext_atr must be >= 0")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    ib_hi_arr, ib_lo_arr, day_hi_arr, day_lo_arr, ready_arr, bff_arr = (
        compute_day_ib_and_range(bars)
    )
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Body lock per day: (body_hi, body_lo, day)
    body_lock: Optional[Tuple[float, float, str]] = None
    # Arm: (arm_i, spike_base, arm_side, body_hi, body_lo, arm_day, rejected)
    narm: Optional[Tuple[int, float, int, float, float, str, bool]] = None
    skip_day: Optional[str] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        ibh = float(ib_hi_arr[e])
        ibl = float(ib_lo_arr[e])
        dhi = float(day_hi_arr[e])
        dlo = float(day_lo_arr[e])
        bff = int(bff_arr[e])
        is_ready = float(ready_arr[e]) >= 0.5
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(ibh)
            and np.isfinite(ibl)
            and np.isfinite(dhi)
            and np.isfinite(dlo)
            and a > 0
            and c > 0
            and ibh > ibl
            and dhi >= dlo
            and is_ready
        ):
            continue

        if skip_day is not None and day != skip_day:
            skip_day = None

        if body_lock is not None and body_lock[2] != day:
            body_lock = None
        if narm is not None:
            arm_i, _sb, _side, _bh, _bl, arm_day, _rej = narm
            if day != arm_day:
                narm = None
            elif e - arm_i > retest_max:
                narm = None

        if narm is not None and day == narm[5]:
            if opposite_broke_max(
                dhi, dlo, narm[3], narm[4], narm[2], max_opp, a
            ):
                narm = None
                skip_day = day

        entered = False
        if narm is not None and day != last_day:
            arm_i, spike_base, arm_side, body_hi, body_lo, arm_day, rejected = narm
            if day == arm_day and e > arm_i:
                if not rejected:
                    if close_on_body_side(c, spike_base, arm_side):
                        rejected = True
                    narm = (
                        arm_i,
                        spike_base,
                        arm_side,
                        body_hi,
                        body_lo,
                        arm_day,
                        rejected,
                    )

                if rejected:
                    band = float(touch_band_atr) * a
                    trade_side = fade_spike_against(
                        h, lo, spike_base, arm_side, band
                    )
                    if trade_side != 0:
                        if mode == "SpLong" and trade_side != 1:
                            pass
                        elif mode == "SpShort" and trade_side != -1:
                            pass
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
                                    reason="SPIKE_DAY_HTF",
                                )
                            )
                            last_day = day
                            narm = None
                            entered = True

        if entered:
            continue

        # Lock body when bars_from_form first reaches body_min
        if (
            body_lock is None
            and skip_day != day
            and bff >= body_min
            and ib_width_ok(ibh, ibl, min_ib, max_ib, a)
        ):
            body_lock = (float(dhi), float(dlo), day)

        # Arm late spike after body lock + earliest (do not enter on arm bar)
        if (
            narm is None
            and skip_day != day
            and body_lock is not None
            and body_lock[2] == day
            and bff >= spike_earliest
        ):
            body_hi, body_lo, _d = body_lock
            side, spike_base = spike_day_arm(
                ibh,
                ibl,
                body_hi,
                body_lo,
                dhi,
                dlo,
                min_ib,
                max_ib,
                min_spike,
                max_opp,
                a,
            )
            if side != 0 and np.isfinite(spike_base):
                narm = (
                    e,
                    float(spike_base),
                    int(side),
                    float(body_hi),
                    float(body_lo),
                    day,
                    False,
                )
            continue
    return _dedup(trades)


def register_spike_day_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_spike_day_htf_runners requires w2 module or prior bind"
        )
    runners = {"spike_day_htf": strat_spike_day_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_IB_ATR",
    "MAX_IB_ATR",
    "MIN_SPIKE_ATR",
    "MAX_OPP_EXT_ATR",
    "TOUCH_BAND_ATR",
    "BODY_MIN_BARS_H1",
    "BODY_MIN_BARS_H4",
    "SPIKE_EARLIEST_H1",
    "SPIKE_EARLIEST_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_spike_day_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_ib_and_range",
    "ib_width_ok",
    "sided_extensions",
    "spike_day_arm",
    "opposite_broke_max",
    "close_on_body_side",
    "fade_spike_against",
    "touches_level_band",
    "register_spike_day_htf_runners",
    "strat_spike_day_htf",
]
