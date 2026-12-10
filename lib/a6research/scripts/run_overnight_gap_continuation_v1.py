#!/usr/bin/env python3
"""Runner: overnight/weekend gap continuation HTF IS-stable scan."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.overnight_gap_continuation_v1 import main

if __name__ == "__main__":
    summary = main()
    h = summary.get("headline") or {}
    print(
        f"ok=true status={summary.get('status')} "
        f"sleeve_pass={summary.get('sleeve_is_stable_pass')} "
        f"seal_c_candidate={summary.get('seal_c_candidate')} "
        f"edge_lift_pause={summary.get('edge_lift_pause')} "
        f"success_claim={summary.get('success_claim')} "
        f"n_pass={h.get('n_pass')}/{h.get('n_scanned')} "
        f"ENABLE=false"
    )
