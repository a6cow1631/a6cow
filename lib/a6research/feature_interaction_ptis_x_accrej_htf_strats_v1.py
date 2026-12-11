"""
RESEARCH_ONLY — feature-interaction-ptis-x-accrej-htf (PXA).

Dual-feature: PTISRC fade/with ∩ Dalton acceptance-rejection same UTC-day side.
≠ PXF/FVG; ≠ PXC/CTC; ≠ ops shells; ≠ single ACCREJ; ≠ day-rate sum.
Modes: PxaAgreeReject / PxaAgreeAccept / PxaConflictFade.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from a6research.acceptance_rejection_htf_strats_v1 import (
    ACCEPT_MIN_H1,
    ACCEPT_MIN_H4,
    EXT_MIN_ATR,
    READY_MIN_H1,
    READY_MIN_H4,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    accept_confirm_side,
    probe_high_armed,
    probe_low_armed,
    reject_confirm_side,
)
from a6research.perm_temp_impact_share_return_crosscorr_htf_strats_v1 import (
    CLIMAX_MULT,
    FADE_FRAC,
    FADE_MAX_H1,
    FADE_MAX_H4,
    LOOK_H1,
    LOOK_H4,
    PERM_H_H1,
    PERM_H_H4,
    PTIS_WIN,
    PTISRC_WIN,
    find_ptisrc_fade,
    perm_temp_impact_share_return_crosscorr_series,
    ptisrc_side,
)
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

FAMILY = "feature-interaction-ptis-x-accrej-htf"
CODE = "PXA"
MODE_NAMES = ("PxaAgreeReject", "PxaAgreeAccept", "PxaConflictFade")
SYMBOLS: Sequence[str] = ("EURUSD", "GBPUSD", "XAUUSD", "XAGUSD")
TFS: Sequence[str] = ("H1", "H4")
EPS = 1e-12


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
            "feature_interaction_ptis_x_accrej_htf: call bind_wave2_helpers() after bootstrap()"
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


def pxa_side(ptis_side: int, ar_side: int, mode: str) -> int:
    """Map dual-feature sides → trade side; 0 = no trade."""
    if mode not in MODE_NAMES:
        return 0
    if ptis_side not in (-1, 1) or ar_side not in (-1, 1):
        return 0
    agree = ptis_side == ar_side
    if mode == "PxaAgreeReject":
        return ptis_side if agree else 0
    if mode == "PxaAgreeAccept":
        return ptis_side if agree else 0
    # ConflictFade: opposite → take PTIS fade side
    if agree:
        return 0
    return ptis_side


def assert_feature_interaction_ptis_x_accrej_geometry() -> None:
    if len(MODE_NAMES) * len(SYMBOLS) * len(TFS) != 24:
        raise RuntimeError("PXA must declare 24")
    if pxa_side(1, 1, "PxaAgreeReject") != 1:
        raise RuntimeError("agree")
    if pxa_side(1, -1, "PxaAgreeReject") != 0:
        raise RuntimeError("agree requires same")
    if pxa_side(1, -1, "PxaConflictFade") != 1:
        raise RuntimeError("conflict")
    if pxa_side(1, 1, "PxaConflictFade") != 0:
        raise RuntimeError("conflict requires opposite")
    books = declare_24_cell_books()
    if len({b["cell_id"] for b in books}) != 24:
        raise RuntimeError("ids")


def declare_24_cell_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for sym in SYMBOLS:
        for tf in TFS:
            for mode in MODE_NAMES:
                books.append(
                    {
                        "cell_id": f"{sym}-PXAHTF-{tf}-{mode}",
                        "family": FAMILY,
                        "code": CODE,
                        "symbol": sym,
                        "timeframe": tf,
                        "mode": mode,
                        "runner": "feature_interaction_ptis_x_accrej_htf",
                        "params": {"mode_name": mode},
                    }
                )
    return books


def grid_summary() -> Dict[str, Any]:
    return {
        "family": FAMILY,
        "code": CODE,
        "modes": list(MODE_NAMES),
        "symbols": list(SYMBOLS),
        "timeframes": list(TFS),
        "n_declared": 24,
    }


def _ar_side_at_bar(
    close: float,
    prior_hi: float,
    prior_lo: float,
    hi_probed: bool,
    lo_probed: bool,
    dwell_hi: int,
    dwell_lo: int,
    dwell_hi_for_reject: int,
    dwell_lo_for_reject: int,
    accept_min: int,
    ar_mode: str,
) -> int:
    """Mirror ACCREJ preference: Accept first for ArBoth."""
    if ar_mode in ("ArAccept", "ArBoth"):
        side = accept_confirm_side(
            close,
            prior_hi,
            prior_lo,
            hi_probed,
            lo_probed,
            dwell_hi,
            dwell_lo,
            accept_min,
        )
        if side != 0:
            return int(side)
    if ar_mode in ("ArReject", "ArBoth"):
        side = reject_confirm_side(
            close,
            prior_hi,
            prior_lo,
            hi_probed,
            lo_probed,
            dwell_hi_for_reject,
            dwell_lo_for_reject,
            accept_min,
        )
        if side != 0:
            return int(side)
    return 0


def strat_feature_interaction_ptis_x_accrej_htf(
    bars: np.ndarray, params: dict[str, Any]
) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "PxaAgreeReject")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    ptisrc_win = int(params.get("ptisrc_win", PTISRC_WIN))
    ptis_win = int(params.get("ptis_win", PTIS_WIN))
    perm_h = int(params.get("perm_h", PERM_H_H1))
    ready_min = int(params.get("ready_min_bars") or READY_MIN_H1)
    accept_min = int(params.get("accept_min_bars") or ACCEPT_MIN_H1)
    ext_min_atr = float(params.get("ext_min_atr", EXT_MIN_ATR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if ready_min < 1 or accept_min < 1 or ext_min_atr <= 0:
        raise ValueError("ACCREJ knobs invalid")

    # Map interaction mode → which ACCREJ path + PTIS side mapping
    if mode == "PxaAgreeAccept":
        ar_mode, ptis_mode = "ArAccept", "PtisrcWith"
    elif mode == "PxaConflictFade":
        ar_mode, ptis_mode = "ArBoth", "PtisrcFade"
    else:
        ar_mode, ptis_mode = "ArReject", "PtisrcFade"

    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    times = bars["time"]
    ptis_int, ptis_signs = perm_temp_impact_share_return_crosscorr_series(
        bars, win=ptisrc_win, ptis_win=ptis_win, perm_h=perm_h
    )
    ptis_fill = np.abs(np.nan_to_num(ptis_int, nan=0.0))
    mean_ptis = rolling_mean_mag(ptis_fill, look)
    n = len(bars)
    trades: List[Any] = []

    day_hi_acc = float("-inf")
    day_lo_acc = float("inf")
    day_seen = False
    last_day: Optional[str] = None
    day_form_i = 0
    prior_hi = float("nan")
    prior_lo = float("nan")
    cur_hi = float("-inf")
    cur_lo = float("inf")
    cur_seen = False
    hi_probed = False
    lo_probed = False
    dwell_hi = 0
    dwell_lo = 0
    hi_accepted = False
    lo_accepted = False
    skip_day: Optional[str] = None

    warm = max(look, atr_len, fade_max, ptisrc_win, ptis_win, perm_h, ready_min, 4) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])

        if day != last_day:
            if last_day is not None and day_seen:
                prior_hi = float(day_hi_acc)
                prior_lo = float(day_lo_acc)
            else:
                prior_hi = float("nan")
                prior_lo = float("nan")
            last_day = day
            day_form_i = e
            day_hi_acc = float("-inf")
            day_lo_acc = float("inf")
            day_seen = False
            cur_hi = float("-inf")
            cur_lo = float("inf")
            cur_seen = False
            hi_probed = False
            lo_probed = False
            dwell_hi = 0
            dwell_lo = 0
            hi_accepted = False
            lo_accepted = False

        if np.isfinite(h) and np.isfinite(lo) and np.isfinite(c):
            day_hi_acc = max(day_hi_acc, float(h)) if day_seen else float(h)
            day_lo_acc = min(day_lo_acc, float(lo)) if day_seen else float(lo)
            day_seen = True
            cur_hi = max(cur_hi, float(h)) if cur_seen else float(h)
            cur_lo = min(cur_lo, float(lo)) if cur_seen else float(lo)
            cur_seen = True

        bff = e - day_form_i
        if not (
            np.isfinite(a)
            and np.isfinite(c)
            and np.isfinite(prior_hi)
            and np.isfinite(prior_lo)
            and a > 0
            and c > 0
            and prior_hi >= prior_lo
            and cur_seen
        ):
            continue
        if bff < ready_min:
            continue

        if probe_high_armed(cur_hi, prior_hi, a, ext_min_atr):
            hi_probed = True
        if probe_low_armed(cur_lo, prior_lo, a, ext_min_atr):
            lo_probed = True
        if hi_probed and float(c) > float(prior_hi):
            dwell_hi += 1
            if dwell_hi >= accept_min:
                hi_accepted = True
        if lo_probed and float(c) < float(prior_lo):
            dwell_lo += 1
            if dwell_lo >= accept_min:
                lo_accepted = True

        if skip_day is not None and day != skip_day:
            skip_day = None
        if skip_day == day:
            continue

        dwell_hi_for_reject = accept_min if hi_accepted else dwell_hi
        dwell_lo_for_reject = accept_min if lo_accepted else dwell_lo
        ar_side = _ar_side_at_bar(
            c,
            prior_hi,
            prior_lo,
            hi_probed,
            lo_probed,
            dwell_hi,
            dwell_lo,
            dwell_hi_for_reject,
            dwell_lo_for_reject,
            accept_min,
            ar_mode,
        )
        if ar_side == 0:
            continue

        bounce, _ = find_ptisrc_fade(
            ptis_int, ptis_signs, mean_ptis, e, fade_max, climax_mult, fade_frac
        )
        p_side = ptisrc_side(int(bounce), ptis_mode)
        side = pxa_side(int(p_side), int(ar_side), mode)
        if side == 0:
            continue

        stop_dist = max(atr_mult * a, injected, 1e-12)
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
                reason="FEATURE_INTERACTION_PTIS_X_ACCREJ_HTF",
            )
        )
        skip_day = day
    return _dedup(trades)


def register_feature_interaction_ptis_x_accrej_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_feature_interaction_ptis_x_accrej_htf_runners requires w2 or prior bind"
        )
    runners = {
        "feature_interaction_ptis_x_accrej_htf": strat_feature_interaction_ptis_x_accrej_htf
    }
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "FAMILY",
    "CODE",
    "MODE_NAMES",
    "LOOK_H1",
    "LOOK_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "ACCEPT_MIN_H1",
    "ACCEPT_MIN_H4",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "EXT_MIN_ATR",
    "CLIMAX_MULT",
    "FADE_FRAC",
    "PERM_H_H1",
    "PERM_H_H4",
    "PTIS_WIN",
    "PTISRC_WIN",
    "assert_feature_interaction_ptis_x_accrej_geometry",
    "declare_24_cell_books",
    "grid_summary",
    "bind_wave2_helpers",
    "pxa_side",
    "register_feature_interaction_ptis_x_accrej_htf_runners",
    "strat_feature_interaction_ptis_x_accrej_htf",
]
