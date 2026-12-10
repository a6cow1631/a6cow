#!/usr/bin/env python3
"""Runner: RESEARCH_ONLY Wave23 durable E_R push scaffold (AC-116)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.wave23_er_push_v1 import main

if __name__ == "__main__":
    main()
