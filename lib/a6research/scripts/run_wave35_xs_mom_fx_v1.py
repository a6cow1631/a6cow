#!/usr/bin/env python3
"""Runner: Wave35 E3 FX daily cross-sectional momentum IS-stable scan (true bar)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave35_xs_mom_fx_v1 import main

if __name__ == "__main__":
    summary = main()
    h = summary.get("headline") or {}
    stop = summary.get("family_stop") or {}
    print(
        f"ok=true status={summary.get('status')} "
        f"success_claim={summary.get('success_claim')} "
        f"FAMILY_EXHAUSTED={stop.get('FAMILY_EXHAUSTED')} "
        f"RESEARCH_LINE_PAUSE={stop.get('RESEARCH_LINE_PAUSE')} "
        f"n_pass={h.get('n_pass')} n_scanned={h.get('n_scanned')} "
        f"oil_mass=0 ENABLE=false"
    )
