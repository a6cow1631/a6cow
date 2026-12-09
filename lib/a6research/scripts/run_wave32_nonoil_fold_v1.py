#!/usr/bin/env python3
"""Runner: Wave32 fold non-oil passers + joint stress/seal retest (AC-127)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave32_nonoil_fold_v1 import main

if __name__ == "__main__":
    summary = main()
    print(
        f"ok=true status={summary.get('status')} "
        f"success_claim={summary.get('success_claim')} ENABLE=false"
    )
