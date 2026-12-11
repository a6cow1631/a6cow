"""
RESEARCH_ONLY — feature-interaction-ptis-x-ias-htf (P3D).

Dual-feature: PTISRC fade/with ∩ impact-asymmetry same UTC-day side.
≠ P3C/ITS; ≠ PXU/UA; ≠ PXV/VI; ≠ PXA; ≠ ops shells.
Modes: P3dAgreeFade / P3dAgreeWith / P3dConflictFade.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Sequence

import numpy as np

from a6research.impact_asymmetry_htf_strats_v1 import (
    IAS_WIN,
    LOOK_H1 as IAS_LOOK_H1,
    LOOK_H4 as IAS_LOOK_H4,
    FADE_MAX_H1 as IAS_FADE_MAX_H1,
    FADE_MAX_H4 as IAS_FADE_MAX_H4,
    PERM_H_H1 as IAS_PERM_H_H1,
    PERM_H_H4 as IAS_PERM_H_H4,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    SHOCK_MULT,
    bind_wave2_helpers as bind_ias,
    strat_impact_asymmetry_htf,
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

FAMILY = "feature-interaction-ptis-x-ias-htf"
CODE = "P3D"
MODE_NAMES = ("P3dAgreeFade", "P3dAgreeWith", "P3dConflictFade")
SYMBOLS: Sequence[str] = ("EURUSD", "GBPUSD", "XAUUSD", "XAGUSD")
TFS: Sequence[str] = ("H1", "H4")


def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _simulate_exits, _ymd_utc
    bind_ias(w2)
    bind_ptis(w2)
    _Trade = w2.Trade
    _simulate_exits = w2._simulate_exits
    _ymd_utc = w2._ymd_utc


def _require() -> None:
    if _ymd_utc is None or _simulate_exits is None or _Trade is None:
        raise RuntimeError("P3D: bind_wave2_helpers required")


def p3d_side(ptis_side: int, ias_side: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if ptis_side not in (-1, 1) or ias_side not in (-1, 1):
        return 0
    agree = ptis_side == ias_side
    if mode in ("P3dAgreeFade", "P3dAgreeWith"):
        return ptis_side if agree else 0
    if agree:
        return 0
    return ptis_side


def assert_feature_interaction_ptis_x_ias_geometry() -> None:
    if len(MODE_NAMES) * len(SYMBOLS) * len(TFS) != 24:
        raise RuntimeError("24")
    if p3d_side(1, 1, "P3dAgreeFade") != 1:
        raise RuntimeError("agree")
    if p3d_side(1, -1, "P3dAgreeFade") != 0:
        raise RuntimeError("agree requires same")
    if p3d_side(1, -1, "P3dConflictFade") != 1:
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
                        "cell_id": f"{sym}-P3DHTF-{tf}-{mode}",
                        "family": FAMILY,
                        "code": CODE,
                        "symbol": sym,
                        "timeframe": tf,
                        "mode": mode,
                        "runner": "feature_interaction_ptis_x_ias_htf",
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


def strat_feature_interaction_ptis_x_ias_htf(
    bars: np.ndarray, params: dict[str, Any]
) -> list:
    _require()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "P3dAgreeFade")
    if mode not in MODE_NAMES:
        raise ValueError(mode)

    if mode == "P3dAgreeWith":
        ptis_mode = "PtisrcWith"
    else:
        ptis_mode = "PtisrcFade"

    ias_params = dict(params)
    ias_params["mode_name"] = "IasBoth"
    ias_trades = strat_impact_asymmetry_htf(bars, ias_params)
    ptis_days = _ptis_day_sides(bars, params, ptis_mode)

    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    n = len(bars)
    kept: List[Any] = []
    for t in ias_trades:
        e = int(t.entry_i)
        day = _ymd_utc(int(bars["time"][e]))
        p_side = int(ptis_days.get(day, 0))
        ias_side = int(t.side)
        side = p3d_side(p_side, ias_side, mode)
        if side == 0:
            continue
        if side == ias_side:
            # Preserve ER-simulated path when sides already match
            nt = _Trade(
                entry_i=t.entry_i,
                exit_i=t.exit_i,
                side=t.side,
                entry_px=t.entry_px,
                exit_px=t.exit_px,
                stop_distance=t.stop_distance,
                take_distance=t.take_distance,
                reason="FEATURE_INTERACTION_PTIS_X_IAS_HTF",
            )
            kept.append(nt)
            continue
        # Conflict: re-simulate with PTIS side at same entry bar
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
                reason="FEATURE_INTERACTION_PTIS_X_IAS_HTF",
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


def register_feature_interaction_ptis_x_ias_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_feature_interaction_ptis_x_ias_htf_runners requires w2 or prior bind"
        )
    runners = {
        "feature_interaction_ptis_x_ias_htf": strat_feature_interaction_ptis_x_ias_htf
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
    "IAS_WIN",
    "IAS_LOOK_H1",
    "IAS_LOOK_H4",
    "IAS_FADE_MAX_H1",
    "IAS_FADE_MAX_H4",
    "IAS_PERM_H_H1",
    "IAS_PERM_H_H4",
    "SHOCK_MULT",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "CLIMAX_MULT",
    "FADE_FRAC",
    "PERM_H_H1",
    "PERM_H_H4",
    "PTIS_WIN",
    "PTISRC_WIN",
    "assert_feature_interaction_ptis_x_ias_geometry",
    "declare_24_cell_books",
    "grid_summary",
    "bind_wave2_helpers",
    "p3d_side",
    "register_feature_interaction_ptis_x_ias_htf_runners",
    "strat_feature_interaction_ptis_x_ias_htf",
]
