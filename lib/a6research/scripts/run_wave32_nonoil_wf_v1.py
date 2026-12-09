#!/usr/bin/env python3
"""Runner: Wave32 non-USOIL true-bar new-family coarse WF (AC-127)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave32_nonoil_wf_v1 import main

if __name__ == "__main__":
    handoff = main()
    n = handoff.get("n_passers", 0)
    print(f"ok=true nonoil_passers={n} status={handoff.get('non_oil_edge_status')} ENABLE=false")
