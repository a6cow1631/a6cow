"""CLI: holding-horizon cost-wall stack-opt HTF.

Sealed 24-cell requires local Exness M5 + wave runtime.
Cloud: geometry + BLOCKED_SELF_HOSTED only (no fake screen).
"""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.holding_horizon_cost_wall_stack_opt_htf_v1 import main

if __name__ == "__main__":
    summary = main()
    hit = bool((summary or {}).get("success_claim_3y_100x"))
    raise SystemExit(0 if hit else 1)
