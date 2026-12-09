#!/usr/bin/env python3
"""Runner: Wave32 second-pass near-miss non-oil WF."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave32_second_pass_near_miss_v1 import main

if __name__ == "__main__":
    payload = main()
    print(f"ok=true second_pass_passers={payload.get('n_passers')} ENABLE=false")
