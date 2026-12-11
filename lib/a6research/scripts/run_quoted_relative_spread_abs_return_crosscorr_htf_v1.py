"""CLI: quoted-relative-spread-abs-return-crosscorr HTF (Q×|r|).

Sealed 24-cell requires local Exness M5 + wave pyc (BLOCKED_SELF_HOSTED on cloud).
"""
from __future__ import annotations
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.quoted_relative_spread_abs_return_crosscorr_htf_v1 import main
if __name__ == "__main__":
    raise SystemExit(main())
