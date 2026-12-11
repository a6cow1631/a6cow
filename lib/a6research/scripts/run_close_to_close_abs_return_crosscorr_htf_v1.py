"""CLI: close-to-close-abs-return-crosscorr HTF (ctc σ × |r|).

Sealed 24-cell requires local Exness M5 + wave pyc (BLOCKED_SELF_HOSTED on cloud).
"""
from __future__ import annotations
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.close_to_close_abs_return_crosscorr_htf_v1 import main
if __name__ == "__main__":
    summary = main()
    hit = bool((summary or {}).get("success_claim_3y_100x"))
    raise SystemExit(0 if hit else 1)