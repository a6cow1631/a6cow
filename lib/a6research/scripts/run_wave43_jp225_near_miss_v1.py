#!/usr/bin/env python3
"""Runner: Wave43 JP225 U1 near-miss sealed neighborhood."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave43_jp225_near_miss_v1 import main

if __name__ == "__main__":
    payload = main()
    print(
        f"ok=true n_pass={payload.get('n_pass_calib_primary')} "
        f"flag={payload.get('ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST')} "
        f"success_claim={payload.get('success_claim')} ENABLE=false"
    )
