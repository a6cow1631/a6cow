"""
RESEARCH_ONLY — portfolio-risk-budget-allocator-htf (PRBA) — OPENED after EDSG.

24 books = cap_profile × ask_scheme × sleeve_universe.
≠ ERS scale-as-rate; ≠ RVB; ≠ OSSO corr gate; ≠ EDSG suppress.
ENABLE=false. Never mints/sums day-rates.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence

FAMILY = "portfolio-risk-budget-allocator-htf"
CODE = "PRBA"

CAP_PROFILES: Sequence[str] = ("Default", "TightCap", "WideCap")
ASK_SCHEMES: Sequence[str] = ("ClaimableHeavy", "EqualAsk", "ResearchTilt", "ProductMix")
SLEEVE_UNIVERSES: Sequence[str] = ("PtisrcSolo", "PtisrcPlusResearch")


def assert_portfolio_risk_budget_allocator_geometry() -> None:
    if len(CAP_PROFILES) * len(ASK_SCHEMES) * len(SLEEVE_UNIVERSES) != 24:
        raise RuntimeError("PRBA must declare 24")
    books = declare_24_cell_books()
    if len(books) != 24 or len({b["cell_id"] for b in books}) != 24:
        raise RuntimeError("book ids")
    for b in books:
        p = b["params"]
        if not p.get("forbid_day_rate_sum"):
            raise RuntimeError("forbid_day_rate_sum")
        if not p.get("forbid_scale_as_day_rate"):
            raise RuntimeError("forbid_scale_as_day_rate")
        if b["family"] in (
            "equity-risk-scale-htf",
            "regime-vol-budget-htf",
            "osso-soft-throttle-rename-htf",
        ):
            raise RuntimeError("family collision")


def _cap_knobs(name: str) -> Dict[str, float]:
    # n=2 requires max_sleeve_share ≥ 0.50 for feasible unit-sum; TightCap
    # tightens the diversity floor instead of an infeasible hard cap.
    if name == "TightCap":
        return {"max_sleeve_share": 0.50, "min_sleeve_share": 0.25}
    if name == "WideCap":
        return {"max_sleeve_share": 0.70, "min_sleeve_share": 0.05}
    return {"max_sleeve_share": 0.50, "min_sleeve_share": 0.10}


def declare_24_cell_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for cap in CAP_PROFILES:
        knobs = _cap_knobs(cap)
        for scheme in ASK_SCHEMES:
            for univ in SLEEVE_UNIVERSES:
                cell = f"PRBA-{cap}-{scheme}-{univ}"
                books.append(
                    {
                        "cell_id": cell,
                        "family": FAMILY,
                        "code": CODE,
                        "hypothesis": (
                            f"risk budget alloc cap={cap} ask={scheme} "
                            f"univ={univ}; ≠ ERS/RVB/OSSO day-rate mint"
                        ),
                        "runner": "portfolio_risk_budget_allocator_htf",
                        "params": {
                            "cap_profile": cap,
                            "ask_scheme": scheme,
                            "sleeve_universe": univ,
                            **knobs,
                            "forbid_day_rate_sum": True,
                            "forbid_scale_as_day_rate": True,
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
        "cap_profiles": list(CAP_PROFILES),
        "ask_schemes": list(ASK_SCHEMES),
        "sleeve_universes": list(SLEEVE_UNIVERSES),
        "n_declared": 24,
        "status": "PRBA_OPENED_AFTER_EDSG",
    }


__all__ = [
    "FAMILY",
    "CODE",
    "assert_portfolio_risk_budget_allocator_geometry",
    "declare_24_cell_books",
    "grid_summary",
]
