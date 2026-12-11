"""
RESEARCH_ONLY — execution-cost-wall-adaptive-htf (ECWA).

24 books = profile × slip_tape × sleeve_subset.
≠ HCW entry CLEAR/FAIL reopen; ≠ HHSO time_stop overlay; ≠ day-rate mint.
ENABLE=false. cost×1.5 locked.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence

FAMILY = "execution-cost-wall-adaptive-htf"
CODE = "ECWA"

PROFILES: Sequence[str] = ("Default", "TightShrink", "WideAllow")
SLIP_TAPES: Sequence[str] = ("HistTape", "StressHiSlip", "StressLoSlip", "MixedRegime")
SLEEVE_SUBSETS: Sequence[str] = ("PtisrcOnly", "PtisrcPlusHhsoBase")


def assert_execution_cost_wall_adaptive_geometry() -> None:
    if len(PROFILES) * len(SLIP_TAPES) * len(SLEEVE_SUBSETS) != 24:
        raise RuntimeError("ECWA must declare 24")
    books = declare_24_cell_books()
    if len(books) != 24 or len({b["cell_id"] for b in books}) != 24:
        raise RuntimeError("book ids")
    for b in books:
        p = b["params"]
        if not p.get("forbid_hcw_entry_reopen"):
            raise RuntimeError("forbid_hcw_entry_reopen")
        if not p.get("forbid_hhso_time_stop_reopen"):
            raise RuntimeError("forbid_hhso_time_stop_reopen")
        if float(p.get("cost_mult", 0)) < 1.5 - 1e-12:
            raise RuntimeError("cost_mult>=1.5")
        if b["family"] in ("holding-cost-wall-htf", "holding-horizon-cost-wall-stack-opt"):
            raise RuntimeError("family collision")


def _profile_knobs(name: str) -> Dict[str, float]:
    if name == "TightShrink":
        return {
            "slip_widen_ratio": 1.10,
            "slip_tighten_ratio": 0.60,
            "min_participation": 0.20,
            "max_participation": 1.0,
        }
    if name == "WideAllow":
        return {
            "slip_widen_ratio": 1.40,
            "slip_tighten_ratio": 0.85,
            "min_participation": 0.30,
            "max_participation": 1.0,
        }
    return {
        "slip_widen_ratio": 1.25,
        "slip_tighten_ratio": 0.75,
        "min_participation": 0.25,
        "max_participation": 1.0,
    }


def declare_24_cell_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for prof in PROFILES:
        knobs = _profile_knobs(prof)
        for tape in SLIP_TAPES:
            for subset in SLEEVE_SUBSETS:
                cell = f"ECWA-{prof}-{tape}-{subset}"
                books.append(
                    {
                        "cell_id": cell,
                        "family": FAMILY,
                        "code": CODE,
                        "hypothesis": (
                            f"post-entry participation adapt profile={prof} "
                            f"tape={tape} subset={subset}; ≠ HCW entry; ≠ HHSO TS"
                        ),
                        "runner": "execution_cost_wall_adaptive_htf",
                        "params": {
                            "profile_name": prof,
                            "slip_tape": tape,
                            "sleeve_subset": subset,
                            "cost_mult": 1.5,
                            "wall_atr_floor": 0.15,
                            **knobs,
                            "forbid_hcw_entry_reopen": True,
                            "forbid_hhso_time_stop_reopen": True,
                            "forbid_day_rate_mint": True,
                        },
                    }
                )
    assert len(books) == 24
    return books


def grid_summary() -> Dict[str, Any]:
    return {
        "family": FAMILY,
        "code": CODE,
        "profiles": list(PROFILES),
        "slip_tapes": list(SLIP_TAPES),
        "sleeve_subsets": list(SLEEVE_SUBSETS),
        "n_declared": 24,
    }


__all__ = [
    "FAMILY",
    "CODE",
    "assert_execution_cost_wall_adaptive_geometry",
    "declare_24_cell_books",
    "grid_summary",
]
