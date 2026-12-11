"""
RESEARCH_ONLY — feature-interaction-ptis-x-ua-htf (PXU).

Dual-feature: PTISRC fade ∩ Unfinished-Auction wick fill.
≠ PXU/VI; ≠ PXA/ACCREJ; ≠ PXF/FVG; ≠ PXC/CTC; ≠ CBS; ≠ ops shells.
Modes: PxuAgreeFade / PxuAgreeWith / PxuConflictFade.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Sequence, Tuple

import numpy as np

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
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    find_ptisrc_fade,
    perm_temp_impact_share_return_crosscorr_series,
    ptisrc_side,
)
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag
from a6research.unfinished_auction_htf_strats_v1 import (
    FILL_MAX_H1,
    FILL_MAX_H4,
    MIN_WICK_ATR,
    detect_unfinished_auction,
    touches_auc_zone,
)

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

FAMILY = "feature-interaction-ptis-x-ua-htf"
CODE = "PXU"
MODE_NAMES = ("PxuAgreeFade", "PxuAgreeWith", "PxuConflictFade")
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
            "feature_interaction_ptis_x_ua_htf: call bind_wave2_helpers() after bootstrap()"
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


def pxu_side(ptis_side: int, ua_fill_side: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if ptis_side not in (-1, 1) or ua_fill_side not in (-1, 1):
        return 0
    agree = ptis_side == ua_fill_side
    if mode == "PxuAgreeFade":
        return ptis_side if agree else 0
    if mode == "PxuAgreeWith":
        return ptis_side if agree else 0
    if agree:
        return 0
    return ptis_side


def assert_feature_interaction_ptis_x_ua_geometry() -> None:
    if len(MODE_NAMES) * len(SYMBOLS) * len(TFS) != 24:
        raise RuntimeError("PXU must declare 24")
    if pxu_side(1, 1, "PxuAgreeFade") != 1:
        raise RuntimeError("agree")
    if pxu_side(1, -1, "PxuAgreeFade") != 0:
        raise RuntimeError("agree requires same")
    if pxu_side(1, -1, "PxuConflictFade") != 1:
        raise RuntimeError("conflict")
    books = declare_24_cell_books()
    if len({b["cell_id"] for b in books}) != 24:
        raise RuntimeError("ids")


def declare_24_cell_books() -> List[dict[str, Any]]:
    books: List[dict[str, Any]] = []
    for sym in SYMBOLS:
        for tf in TFS:
            for mode in MODE_NAMES:
                books.append(
                    {
                        "cell_id": f"{sym}-PXUHTF-{tf}-{mode}",
                        "family": FAMILY,
                        "code": CODE,
                        "symbol": sym,
                        "timeframe": tf,
                        "mode": mode,
                        "runner": "feature_interaction_ptis_x_ua_htf",
                        "params": {"mode_name": mode},
                    }
                )
    return books


def grid_summary() -> dict[str, Any]:
    return {
        "family": FAMILY,
        "code": CODE,
        "modes": list(MODE_NAMES),
        "symbols": list(SYMBOLS),
        "timeframes": list(TFS),
        "n_declared": 24,
        "note": "After PXV; CBS still frozen; UA had PASS_BELOW",
    }


def strat_feature_interaction_ptis_x_ua_htf(
    bars: np.ndarray, params: dict[str, Any]
) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "PxuAgreeFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    ptisrc_win = int(params.get("ptisrc_win", PTISRC_WIN))
    ptis_win = int(params.get("ptis_win", PTIS_WIN))
    perm_h = int(params.get("perm_h", PERM_H_H1))
    fill_max = int(params.get("fill_max", FILL_MAX_H1))
    min_wick = float(params.get("min_wick_atr", MIN_WICK_ATR))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")

    ptis_mode = "PtisrcFade"
    if mode == "PxuAgreeWith":
        ptis_mode = "PtisrcWith"

    atr = _atr(bars, atr_len)
    high = bars["high"]
    low = bars["low"]
    close = bars["close"]
    open_ = bars["open"]
    ptis_int, ptis_signs = perm_temp_impact_share_return_crosscorr_series(
        bars, win=ptisrc_win, ptis_win=ptis_win, perm_h=perm_h
    )
    ptis_fill = np.abs(np.nan_to_num(ptis_int, nan=0.0))
    mean_ptis = rolling_mean_mag(ptis_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    pending: Optional[Tuple[int, int, float, float]] = None
    warm = max(look, atr_len, fade_max, ptisrc_win, ptis_win, perm_h, 4) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        a = float(atr[e])
        c = float(close[e])
        h = float(high[e])
        lo = float(low[e])
        if not (np.isfinite(a) and a > 0 and np.isfinite(c)):
            continue

        if pending is not None:
            form_i, impulse, zlo, zhi = pending
            if e - form_i > fill_max:
                pending = None

        ua_side = 0
        if pending is not None and day != last_day:
            form_i, impulse, zlo, zhi = pending
            if e > form_i and touches_auc_zone(h, lo, zlo, zhi):
                ua_side = -int(impulse)  # fill fade
                pending = None

        if pending is None and ua_side == 0:
            setup = e - 1
            prior = setup - 1
            if prior >= 0:
                a_setup = float(atr[setup])
                if np.isfinite(a_setup) and a_setup > 0:
                    impulse, zlo, zhi = detect_unfinished_auction(
                        float(open_[setup]),
                        float(high[setup]),
                        float(low[setup]),
                        float(close[setup]),
                        a_setup,
                        min_wick,
                    )
                    if impulse != 0 and np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo:
                        pending = (setup, int(impulse), float(zlo), float(zhi))

        if ua_side == 0 or day == last_day:
            continue

        bounce, _ = find_ptisrc_fade(
            ptis_int, ptis_signs, mean_ptis, e, fade_max, climax_mult, fade_frac
        )
        p_side = ptisrc_side(int(bounce), ptis_mode)
        side = pxu_side(int(p_side), int(ua_side), mode)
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
                reason="FEATURE_INTERACTION_PTIS_X_UA_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_feature_interaction_ptis_x_ua_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_feature_interaction_ptis_x_ua_htf_runners requires w2 or prior bind"
        )
    runners = {
        "feature_interaction_ptis_x_ua_htf": strat_feature_interaction_ptis_x_ua_htf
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
    "FILL_MAX_H1",
    "FILL_MAX_H4",
    "MIN_WICK_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "CLIMAX_MULT",
    "FADE_FRAC",
    "PERM_H_H1",
    "PERM_H_H4",
    "PTIS_WIN",
    "PTISRC_WIN",
    "assert_feature_interaction_ptis_x_ua_geometry",
    "declare_24_cell_books",
    "grid_summary",
    "bind_wave2_helpers",
    "pxu_side",
    "register_feature_interaction_ptis_x_ua_htf_runners",
    "strat_feature_interaction_ptis_x_ua_htf",
]
