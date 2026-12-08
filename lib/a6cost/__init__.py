"""a6cost — live cost params import boundary.

Authority file: exness_cost_params_v1.json (sibling).
Thin package surface only. ENABLE / AllowSend stay false.
G6 CLOSED ≠ ENABLE.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PACKAGE_DIR = Path(__file__).resolve().parent
LIVE_PARAMS_PATH = PACKAGE_DIR / "exness_cost_params_v1.json"
LIVE_PARAMS_SHA_PATH = PACKAGE_DIR / "exness_cost_params_v1.json.sha256"

ENABLE = False
ALLOW_SEND = False
CLAIM_ID = "A6COST-IMPORT-BOUNDARY"
PACKAGE_KIND = "IMPORT_BOUNDARY"

__all__ = [
    "ALLOW_SEND",
    "CLAIM_ID",
    "ENABLE",
    "LIVE_PARAMS_PATH",
    "LIVE_PARAMS_SHA_PATH",
    "PACKAGE_DIR",
    "PACKAGE_KIND",
    "gate_status",
    "live_params_path",
    "live_params_sha256",
    "load_live_params",
]


def live_params_path() -> Path:
    return LIVE_PARAMS_PATH


def live_params_sha256() -> str | None:
    if LIVE_PARAMS_SHA_PATH.is_file():
        text = LIVE_PARAMS_SHA_PATH.read_text(encoding="utf-8").strip().split()[0]
        return text or None
    if not LIVE_PARAMS_PATH.is_file():
        return None
    return hashlib.sha256(LIVE_PARAMS_PATH.read_bytes()).hexdigest()


def load_live_params() -> dict[str, Any]:
    if not LIVE_PARAMS_PATH.is_file():
        raise FileNotFoundError(
            f"LIVE_COST_MISSING: {LIVE_PARAMS_PATH} — not inventing pins"
        )
    return json.loads(LIVE_PARAMS_PATH.read_text(encoding="utf-8"))


def gate_status() -> dict[str, Any]:
    """Read-only gate surface. Never sets ENABLE / AllowSend true."""
    present = LIVE_PARAMS_PATH.is_file()
    g6 = "UNKNOWN"
    closable = None
    release_tag = None
    if present:
        data = load_live_params()
        release_tag = data.get("release_status")
        prov = data.get("provenance") or {}
        closed = prov.get("g6_closed") or {}
        closable_apply = prov.get("g6_closable_apply") or {}
        if closed.get("G6"):
            g6 = closed["G6"]
            closable = closed.get("closable")
        elif closable_apply.get("G6"):
            g6 = closable_apply["G6"]
            closable = closable_apply.get("closable")
    return {
        "claim_id": CLAIM_ID,
        "package_kind": PACKAGE_KIND,
        "live_params_present": present,
        "live_params_path": str(LIVE_PARAMS_PATH),
        "live_params_sha256": live_params_sha256(),
        "release_status": release_tag,
        "G6": g6,
        "closable": closable,
        "ENABLE": False,
        "AllowSend": False,
        "note": (
            "Import boundary only. G6 CLOSED does not ENABLE. "
            "No trade path. No invented pins."
        ),
    }
