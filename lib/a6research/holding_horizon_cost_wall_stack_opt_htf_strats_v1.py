"""
RESEARCH_ONLY — holding-horizon-cost-wall-stack-opt HTF.

Stack-opt overlay on already-gated sleeves (PTISRC primary):
  vary holding horizon / time_stop relative to the cost wall.
≠ reopen holding-cost-wall-htf entry micro-variants (PASS_BELOW_0P61).
≠ new microstructure σ; ≠ ERS risk_fraction; ≠ survivability sleeve weights.
ENABLE=false. Geometry + declare-24 on cloud; sealed screen needs bars.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

FAMILY = "holding-horizon-cost-wall-stack-opt"
CODE = "HHSO"
MODE_NAMES = ("HhsoTight", "HhsoBase", "HhsoWide")
# Baseline clocks from thick-edge mid/low-frequency over cost wall.
BASE_TS_H1 = 48
BASE_TS_H4 = 18
# Discrete a priori multipliers (≠ OOS-tuned).
TIGHT_MULT = 0.50
WIDE_MULT = 1.50
WALL_FLOOR_ATR = 0.05
# Structural EURUSD WF rtc×1.5 (probe / assert only; same as HCW).
EURUSD_RTC_X1P5 = 0.00036
EPS = 1e-12
# Upstream sleeve this overlay targets (claimable day-rate holds).
BASE_SLEEVE = "perm-temp-impact-share-return-crosscorr-htf"
# Forbidden reopen of exhausted/pass-below entry family.
FORBIDDEN_ENTRY_FAMILY = "holding-cost-wall-htf"


def wall_atr(atr: float, rtc_price: float, wall_floor_atr: float = WALL_FLOOR_ATR) -> float:
    """Cost wall height in ATR units (rtc×1.5 / ATR)."""
    if not np.isfinite(atr) or atr <= EPS:
        return float("nan")
    return float(max(rtc_price / atr, wall_floor_atr))


def horizon_bars(base_ts: int, mode: str) -> int:
    """Map mode → integer time_stop bars (a priori discrete)."""
    if mode not in MODE_NAMES:
        raise ValueError(f"mode invalid: {mode}")
    if base_ts < 1:
        raise ValueError("base_ts must be >= 1")
    if mode == "HhsoTight":
        out = max(1, int(round(base_ts * TIGHT_MULT)))
    elif mode == "HhsoWide":
        out = max(1, int(round(base_ts * WIDE_MULT)))
    else:
        out = int(base_ts)
    return out


def wall_normalized_horizon(
    base_ts: int,
    wall: float,
    ref_wall: float,
    mode: str,
) -> int:
    """
    Optional adaptive clamp: taller wall → shorter effective horizon under Tight;
    Base ignores wall; Wide stretches when wall < ref.
    Still returns discrete bars; not a continuous OOS fit.
    """
    h = horizon_bars(base_ts, mode)
    if mode == "HhsoBase" or not (np.isfinite(wall) and np.isfinite(ref_wall) and ref_wall > EPS):
        return h
    ratio = float(wall / ref_wall)
    if mode == "HhsoTight" and ratio > 1.0:
        return max(1, int(round(h / min(ratio, 2.0))))
    if mode == "HhsoWide" and ratio < 1.0:
        return max(h, int(round(h / max(ratio, 0.5))))
    return h


def assert_holding_horizon_cost_wall_stack_opt_geometry() -> None:
    """Cloud-runnable: stack-opt ≠ HCW entry; modes distinct; wall math sane."""
    # Cost wall
    w = wall_atr(0.001, EURUSD_RTC_X1P5)
    expect = EURUSD_RTC_X1P5 / 0.001
    if abs(w - expect) > 1e-12:
        raise RuntimeError(f"wall_atr: {w} != {expect}")
    w_floor = wall_atr(10.0, EURUSD_RTC_X1P5)
    if abs(w_floor - WALL_FLOOR_ATR) > 1e-12:
        raise RuntimeError("wall floor failed")

    # Modes distinct on H1 / H4
    t48 = horizon_bars(BASE_TS_H1, "HhsoTight")
    b48 = horizon_bars(BASE_TS_H1, "HhsoBase")
    w48 = horizon_bars(BASE_TS_H1, "HhsoWide")
    if not (t48 < b48 < w48):
        raise RuntimeError(f"H1 horizon order: {t48},{b48},{w48}")
    if b48 != BASE_TS_H1:
        raise RuntimeError("HhsoBase must equal BASE_TS_H1")
    t18 = horizon_bars(BASE_TS_H4, "HhsoTight")
    b18 = horizon_bars(BASE_TS_H4, "HhsoBase")
    w18 = horizon_bars(BASE_TS_H4, "HhsoWide")
    if not (t18 < b18 < w18):
        raise RuntimeError(f"H4 horizon order: {t18},{b18},{w18}")

    # Adaptive: tall wall shortens Tight further
    tight_tall = wall_normalized_horizon(BASE_TS_H1, wall=2.0, ref_wall=1.0, mode="HhsoTight")
    if tight_tall >= t48:
        raise RuntimeError("tall wall must shorten HhsoTight")
    base_tall = wall_normalized_horizon(BASE_TS_H1, wall=2.0, ref_wall=1.0, mode="HhsoBase")
    if base_tall != BASE_TS_H1:
        raise RuntimeError("HhsoBase must ignore wall")

    # Family contract: not HCW entry reopen
    if FAMILY == FORBIDDEN_ENTRY_FAMILY:
        raise RuntimeError("HHSO must not equal HCW family id")
    if CODE == "HCW":
        raise RuntimeError("HHSO code collision with HCW")
    # Entry-arm knobs of HCW must NOT appear as HHSO primary params
    forbidden_param_keys = {
        "hcw_min",
        "wall_hi",
        "wall_fail",
        "ext_wall",
        "mode_hcw",
        "hcw_fail",
        "hcw_clear",
        "hcw_both",
    }
    books = declare_24_cell_books()
    for b in books:
        keys = {str(k).lower() for k in b["params"].keys()}
        if keys & forbidden_param_keys:
            raise RuntimeError("HHSO params must not embed HCW entry knobs")
        if "time_stop_bars" not in b["params"]:
            raise RuntimeError("HHSO must declare time_stop_bars")
        if b["params"]["base_sleeve"] != BASE_SLEEVE:
            raise RuntimeError("base sleeve lock")
        if b["family"] != FAMILY:
            raise RuntimeError("family id")
        if not b["params"].get("forbid_hcw_entry_reopen"):
            raise RuntimeError("forbid_hcw_entry_reopen must be true")
    if len(books) != 24:
        raise RuntimeError("must declare exactly 24")

    # Mode name collision vs HCW
    from a6research.holding_cost_wall_htf_strats_v1 import MODE_NAMES as HCW_MODES

    if set(MODE_NAMES) & set(HCW_MODES):
        raise RuntimeError("mode names must not collide with HCW")


def declare_24_cell_books() -> List[Dict[str, Any]]:
    """A priori 24-cell: 4 symbols × 2 TF × 3 horizon modes; overlay on BASE_SLEEVE."""
    symbols = ("EURUSD", "GBPUSD", "XAUUSD", "XAGUSD")
    books: List[Dict[str, Any]] = []
    for sym in symbols:
        for tf, base_ts in (("H1", BASE_TS_H1), ("H4", BASE_TS_H4)):
            for mode in MODE_NAMES:
                ts = horizon_bars(base_ts, mode)
                books.append(
                    {
                        "cell_id": f"{sym}-HHSO-{tf}-{mode}-TS{ts}-Base{base_ts}",
                        "symbol": sym,
                        "timeframe": tf,
                        "family": FAMILY,
                        "hypothesis": (
                            f"stack-opt holding horizon on {BASE_SLEEVE}; "
                            f"mode={mode} TS={ts} vs cost wall; ≠ HCW entry reopen"
                        ),
                        "runner": "holding_horizon_cost_wall_stack_opt_htf",
                        "params": {
                            "mode_name": mode,
                            "base_sleeve": BASE_SLEEVE,
                            "base_time_stop_bars": base_ts,
                            "time_stop_bars": ts,
                            "tight_mult": TIGHT_MULT,
                            "wide_mult": WIDE_MULT,
                            "wall_floor_atr": WALL_FLOOR_ATR,
                            "cost_stress_mult": 1.5,
                            "rr_overlay": 2.0,
                            "atr_len": 14,
                            "stop_atr_mult": 2.0,
                            "forbid_hcw_entry_reopen": True,
                        },
                    }
                )
    assert len(books) == 24
    return books


def horizon_grid_summary() -> Dict[str, Any]:
    rows: List[Dict[str, Any]] = []
    for tf, base in (("H1", BASE_TS_H1), ("H4", BASE_TS_H4)):
        for mode in MODE_NAMES:
            rows.append(
                {
                    "tf": tf,
                    "mode": mode,
                    "base_ts": base,
                    "time_stop_bars": horizon_bars(base, mode),
                }
            )
    return {
        "family": FAMILY,
        "code": CODE,
        "base_sleeve": BASE_SLEEVE,
        "forbidden_entry_family": FORBIDDEN_ENTRY_FAMILY,
        "modes": list(MODE_NAMES),
        "grid": rows,
    }


__all__ = [
    "FAMILY",
    "CODE",
    "MODE_NAMES",
    "BASE_SLEEVE",
    "FORBIDDEN_ENTRY_FAMILY",
    "assert_holding_horizon_cost_wall_stack_opt_geometry",
    "declare_24_cell_books",
    "horizon_bars",
    "horizon_grid_summary",
    "wall_atr",
    "wall_normalized_horizon",
]
