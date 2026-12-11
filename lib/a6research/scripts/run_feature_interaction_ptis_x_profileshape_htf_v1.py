"""CLI: PTIS×PROFILESHAPE feature interaction (P2X) sealed 24-cell true screen."""
from __future__ import annotations
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.feature_interaction_ptis_x_profileshape_htf_v1 import main
if __name__ == "__main__":
    summary = main()
    hit = bool((summary or {}).get("claimable_upgraded"))
    raise SystemExit(0 if hit else 1)
