"""
RESEARCH_ONLY — edge-decay-staleness-gate-htf (EDSG) — OPENED after ECWA seal.

24 books = profile × hl_model × sleeve_subset.
≠ calendar PAUSE reopen; ≠ EHL diagnostic-only; ≠ ECWA fills.
ENABLE=false. Never mints day-rate from suppress.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence

FAMILY = "edge-decay-staleness-gate-htf"
CODE = "EDSG"

PROFILES: Sequence[str] = ("Default", "Strict", "Loose")
HL_MODELS: Sequence[str] = ("ExpDecay", "LinearSlope", "SignPersist", "PeakEnvelope")
SLEEVE_SUBSETS: Sequence[str] = ("PtisrcOnly", "PtisrcPlusHhsoBase")


def assert_edge_decay_staleness_gate_geometry() -> None:
    if len(PROFILES) * len(HL_MODELS) * len(SLEEVE_SUBSETS) != 24:
        raise RuntimeError("EDSG must declare 24")
    books = declare_24_cell_books()
    if len(books) != 24 or len({b["cell_id"] for b in books}) != 24:
        raise RuntimeError("book ids")
    for b in books:
        p = b["params"]
        if not p.get("forbid_calendar_seasonality_entry"):
            raise RuntimeError("forbid_calendar_seasonality_entry")
        if not p.get("forbid_day_rate_mint"):
            raise RuntimeError("forbid_day_rate_mint")
        if b["family"] in (
            "thick-edge-calendar-pause",
            "edge-decay-calendar-gate-htf",
            "execution-cost-wall-adaptive-htf",
        ):
            raise RuntimeError("family collision")


def _profile_knobs(name: str) -> Dict[str, float]:
    if name == "Strict":
        return {"half_life_warn_days": 14.0, "half_life_suppress_days": 28.0}
    if name == "Loose":
        return {"half_life_warn_days": 30.0, "half_life_suppress_days": 60.0}
    return {"half_life_warn_days": 21.0, "half_life_suppress_days": 42.0}


def declare_24_cell_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for prof in PROFILES:
        knobs = _profile_knobs(prof)
        for model in HL_MODELS:
            for subset in SLEEVE_SUBSETS:
                cell = f"EDSG-{prof}-{model}-{subset}"
                books.append(
                    {
                        "cell_id": cell,
                        "family": FAMILY,
                        "code": CODE,
                        "hypothesis": (
                            f"actionable staleness gate profile={prof} "
                            f"model={model} subset={subset}; ≠ calendar PAUSE"
                        ),
                        "runner": "edge_decay_staleness_gate_htf",
                        "params": {
                            "profile_name": prof,
                            "hl_model": model,
                            "sleeve_subset": subset,
                            "window": 60,
                            **knobs,
                            "min_obs": 8,
                            "forbid_calendar_seasonality_entry": True,
                            "forbid_thick_edge_calendar_pause_reopen": True,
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
        "hl_models": list(HL_MODELS),
        "sleeve_subsets": list(SLEEVE_SUBSETS),
        "n_declared": 24,
        "status": "EDSG_OPENED_AFTER_ECWA",
    }


__all__ = [
    "FAMILY",
    "CODE",
    "assert_edge_decay_staleness_gate_geometry",
    "declare_24_cell_books",
    "grid_summary",
]
