"""One-shot generator: PXC screen → PXF screen."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
src = (ROOT / "lib/a6research/feature_interaction_ptis_x_ctc_htf_v1.py").read_text(
    encoding="utf-8"
)
text = src
for a, b in [
    ("feature_interaction_ptis_x_ctc_htf", "feature_interaction_ptis_x_fvg_htf"),
    ("feature-interaction-ptis-x-ctc-htf", "feature-interaction-ptis-x-fvg-htf"),
    ("PTIS×CTC", "PTIS×FVG"),
    ("PXC", "PXF"),
    ("PxcAgreeFade", "PxfAgreeFade"),
    ("PxcAgreeWith", "PxfAgreeWith"),
    ("PxcConflictFade", "PxfConflictFade"),
    ("pxc-", "pxf-"),
    ("H-PXC-", "H-PXF-"),
    ("THICK_EDGE_PXC", "THICK_EDGE_PXF"),
    ("THICK_EDGE_PXCHTF", "THICK_EDGE_PXFHTF"),
]:
    text = text.replace(a, b)

# Import block: CTCRC_WIN → FILL_MAX + MIN_GAP
text = text.replace(
    """from a6research.feature_interaction_ptis_x_fvg_htf_strats_v1 import (  # noqa: E402
    CLIMAX_MULT,
    CODE,
    CTCRC_WIN,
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
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    assert_feature_interaction_ptis_x_fvg_geometry,
    register_feature_interaction_ptis_x_fvg_htf_runners,
)""",
    """from a6research.feature_interaction_ptis_x_fvg_htf_strats_v1 import (  # noqa: E402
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
    assert_feature_interaction_ptis_x_fvg_geometry,
    register_feature_interaction_ptis_x_fvg_htf_runners,
)""",
)

text = text.replace(
    '''NEXT_FAMILY = "feature-interaction-ptis-x-fvg-htf"
NEXT_FAMILY_NOTE = (
    "Next after PXF (PTIS×FVG dual-feature, true-edge): "
    "feature-interaction-ptis-x-fvg-htf — PTIS×FVG interaction "
    "(!= PXF/CTC; != ops shells; FVG had PASS_BELOW; no PAUSE reopen)."
)''',
    '''NEXT_FAMILY = "feature-interaction-ptis-x-accrej-htf"
NEXT_FAMILY_NOTE = (
    "Next after PXF (PTIS×FVG dual-feature, true-edge): "
    "feature-interaction-ptis-x-accrej-htf — PTIS×acceptance-rejection "
    "(!= PXF/FVG; != PXC/CTC; != ops shells; ACCREJ had PASS_BELOW)."
)''',
)

# ctcrc_win → fill_max in TF_SPECS / SPECS
text = text.replace('"ctcrc_win": CTCRC_WIN,', '"fill_max": FILL_MAX_H1,')
# second TF block still has FILL_MAX_H1 from above — fix H4 by unique context
text = text.replace(
    '''        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "look": LOOK_H4,
        "fade_max": FADE_MAX_H4,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "ptisrc_win": PTISRC_WIN,
        "ptis_win": PTIS_WIN,
        "perm_h": PERM_H_H4,
        "fill_max": FILL_MAX_H1,''',
    '''        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "look": LOOK_H4,
        "fade_max": FADE_MAX_H4,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "ptisrc_win": PTISRC_WIN,
        "ptis_win": PTIS_WIN,
        "perm_h": PERM_H_H4,
        "fill_max": FILL_MAX_H4,''',
)
text = text.replace('"ctcrc_win": int(_tf["ctcrc_win"]),', '"fill_max": int(_tf["fill_max"]),')
text = text.replace(
    '"ctcrc_win": int(spec["ctcrc_win"]),',
    '"fill_max": int(spec["fill_max"]),\n                        "min_gap_atr": float(MIN_GAP_ATR),',
)
text = text.replace(
    "f\"-I{int(spec['ptis_win'])}-C{int(spec['ctcrc_win'])}\"",
    "f\"-I{int(spec['ptis_win'])}-G{int(spec['fill_max'])}\"",
)
# leftover ctcrc after partial replaces
text = text.replace("ctcrc_win", "fill_max")
text = text.replace("≠ CTCRC alone", "≠ FVG alone")
text = text.replace("MIN_GAP_ATR),", "MIN_GAP_ATR),")  # noop

out = ROOT / "lib/a6research/feature_interaction_ptis_x_fvg_htf_v1.py"
out.write_text(text, encoding="utf-8")
print("wrote", out, "bytes", out.stat().st_size)
