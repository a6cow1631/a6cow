"""
RESEARCH_ONLY — drawdown-path-survivability-htf (DPS) 24-scenario books.

MetricFocus × DD scenario × sleeve subset = 24.
≠ SURV weights; ≠ peak MDD only; ≠ new σ; ≠ PAUSE reopen.
ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence

FAMILY = "drawdown-path-survivability-htf"
CODE = "DPS"

METRIC_FOCI: Sequence[str] = ("MaxMddCap", "TuWCap", "RecoveryHalfLife")
DD_SCENARIOS: Sequence[str] = ("HistPath", "Shock20", "Shock30", "Shock40")
SLEEVE_SUBSETS: Sequence[str] = ("PtisrcOnly", "PtisrcPlusHhsoBase")

# A priori caps (research 40% hard aligned; not production 8%).
MAX_MDD_CAP = 0.40
TUW_FRAC_CAP = 0.55  # longest_tuw / n_days
RECOVERY_MEDIAN_CAP = 40  # days
SHOCK_FRAC = {"Shock20": 0.20, "Shock30": 0.30, "Shock40": 0.40}


def assert_drawdown_path_survivability_geometry() -> None:
    if len(METRIC_FOCI) * len(DD_SCENARIOS) * len(SLEEVE_SUBSETS) != 24:
        raise RuntimeError("DPS must declare 24")
    books = declare_24_cell_books()
    if len(books) != 24 or len({b["cell_id"] for b in books}) != 24:
        raise RuntimeError("book ids")
    for b in books:
        if not b["params"].get("forbid_new_sigma"):
            raise RuntimeError("forbid_new_sigma")
        if b["family"] == "pass-below-sleeve-reweight-survivability-htf":
            raise RuntimeError("must not equal SURV family id")


def declare_24_cell_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for focus in METRIC_FOCI:
        for scen in DD_SCENARIOS:
            for subset in SLEEVE_SUBSETS:
                cell = f"DPS-{focus}-{scen}-{subset}"
                books.append(
                    {
                        "cell_id": cell,
                        "family": FAMILY,
                        "code": CODE,
                        "hypothesis": (
                            f"drawdown path metrics focus={focus} scenario={scen} "
                            f"subset={subset}; ≠ SURV weights; ≠ peak MDD only"
                        ),
                        "runner": "drawdown_path_survivability_htf",
                        "params": {
                            "metric_focus": focus,
                            "dd_scenario": scen,
                            "sleeve_subset": subset,
                            "max_mdd_cap": MAX_MDD_CAP,
                            "tuw_frac_cap": TUW_FRAC_CAP,
                            "recovery_median_cap": RECOVERY_MEDIAN_CAP,
                            "shock_frac": float(SHOCK_FRAC.get(scen, 0.0)),
                            "forbid_new_sigma": True,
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
        "metric_foci": list(METRIC_FOCI),
        "dd_scenarios": list(DD_SCENARIOS),
        "sleeve_subsets": list(SLEEVE_SUBSETS),
        "n_declared": 24,
        "caps": {
            "max_mdd_cap": MAX_MDD_CAP,
            "tuw_frac_cap": TUW_FRAC_CAP,
            "recovery_median_cap": RECOVERY_MEDIAN_CAP,
        },
    }


__all__ = [
    "FAMILY",
    "CODE",
    "assert_drawdown_path_survivability_geometry",
    "declare_24_cell_books",
    "grid_summary",
]
