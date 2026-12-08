#!/usr/bin/env python3
"""Runner: Wave25 new-family coarse WF on live/cached bars (AC-118)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave25_local_alpha_wf_v1 import main

if __name__ == "__main__":
    handoff = main()
    n = handoff.get("summary", {}).get("n_new_family_passers", 0)
    print(f"ok=true new_family_passers={n} ENABLE=false")
