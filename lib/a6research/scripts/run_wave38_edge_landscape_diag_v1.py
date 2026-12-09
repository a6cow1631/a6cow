#!/usr/bin/env python3
"""Runner: Wave38 Family L edge-landscape-diag (true bar)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "lib"))

from a6research.wave38_edge_landscape_diag_v1 import main


if __name__ == "__main__":
    summary = main()
    print(
        json.dumps(
            {
                "ok": True,
                "status": summary.get("status"),
                "success_claim": summary.get("success_claim"),
                "FAMILY_EXHAUSTED": (summary.get("family_stop") or {}).get("FAMILY_EXHAUSTED"),
                "n_pass_new": (summary.get("screens") or {}).get("n_pass_new"),
                "n_scanned": (summary.get("screens") or {}).get("n_scanned"),
                "oil_mass": summary.get("oil_mass"),
                "ENABLE": summary.get("ENABLE"),
            },
            ensure_ascii=False,
        ),
        flush=True,
    )
