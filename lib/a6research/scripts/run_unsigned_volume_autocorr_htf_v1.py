"""CLI: unsigned-volume-autocorr HTF (lag-1 unsigned-vol autocorr + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.unsigned_volume_autocorr_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
