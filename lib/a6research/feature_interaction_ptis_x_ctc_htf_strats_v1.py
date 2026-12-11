"""
RESEARCH_ONLY — feature-interaction-ptis-x-ctc-htf (PXC).

Dual-feature interaction: PTISRC fade ∩ CTCRC fade.
≠ single PTISRC; ≠ single CTCRC; ≠ ops shells; ≠ day-rate sum.
Modes: PxcAgreeFade / PxcAgreeWith / PxcConflictFade.
ENABLE=false. cost×1.5 via wave screen.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional

import numpy as np

from a6research.close_to_close_return_crosscorr_htf_strats_v1 import (
    CTCRC_WIN,
    close_to_close_return_crosscorr_series,
    find_ctcrc_fade,
)
from a6research.perm_temp_impact_share_return_crosscorr_htf_strats_v1 import (
    PERM_H_H1,
    PERM_H_H4,
    PTIS_WIN,
    PTISRC_WIN,
    find_ptisrc_fade,
    perm_temp_impact_share_return_crosscorr_series,
)
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

FAMILY = "feature-interaction-ptis-x-ctc-htf"
CODE = "PXC"
MODE_NAMES = ("PxcAgreeFade", "PxcAgreeWith", "PxcConflictFade")
CLIMAX_MULT = 2.0
FADE_FRAC = 0.45
LOOK_H1 = 24
LOOK_H4 = 12
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18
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
            "feature_interaction_ptis_x_ctc_htf: call bind_wave2_helpers() after bootstrap()"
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


def pxc_side(ptis_bounce: int, ctc_bounce: int, mode: str) -> int:
    """Map dual-feature bounce signs → trade side; 0 = no trade."""
    if mode not in MODE_NAMES:
        return 0
    if ptis_bounce not in (-1, 1) or ctc_bounce not in (-1, 1):
        return 0
    agree = ptis_bounce == ctc_bounce
    if mode == "PxcAgreeFade":
        return -ptis_bounce if agree else 0
    if mode == "PxcAgreeWith":
        return ptis_bounce if agree else 0
    # PxcConflictFade: opposite signs → fade the PTIS bounce
    if agree:
        return 0
    return -ptis_bounce


def assert_feature_interaction_ptis_x_ctc_geometry() -> None:
    if len(MODE_NAMES) != 3:
        raise RuntimeError("modes")
    # Agree fade
    if pxc_side(1, 1, "PxcAgreeFade") != -1:
        raise RuntimeError("agree fade")
    if pxc_side(1, 1, "PxcAgreeWith") != 1:
        raise RuntimeError("agree with")
    if pxc_side(1, 1, "PxcConflictFade") != 0:
        raise RuntimeError("conflict requires opposite")
    if pxc_side(1, -1, "PxcConflictFade") != -1:
        raise RuntimeError("conflict fade")
    if pxc_side(1, -1, "PxcAgreeFade") != 0:
        raise RuntimeError("agree requires same")
    # 24 books: 4 symbols × 2 TF × 3 modes
    if 4 * 2 * 3 != 24:
        raise RuntimeError("24")


def strat_feature_interaction_ptis_x_ctc_htf(
    bars: np.ndarray, params: dict[str, Any]
) -> list:
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or "PxcAgreeFade")
    look = int(params.get("look", LOOK_H1))
    fade_max = int(params.get("fade_max", FADE_MAX_H1))
    climax_mult = float(params.get("climax_mult", CLIMAX_MULT))
    fade_frac = float(params.get("fade_frac", FADE_FRAC))
    ptisrc_win = int(params.get("ptisrc_win", PTISRC_WIN))
    ptis_win = int(params.get("ptis_win", PTIS_WIN))
    perm_h = int(params.get("perm_h", PERM_H_H1))
    ctcrc_win = int(params.get("ctcrc_win", CTCRC_WIN))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_len = int(params.get("atr_len", 14))
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")
    if look < 4 or fade_max < 1:
        raise ValueError("look/fade_max invalid")

    atr = _atr(bars, atr_len)
    ptis_int, ptis_signs = perm_temp_impact_share_return_crosscorr_series(
        bars, win=ptisrc_win, ptis_win=ptis_win, perm_h=perm_h
    )
    ctc_int, ctc_signs = close_to_close_return_crosscorr_series(bars, win=ctcrc_win)
    ptis_fill = np.abs(np.nan_to_num(ptis_int, nan=0.0))
    ctc_fill = np.abs(np.nan_to_num(ctc_int, nan=0.0))
    mean_ptis = rolling_mean_mag(ptis_fill, look)
    mean_ctc = rolling_mean_mag(ctc_fill, look)
    n = len(bars)
    trades: List[Any] = []
    last_day = None
    warm = max(look, atr_len, fade_max, ptisrc_win, ptis_win, perm_h, ctcrc_win) + 2
    for e in range(warm, n - 2):
        day = _ymd_utc(int(bars["time"][e]))
        if day == last_day:
            continue
        aa = float(atr[e])
        c = float(bars["close"][e])
        if not (np.isfinite(aa) and aa > 0 and np.isfinite(c)):
            continue
        ptis_b, _ = find_ptisrc_fade(
            ptis_int, ptis_signs, mean_ptis, e, fade_max, climax_mult, fade_frac
        )
        ctc_b, _ = find_ctcrc_fade(
            ctc_int, ctc_signs, mean_ctc, e, fade_max, climax_mult, fade_frac
        )
        side = pxc_side(int(ptis_b), int(ctc_b), mode)
        if side == 0:
            continue
        stop_dist = max(atr_mult * aa, injected, 1e-12)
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
                reason="FEATURE_INTERACTION_PTIS_X_CTC_HTF",
            )
        )
        last_day = day
    return _dedup(trades)


def register_feature_interaction_ptis_x_ctc_htf_runners(
    w19: Any, w2: Any = None
) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_feature_interaction_ptis_x_ctc_htf_runners requires w2 or prior bind"
        )
    runners = {
        "feature_interaction_ptis_x_ctc_htf": strat_feature_interaction_ptis_x_ctc_htf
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
    "CLIMAX_MULT",
    "FADE_FRAC",
    "PERM_H_H1",
    "PERM_H_H4",
    "PTIS_WIN",
    "PTISRC_WIN",
    "CTCRC_WIN",
    "assert_feature_interaction_ptis_x_ctc_geometry",
    "bind_wave2_helpers",
    "pxc_side",
    "register_feature_interaction_ptis_x_ctc_htf_runners",
    "strat_feature_interaction_ptis_x_ctc_htf",
]
