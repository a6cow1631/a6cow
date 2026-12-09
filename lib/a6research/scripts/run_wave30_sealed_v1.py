#!/usr/bin/env python3
"""Runner: Wave30 sealed-style calendar holdout + G-PORT-spirit check."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave30_sealed_v1 import main

if __name__ == "__main__":
    out = main()
    print(f"ok=true out={out} ENABLE=false")
