"""Generate PXU (PTIS×UA) screen from PXV screen + strats skeleton from PXV strats."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# --- strats ---
st = (ROOT / "lib/a6research/feature_interaction_ptis_x_vi_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
for a, b in [
    ("feature_interaction_ptis_x_vi_htf", "feature_interaction_ptis_x_ua_htf"),
    ("feature-interaction-ptis-x-vi-htf", "feature-interaction-ptis-x-ua-htf"),
    ("Volume-Imbalance body-gap fill", "Unfinished-Auction wick fill"),
    ("≠ PXA/ACCREJ; ≠ PXF/FVG; ≠ PXC/CTC; ≠ CBS (factor bars absent); ≠ ops shells.",
     "≠ PXV/VI; ≠ PXA/ACCREJ; ≠ PXF/FVG; ≠ PXC/CTC; ≠ CBS; ≠ ops shells."),
    ("PXV", "PXU"),
    ("PxvAgreeFade", "PxuAgreeFade"),
    ("PxvAgreeWith", "PxuAgreeWith"),
    ("PxvConflictFade", "PxuConflictFade"),
    ("pxv_side", "pxu_side"),
    ("vi_fill_side", "ua_fill_side"),
    ("vi_side", "ua_side"),
    (
        "from a6research.volume_imbalance_htf_strats_v1 import (\n"
        "    FILL_MAX_H1,\n"
        "    FILL_MAX_H4,\n"
        "    MIN_IMB_ATR,\n"
        "    detect_volume_imbalance,\n"
        "    touches_imb_zone,\n"
        ")",
        "from a6research.unfinished_auction_htf_strats_v1 import (\n"
        "    FILL_MAX_H1,\n"
        "    FILL_MAX_H4,\n"
        "    MIN_WICK_ATR,\n"
        "    detect_unfinished_auction,\n"
        "    touches_auc_zone,\n"
        ")",
    ),
    ("MIN_IMB_ATR", "MIN_WICK_ATR"),
    ("min_imb_atr", "min_wick_atr"),
    ("min_imb", "min_wick"),
    ("detect_volume_imbalance", "detect_unfinished_auction"),
    ("touches_imb_zone", "touches_auc_zone"),
    ("FEATURE_INTERACTION_PTIS_X_VI_HTF", "FEATURE_INTERACTION_PTIS_X_UA_HTF"),
    ("CBS skipped: US30/USTEC sealed M5 absent on disk",
     "After PXV; CBS still frozen; UA had PASS_BELOW"),
]:
    st = st.replace(a, b)

# Fix detect call signature: UA needs OHLC of setup bar
st = st.replace(
    """                    impulse, zlo, zhi = detect_unfinished_auction(
                        float(close[prior]),
                        float(open_[setup]),
                        a_setup,
                        min_wick,
                    )""",
    """                    impulse, zlo, zhi = detect_unfinished_auction(
                        float(open_[setup]),
                        float(high[setup]),
                        float(low[setup]),
                        float(close[setup]),
                        a_setup,
                        min_wick,
                    )""",
)
# pending no longer needs prior for detection; keep setup as form_i
out_st = ROOT / "lib/a6research/feature_interaction_ptis_x_ua_htf_strats_v1.py"
out_st.write_text(st, encoding="utf-8")
print("wrote", out_st)

# --- v1 screen ---
text = (ROOT / "lib/a6research/feature_interaction_ptis_x_vi_htf_v1.py").read_text(
    encoding="utf-8"
)
for a, b in [
    ("feature_interaction_ptis_x_vi_htf", "feature_interaction_ptis_x_ua_htf"),
    ("feature-interaction-ptis-x-vi-htf", "feature-interaction-ptis-x-ua-htf"),
    ("PTIS×VI", "PTIS×UA"),
    ("PXV", "PXU"),
    ("PxvAgreeFade", "PxuAgreeFade"),
    ("PxvAgreeWith", "PxuAgreeWith"),
    ("PxvConflictFade", "PxuConflictFade"),
    ("pxv-", "pxu-"),
    ("H-PXV-", "H-PXU-"),
    ("THICK_EDGE_PXV", "THICK_EDGE_PXU"),
    ("THICK_EDGE_PXVHTF", "THICK_EDGE_PXUHTF"),
    ("MIN_IMB_ATR", "MIN_WICK_ATR"),
    ("min_imb_atr", "min_wick_atr"),
    ("≠ VI alone", "≠ UA alone"),
]:
    text = text.replace(a, b)

text = re.sub(
    r'NEXT_FAMILY = "[^"]+"',
    'NEXT_FAMILY = "feature-interaction-ptis-x-er-htf"',
    text,
    count=1,
)
text = re.sub(
    r"NEXT_FAMILY_NOTE = \(\n(?:.*\n)*?\)",
    (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after PXU (PTIS×UA dual-feature, true-edge): "\n'
        '    "feature-interaction-ptis-x-er-htf — PTIS×excess-reclaim "\n'
        '    "(!= PXU/UA; != PXV/VI; != PXA; ER had PASS_BELOW)."\n'
        ")"
    ),
    text,
    count=1,
)

out_v = ROOT / "lib/a6research/feature_interaction_ptis_x_ua_htf_v1.py"
out_v.write_text(text, encoding="utf-8")
print("wrote", out_v)

cli = ROOT / "lib/a6research/scripts/run_feature_interaction_ptis_x_ua_htf_v1.py"
cli.write_text(
    '''"""CLI: PTIS×UA feature interaction (PXU) sealed 24-cell true screen."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.feature_interaction_ptis_x_ua_htf_v1 import main

if __name__ == "__main__":
    summary = main()
    hit = bool((summary or {}).get("claimable_upgraded"))
    raise SystemExit(0 if hit else 1)
''',
    encoding="utf-8",
)
print("wrote", cli)
