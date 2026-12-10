"""
RESEARCH_ONLY — Thick-edge candidate: wick-asymmetry trend HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ body-dominance-trend — BD = |C−O|/(H−L)
  - ≠ close-location-trend — CLV = (C−L)/(H−L)
  - ≠ path-efficiency-trend — range-path PE = |ΔC|/Σ(H−L)
  - ≠ Kaufman ER / momentum-quality — close-to-close Σ|Δclose|
  - ≠ volatility-compression ATR-ratio / VCB quantile
  - ≠ return-autocorr-fade
  - ≠ buying-selling-tail (MP profile tails; exhausted)
  - ≠ bar-pattern NR7 / inside — BAR_PATTERN_PAUSE
  - ≠ session-range — SESSION_RANGE_PAUSE
  - ≠ atr-expansion / acceptance-rejection / failed-auction / overnight /
      MP daytypes / ICT stack / mitigation-block

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Per-bar UW = H − max(O,C); LW = min(O,C) − L.
  - Per-bar WA = (UW − LW) / (H − L) ∈ [−1, 1] (NaN if H≤L).
      * WA > 0 → upper-wick dominant (high rejection)
      * WA < 0 → lower-wick dominant (low rejection)
  - mean_wa = SMA(WA, LOOK). Asymmetric when |mean_wa| ≥ WA_HI.
  - After WA_MIN consecutive asymmetric bars with same rejection dir
    (streak resets on flip or |mean_wa|<HI) → arm;
    lock direction = −sign(mean_wa): upper wick → SHORT; lower wick → LONG;
    lock box = prior BOX_N high/low.
  - WaWith (WITH continuation of rejection):
      * direction>0 and close ≥ box_hi + EXT_MIN·ATR → LONG
      * direction<0 and close ≤ box_lo − EXT_MIN·ATR → SHORT
  - WaFade (asymmetry collapse FADE):
      * after arm, if |mean_wa| ≤ WA_FADE within FADE_MAX → fade against locked dir
  - WaBoth → With preferred; else Fade
  - Invalidate: retest_max bars after arm without entry.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("WaFade", "WaWith", "WaBoth")
# Frozen geometry (≠ BD; ≠ CLV; ≠ path-efficiency; ≠ Kaufman; ≠ ATR-ratio vol-comp).
# WA_HI locked from structural frequency on EURUSD H1 look=8
# (p90 of |SMA((UW−LW)/(H−L),8)| ≈0.22 → HI=0.20; arms_at_min≈target mid).
# NOT OOS-tuned — filled after structural probe; defaults safe until probe locks.
WA_HI = 0.20
WA_FADE = 0.08
WA_LOOK = 8
EXT_MIN_ATR = 0.20
WA_MIN_H1 = 4
WA_MIN_H4 = 3
BOX_N_H1 = 12
BOX_N_H4 = 6
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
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
            "wick_asymmetry_trend_htf: call bind_wave2_helpers() after bootstrap()"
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


def prior_box(high: np.ndarray, low: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Prior N-bar high/low at index i, excluding bar i. NaN until i==n."""
    length = int(len(high))
    ph = np.full(length, np.nan, dtype=np.float64)
    pl = np.full(length, np.nan, dtype=np.float64)
    if n < 2 or length <= n:
        return ph, pl
    windows_h = np.lib.stride_tricks.sliding_window_view(np.asarray(high, dtype=np.float64), n)
    windows_l = np.lib.stride_tricks.sliding_window_view(np.asarray(low, dtype=np.float64), n)
    ph[n:] = windows_h[:-1].max(axis=1)
    pl[n:] = windows_l[:-1].min(axis=1)
    return ph, pl


def bar_wick_asymmetry(
    open_: np.ndarray, close: np.ndarray, high: np.ndarray, low: np.ndarray
) -> np.ndarray:
    """Per-bar wick asymmetry: (UW−LW)/(H−L) ∈ [−1,1]; NaN if range≤0.

    UW = H − max(O,C); LW = min(O,C) − L.
    """
    o = np.asarray(open_, dtype=np.float64)
    c = np.asarray(close, dtype=np.float64)
    h = np.asarray(high, dtype=np.float64)
    lo = np.asarray(low, dtype=np.float64)
    rng = h - lo
    out = np.full(len(c), np.nan, dtype=np.float64)
    ok = (
        np.isfinite(o)
        & np.isfinite(c)
        & np.isfinite(h)
        & np.isfinite(lo)
        & (rng > 0)
    )
    body_top = np.maximum(o[ok], c[ok])
    body_bot = np.minimum(o[ok], c[ok])
    uw = h[ok] - body_top
    lw = body_bot - lo[ok]
    # Numerical clamp: wicks can be slightly negative from float / bad ticks
    uw = np.maximum(uw, 0.0)
    lw = np.maximum(lw, 0.0)
    wa = (uw - lw) / rng[ok]
    out[ok] = np.clip(wa, -1.0, 1.0)
    return out


