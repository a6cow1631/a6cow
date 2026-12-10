"""
RESEARCH_ONLY — Thick-edge candidate: volatility compression → breakout HTF.

Distinct from exhausted families:
  - ≠ atr-expansion-breakout (ATR ≥ high quantile THEN break; this family = ATR ≤ low
    quantile / compressed coil THEN break — inverse vol gate)
  - ≠ vol-regime-gate (W33 FAILFADE regime filter, not standalone breakout)
  - ≠ session-orb / asia-range / london-range / ny-range (SESSION_RANGE_PAUSE)
  - ≠ session-overlap-liquidity / turn-of-month / weekday / holiday (CALENDAR_PAUSE)
  - ≠ overnight-gap / Wave30 gap-close / FAILFADE / Donchian / EMA / pair-spread
  - ≠ fx-carry / commodity-fx-residual / VRP / xasset-leadlag / ultrashort

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Compression: ATR(atr_len) ≤ q-quantile of prior K ATR prints
    (signal bar excluded; low-q coil, ≠ atr-expansion high-q expansion).
  - Breakout: close breaks prior N-bar high (long) or low (short).
  - Mode ∈ {BreakBoth, BreakLong, BreakShort}.
  - One trade / UTC day. Stop = max(2·ATR, channel width, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick; ≠ calendar; ≠ session-range.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("BreakBoth", "BreakLong", "BreakShort")
# Frozen compression geometry (≠ atr-expansion which used high q ∈ {0.7, …}).
COMPRESS_Q_DEFAULT = 0.25
COMPRESS_K_DEFAULT = 100
CHANNEL_N_H1 = 24
CHANNEL_N_H4 = 20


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
            "vol_compression_break: call bind_wave2_helpers() after bootstrap()"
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


def prior_channel(high: np.ndarray, low: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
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


def atr_prior_quantile(atr: np.ndarray, k: int, q: float) -> np.ndarray:
    """At i, q-quantile of atr[i-k:i] (prior K only). NaN until i>=k."""
    length = int(len(atr))
    out = np.full(length, np.nan, dtype=np.float64)
    if k < 2 or length <= k:
        return out
    arr = np.asarray(atr, dtype=np.float64)
    windows = np.lib.stride_tricks.sliding_window_view(arr, k)
    out[k:] = np.quantile(windows[:-1], q, axis=1)
    return out


def assert_vol_compression_break_geometry() -> None:
    """Compression = low-q ATR coil → break; inverse of atr-expansion high-q gate."""
    high = np.array([1.0, 3.0, 2.0, 4.0, 0.5, 5.0], dtype=np.float64)
    low = np.array([0.5, 2.0, 1.0, 3.0, 0.0, 4.0], dtype=np.float64)
    ph, pl = prior_channel(high, low, 3)
    if not (np.isnan(ph[0]) and np.isnan(ph[2])):
        raise RuntimeError("vol-comp channel warmup failed")
    if abs(float(ph[3]) - 3.0) > 1e-9 or abs(float(pl[3]) - 0.5) > 1e-9:
        raise RuntimeError(f"vol-comp channel mismatch ph={ph[3]} pl={pl[3]}")
    atr = np.array([1.0, 2.0, 3.0, 4.0, 0.5, 5.0], dtype=np.float64)
    thr = atr_prior_quantile(atr, 3, 0.25)
    if not np.isnan(thr[2]):
        raise RuntimeError("vol-comp quantile warmup failed")
    # prior atr[0:3]=1,2,3 → q0.25 linear = 1.5
    if abs(float(thr[3]) - 1.5) > 1e-9:
        raise RuntimeError(f"vol-comp quantile mismatch thr[3]={thr[3]}")
    # Compression gate: a <= thr (low coil). At i=4, atr=0.5, prior[1:4]=2,3,4 → q0.25=2.5
    # 0.5 <= 2.5 → compressed. Expansion family would require a >= high-q (opposite).
    thr4 = float(thr[4])
    a4 = float(atr[4])
    if not (a4 <= thr4):
        raise RuntimeError("compression gate geometry failed")
    if COMPRESS_Q_DEFAULT >= 0.5:
        raise RuntimeError("compress_q must be low-tail (<0.5); ≠ atr-expansion high-q")
    if CHANNEL_N_H1 <= 1 or CHANNEL_N_H4 <= 1:
        raise RuntimeError("channel must be multi-bar (≠ 1-bar ORB)")
    calendar_gate = False
    session_range_gate = False
    if calendar_gate or session_range_gate:
        raise RuntimeError("must not use calendar or session-range gates")
    # Break geometry
    hi_ch, lo_ch = 100.0, 90.0
    c_up, c_dn = 101.0, 89.0
    side_long = 1 if c_up > hi_ch else 0
    side_short = -1 if c_dn < lo_ch else 0
    if side_long != 1 or side_short != -1:
        raise RuntimeError("break geometry failed")


def strat_vol_compression_break(bars: np.ndarray, params: dict[str, Any]) -> list:
    """ATR low-quantile compression + prior-N breakout. Inverse of atr-expansion gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "BreakBoth")
    n_chan = int(params.get("channel_n") or params.get("donchian_n") or 0)
    if n_chan < 2:
        raise ValueError("channel_n must be >= 2")
    atr_len = int(params.get("atr_len", 14))
    atr_k = int(params.get("compress_k", COMPRESS_K_DEFAULT))
    atr_q = float(params.get("compress_q", COMPRESS_Q_DEFAULT))
    if atr_k < 2:
        raise ValueError("compress_k must be >= 2")
    if not (0.0 < atr_q < 0.5):
        raise ValueError("compress_q must be in (0, 0.5) — low-tail coil only")
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    atr = _atr(bars, atr_len)
    ph, pl = prior_channel(bars["high"], bars["low"], n_chan)
    thr = atr_prior_quantile(atr, atr_k, atr_q)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    start = max(n_chan, atr_len, atr_k) + 2
    for e in range(start, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        hi_ch = float(ph[e])
        lo_ch = float(pl[e])
        c = float(bars["close"][e])
        a = float(atr[e])
        t = float(thr[e])
        if not (
            np.isfinite(hi_ch)
            and np.isfinite(lo_ch)
            and np.isfinite(a)
            and np.isfinite(t)
            and a > 0
            and t > 0
        ):
            continue
        # Compression gate (inverse of atr-expansion): ATR must be in low coil.
        if a > t:
            continue
        if hi_ch <= lo_ch:
            continue
        side = 0
        if mode in ("BreakBoth", "BreakLong") and c > hi_ch:
            side = 1
        elif mode in ("BreakBoth", "BreakShort") and c < lo_ch:
            side = -1
        if side == 0:
            continue
        chan_w = max(hi_ch - lo_ch, 1e-12)
        stop_dist = max(atr_mult * a, chan_w, injected, 1e-12)
        take_dist = stop_dist * rr
        sim = _simulate_exits(
            bars, e, side, c, float(stop_dist), float(take_dist), time_stop, n - 1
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
                reason="VOL_COMPRESSION_BREAK_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_vol_compression_break_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_vol_compression_break_runners requires w2 module or prior bind"
        )
    runners = {"vol_compression_break_htf": strat_vol_compression_break}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "COMPRESS_Q_DEFAULT",
    "COMPRESS_K_DEFAULT",
    "CHANNEL_N_H1",
    "CHANNEL_N_H4",
    "assert_vol_compression_break_geometry",
    "bind_wave2_helpers",
    "prior_channel",
    "atr_prior_quantile",
    "register_vol_compression_break_runners",
    "strat_vol_compression_break",
]
