"""CLI: realized-kurtosis-crush HTF (screen + ortho stack lift)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.realized_kurtosis_crush_htf_v1 import main  # noqa: E402


if __name__ == "__main__":
    summary = main()
    print(
        json.dumps(
            {
                "ok": True,
                "status": summary.get("status"),
                "primary_scheme": summary.get("primary_scheme"),
                "primary_oos_day_rate": summary.get("primary_oos_day_rate"),
                "base_ortho_session_order_oos": summary.get(
                    "base_ortho_session_order_oos"
                ),
                "lift_vs_base_oos": summary.get("lift_vs_base_oos"),
                "n_pass": (summary.get("headline") or {}).get("n_pass"),
                "n_scanned": (summary.get("headline") or {}).get("n_scanned"),
                "n_stack_admitted": (summary.get("headline") or {}).get(
                    "n_stack_admitted"
                ),
                "admitted_sleeve_ids": summary.get("admitted_sleeve_ids"),
                "best_solo_passer_oos": summary.get("best_solo_passer_oos"),
                "success_claim_3y_100x": summary.get("success_claim_3y_100x"),
                "ENABLE": summary.get("ENABLE"),
                "distance_zh": summary.get("distance_zh"),
                "next_family": summary.get("next_family"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
