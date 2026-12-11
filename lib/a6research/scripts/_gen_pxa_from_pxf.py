"""Generate PXA screen module from PXF screen."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
text = (ROOT / "lib/a6research/feature_interaction_ptis_x_fvg_htf_v1.py").read_text(
    encoding="utf-8"
)
for a, b in [
    ("feature_interaction_ptis_x_fvg_htf", "feature_interaction_ptis_x_accrej_htf"),
    ("feature-interaction-ptis-x-fvg-htf", "feature-interaction-ptis-x-accrej-htf"),
    ("PTIS×FVG", "PTIS×ACCREJ"),
    ("PXF", "PXA"),
    ("PxfAgreeFade", "PxaAgreeReject"),
    ("PxfAgreeWith", "PxaAgreeAccept"),
    ("PxfConflictFade", "PxaConflictFade"),
    ("pxf-", "pxa-"),
    ("H-PXF-", "H-PXA-"),
    ("THICK_EDGE_PXF", "THICK_EDGE_PXA"),
    ("THICK_EDGE_PXFHTF", "THICK_EDGE_PXAHTF"),
]:
    text = text.replace(a, b)

# Imports: drop FILL/MIN_GAP; add ACCREJ knobs
text = text.replace(
    """from a6research.feature_interaction_ptis_x_accrej_htf_strats_v1 import (  # noqa: E402
    CLIMAX_MULT,
    CODE,
    FADE_FRAC,
    FADE_MAX_H1,
    FADE_MAX_H4,
    FAMILY,
    FILL_MAX_H1,
    FILL_MAX_H4,
    LOOK_H1,
    LOOK_H4,
    MIN_GAP_ATR,
    MODE_NAMES,
    PERM_H_H1,
    PERM_H_H4,
    PTIS_WIN,
    PTISRC_WIN,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    assert_feature_interaction_ptis_x_accrej_geometry,
    register_feature_interaction_ptis_x_accrej_htf_runners,
)""",
    """from a6research.feature_interaction_ptis_x_accrej_htf_strats_v1 import (  # noqa: E402
    ACCEPT_MIN_H1,
    ACCEPT_MIN_H4,
    CLIMAX_MULT,
    CODE,
    EXT_MIN_ATR,
    FADE_FRAC,
    FADE_MAX_H1,
    FADE_MAX_H4,
    FAMILY,
    LOOK_H1,
    LOOK_H4,
    MODE_NAMES,
    PERM_H_H1,
    PERM_H_H4,
    PTIS_WIN,
    PTISRC_WIN,
    READY_MIN_H1,
    READY_MIN_H4,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    assert_feature_interaction_ptis_x_accrej_geometry,
    register_feature_interaction_ptis_x_accrej_htf_runners,
)""",
)

text = text.replace(
    '''NEXT_FAMILY = "feature-interaction-ptis-x-accrej-htf"
NEXT_FAMILY_NOTE = (
    "Next after PXA (PTIS×ACCREJ dual-feature, true-edge): "
    "feature-interaction-ptis-x-accrej-htf — PTIS×acceptance-rejection "
    "(!= PXA/FVG; != PXC/CTC; != ops shells; ACCREJ had PASS_BELOW)."
)''',
    '''NEXT_FAMILY = "feature-interaction-ptis-x-cbs-htf"
NEXT_FAMILY_NOTE = (
    "Next after PXA (PTIS×ACCREJ dual-feature, true-edge): "
    "feature-interaction-ptis-x-cbs-htf — PTIS×cross-beta-shock "
    "(!= PXA/ACCREJ; != PXF/FVG; != PXC; != ops shells; CBS had PASS_BELOW)."
)''',
)

# TF fill_max → accept/ready/ext
text = text.replace('"fill_max": FILL_MAX_H1,', '"accept_min_bars": ACCEPT_MIN_H1,\n        "ready_min_bars": READY_MIN_H1,\n        "ext_min_atr": EXT_MIN_ATR,')
text = text.replace('"fill_max": FILL_MAX_H4,', '"accept_min_bars": ACCEPT_MIN_H4,\n        "ready_min_bars": READY_MIN_H4,\n        "ext_min_atr": EXT_MIN_ATR,')
text = text.replace(
    '"fill_max": int(_tf["fill_max"]),',
    '"accept_min_bars": int(_tf["accept_min_bars"]),\n                "ready_min_bars": int(_tf["ready_min_bars"]),\n                "ext_min_atr": float(_tf["ext_min_atr"]),',
)
text = text.replace(
    '"fill_max": int(spec["fill_max"]),\n                        "min_gap_atr": float(MIN_GAP_ATR),',
    '"accept_min_bars": int(spec["accept_min_bars"]),\n                        "ready_min_bars": int(spec["ready_min_bars"]),\n                        "ext_min_atr": float(spec["ext_min_atr"]),',
)
text = text.replace(
    "f\"-I{int(spec['ptis_win'])}-G{int(spec['fill_max'])}\"",
    "f\"-I{int(spec['ptis_win'])}-A{int(spec['accept_min_bars'])}\"",
)
text = text.replace("+ int(spec[\"fill_max\"])", "+ int(spec[\"accept_min_bars\"]) + int(spec[\"ready_min_bars\"])")
text = text.replace("≠ FVG alone", "≠ ACCREJ alone")
# leftover fill_max / MIN_GAP
text = text.replace("min_gap_atr", "ext_min_atr")
text = text.replace("MIN_GAP_ATR", "EXT_MIN_ATR")
text = text.replace("fill_max", "accept_min_bars")

out = ROOT / "lib/a6research/feature_interaction_ptis_x_accrej_htf_v1.py"
out.write_text(text, encoding="utf-8")
print("wrote", out)
