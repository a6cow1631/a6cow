"""CLI: regime-vol-budget HTF (vol/regime risk budget on sleeve-stack)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.regime_vol_budget_htf_v1 import main  # noqa: E402


if __name__ == "__main__":
    summary = main()
    print(
        json.dumps(
            {
                "ok": True,
                "status": summary.get("status"),
                "primary_scheme": summary.get("primary_scheme"),
                "primary_oos_day_rate": summary.get("primary_oos_day_rate"),
                "success_claim_3y_100x": summary.get("success_claim_3y_100x"),
                "ENABLE": summary.get("ENABLE"),
                "distance_zh": summary.get("distance_zh"),
                "next_family": summary.get("next_family"),
                "scheme_table": summary.get("scheme_table"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
