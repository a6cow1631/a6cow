"""
RESEARCH_ONLY — edge-half-life-monitor-htf (EHL).

Diagnostic half-life of sleeve edge on committed trades.
≠ day-rate mint; ≠ calendar PAUSE reopen; ≠ SURV/DPS.
24 books = window × model × sleeve_subset (4×3×2).
ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence

FAMILY = "edge-half-life-monitor-htf"
CODE = "EHL"

WINDOWS: Sequence[int] = (20, 40, 60, 80)
MODELS: Sequence[str] = ("ExpDecay", "LinearSlope", "SignPersist")
SLEEVE_SUBSETS: Sequence[str] = ("PtisrcOnly", "PtisrcPlusHhsoBase")


def assert_edge_half_life_monitor_geometry() -> None:
    n = len(WINDOWS) * len(MODELS) * len(SLEEVE_SUBSETS)
    if n != 24:
        raise RuntimeError(f"EHL must declare 24 got {n}")
    books = declare_24_cell_books()
    if len(books) != 24:
        raise RuntimeError("books")
    for b in books:
        if not b["params"].get("forbid_day_rate_mint"):
            raise RuntimeError("forbid_day_rate_mint")
        if b["family"] in (
            "pass-below-sleeve-reweight-survivability-htf",
            "drawdown-path-survivability-htf",
        ):
            raise RuntimeError("family collision")


def declare_24_cell_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for win in WINDOWS:
        for model in MODELS:
            for subset in SLEEVE_SUBSETS:
                cell = f"EHL-W{win}-{model}-{subset}"
                books.append(
                    {
                        "cell_id": cell,
                        "family": FAMILY,
                        "code": CODE,
                        "hypothesis": (
                            f"edge half-life diagnostic win={win} model={model} "
                            f"subset={subset}; ≠ mint day-rate; ≠ calendar gate"
                        ),
                        "runner": "edge_half_life_monitor_htf",
                        "params": {
                            "window": int(win),
                            "model": model,
                            "sleeve_subset": subset,
                            "forbid_day_rate_mint": True,
                            "forbid_calendar_pause_reopen": True,
                        },
                    }
                )
    assert len(books) == 24
    return books


__all__ = [
    "FAMILY",
    "CODE",
    "assert_edge_half_life_monitor_geometry",
    "declare_24_cell_books",
]
