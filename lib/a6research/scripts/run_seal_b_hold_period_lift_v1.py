#!/usr/bin/env python3
"""Runner: Seal B same-source hold-period lift (W33 product core TF ladder)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.seal_b_hold_period_lift_v1 import main

if __name__ == "__main__":
    summary = main()
    h = summary.get("headline") or {}
    print(
        f"ok=true status={summary.get('status')} "
        f"edge_lift_pass={summary.get('edge_lift_pass')} "
        f"success_claim={summary.get('success_claim')} "
        f"n_lift={h.get('n_symbol_lift_pass')}/{h.get('n_symbols')} "
        f"ENABLE=false"
    )
