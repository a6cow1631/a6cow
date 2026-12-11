"""Generate PXV screen module from PXF screen."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
text = (ROOT / "lib/a6research/feature_interaction_ptis_x_fvg_htf_v1.py").read_text(
    encoding="utf-8"
)
for a, b in [
    ("feature_interaction_ptis_x_fvg_htf", "feature_interaction_ptis_x_vi_htf"),
    ("feature-interaction-ptis-x-fvg-htf", "feature-interaction-ptis-x-vi-htf"),
    ("PTIS×FVG", "PTIS×VI"),
    ("PXF", "PXV"),
    ("PxfAgreeFade", "PxvAgreeFade"),
    ("PxfAgreeWith", "PxvAgreeWith"),
    ("PxfConflictFade", "PxvConflictFade"),
    ("pxf-", "pxv-"),
    ("H-PXF-", "H-PXV-"),
    ("THICK_EDGE_PXF", "THICK_EDGE_PXV"),
    ("THICK_EDGE_PXFHTF", "THICK_EDGE_PXVHTF"),
    (
        "assert_feature_interaction_ptis_x_fvg_geometry",
        "assert_feature_interaction_ptis_x_vi_geometry",
    ),
    ("MIN_GAP_ATR", "MIN_IMB_ATR"),
    ("min_gap_atr", "min_imb_atr"),
    ("≠ FVG alone", "≠ VI alone"),
]:
    text = text.replace(a, b)

text = re.sub(
    r'NEXT_FAMILY = "[^"]+"',
    'NEXT_FAMILY = "feature-interaction-ptis-x-ua-htf"',
    text,
    count=1,
)
text = re.sub(
    r"NEXT_FAMILY_NOTE = \(\n(?:.*\n)*?\)",
    (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after PXV (PTIS×VI dual-feature, true-edge): "\n'
        '    "feature-interaction-ptis-x-ua-htf — PTIS×unfinished-auction "\n'
        '    "(!= PXV/VI; != PXA; != PXF; CBS frozen no US30/USTEC M5; UA had PASS_BELOW)."\n'
        ")"
    ),
    text,
    count=1,
)

out = ROOT / "lib/a6research/feature_interaction_ptis_x_vi_htf_v1.py"
out.write_text(text, encoding="utf-8")
print("wrote", out, "bytes", out.stat().st_size)

cli = ROOT / "lib/a6research/scripts/run_feature_interaction_ptis_x_vi_htf_v1.py"
cli.write_text(
    '''"""CLI: PTIS×VI feature interaction (PXV) sealed 24-cell true screen."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.feature_interaction_ptis_x_vi_htf_v1 import main

if __name__ == "__main__":
    summary = main()
    hit = bool((summary or {}).get("claimable_upgraded"))
    raise SystemExit(0 if hit else 1)
''',
    encoding="utf-8",
)
print("wrote", cli)
