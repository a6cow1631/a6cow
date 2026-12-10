"""CLI: pass-below sleeve stack HTF (session-order risk overlay)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.pass_below_sleeve_stack_htf_v1 import main  # noqa: E402


if __name__ == "__main__":
    summary = main()
    print(
        json.dumps(
            {
                "ok": True,
                "status": summary.get("status"),
                "primary_oos_day_rate": summary.get("primary_oos_day_rate"),
                "success_claim_3y_100x": summary.get("success_claim_3y_100x"),
                "ENABLE": summary.get("ENABLE"),
                "distance_zh": summary.get("distance_zh"),
                "next_family": summary.get("next_family"),
                "n_sleeves_ok": summary.get("n_sleeves_ok"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
