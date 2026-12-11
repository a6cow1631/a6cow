"""
RESEARCH_ONLY — feature-interaction-ptis-x-impactterm-htf (P3C).

Dual-feature: PTISRC fade/with ∩ impact-term-structure same UTC-day side.
≠ P3B/ICX; ≠ P3A/HCW; ≠ PTIS alone; ≠ ITS alone; ≠ ops shells.
Modes: P3cAgreeFade / P3cAgreeWith / P3cConflictFade.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Sequence

import numpy as np

from a6research.impact_term_structure_htf_strats_v1 import (
    H_LONG_H1,
    H_LONG_H4,
    H_SHORT_H1,
    H_SHORT_H4,
    ITS_WIN,
    LOOK_H1 as ITS_LOOK_H1,
    LOOK_H4 as ITS_LOOK_H4,
    FADE_MAX_H1 as ITS_FADE_MAX_H1,
    FADE_MAX_H4 as ITS_FADE_MAX_H4,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    SHOCK_MULT,
    bind_wave2_helpers as bind_its,
    strat_impact_term_structure_htf,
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
    bind_wave2_helpers as bind_ptis,
    find_ptisrc_fade,
    perm_temp_impact_share_return_crosscorr_series,
    ptisrc_side,
)
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

FAMILY = "feature-interaction-ptis-x-impactterm-htf"
CODE = "P3C"
MODE_NAMES = ("P3cAgreeFade", "P3cAgreeWith", "P3cConflictFade")
SYMBOLS: Sequence[str] = ("EURUSD", "GBPUSD", "XAUUSD", "XAGUSD")
TFS: Sequence[str] = ("H1", "H4")


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _simulate_exits, _ymd_utc
    bind_its(w2)
    bind_ptis(w2)
    _Trade = w2.Trade
    _simulate_exits = w2._simulate_exits
    _ymd_utc = w2._ymd_utc


def _require() -> None:
    if _ymd_utc is None or _simulate_exits is None or _Trade is None:
        raise RuntimeError("P3C: bind_wave2_helpers required")


def p3c_side(ptis_side: int, its_side: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if ptis_side not in (-1, 1) or its_side not in (-1, 1):
        return 0
    agree = ptis_side == its_side
    if mode in ("P3cAgreeFade", "P3cAgreeWith"):
        return ptis_side if agree else 0
    if agree:
        return 0
    return ptis_side


def assert_feature_interaction_ptis_x_impactterm_geometry() -> None:
    if len(MODE_NAMES) * len(SYMBOLS) * len(TFS) != 24:
        raise RuntimeError("24")
    if p3c_side(1, 1, "P3cAgreeFade") != 1:
        raise RuntimeError("agree")
    if p3c_side(1, -1, "P3cAgreeFade") != 0:
        raise RuntimeError("agree requires same")
    if p3c_side(1, -1, "P3cConflictFade") != 1:
        raise RuntimeError("conflict")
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
                        "cell_id": f"{sym}-P3CHTF-{tf}-{mode}",
                        "family": FAMILY,
                        "code": CODE,
                        "symbol": sym,
                        "timeframe": tf,
                        "mode": mode,
                        "runner": "feature_interaction_ptis_x_impactterm_htf",
                        "params": {"mode_name": mode},
                    }
                )
    return books


def grid_summary() -> Dict[str, Any]:
    return {
        "family": FAMILY,
        "code": CODE,
        "modes": list(MODE_NAMES),
        "n_declared": 24,
    }


def _ptis_day_sides(bars: np.ndarray, params: dict[str, Any], ptis_mode: str) -> Dict[str, int]:
    _require()
    assert _ymd_utc is not None
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    ptisrc_win = int(params.get("ptisrc_win", PTISRC_WIN))
    ptis_win = int(params.get("ptis_win", PTIS_WIN))
    perm_h = int(params.get("perm_h", PERM_H_H1))
    intensity, signs = perm_temp_impact_share_return_crosscorr_series(
        bars, win=ptisrc_win, ptis_win=ptis_win, perm_h=perm_h
    )
    mean_lam = rolling_mean_mag(np.abs(np.nan_to_num(intensity, nan=0.0)), look)
    n = len(bars)
    warm = max(look, fade_max, ptisrc_win, ptis_win, perm_h) + 2
    out: Dict[str, int] = {}
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day in out:
            continue
        bounce, _ = find_ptisrc_fade(
            intensity, signs, mean_lam, e, fade_max, climax_mult, fade_frac
        )
        side = ptisrc_side(int(bounce), ptis_mode)
        if side != 0:
            out[day] = int(side)
    return out


def strat_feature_interaction_ptis_x_impactterm_htf(
    bars: np.ndarray, params: dict[str, Any]
) -> list:
    _require()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "P3cAgreeFade")
    if mode not in MODE_NAMES:
        raise ValueError(mode)

    if mode == "P3cAgreeWith":
        ptis_mode = "PtisrcWith"
    else:
        ptis_mode = "PtisrcFade"

    its_params = dict(params)
    its_params["mode_name"] = "ItsBoth"
    its_trades = strat_impact_term_structure_htf(bars, its_params)
    ptis_days = _ptis_day_sides(bars, params, ptis_mode)

    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    injected = float(params.get("stop_distance_price") or 0.0)
    n = len(bars)
    kept: List[Any] = []
    for t in its_trades:
        e = int(t.entry_i)
        day = _ymd_utc(int(bars["time"][e]))
        p_side = int(ptis_days.get(day, 0))
        its_side = int(t.side)
        side = p3c_side(p_side, its_side, mode)
        if side == 0:
            continue
        if side == its_side:
            nt = _Trade(
                entry_i=t.entry_i,
                exit_i=t.exit_i,
                side=t.side,
                entry_px=t.entry_px,
                exit_px=t.exit_px,
                stop_distance=t.stop_distance,
                take_distance=t.take_distance,
                reason="FEATURE_INTERACTION_PTIS_X_IMPACTTERM_HTF",
            )
            kept.append(nt)
            continue
        c = float(bars["close"][e])
        stop_dist = max(float(t.stop_distance), injected, 1e-12)
        take_dist = stop_dist * rr
        sim = _simulate_exits(
            bars, e, side, c, float(stop_dist), float(take_dist), time_stop, n - 1
        )
        kept.append(
            _Trade(
                entry_i=sim.entry_i,
                exit_i=sim.exit_i,
                side=sim.side,
                entry_px=sim.entry_px,
                exit_px=sim.exit_px,
                stop_distance=sim.stop_distance,
                take_distance=sim.take_distance,
                reason="FEATURE_INTERACTION_PTIS_X_IMPACTTERM_HTF",
            )
        )
    seen = set()
    out: List[Any] = []
    for t in kept:
        if t.entry_i in seen:
            continue
        seen.add(t.entry_i)
        out.append(t)
    return out


def register_feature_interaction_ptis_x_impactterm_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_feature_interaction_ptis_x_impactterm_htf_runners requires w2 or prior bind"
        )
    runners = {
        "feature_interaction_ptis_x_impactterm_htf": strat_feature_interaction_ptis_x_impactterm_htf
    }
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "FAMILY",
    "CODE",
    "MODE_NAMES",
    "SYMBOLS",
    "TFS",
    "CLIMAX_MULT",
    "FADE_FRAC",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "LOOK_H1",
    "LOOK_H4",
    "PERM_H_H1",
    "PERM_H_H4",
    "PTIS_WIN",
    "PTISRC_WIN",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "ITS_WIN",
    "H_SHORT_H1",
    "H_SHORT_H4",
    "H_LONG_H1",
    "H_LONG_H4",
    "SHOCK_MULT",
    "ITS_LOOK_H1",
    "ITS_LOOK_H4",
    "ITS_FADE_MAX_H1",
    "ITS_FADE_MAX_H4",
    "bind_wave2_helpers",
    "p3c_side",
    "assert_feature_interaction_ptis_x_impactterm_geometry",
    "declare_24_cell_books",
    "grid_summary",
    "strat_feature_interaction_ptis_x_impactterm_htf",
    "register_feature_interaction_ptis_x_impactterm_htf_runners",
]
