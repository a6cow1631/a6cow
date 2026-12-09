#!/usr/bin/env python3
"""Runner: RESEARCH_ONLY explosive 40% MDD main-track calibration."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.explosive_40pct_maintrack_calibrate_v1 import main

if __name__ == "__main__":
    main()
