"""CLI: impact-term-structure-abs-return-crosscorr HTF."""
from __future__ import annotations
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.impact_term_structure_abs_return_crosscorr_htf_v1 import main
if __name__ == "__main__":
    raise SystemExit(main())
