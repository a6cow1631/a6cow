"""
RESEARCH_ONLY — pass-below-sleeve-reweight-survivability-htf (SURV).

24 a priori books = weight_scheme × dd_scenario × sleeve_subset.
≠ new microstruct σ; ≠ ERS risk_fraction; ≠ OSSO corr gate; ≠ DPS path metrics only.
≠ PAUSE reopen; ≠ CTC/OTC/CTO OHLC micro-variants.
ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple

FAMILY = "pass-below-sleeve-reweight-survivability-htf"
CODE = "SURV"

# A priori axes (3 × 4 × 2 = 24).
WEIGHT_SCHEMES: Sequence[str] = ("NominalScale", "RecoveryBias", "ClaimableOnly")
DD_SCENARIOS: Sequence[str] = ("HistPath", "Shock20", "Shock30", "Shock40")
SLEEVE_SUBSETS: Sequence[str] = ("PtisrcOnly", "PtisrcPlusHhsoBase")

# Align B4 / design contract.
DEGRADE_START = 0.30
HARD = 0.40
MIN_SCALE = 0.50
CORR_MAX = 0.45
RECOVERY_STREAK = 3
SHOCK_FRAC = {"Shock20": 0.20, "Shock30": 0.30, "Shock40": 0.40}


def assert_pass_below_sleeve_reweight_survivability_geometry() -> None:
    if len(WEIGHT_SCHEMES) * len(DD_SCENARIOS) * len(SLEEVE_SUBSETS) != 24:
        raise RuntimeError("SURV must declare exactly 24 books")
    books = declare_24_cell_books()
    if len(books) != 24:
        raise RuntimeError("declare_24_cell_books length")
    ids = [b["cell_id"] for b in books]
    if len(set(ids)) != 24:
        raise RuntimeError("duplicate cell_id")
    for b in books:
        p = b["params"]
        if p.get("forbid_new_sigma") is not True:
            raise RuntimeError("forbid_new_sigma")
        if p.get("forbid_ers_risk_fraction_as_weight") is not True:
            raise RuntimeError("forbid ers collision")
        if float(p["hard"]) <= float(p["degrade_start"]):
            raise RuntimeError("hard must exceed degrade_start")
        if FAMILY == "holding-cost-wall-htf":
            raise RuntimeError("family collision")
    # Axes distinct
    if set(WEIGHT_SCHEMES) & set(DD_SCENARIOS):
        raise RuntimeError("scheme/scenario name collision")


def declare_24_cell_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for scheme in WEIGHT_SCHEMES:
        for scen in DD_SCENARIOS:
            for subset in SLEEVE_SUBSETS:
                cell = f"SURV-{scheme}-{scen}-{subset}"
                books.append(
                    {
                        "cell_id": cell,
                        "family": FAMILY,
                        "code": CODE,
                        "hypothesis": (
                            f"survivability sleeve reweight scheme={scheme} "
                            f"scenario={scen} subset={subset}; ≠ new σ; ≠ ERS; ≠ OSSO"
                        ),
                        "runner": "pass_below_sleeve_reweight_survivability_htf",
                        "params": {
                            "weight_scheme": scheme,
                            "dd_scenario": scen,
                            "sleeve_subset": subset,
                            "degrade_start": DEGRADE_START,
                            "hard": HARD,
                            "min_scale": MIN_SCALE,
                            "corr_max": CORR_MAX,
                            "recovery_streak": RECOVERY_STREAK,
                            "shock_frac": float(SHOCK_FRAC.get(scen, 0.0)),
                            "forbid_new_sigma": True,
                            "forbid_ers_risk_fraction_as_weight": True,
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
        "weight_schemes": list(WEIGHT_SCHEMES),
        "dd_scenarios": list(DD_SCENARIOS),
        "sleeve_subsets": list(SLEEVE_SUBSETS),
        "n_declared": 24,
        "profile": {
            "degrade_start": DEGRADE_START,
            "hard": HARD,
            "min_scale": MIN_SCALE,
            "corr_max": CORR_MAX,
            "recovery_streak": RECOVERY_STREAK,
        },
    }


__all__ = [
    "FAMILY",
    "CODE",
    "WEIGHT_SCHEMES",
    "DD_SCENARIOS",
    "SLEEVE_SUBSETS",
    "assert_pass_below_sleeve_reweight_survivability_geometry",
    "declare_24_cell_books",
    "grid_summary",
]
