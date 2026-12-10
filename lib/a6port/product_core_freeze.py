"""Product M5 core freeze — W33 EUR/XAU/XAG deliverable list (no new edge families).

Loads research/product/product_core_freeze_2026_12_10.json and validates red lines.
ENABLE stays false. Expectation ≠ guarantee.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

REPO = Path(__file__).resolve().parents[2]
FREEZE_PATH = REPO / "research" / "product" / "product_core_freeze_2026_12_10.json"

REQUIRED_SYMBOLS = ("EURUSD", "XAUUSD", "XAGUSD")
REQUIRED_CELLS = {
    "EURUSD": "EURUSD-K0p50-TS72-SS1p25-RR2p000-AF0p50",
    "XAUUSD": "XAUUSD-K0p00-TS72-SS1p00-RR2p500-AFNA",
    "XAGUSD": "XAGUSD-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5",
}


def load_freeze(path: Path = FREEZE_PATH) -> Dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"product core freeze missing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def deliverable_core_rows(doc: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
    doc = doc or load_freeze()
    return list(doc.get("deliverable_core") or [])


def validate_freeze(doc: Dict[str, Any] | None = None) -> Tuple[bool, List[str]]:
    """Return (ok, errors). Fail closed on red-line drift."""
    doc = doc or load_freeze()
    errors: List[str] = []

    if doc.get("ENABLE") is not False:
        errors.append("ENABLE must be false")
    if doc.get("AllowSend") is not False:
        errors.append("AllowSend must be false")
    if doc.get("success_claim_daily_profit") is not False:
        errors.append("success_claim_daily_profit must be false")
    if doc.get("no_new_edge_families") is not True:
        errors.append("no_new_edge_families must be true")
    if doc.get("oil_mass") != 0:
        errors.append("oil_mass must be 0")
    if float(doc.get("production_mdd_hard", -1)) != 0.08:
        errors.append("production_mdd_hard must be 0.08")
    if float(doc.get("research_mdd_hard_sim_only", -1)) != 0.40:
        errors.append("research_mdd_hard_sim_only must be 0.40")
    if doc.get("timeframe") != "M5":
        errors.append("timeframe must be M5")

    rows = deliverable_core_rows(doc)
    if len(rows) != 3:
        errors.append(f"deliverable_core must have exactly 3 lines, got {len(rows)}")

    by_sym = {r.get("symbol"): r for r in rows}
    for sym in REQUIRED_SYMBOLS:
        if sym not in by_sym:
            errors.append(f"missing product symbol {sym}")
            continue
        cell = by_sym[sym].get("cell_id")
        if cell != REQUIRED_CELLS[sym]:
            errors.append(f"{sym} cell_id drift: {cell!r} != {REQUIRED_CELLS[sym]!r}")

    # Forbidden symbols must not sneak into deliverable core.
    forbidden = {"USTEC", "US30", "USOIL", "XTIUSD"}
    for r in rows:
        if r.get("symbol") in forbidden:
            errors.append(f"forbidden symbol in core: {r.get('symbol')}")

    return (len(errors) == 0, errors)


def freeze_summary(doc: Dict[str, Any] | None = None) -> Dict[str, Any]:
    doc = doc or load_freeze()
    ok, errors = validate_freeze(doc)
    return {
        "claim_id": doc.get("claim_id"),
        "status": doc.get("status"),
        "ok": ok,
        "errors": errors,
        "symbols": [r["symbol"] for r in deliverable_core_rows(doc)],
        "cell_ids": [r["cell_id"] for r in deliverable_core_rows(doc)],
        "ENABLE": False,
        "AllowSend": False,
        "no_new_edge_families": True,
        "edge_lift_pause": bool(doc.get("edge_lift_pause", True)),
        "sealed_smooth_daily_rate": (doc.get("portfolio") or {}).get(
            "sealed_smooth_daily_rate"
        ),
        "honest_ceiling_p50_c15_usd": (doc.get("portfolio") or {}).get(
            "honest_ceiling_p50_c15_usd"
        ),
    }
