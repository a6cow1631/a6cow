"""CLI: EHL (edge-half-life-monitor) sealed 24-cell diagnostic."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.edge_half_life_monitor_htf_v1 import main

if __name__ == "__main__":
    summary = main()
    hit = bool((summary or {}).get("success_claim_3y_100x"))
    raise SystemExit(0 if hit else 1)
