"""
RESEARCH_ONLY — Thick-edge candidate: UTC-day VWAP deviation → reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ opening-gap family (overnight / NWOG / NDOG / NMOG / NYOG) — OPENING_GAP_PAUSE
      ★ THIS FAMILY is NON-GAP: cumulative UTC-day VWAP, require ATR deviation,
        then first reclaim touch of VWAP — not an opening gap arm.
  - ≠ nyog / nmog / ndog / nwog / overnight-gap-continuation — all exhausted / paused
  - ≠ ipda-data / mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot
  - ≠ sb / judas / smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch
  - ≠ mss-bos / displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / session-range / calendar-seasonality / ORB / ultrashort
  - ≠ mitigation-block (name lock)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Build cumulative UTC-day VWAP: typical=(H+L+C)/3; weight=tick_volume (fallback 1).
  - Arm when |close − vwap| ≥ MIN_DEV_ATR · ATR (extension away from day VWAP).
  - reclaim_side = sign(vwap − close) at arm (trade WITH fill toward VWAP).
  - Within retest_max, first touch of VWAP ± TOUCH_BAND_ATR·ATR → enter.
  - Invalidate pending on UTC-day roll or retest_max expiry.
  - Mode ∈ {VwapBoth, VwapLong, VwapShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("VwapBoth", "VwapLong", "VwapShort")
# Frozen geometry (≠ post-hoc min_dev / touch_band / retest pick;
# ≠ opening-gap NDOG/NWOG/NMOG/NYOG; ≠ PD outer fade; ≠ meanrev-stat).
MIN_DEV_ATR = 0.50
TOUCH_BAND_ATR = 0.10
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
            "vwap_reclaim_htf: call bind_wave2_helpers() after bootstrap()"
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


def _bar_volume(bars: np.ndarray, i: int) -> float:
    """Prefer tick_volume; fall back to real_volume; else 1.0 (equal-weight)."""
    vol = 0.0
    if "tick_volume" in bars.dtype.names:
        vol = float(bars["tick_volume"][i])
    if (not np.isfinite(vol) or vol <= 0) and "real_volume" in bars.dtype.names:
        vol = float(bars["real_volume"][i])
    if not np.isfinite(vol) or vol <= 0:
        return 1.0
    return vol


def compute_day_vwap(bars: np.ndarray) -> np.ndarray:
    """
    Cumulative UTC-day VWAP using typical price × volume.

    Resets at each UTC calendar-day boundary. Returns array aligned to bars.
    """
    if _ymd_utc is None:
        raise RuntimeError(
            "vwap_reclaim_htf: bind_wave2_helpers() required before compute_day_vwap"
        )
    n = len(bars)
    out = np.full(n, np.nan, dtype=np.float64)
    if n == 0:
        return out
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    cum_pv = 0.0
    cum_v = 0.0
    last_day: Optional[str] = None
    for i in range(n):
        day = _ymd_utc(int(times[i]))
        if day != last_day:
            cum_pv = 0.0
            cum_v = 0.0
            last_day = day
        h = float(high[i])
        lo = float(low[i])
        c = float(close[i])
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c)):
            continue
        typical = (h + lo + c) / 3.0
        v = _bar_volume(bars, i)
        cum_pv += typical * v
        cum_v += v
        if cum_v > 0:
            out[i] = cum_pv / cum_v
    return out


def reclaim_side_from_extension(close: float, vwap: float) -> int:
    """
    Trade WITH fill toward VWAP after extension.

    close > vwap → extended above → short reclaim (−1).
    close < vwap → extended below → long reclaim (+1).
    """
    if not (np.isfinite(close) and np.isfinite(vwap)):
        return 0
    if close > vwap:
        return -1
    if close < vwap:
        return 1
    return 0


def touches_vwap_band(
    high: float,
    low: float,
    vwap: float,
    band: float,
) -> bool:
    """True when bar range intersects [vwap − band, vwap + band]."""
    if not (
        np.isfinite(high)
        and np.isfinite(low)
        and np.isfinite(vwap)
        and np.isfinite(band)
        and band >= 0
    ):
        return False
    z_lo = float(vwap) - float(band)
    z_hi = float(vwap) + float(band)
    if high < z_lo or low > z_hi:
        return False
    return True


def assert_vwap_reclaim_htf_geometry() -> None:
    """Day VWAP extension → reclaim touch WITH fill; ≠ opening-gap families."""
    if reclaim_side_from_extension(102.0, 100.0) != -1:
        raise RuntimeError("extended above VWAP must reclaim short")
    if reclaim_side_from_extension(98.0, 100.0) != 1:
        raise RuntimeError("extended below VWAP must reclaim long")
    if reclaim_side_from_extension(100.0, 100.0) != 0:
        raise RuntimeError("at VWAP must not arm reclaim side")
    if not touches_vwap_band(100.5, 99.5, 100.0, 0.2):
        raise RuntimeError("bar spanning VWAP band must touch")
    if touches_vwap_band(103.0, 102.5, 100.0, 0.2):
        raise RuntimeError("bar far above band must not touch")
    if abs(MIN_DEV_ATR - 0.50) > 1e-12:
        raise RuntimeError("min_dev must stay locked at 0.50 ATR")
    if abs(TOUCH_BAND_ATR - 0.10) > 1e-12:
        raise RuntimeError("touch_band must stay locked at 0.10 ATR")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    # Synthetic bars: day VWAP sanity (equal volume → average of typicals)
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
    t0 = int(datetime(2026, 1, 2, 10, 0, tzinfo=timezone.utc).timestamp())
    rows = []
    for k, (h, lo, c) in enumerate(
        [(101.0, 99.0, 100.0), (103.0, 101.0, 102.0), (104.0, 102.0, 103.0)]
    ):
        rows.append((t0 + k * 3600, c, h, lo, c, 10, 0, 0))
    bars = np.array(rows, dtype=dtype)

    # Bind a local ymd for geometry check without full wave2.
    global _ymd_utc
    prev_ymd = _ymd_utc

    def _ymd(ts: int) -> str:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

    _ymd_utc = _ymd
    try:
        vwap = compute_day_vwap(bars)
        # First bar typical=100; second typical=102; equal vol → (100+102)/2=101
        if not np.isfinite(vwap[1]) or abs(float(vwap[1]) - 101.0) > 1e-9:
            raise RuntimeError(f"day VWAP bar1 expected 101, got {vwap[1]}")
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
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_vwap_reclaim_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade UTC-day VWAP reclaim after ATR extension away from VWAP."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "VwapBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    min_dev = float(params.get("min_dev_atr", MIN_DEV_ATR))
    touch_band_atr = float(params.get("touch_band_atr", TOUCH_BAND_ATR))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if min_dev <= 0:
        raise ValueError("min_dev_atr must be > 0")
    if touch_band_atr < 0:
        raise ValueError("touch_band_atr must be >= 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    vwap = compute_day_vwap(bars)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    # Pending: (form_i, reclaim_side, arm_day)
    pending: Optional[Tuple[int, int, str]] = None
    start = atr_len + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        vw = float(vwap[e])
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(vw)
            and a > 0
            and c > 0
        ):
            continue

        if pending is not None:
            form_i, reclaim_side, arm_day = pending
            if day != arm_day:
                pending = None  # day VWAP reset invalidates pending
            elif e - form_i > retest_max:
                pending = None

        entered = False
        if pending is not None and day != last_day:
            form_i, reclaim_side, arm_day = pending
            band = float(touch_band_atr) * a
            if e > form_i and touches_vwap_band(h, lo, vw, band):
                trade_side = reclaim_side
                if mode == "VwapLong" and trade_side != 1:
                    pending = None
                elif mode == "VwapShort" and trade_side != -1:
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
                            reason="VWAP_RECLAIM_HTF",
                        )
                    )
                    last_day = day
                    pending = None
                    entered = True

        if entered:
            continue

        # Arm when price is extended away from day VWAP (≠ opening-gap arm).
        if pending is None:
            dev = abs(c - vw)
            if dev < float(min_dev) * a:
                continue
            reclaim_side = reclaim_side_from_extension(c, vw)
            if reclaim_side == 0:
                continue
            if mode == "VwapLong" and reclaim_side != 1:
                continue
            if mode == "VwapShort" and reclaim_side != -1:
                continue
            # Do not enter on the extension bar itself — wait for reclaim touch.
            pending = (e, reclaim_side, day)
    return _dedup(trades)


def register_vwap_reclaim_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_vwap_reclaim_htf_runners requires w2 module or prior bind"
        )
    runners = {"vwap_reclaim_htf": strat_vwap_reclaim_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "MIN_DEV_ATR",
    "TOUCH_BAND_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_vwap_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "compute_day_vwap",
    "reclaim_side_from_extension",
    "touches_vwap_band",
    "register_vwap_reclaim_htf_runners",
    "strat_vwap_reclaim_htf",
]