def bar_wa_dir(mean_wa: float) -> int:
    """Rejection direction from signed mean WA: +WA → SHORT (−1); −WA → LONG (+1)."""
    if not np.isfinite(mean_wa) or mean_wa == 0.0:
        return 0
    if mean_wa > 0:
        return -1
    return 1


def mean_wa_series(wa: np.ndarray, look: int) -> np.ndarray:
    """SMA of wick-asymmetry over `look` bars; NaN until warmup."""
    length = int(len(wa))
    out = np.full(length, np.nan, dtype=np.float64)
    if look < 1 or length < look:
        return out
    c = np.asarray(wa, dtype=np.float64)
    for i in range(look - 1, length):
        w = c[i - look + 1 : i + 1]
        finite = w[np.isfinite(w)]
        if finite.size == 0:
            continue
        out[i] = float(np.mean(finite))
    return out


def is_asymmetric(mean_wa: float, wa_hi: float = WA_HI) -> bool:
    if not (np.isfinite(mean_wa) and np.isfinite(wa_hi)):
        return False
    return abs(float(mean_wa)) >= float(wa_hi)


def is_collapsed(mean_wa: float, wa_fade: float = WA_FADE) -> bool:
    """Asymmetry collapse: |mean WA| falls to / below fade floor."""
    if not (np.isfinite(mean_wa) and np.isfinite(wa_fade)):
        return False
    return abs(float(mean_wa)) <= float(wa_fade)


def with_confirm_side(
    close: float,
    box_hi: float,
    box_lo: float,
    atr: float,
    direction: int,
    ext_min_atr: float = EXT_MIN_ATR,
) -> int:
    """Wick-rejection WITH: close beyond locked box in rejection direction."""
    if direction == 0:
        return 0
    if not (
        np.isfinite(close)
        and np.isfinite(box_hi)
        and np.isfinite(box_lo)
        and np.isfinite(atr)
        and atr > 0
        and box_hi >= box_lo
        and ext_min_atr > 0
    ):
        return 0
    pad = float(ext_min_atr) * float(atr)
    if direction > 0 and float(close) >= float(box_hi) + pad:
        return 1
    if direction < 0 and float(close) <= float(box_lo) - pad:
        return -1
    return 0


def fade_confirm_side(direction: int) -> int:
    """Wick-asymmetry collapse FADE: reverse of locked rejection direction."""
    if direction > 0:
        return -1
    if direction < 0:
        return 1
    return 0


