"""CLI: multi-lag PTIS×r HTF (lag≥2).

Sealed 24-cell requires local Exness M5 + wave runtime.
Cloud: geometry + BLOCKED_SELF_HOSTED only (no fake screen).
"""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.multi_lag_ptis_return_crosscorr_htf_v1 import main

if __name__ == "__main__":
    summary = main()
    # Exit 0 only on true 0.61 hit; blocked scaffold exits 1 (not a success claim).
    hit = bool((summary or {}).get("success_claim_3y_100x"))
    raise SystemExit(0 if hit else 1)
