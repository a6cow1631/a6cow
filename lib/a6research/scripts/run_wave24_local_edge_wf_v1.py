#!/usr/bin/env python3
"""Runner: Wave24 local edge coarse WF on live bars (AC-117)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave24_local_edge_wf_v1 import main

if __name__ == "__main__":
    handoff = main()
    n = handoff.get("summary", {}).get("n_passers", 0)
    print(f"ok=true passers={n} ENABLE=false success_claim_ready={n >= 1}")
