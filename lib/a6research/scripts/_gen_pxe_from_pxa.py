"""Generate PXE screen module from PXA screen (ACCREJ-style knobs → ER knobs)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
text = (ROOT / "lib/a6research/feature_interaction_ptis_x_accrej_htf_v1.py").read_text(
    encoding="utf-8"
)
for a, b in [
    ("feature_interaction_ptis_x_accrej_htf", "feature_interaction_ptis_x_er_htf"),
    ("feature-interaction-ptis-x-accrej-htf", "feature-interaction-ptis-x-er-htf"),
    ("PTIS×ACCREJ", "PTIS×ER"),
    ("PXA", "PXE"),
    ("PxaAgreeReject", "PxeAgreeFade"),
    ("PxaAgreeAccept", "PxeAgreeWith"),
    ("PxaConflictFade", "PxeConflictFade"),
    ("pxa-", "pxe-"),
    ("H-PXA-", "H-PXE-"),
    ("THICK_EDGE_PXA", "THICK_EDGE_PXE"),
    ("THICK_EDGE_PXAHTF", "THICK_EDGE_PXEHTF"),
    ("≠ ACCREJ alone", "≠ ER alone"),
    (
        "assert_feature_interaction_ptis_x_accrej_geometry",
        "assert_feature_interaction_ptis_x_er_geometry",
    ),
]:
    text = text.replace(a, b)

# Import block: ACCREJ knobs → ER knobs
text = text.replace(
    """from a6research.feature_interaction_ptis_x_er_htf_strats_v1 import (  # noqa: E402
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
    assert_feature_interaction_ptis_x_er_geometry,
    register_feature_interaction_ptis_x_er_htf_runners,
)""",
    """from a6research.feature_interaction_ptis_x_er_htf_strats_v1 import (  # noqa: E402
    BIN_WIDTH_ATR,
    CLIMAX_MULT,
    CODE,
    FADE_FRAC,
    FADE_MAX_H1,
    FADE_MAX_H4,
    FAMILY,
    LOOK_H1,
    LOOK_H4,
    MIN_DEV_ATR,
    MIN_EXCESS_BINS,
    MODE_NAMES,
    PERM_H_H1,
    PERM_H_H4,
    PTIS_WIN,
    PTISRC_WIN,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    TOUCH_BAND_ATR,
    assert_feature_interaction_ptis_x_er_geometry,
    register_feature_interaction_ptis_x_er_htf_runners,
)""",
)

text = re.sub(
    r'NEXT_FAMILY = "[^"]+"',
    'NEXT_FAMILY = "feature-interaction-ptis-x-ovn-htf"',
    text,
    count=1,
)
text = re.sub(
    r"NEXT_FAMILY_NOTE = \(\n(?:.*\n)*?\)",
    (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after PXE (PTIS×ER dual-feature, true-edge): "\n'
        '    "feature-interaction-ptis-x-ovn-htf — PTIS×overnight-inventory "\n'
        '    "(!= PXE/ER; != PXU; != PXV; OVN had PASS_BELOW)."\n'
        ")"
    ),
    text,
    count=1,
)

# TF_SPECS knobs
text = text.replace(
    '"accept_min_bars": ACCEPT_MIN_H1,\n        "ready_min_bars": READY_MIN_H1,\n        "ext_min_atr": EXT_MIN_ATR,',
    '"min_dev_atr": MIN_DEV_ATR,\n        "touch_band_atr": TOUCH_BAND_ATR,\n        "bin_width_atr": BIN_WIDTH_ATR,',
)
text = text.replace(
    '"accept_min_bars": ACCEPT_MIN_H4,\n        "ready_min_bars": READY_MIN_H4,\n        "ext_min_atr": EXT_MIN_ATR,',
    '"min_dev_atr": MIN_DEV_ATR,\n        "touch_band_atr": TOUCH_BAND_ATR,\n        "bin_width_atr": BIN_WIDTH_ATR,',
)
text = text.replace(
    '"accept_min_bars": int(_tf["accept_min_bars"]),\n                "ready_min_bars": int(_tf["ready_min_bars"]),\n                "ext_min_atr": float(_tf["ext_min_atr"]),',
    '"min_dev_atr": float(_tf["min_dev_atr"]),\n                "touch_band_atr": float(_tf["touch_band_atr"]),\n                "bin_width_atr": float(_tf["bin_width_atr"]),',
)
text = text.replace(
    '"accept_min_bars": int(spec["accept_min_bars"]),\n                        "ready_min_bars": int(spec["ready_min_bars"]),\n                        "ext_min_atr": float(spec["ext_min_atr"]),',
    '"min_dev_atr": float(spec["min_dev_atr"]),\n                        "touch_band_atr": float(spec["touch_band_atr"]),\n                        "bin_width_atr": float(spec["bin_width_atr"]),',
)
text = text.replace(
    "f\"-I{int(spec['ptis_win'])}-A{int(spec['accept_min_bars'])}\"",
    "f\"-I{int(spec['ptis_win'])}-D{spec['min_dev_atr']}\"",
)
text = text.replace(
    "+ int(spec[\"accept_min_bars\"]) + int(spec[\"ready_min_bars\"])",
    "+ 8",
)
# leftover accept/ready in materialize
text = text.replace(
    '"accept_min_bars": int(spec["accept_min_bars"]),\n                        "ready_min_bars": int(spec["ready_min_bars"]),\n                        "ext_min_atr": float(spec["ext_min_atr"]),',
    '"min_dev_atr": float(spec["min_dev_atr"]),\n                        "touch_band_atr": float(spec["touch_band_atr"]),\n                        "bin_width_atr": float(spec["bin_width_atr"]),',
)
# any remaining accept_min / ready / ext
for a, b in [
    ("accept_min_bars", "min_dev_atr"),
    ("ready_min_bars", "touch_band_atr"),
    ("ext_min_atr", "bin_width_atr"),
    ("ACCEPT_MIN_H1", "MIN_DEV_ATR"),
    ("ACCEPT_MIN_H4", "MIN_DEV_ATR"),
    ("READY_MIN_H1", "TOUCH_BAND_ATR"),
    ("READY_MIN_H4", "TOUCH_BAND_ATR"),
    ("EXT_MIN_ATR", "BIN_WIDTH_ATR"),
]:
    text = text.replace(a, b)

out = ROOT / "lib/a6research/feature_interaction_ptis_x_er_htf_v1.py"
out.write_text(text, encoding="utf-8")
print("wrote", out)

cli = ROOT / "lib/a6research/scripts/run_feature_interaction_ptis_x_er_htf_v1.py"
cli.write_text(
    '''"""CLI: PTIS×ER feature interaction (PXE) sealed 24-cell true screen."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.feature_interaction_ptis_x_er_htf_v1 import main

if __name__ == "__main__":
    summary = main()
    hit = bool((summary or {}).get("claimable_upgraded"))
    raise SystemExit(0 if hit else 1)
''',
    encoding="utf-8",
)
print("wrote", cli)
