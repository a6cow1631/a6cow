"""
RESEARCH_ONLY — cockroach-equity-band-transition-s0-s1-htf (CEBT) — OPENED after PRBA.

24 books = hysteresis_profile × equity_path × seed_mode.
≠ 1k ERS ladder; ≠ PRBA shares; ≠ instantaneous stage_band_label alone.
ENABLE=false. Never mints day-rate.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence

FAMILY = "cockroach-equity-band-transition-s0-s1-htf"
CODE = "CEBT"

HYSTERESIS_PROFILES: Sequence[str] = ("Default", "TightBuf", "WideBuf")
EQUITY_PATHS: Sequence[str] = ("ClimbS0toS1", "DropS1toS0", "OscillateBand", "FlatS0")
SEED_MODES: Sequence[str] = ("PreS0Seed1k", "StartS0")


def assert_cockroach_equity_band_transition_geometry() -> None:
    if len(HYSTERESIS_PROFILES) * len(EQUITY_PATHS) * len(SEED_MODES) != 24:
        raise RuntimeError("CEBT must declare 24")
    books = declare_24_cell_books()
    if len(books) != 24 or len({b["cell_id"] for b in books}) != 24:
        raise RuntimeError("book ids")
    for b in books:
        p = b["params"]
        if not p.get("forbid_enable"):
            raise RuntimeError("forbid_enable")
        if not p.get("forbid_day_rate_mint"):
            raise RuntimeError("forbid_day_rate_mint")
        if b["family"] in (
            "cockroach-1k-symmetric-scale-ers",
            "equity-risk-scale-htf",
        ):
            raise RuntimeError("family collision")


def _buf_knobs(name: str) -> Dict[str, float]:
    if name == "TightBuf":
        return {"enter_s1_buffer": 0.01, "exit_s1_buffer": 0.01}
    if name == "WideBuf":
        return {"enter_s1_buffer": 0.05, "exit_s1_buffer": 0.05}
    return {"enter_s1_buffer": 0.02, "exit_s1_buffer": 0.02}


def declare_24_cell_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for prof in HYSTERESIS_PROFILES:
        knobs = _buf_knobs(prof)
        for path in EQUITY_PATHS:
            for seed in SEED_MODES:
                cell = f"CEBT-{prof}-{path}-{seed}"
                books.append(
                    {
                        "cell_id": cell,
                        "family": FAMILY,
                        "code": CODE,
                        "hypothesis": (
                            f"S0↔S1 hysteresis profile={prof} path={path} "
                            f"seed={seed}; ≠ 1k ERS ladder; dry-run only"
                        ),
                        "runner": "cockroach_equity_band_transition_htf",
                        "params": {
                            "hysteresis_profile": prof,
                            "equity_path": path,
                            "seed_mode": seed,
                            **knobs,
                            "forbid_enable": True,
                            "forbid_allow_send": True,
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
        "hysteresis_profiles": list(HYSTERESIS_PROFILES),
        "equity_paths": list(EQUITY_PATHS),
        "seed_modes": list(SEED_MODES),
        "n_declared": 24,
        "status": "CEBT_OPENED_AFTER_PRBA",
    }


__all__ = [
    "FAMILY",
    "CODE",
    "assert_cockroach_equity_band_transition_geometry",
    "declare_24_cell_books",
    "grid_summary",
]
