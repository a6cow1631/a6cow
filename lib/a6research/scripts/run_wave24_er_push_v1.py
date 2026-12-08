#!/usr/bin/env python3
"""Runner: Wave24 E_R push calibration + 40% pack fold-in (AC-117)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave24_er_push_v1 import main

if __name__ == "__main__":
    out = main()
    print(f"ok=true out={out} ENABLE=false")
