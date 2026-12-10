"""CLI: effective-tick HTF (Holden 2009 screen + ortho/AR stack lift)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.effective_tick_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
