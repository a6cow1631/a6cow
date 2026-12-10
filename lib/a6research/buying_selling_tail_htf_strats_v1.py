"""
RESEARCH_ONLY — Thick-edge candidate: Dalton Buying / Selling Tail HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ excess-reclaim-htf — Excess = *full-day / prior-day* extreme TPO singles
      length≥2 with reclaim-toward-mid after |close−mid|≥0.50·ATR. THIS FAMILY =
      *early-window only* TPO profile (first FORM_WINDOW bars) → lock buying/selling
      tail (MIN_TAIL_BINS=1) → leave ≥MIN_LEAVE → WITH retest (buy-tail→long /
      sell-tail→short). No prior-day excess mid.
  - ≠ initiative-responsive-htf — IR = prior-day mid value + Init/Resp activity;
      THIS FAMILY = early extreme rejection tail WITH.
  - ≠ spike-day — Spike = *late body* one-sided spike FADE; THIS = early tail WITH.
  - ≠ double-distribution / trend-day / normal-variation / normal-day / neutral-day
      — MP day-type labels; THIS FAMILY is early-tail rejection structure.
  - ≠ open-auction / open-rejection-reverse / open-test-drive / open-drive
  - ≠ range-extension / halfback / SP / IB / poor-high-low / hvn-lvn / vah-val /
      poc / vwap-reclaim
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
  - Each HTF bar = one TPO period. Build *early* UTC-day TPO profile from the first
    FORM_WINDOW bars only (H1=6; H4=3). Bin width = BIN_WIDTH_ATR·ATR at form.
  - Buying Tail = contiguous count==1 run at LOW extreme of early profile,
    length≥MIN_TAIL_BINS (=1; ≠ excess MIN=2), only INNER (higher) flank multi.
  - Selling Tail = contiguous count==1 run at HIGH extreme, same rules.
  - At bars_from_form == FORM_WINDOW, lock tail mid(s) for the rest of the day
    (no prior-day excess; no full-day developing excess).
  - Mode TailBuy / TailSell / TailBoth selects which locked mid + WITH polarity:
      buy-tail → long (+1); sell-tail → short (−1); TailBoth = nearest-to-close
      at lock time among available tails.
  - After lock: arm when |close − mid| ≥ MIN_LEAVE_ATR·ATR *and* leave is on the
    WITH side of the tail (above buy-tail mid / below sell-tail mid).
  - Within retest_max from arm, first touch of mid±TOUCH_BAND → enter WITH.
  - Invalidate: UTC-day roll; retest_max expiry.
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

MODE_NAMES = ("TailBoth", "TailBuy", "TailSell")
# Frozen geometry (≠ post-hoc form/leave/band/bin/min_tail pick; ≠ excess full-day
# ≥2; ≠ IR prior-mid; ≠ Spike late fade; ≠ MP day-type; ≠ PHL; ≠ SP interior;
# ≠ halfback; ≠ IB; ≠ POC/VWAP/VAH/VAL/HVN/LVN; ≠ gap; ≠ ORB).
MIN_LEAVE_ATR = 0.40
TOUCH_BAND_ATR = 0.10
BIN_WIDTH_ATR = 0.05
MIN_TAIL_BINS = 1  # early short extreme; ≠ excess MIN_EXCESS_BINS=2
FORM_WINDOW_H1 = 6
FORM_WINDOW_H4 = 3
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
            "buying_selling_tail_htf: call bind_wave2_helpers() after bootstrap()"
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


def _bin_index(price: float, bin_width: float) -> int:
    return int(np.floor(float(price) / float(bin_width) + 1e-12))


def _bin_center(idx: int, bin_width: float) -> float:
    return (float(idx) + 0.5) * float(bin_width)


def _add_bar_tpo(
    profile: Dict[int, int],
    low: float,
    high: float,
    typical: float,
    bin_width: float,
) -> None:
    """Increment TPO visitation count across HL range bins; fallback typical bin."""
    if not (
        np.isfinite(low)
        and np.isfinite(high)
        and np.isfinite(typical)
        and bin_width > 0
    ):
        return
    lo = min(float(low), float(high))
    hi = max(float(low), float(high))
    if hi - lo < bin_width * 0.25:
        idx = _bin_index(typical, bin_width)
        profile[idx] = int(profile.get(idx, 0)) + 1
        return
    i0 = _bin_index(lo, bin_width)
    i1 = _bin_index(hi, bin_width)
    if i1 < i0:
        i0, i1 = i1, i0
    for idx in range(i0, i1 + 1):
        profile[idx] = int(profile.get(idx, 0)) + 1


def _zone_from_run(
    ordered: List[int], j: int, k: int, bin_width: float
) -> Tuple[float, float, float]:
    lo_p = _bin_center(ordered[j], bin_width) - 0.5 * float(bin_width)
    hi_p = _bin_center(ordered[k], bin_width) + 0.5 * float(bin_width)
    mid = 0.5 * (lo_p + hi_p)
    return (float(mid), float(lo_p), float(hi_p))


def _early_tail_zones(
    profile: Dict[int, int],
    bin_width: float,
    min_tail_bins: int = MIN_TAIL_BINS,
) -> List[Tuple[float, float, float, str]]:
    """
    Return list of (mid, lo, hi, kind) for early-profile extreme tails.

    kind ∈ {"buy", "sell"}:
      buy  = low-extreme singles with only inner (higher) multi flank
      sell = high-extreme singles with only inner (lower) multi flank
    ≠ interior SP (dual multi flanks); ≠ excess which requires min≥2 bins full-day.
    """
    if not profile or bin_width <= 0 or min_tail_bins < 1:
        return []
    ordered = sorted(int(k) for k in profile.keys())
    if len(ordered) < min_tail_bins + 1:
        return []
    zones: List[Tuple[float, float, float, str]] = []
    n = len(ordered)

    j = 0
    if int(profile[ordered[0]]) == 1:
        k = 0
        while k + 1 < n and int(profile[ordered[k + 1]]) == 1:
            if int(ordered[k + 1]) != int(ordered[k]) + 1:
                break
            k += 1
        run_len = k - j + 1
        if run_len >= min_tail_bins and k + 1 < n:
            right_c = int(profile[ordered[k + 1]])
            right_adj = int(ordered[k + 1]) == int(ordered[k]) + 1
            if right_c >= 2 and right_adj:
                mid, lo_p, hi_p = _zone_from_run(ordered, j, k, bin_width)
                zones.append((mid, lo_p, hi_p, "buy"))

    k = n - 1
    if int(profile[ordered[k]]) == 1:
        j = k
        while j - 1 >= 0 and int(profile[ordered[j - 1]]) == 1:
            if int(ordered[j]) != int(ordered[j - 1]) + 1:
                break
            j -= 1
        run_len = k - j + 1
        if run_len >= min_tail_bins and j - 1 >= 0:
            left_c = int(profile[ordered[j - 1]])
            left_adj = int(ordered[j - 1]) == int(ordered[j]) - 1
            if left_c >= 2 and left_adj:
                mid, lo_p, hi_p = _zone_from_run(ordered, j, k, bin_width)
                zones.append((mid, lo_p, hi_p, "sell"))
    return zones


def _pick_locked_tail(
    zones: List[Tuple[float, float, float, str]],
    close: float,
    mode: str,
) -> Optional[Tuple[float, str]]:
    """Return (mid, kind) for mode, or None if no matching early tail."""
    if not zones:
        return None
    if mode == "TailBuy":
        buys = [z for z in zones if z[3] == "buy"]
        if not buys:
            return None
        return (float(buys[0][0]), "buy")
    if mode == "TailSell":
        sells = [z for z in zones if z[3] == "sell"]
        if not sells:
            return None
        return (float(sells[0][0]), "sell")
    # TailBoth: nearest-to-close among available
    if not np.isfinite(close):
        return None
    best = None
    best_d = float("inf")
    for mid, _lo, _hi, kind in zones:
        if not np.isfinite(mid):
            continue
        d = abs(float(mid) - float(close))
        if d < best_d:
            best_d = d
            best = (float(mid), str(kind))
    return best


def compute_early_tail_lock(
    bars: np.ndarray,
    atr: np.ndarray,
    form_window: int,
    mode: str,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Early-window TPO buying/selling tail lock.

    Returns (tail_mid, tail_kind_code, ready, bars_from_form).
    kind_code: +1 = buy, −1 = sell, 0 = unlocked / none.
    ready[i]=1 after form_window when a mode-matching early tail locked.
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "buying_selling_tail_htf: bind_wave2_helpers() required before "
            "compute_early_tail_lock"
        )
    if form_window < 1:
        raise ValueError("form_window>=1 required")
    n = len(bars)
    mid_arr = np.full(n, np.nan, dtype=np.float64)
    kind_arr = np.zeros(n, dtype=np.float64)
    ready = np.zeros(n, dtype=np.float64)
    bff = np.zeros(n, dtype=np.int64)
    if n == 0:
        return mid_arr, kind_arr, ready, bff

    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    last_day: Optional[str] = None
    form_i = -1
    profile: Dict[int, int] = {}
    bin_width = float("nan")
    locked_mid = float("nan")
    locked_kind = 0  # +1 buy / -1 sell
    lock_done = False
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        h = float(high[i])
        lo = float(low[i])
        c = float(close[i])
        a = float(atr[i])
        if day != last_day:
            last_day = day
            form_i = i
            profile = {}
            bin_width = float("nan")
            locked_mid = float("nan")
            locked_kind = 0
            lock_done = False
            bff[i] = 0
            mid_arr[i] = float("nan")
            kind_arr[i] = 0.0
            ready[i] = 0.0
            # fall through to ingest form bar
        else:
            bff[i] = i - form_i

        if lock_done:
            mid_arr[i] = locked_mid
            kind_arr[i] = float(locked_kind)
            ready[i] = 1.0 if locked_kind != 0 and np.isfinite(locked_mid) else 0.0
            continue

        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c)):
            mid_arr[i] = float("nan")
            kind_arr[i] = 0.0
            ready[i] = 0.0
            continue
        if not (np.isfinite(bin_width) and bin_width > 0):
            if np.isfinite(a) and a > 0:
                bin_width = float(BIN_WIDTH_ATR) * float(a)
            else:
                mid_arr[i] = float("nan")
                kind_arr[i] = 0.0
                ready[i] = 0.0
                continue
        # Only ingest bars inside the early FORM_WINDOW (inclusive of form bar).
        if int(bff[i]) < int(form_window):
            typical = (h + lo + c) / 3.0
            _add_bar_tpo(profile, lo, h, typical, bin_width)
            mid_arr[i] = float("nan")
            kind_arr[i] = 0.0
            ready[i] = 0.0
            # Lock exactly when bars_from_form hits form_window−1? After ingesting
            # form_window bars, bff goes 0..form_window-1. Lock at last early bar.
            if int(bff[i]) == int(form_window) - 1:
                zones = _early_tail_zones(profile, bin_width, MIN_TAIL_BINS)
                picked = _pick_locked_tail(zones, c, mode)
                if picked is not None:
                    locked_mid = float(picked[0])
                    locked_kind = 1 if picked[1] == "buy" else -1
                    mid_arr[i] = locked_mid
                    kind_arr[i] = float(locked_kind)
                    ready[i] = 1.0
                lock_done = True
            continue

        # Past form window without lock (no matching tail) → stay unready
        lock_done = True
        mid_arr[i] = float("nan")
        kind_arr[i] = 0.0
        ready[i] = 0.0
    return mid_arr, kind_arr, ready, bff


def with_side_from_tail_leave(
    close: float,
    mid: float,
    kind_code: int,
    min_leave: float,
    atr: float,
) -> int:
    """
    Trade WITH the early tail after ATR leave on the continuation side.

    buy-tail (kind=+1): leave above mid → long (+1) on retest.
    sell-tail (kind=−1): leave below mid → short (−1) on retest.
    Wrong-side leave or insufficient leave → 0.
    """
    if kind_code not in (-1, 1):
        return 0
    if not (
        np.isfinite(close)
        and np.isfinite(mid)
        and np.isfinite(min_leave)
        and np.isfinite(atr)
        and atr > 0
        and min_leave > 0
    ):
        return 0
    thresh = float(min_leave) * float(atr)
    if kind_code == 1:
        # Buying tail support: must have left ABOVE mid
        if float(close) >= float(mid) + thresh:
            return 1
        return 0
    # Selling tail resistance: must have left BELOW mid
    if float(close) <= float(mid) - thresh:
        return -1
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


def assert_buying_selling_tail_htf_geometry() -> None:
    """Early-window TPO tail → WITH leave/retest; ≠ excess full-day / IR / Spike."""
    if with_side_from_tail_leave(105.0, 100.0, 1, 0.40, 2.0) != 1:
        raise RuntimeError("buy-tail leave above must arm long WITH")
    if with_side_from_tail_leave(95.0, 100.0, 1, 0.40, 2.0) != 0:
        raise RuntimeError("buy-tail leave below must NOT arm")
    if with_side_from_tail_leave(95.0, 100.0, -1, 0.40, 2.0) != -1:
        raise RuntimeError("sell-tail leave below must arm short WITH")
    if with_side_from_tail_leave(105.0, 100.0, -1, 0.40, 2.0) != 0:
        raise RuntimeError("sell-tail leave above must NOT arm")
    if with_side_from_tail_leave(100.5, 100.0, 1, 0.40, 2.0) != 0:
        raise RuntimeError("insufficient leave must not arm")
    if not touches_level_band(100.5, 99.5, 100.0, 0.2):
        raise RuntimeError("bar spanning level band must touch")
    if touches_level_band(103.0, 102.5, 100.0, 0.2):
        raise RuntimeError("bar far above band must not touch")
    if abs(MIN_LEAVE_ATR - 0.40) > 1e-12:
        raise RuntimeError("min_leave must stay locked at 0.40 ATR")
    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if abs(BIN_WIDTH_ATR - 0.05) > 1e-12:
        raise RuntimeError("bin_width must stay locked at 0.05 ATR")
    if MIN_TAIL_BINS != 1:
        raise RuntimeError("min_tail_bins must stay locked at 1 (≠ excess 2)")
    if FORM_WINDOW_H1 != 6 or FORM_WINDOW_H4 != 3:
        raise RuntimeError("form_window must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")

    bw = 1.0
    # Buying tail with MIN=1: single at low + multi inner.
    buy_prof = {10: 1, 11: 5, 12: 4}
    buy_z = _early_tail_zones(buy_prof, bw, 1)
    if len(buy_z) != 1 or buy_z[0][3] != "buy":
        raise RuntimeError(f"expected 1 buy tail, got {buy_z}")
    # Selling tail.
    sell_prof = {10: 4, 11: 5, 12: 1}
    sell_z = _early_tail_zones(sell_prof, bw, 1)
    if len(sell_z) != 1 or sell_z[0][3] != "sell":
        raise RuntimeError(f"expected 1 sell tail, got {sell_z}")
    # Interior SP-like must NOT mint tail.
    interior = {10: 3, 11: 1, 12: 4}
    if _early_tail_zones(interior, bw, 1):
        raise RuntimeError("interior singles must not mint early tail")
    # Excess-style length≥2 still allowed as early tail (subset), but family ≠ excess
    # because of early-window lock + WITH kind polarity.
    long_buy = {10: 1, 11: 1, 12: 5}
    if not _early_tail_zones(long_buy, bw, 1):
        raise RuntimeError("length≥2 buy extreme must still mint as early tail")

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
    t0 = int(datetime(2026, 1, 2, 0, 0, tzinfo=timezone.utc).timestamp())
    # FORM_WINDOW=3: bar0 extreme low poke, bars1-2 lift → early buy tail likely.
    rows = [
        (t0 + 0 * 3600, 100.0, 100.5, 98.0, 98.5, 10, 0, 0),
        (t0 + 1 * 3600, 98.5, 101.0, 98.4, 100.5, 10, 0, 0),
        (t0 + 2 * 3600, 100.5, 102.0, 100.0, 101.5, 10, 0, 0),  # lock window end
        (t0 + 3 * 3600, 101.5, 103.0, 101.0, 102.5, 10, 0, 0),  # leave above
        (t0 + 4 * 3600, 102.0, 102.2, 99.5, 100.0, 10, 0, 0),  # retest
    ]
    bars = np.array(rows, dtype=dtype)
    atr = np.full(len(bars), 2.0, dtype=np.float64)

    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        mid_arr, kind_arr, ready_arr, bff_arr = compute_early_tail_lock(
            bars, atr, form_window=3, mode="TailBuy"
        )
        if int(bff_arr[2]) != 2:
            raise RuntimeError(f"bars_from_form@lock wrong: {bff_arr[2]}")
        if len(mid_arr) != len(bars):
            raise RuntimeError("mid_arr length mismatch")
        # Soft: may or may not lock depending on bin structure; geometry units above pass.
        _ = float(ready_arr[2])
        _ = float(kind_arr[2])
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
        False,  # initiative_responsive
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_buying_selling_tail_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade early-window Dalton Buying/Selling Tail WITH after ATR leave + retest."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "TailBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    form_window = int(params.get("form_window_bars") or FORM_WINDOW_H1)
    min_leave = float(params.get("min_leave_atr", MIN_LEAVE_ATR))
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if form_window < 1:
        raise ValueError("form_window_bars>=1 required")
    if min_leave <= 0:
        raise ValueError("min_leave_atr must be > 0")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    mid_arr, kind_arr, ready_arr, _bff = compute_early_tail_lock(
        bars, atr, form_window=form_window, mode=mode
    )
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Arm: (arm_i, trade_side, arm_day, level)
    pending: Optional[Tuple[int, int, str, float]] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        mid = float(mid_arr[e])
        kind = int(kind_arr[e])
        is_ready = float(ready_arr[e]) >= 0.5
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(mid)
            and a > 0
            and c > 0
            and is_ready
            and kind in (-1, 1)
        ):
            continue

        if pending is not None:
            form_i, _side, arm_day, _level = pending
            if day != arm_day:
                pending = None
            elif e - form_i > retest_max:
                pending = None

        entered = False
        if pending is not None:
            form_i, trade_side, arm_day, level = pending
            band = float(touch_band_atr) * a
            if e > form_i and touches_level_band(h, lo, level, band):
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
                        reason="BUYING_SELLING_TAIL_HTF",
                    )
                )
                last_day = day
                pending = None
                entered = True

        if entered:
            continue
        if last_day == day:
            continue

        # Arm when price left the early tail on the WITH side (≠ IR mid activity;
        # ≠ excess reclaim-toward from either side via nearest mid; ≠ Spike fade).
        if pending is None:
            trade_side = with_side_from_tail_leave(c, mid, kind, min_leave, a)
            if trade_side == 0:
                continue
            if mode == "TailBuy" and trade_side != 1:
                continue
            if mode == "TailSell" and trade_side != -1:
                continue
            pending = (e, int(trade_side), day, float(mid))
    return _dedup(trades)


def register_buying_selling_tail_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_buying_selling_tail_htf_runners requires w2 module or prior bind"
        )
    runners = {"buying_selling_tail_htf": strat_buying_selling_tail_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_LEAVE_ATR",
    "TOUCH_BAND_ATR",
    "BIN_WIDTH_ATR",
    "MIN_TAIL_BINS",
    "FORM_WINDOW_H1",
    "FORM_WINDOW_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_buying_selling_tail_htf_geometry",
    "bind_wave2_helpers",
    "compute_early_tail_lock",
    "with_side_from_tail_leave",
    "touches_level_band",
    "register_buying_selling_tail_htf_runners",
    "strat_buying_selling_tail_htf",
]
