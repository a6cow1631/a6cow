#!/usr/bin/env python3
"""Runner: Wave36 Family E session-orb-htf H1/H4 IS-stable scan (true bar)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave35_session_orb_htf_v1 import main

if __name__ == "__main__":
    summary = main()
    h = summary.get("headline") or {}
    print(
        f"ok=true status={summary.get('status')} "
        f"success_claim={summary.get('success_claim')} "
        f"FAMILY_EXHAUSTED={(summary.get('family_stop') or {}).get('FAMILY_EXHAUSTED')} "
        f"n_pass={h.get('n_pass')} n_scanned={h.get('n_scanned')} "
        f"oil_mass=0 ENABLE=false"
    )