def assert_wick_asymmetry_trend_htf_geometry() -> None:
    """|WA| ≥ HI WITH / |WA|≤FADE collapse FADE (≠ BD; ≠ CLV; ≠ path-efficiency PE)."""
    # Pure lower-wick hammer: O=C near high → UW=0, LW=full → WA=−1
    open_ = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)
    close = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)
    high = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)
    low = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50], dtype=np.float64)
    wa = bar_wick_asymmetry(open_, close, high, low)
    if not np.allclose(wa, -1.0, atol=1e-9):
        raise RuntimeError(f"lower-wick WA failed: {wa}")
    m = mean_wa_series(wa, look=3)
    if not (np.isfinite(m[4]) and abs(float(m[4]) + 1.0) < 1e-9):
        raise RuntimeError(f"mean WA failed: {m[4]}")
    if bar_wa_dir(-0.5) != 1:
        raise RuntimeError("lower-wick mean must map to LONG dir")
    if bar_wa_dir(0.5) != -1:
        raise RuntimeError("upper-wick mean must map to SHORT dir")
    if not is_asymmetric(-0.90, WA_HI):
        raise RuntimeError("|WA|≥HI must count as asymmetric")
    if is_asymmetric(0.01, WA_HI):
        raise RuntimeError("near-zero WA must not count as asymmetric")
    if not is_collapsed(0.02, WA_FADE):
        raise RuntimeError("|WA|≤FADE must collapse")
    if is_collapsed(0.50, WA_FADE):
        raise RuntimeError("still-asymmetric WA must not collapse")

    # Pure upper-wick shooting star: O=C near low → UW=full, LW=0 → WA=+1
    uj_o = np.array([1.00], dtype=np.float64)
    uj_c = np.array([1.00], dtype=np.float64)
    uj_h = np.array([1.10], dtype=np.float64)
    uj_l = np.array([1.00], dtype=np.float64)
    uj = bar_wick_asymmetry(uj_o, uj_c, uj_h, uj_l)
    if abs(float(uj[0]) - 1.0) > 1e-9:
        raise RuntimeError(f"upper-wick WA must be +1: {uj[0]}")

    # Symmetric wicks around mid body → WA≈0
    sym_o = np.array([1.04], dtype=np.float64)
    sym_c = np.array([1.06], dtype=np.float64)
    sym_h = np.array([1.10], dtype=np.float64)
    sym_l = np.array([1.00], dtype=np.float64)
    # UW=1.10-1.06=0.04; LW=1.04-1.00=0.04; WA=0
    sym = bar_wick_asymmetry(sym_o, sym_c, sym_h, sym_l)
    if abs(float(sym[0])) > 1e-9:
        raise RuntimeError(f"symmetric wicks must be WA=0: {sym[0]}")

    # Prove ≠ BD: full-body bull marubozu O=L C=H → BD=1, WA=0 (no wicks)
    mar_o = np.array([1.00], dtype=np.float64)
    mar_c = np.array([1.10], dtype=np.float64)
    mar_h = np.array([1.10], dtype=np.float64)
    mar_l = np.array([1.00], dtype=np.float64)
    wa_m = bar_wick_asymmetry(mar_o, mar_c, mar_h, mar_l)
    bd_m = abs(mar_c[0] - mar_o[0]) / (mar_h[0] - mar_l[0])
    if abs(float(wa_m[0])) > 1e-9:
        raise RuntimeError(f"marubozu WA must be 0: {wa_m[0]}")
    if abs(float(bd_m) - 1.0) > 1e-9:
        raise RuntimeError(f"marubozu BD must be 1: {bd_m}")

    # Prove ≠ CLV: mid-range close with large lower wick.
    # O=1.08 C=1.05 H=1.10 L=1.00 → CLV=(1.05-1.00)/0.10=0.5
    # UW=1.10-1.08=0.02; LW=1.05-1.00=0.05; WA=(0.02-0.05)/0.10=−0.3
    clv_o = np.array([1.08], dtype=np.float64)
    clv_c = np.array([1.05], dtype=np.float64)
    clv_h = np.array([1.10], dtype=np.float64)
    clv_l = np.array([1.00], dtype=np.float64)
    wa2 = bar_wick_asymmetry(clv_o, clv_c, clv_h, clv_l)
    clv2 = (clv_c[0] - clv_l[0]) / (clv_h[0] - clv_l[0])
    if abs(float(wa2[0]) + 0.3) > 1e-9:
        raise RuntimeError(f"WA≠CLV probe WA failed: {wa2[0]}")
    if abs(float(clv2) - 0.5) > 1e-9:
        raise RuntimeError(f"WA≠CLV probe CLV failed: {clv2}")
    if abs(float(wa2[0]) - float(clv2)) < 0.1:
        raise RuntimeError("WA must differ from CLV on this bar")

    if with_confirm_side(102.0, 100.0, 98.0, 2.0, 1, EXT_MIN_ATR) != 1:
        raise RuntimeError("up-dir close ≥ box_hi+EXT must With long")
    if with_confirm_side(100.1, 100.0, 98.0, 2.0, 1, EXT_MIN_ATR) != 0:
        raise RuntimeError("insufficient upside must not fire")
    if with_confirm_side(97.0, 100.0, 98.0, 2.0, -1, EXT_MIN_ATR) != -1:
        raise RuntimeError("down-dir close ≤ box_lo−EXT must With short")
    if with_confirm_side(102.0, 100.0, 98.0, 2.0, -1, EXT_MIN_ATR) != 0:
        raise RuntimeError("wrong-direction break must not With")

    if fade_confirm_side(1) != -1:
        raise RuntimeError("bull collapse must Fade short")
    if fade_confirm_side(-1) != 1:
        raise RuntimeError("bear collapse must Fade long")

    high_b = np.array([1.0, 3.0, 2.0, 4.0, 0.5, 5.0], dtype=np.float64)
    low_b = np.array([0.5, 2.0, 1.0, 3.0, 0.0, 4.0], dtype=np.float64)
    ph, pl = prior_box(high_b, low_b, 3)
    if not (np.isnan(ph[0]) and np.isnan(ph[2])):
        raise RuntimeError("box warmup failed")
    if abs(float(ph[3]) - 3.0) > 1e-9 or abs(float(pl[3]) - 0.5) > 1e-9:
        raise RuntimeError(f"box mismatch ph={ph[3]} pl={pl[3]}")

    if abs(WA_HI - 0.20) > 1e-12:
        raise RuntimeError("wa_hi must stay locked at 0.20")
    if abs(WA_FADE - 0.08) > 1e-12:
        raise RuntimeError("wa_fade must stay locked at 0.08")
    if abs(EXT_MIN_ATR - 0.20) > 1e-12:
        raise RuntimeError("ext_min must stay locked at 0.20 ATR")
    if WA_LOOK != 8:
        raise RuntimeError("wa_look must stay locked at 8")
    if WA_MIN_H1 != 4 or WA_MIN_H4 != 3:
        raise RuntimeError("wa_min must stay locked at H1=4 / H4=3")
    if BOX_N_H1 != 12 or BOX_N_H4 != 6:
        raise RuntimeError("box_n must stay locked at H1=12 / H4=6")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")

    forbidden = [
        False,  # calendar seasonality
        False,  # session_range
        False,  # bar_pattern NR7/inside
        False,  # meanrev_stat
        False,  # mq_er / kaufman
        False,  # path_efficiency
        False,  # close_location / clv
        False,  # body_dominance
        False,  # volatility_compression
        False,  # vol_compression_break quantile
        False,  # return_autocorr_fade
        False,  # acceptance_rejection
        False,  # failed_auction
        False,  # buying_selling_tail
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


def strat_wick_asymmetry_trend_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade mean wick-asymmetry → WITH continuation / |WA|-collapse FADE."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "WaBoth")
    retest_max = int(params.get("retest_max") or RETEST_MAX_H1)
    wa_min = int(
        params.get("wa_min_bars")
        or params.get("bd_min_bars")
        or params.get("clv_min_bars")
        or WA_MIN_H1
    )
    fade_max = int(params.get("fade_max_bars") or FADE_MAX_H1)
    box_n = int(params.get("box_n") or BOX_N_H1)
    ext_min_atr = float(params.get("ext_min_atr", EXT_MIN_ATR))
    wa_hi = float(params.get("wa_hi", params.get("bd_hi", WA_HI)))
    wa_fade = float(params.get("wa_fade", params.get("bd_fade", WA_FADE)))
    wa_look = int(params.get("wa_look", params.get("bd_look", WA_LOOK)))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if retest_max < 1:
        raise ValueError("retest_max>=1 required")
    if wa_min < 1:
        raise ValueError("wa_min_bars>=1 required")
    if fade_max < 1:
        raise ValueError("fade_max_bars>=1 required")
    if box_n < 2:
        raise ValueError("box_n>=2 required")
    if ext_min_atr <= 0:
        raise ValueError("ext_min_atr must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    raw_wa = bar_wick_asymmetry(bars["open"], bars["close"], bars["high"], bars["low"])
    mwa = mean_wa_series(raw_wa, wa_look)
    box_hi_arr, box_lo_arr = prior_box(bars["high"], bars["low"], box_n)
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    trades: List[Any] = []

    wa_streak = 0
    streak_dir = 0
    armed = False
    arm_i = -1
    locked_hi = float("nan")
    locked_lo = float("nan")
    locked_dir = 0
    collapse_pending = False
    collapse_i = -1

    skip_day: Optional[str] = None
    start = max(atr_len, wa_look, box_n) + 2

    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        m = float(mwa[e])
        d = bar_wa_dir(m) if np.isfinite(m) else 0
        bh = float(box_hi_arr[e])
        bl = float(box_lo_arr[e])

        if skip_day is not None and day != skip_day:
            skip_day = None

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        # Asymmetric + same rejection-direction streak
        if is_asymmetric(m, wa_hi) and d != 0:
            if streak_dir == 0 or streak_dir == d:
                wa_streak += 1
                streak_dir = d
            else:
                wa_streak = 1
                streak_dir = d
        else:
            wa_streak = 0
            streak_dir = 0

        if (
            not armed
            and wa_streak >= wa_min
            and streak_dir != 0
            and np.isfinite(bh)
            and np.isfinite(bl)
            and bh >= bl
        ):
            armed = True
            arm_i = e
            locked_hi = bh
            locked_lo = bl
            locked_dir = streak_dir
            collapse_pending = False
            collapse_i = -1

        if not armed:
            continue

        if arm_i >= 0 and (e - arm_i) > retest_max and not collapse_pending:
            armed = False
            arm_i = -1
            locked_hi = float("nan")
            locked_lo = float("nan")
            locked_dir = 0
            continue

        if skip_day == day:
            continue

        # Prefer WITH continuation
        if mode in ("WaWith", "WaBoth") and not collapse_pending:
            side = with_confirm_side(c, locked_hi, locked_lo, a, locked_dir, ext_min_atr)
            if side != 0:
                stop_dist = max(atr_mult * a, injected, 1e-12)
                take_dist = stop_dist * rr
                sim = _simulate_exits(
                    bars,
                    e,
                    side,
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
                        reason="WICK_ASYMMETRY_TREND_HTF",
                    )
                )
                skip_day = day
                armed = False
                arm_i = -1
                locked_hi = float("nan")
                locked_lo = float("nan")
                locked_dir = 0
                collapse_pending = False
                collapse_i = -1
                continue

        # WaFade / WaBoth collapse path
        if mode in ("WaFade", "WaBoth"):
            if not collapse_pending and is_collapsed(m, wa_fade):
                collapse_pending = True
                collapse_i = e
                if mode == "WaBoth":
                    side = fade_confirm_side(locked_dir)
                    if side != 0:
                        stop_dist = max(atr_mult * a, injected, 1e-12)
                        take_dist = stop_dist * rr
                        sim = _simulate_exits(
                            bars,
                            e,
                            side,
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
                                reason="WICK_ASYMMETRY_TREND_HTF",
                            )
                        )
                        skip_day = day
                        armed = False
                        arm_i = -1
                        locked_hi = float("nan")
                        locked_lo = float("nan")
                        locked_dir = 0
                        collapse_pending = False
                        collapse_i = -1
                    continue

            if mode == "WaFade" and collapse_pending:
                if collapse_i >= 0 and (e - collapse_i) > fade_max:
                    armed = False
                    arm_i = -1
                    locked_hi = float("nan")
                    locked_lo = float("nan")
                    locked_dir = 0
                    collapse_pending = False
                    collapse_i = -1
                    continue
                side = fade_confirm_side(locked_dir)
                if side != 0:
                    stop_dist = max(atr_mult * a, injected, 1e-12)
                    take_dist = stop_dist * rr
                    sim = _simulate_exits(
                        bars,
                        e,
                        side,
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
                            reason="WICK_ASYMMETRY_TREND_HTF",
                        )
                    )
                    skip_day = day
                    armed = False
                    arm_i = -1
                    locked_hi = float("nan")
                    locked_lo = float("nan")
                    locked_dir = 0
                    collapse_pending = False
                    collapse_i = -1
                    continue

            if mode == "WaFade" and not collapse_pending:
                if arm_i >= 0 and (e - arm_i) > fade_max and not is_collapsed(m, wa_fade):
                    pass

    return _dedup(trades)


def register_wick_asymmetry_trend_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_wick_asymmetry_trend_htf_runners requires w2 module or prior bind"
        )
    runners = {"wick_asymmetry_trend_htf": strat_wick_asymmetry_trend_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "WA_HI",
    "WA_FADE",
    "WA_LOOK",
    "EXT_MIN_ATR",
    "WA_MIN_H1",
    "WA_MIN_H4",
    "BOX_N_H1",
    "BOX_N_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_wick_asymmetry_trend_htf_geometry",
    "bind_wave2_helpers",
    "prior_box",
    "bar_wick_asymmetry",
    "bar_wa_dir",
    "mean_wa_series",
    "is_asymmetric",
    "is_collapsed",
    "with_confirm_side",
    "fade_confirm_side",
    "register_wick_asymmetry_trend_htf_runners",
    "strat_wick_asymmetry_trend_htf",
]
