#!/usr/bin/env python3
"""Runner: Wave39 ultrashort U1→U2→U3 ($1000 / HFT-retail)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "lib"))

from a6research.wave39_ultrashort_v1 import main


if __name__ == "__main__":
    rollup = main()
    print(json.dumps({"ok": True, "rollup": rollup.get("families"), "PAUSE": rollup.get("ULTRASHORT_LINE_PAUSE"), "ENABLE": False}, ensure_ascii=False), flush=True)
