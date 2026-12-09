#!/usr/bin/env python3
"""Runner: Wave33 IS-stable / OOS-no-decay screen + stress/seal (AC-128)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave33_is_stable_v1 import main

if __name__ == "__main__":
    summary = main()
    h = summary.get("headline") or {}
    print(
        f"ok=true status={summary.get('status')} "
        f"success_claim={summary.get('success_claim')} "
        f"best_c15={h.get('best_c15_p50')} gap={h.get('best_gap')} "
        f"ENABLE=false"
    )
