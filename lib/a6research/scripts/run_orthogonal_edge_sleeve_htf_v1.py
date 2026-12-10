"""CLI: orthogonal-edge-sleeve HTF (admit low-corr IS-stable passers; restack)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.orthogonal_edge_sleeve_htf_v1 import main  # noqa: E402


if __name__ == "__main__":
    summary = main()
    print(
        json.dumps(
            {
                "ok": True,
                "status": summary.get("status"),
                "primary_scheme": summary.get("primary_scheme"),
                "primary_oos_day_rate": summary.get("primary_oos_day_rate"),
                "base_session_order_oos": summary.get("base_session_order_oos"),
                "n_admitted": summary.get("n_admitted"),
                "admitted_sleeve_ids": summary.get("admitted_sleeve_ids"),
                "success_claim_3y_100x": summary.get("success_claim_3y_100x"),
                "ENABLE": summary.get("ENABLE"),
                "distance_zh": summary.get("distance_zh"),
                "next_family": summary.get("next_family"),
                "corr_table": [
                    {
                        "sleeve_id": r.get("sleeve_id"),
                        "admitted": r.get("admitted"),
                        "abs_rho": (r.get("corr") or {}).get("abs_rho_used"),
                        "solo_oos": r.get("solo_oos_day_rate"),
                    }
                    for r in (summary.get("corr_table") or [])
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
