"""
RESEARCH_ONLY — feature-interaction-ptis-x-fvg-htf (PXF) — OPENED after PXC exhaust.

Dual-feature PTIS×FVG interaction sleeve. ≠ PXC (CTC); ≠ ops shells; ≠ PAUSE.
24 books declared; ENABLE=false; never mint/sum day-rates.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence

FAMILY = "feature-interaction-ptis-x-fvg-htf"
CODE = "PXF"

MODES: Sequence[str] = ("PxfAgreeFade", "PxfAgreeWith", "PxfConflictFade")
SYMBOLS: Sequence[str] = ("EURUSD", "GBPUSD", "XAUUSD", "XAGUSD")
TFS: Sequence[str] = ("H1", "H4")


def assert_feature_interaction_ptis_x_fvg_geometry() -> None:
    if len(MODES) * len(SYMBOLS) * len(TFS) != 24:
        raise RuntimeError("PXF must declare 24")
    books = declare_24_cell_books()
    if len(books) != 24 or len({b["cell_id"] for b in books}) != 24:
        raise RuntimeError("book ids")
    for b in books:
        if b["family"] in (
            "feature-interaction-ptis-x-ctc-htf",
            "fvg-imbalance-fill-htf",
            "perm-temp-impact-share-return-crosscorr-htf",
        ):
            raise RuntimeError("family collision")


def declare_24_cell_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for sym in SYMBOLS:
        for tf in TFS:
            for mode in MODES:
                cell = f"{sym}-PXFHTF-{tf}-{mode}"
                books.append(
                    {
                        "cell_id": cell,
                        "family": FAMILY,
                        "code": CODE,
                        "symbol": sym,
                        "timeframe": tf,
                        "mode": mode,
                        "hypothesis": (
                            f"{sym} {tf} PTIS×FVG interaction mode={mode}; "
                            "≠ PXC/CTC; ≠ ops shells; ≠ PAUSE"
                        ),
                        "runner": "feature_interaction_ptis_x_fvg_htf",
                        "params": {
                            "mode_name": mode,
                            "symbol": sym,
                            "timeframe": tf,
                            "forbid_day_rate_sum": True,
                            "forbid_ops_shell": True,
                        },
                    }
                )
    assert len(books) == 24
    return books


def grid_summary() -> Dict[str, Any]:
    return {
        "family": FAMILY,
        "code": CODE,
        "modes": list(MODES),
        "symbols": list(SYMBOLS),
        "timeframes": list(TFS),
        "n_declared": 24,
        "status": "PXF_OPENED_AFTER_PXC_EXHAUSTED",
    }


__all__ = [
    "FAMILY",
    "CODE",
    "assert_feature_interaction_ptis_x_fvg_geometry",
    "declare_24_cell_books",
    "grid_summary",
]
