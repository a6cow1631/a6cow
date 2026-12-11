"""Generate PXO (PTIS×OVN) from PXE strats+screen."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# --- strats ---
st = (ROOT / "lib/a6research/feature_interaction_ptis_x_er_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
for a, b in [
    ("feature_interaction_ptis_x_er_htf", "feature_interaction_ptis_x_ovn_htf"),
    ("feature-interaction-ptis-x-er-htf", "feature-interaction-ptis-x-ovn-htf"),
    ("excess-reclaim", "overnight-inventory"),
    ("≠ PXU/UA; ≠ PXV/VI; ≠ PXA/ACCREJ; ≠ PXF/FVG; ≠ PXC; ≠ ops shells.",
     "≠ PXE/ER; ≠ PXU/UA; ≠ PXV/VI; ≠ PXA; ≠ ops shells."),
    ("PXE", "PXO"),
    ("PxeAgreeFade", "PxoAgreeFade"),
    ("PxeAgreeWith", "PxoAgreeWith"),
    ("PxeConflictFade", "PxoConflictFade"),
    ("pxe_side", "pxo_side"),
    ("er_side", "ovn_side"),
    ("er_params", "ovn_params"),
    ("er_trades", "ovn_trades"),
    (
        "from a6research.excess_reclaim_htf_strats_v1 import (\n"
        "    BIN_WIDTH_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    MIN_EXCESS_BINS,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    TOUCH_BAND_ATR,\n"
        "    bind_wave2_helpers as bind_er,\n"
        "    strat_excess_reclaim_htf,\n"
        ")",
        "from a6research.overnight_inventory_htf_strats_v1 import (\n"
        "    INV_THRESH_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    TOUCH_BAND_ATR,\n"
        "    bind_wave2_helpers as bind_ovn,\n"
        "    strat_overnight_inventory_htf,\n"
        ")",
    ),
    ("bind_er(w2)", "bind_ovn(w2)"),
    ("strat_excess_reclaim_htf", "strat_overnight_inventory_htf"),
    ('er_params["mode_name"] = "ExBoth"', 'ovn_params["mode_name"] = "InvBoth"'),
    ("FEATURE_INTERACTION_PTIS_X_ER_HTF", "FEATURE_INTERACTION_PTIS_X_OVN_HTF"),
    ("BIN_WIDTH_ATR", "INV_THRESH_ATR"),
    ("MIN_EXCESS_BINS", "READY_MIN_H1"),
]:
    st = st.replace(a, b)
# Fix __all__ leftovers carefully after bulk replace
out_st = ROOT / "lib/a6research/feature_interaction_ptis_x_ovn_htf_strats_v1.py"
out_st.write_text(st, encoding="utf-8")
print("wrote", out_st)

# --- v1 ---
text = (ROOT / "lib/a6research/feature_interaction_ptis_x_er_htf_v1.py").read_text(
    encoding="utf-8"
)
for a, b in [
    ("feature_interaction_ptis_x_er_htf", "feature_interaction_ptis_x_ovn_htf"),
    ("feature-interaction-ptis-x-er-htf", "feature-interaction-ptis-x-ovn-htf"),
    ("PTIS×ER", "PTIS×OVN"),
    ("PXE", "PXO"),
    ("PxeAgreeFade", "PxoAgreeFade"),
    ("PxeAgreeWith", "PxoAgreeWith"),
    ("PxeConflictFade", "PxoConflictFade"),
    ("pxe-", "pxo-"),
    ("H-PXE-", "H-PXO-"),
    ("THICK_EDGE_PXE", "THICK_EDGE_PXO"),
    ("THICK_EDGE_PXEHTF", "THICK_EDGE_PXOHTF"),
    ("≠ ER alone", "≠ OVN alone"),
]:
    text = text.replace(a, b)

# Import knobs: ER → OVN
text = text.replace(
    """from a6research.feature_interaction_ptis_x_ovn_htf_strats_v1 import (  # noqa: E402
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
    register_feature_interaction_ptis_x_ovn_htf_runners,
)""",
    """from a6research.feature_interaction_ptis_x_ovn_htf_strats_v1 import (  # noqa: E402
    CLIMAX_MULT,
    CODE,
    FADE_FRAC,
    FADE_MAX_H1,
    FADE_MAX_H4,
    FAMILY,
    INV_THRESH_ATR,
    LOOK_H1,
    LOOK_H4,
    MIN_DEV_ATR,
    MODE_NAMES,
    PERM_H_H1,
    PERM_H_H4,
    PTIS_WIN,
    PTISRC_WIN,
    READY_MIN_H1,
    READY_MIN_H4,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    TOUCH_BAND_ATR,
    assert_feature_interaction_ptis_x_ovn_geometry,
    register_feature_interaction_ptis_x_ovn_htf_runners,
)""",
)
# assert name if still er
text = text.replace(
    "assert_feature_interaction_ptis_x_er_geometry",
    "assert_feature_interaction_ptis_x_ovn_geometry",
)

text = re.sub(
    r'NEXT_FAMILY = "[^"]+"',
    'NEXT_FAMILY = "feature-interaction-ptis-x-smt-htf"',
    text,
    count=1,
)
text = re.sub(
    r"NEXT_FAMILY_NOTE = \(\n(?:.*\n)*?\)",
    (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after PXO (PTIS×OVN dual-feature, true-edge): "\n'
        '    "feature-interaction-ptis-x-smt-htf — PTIS×smt-divergence "\n'
        '    "(!= PXO/OVN; != PXE/ER; SMT had PASS_BELOW)."\n'
        ")"
    ),
    text,
    count=1,
)

# TF knobs: bin_width → inv_thresh / ready
text = text.replace('"bin_width_atr": BIN_WIDTH_ATR,', '"inv_thresh_atr": INV_THRESH_ATR,\n        "ready_min_bars": READY_MIN_H1,')
# H4 ready fix after first replace may have set READY_MIN_H1 twice — fix H4 block uniquely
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
        "min_dev_atr": MIN_DEV_ATR,
        "touch_band_atr": TOUCH_BAND_ATR,
        "inv_thresh_atr": INV_THRESH_ATR,
        "ready_min_bars": READY_MIN_H1,''',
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
        "min_dev_atr": MIN_DEV_ATR,
        "touch_band_atr": TOUCH_BAND_ATR,
        "inv_thresh_atr": INV_THRESH_ATR,
        "ready_min_bars": READY_MIN_H4,''',
)
text = text.replace(
    '"bin_width_atr": float(_tf["bin_width_atr"]),',
    '"inv_thresh_atr": float(_tf["inv_thresh_atr"]),\n                "ready_min_bars": int(_tf["ready_min_bars"]),',
)
text = text.replace(
    '"bin_width_atr": float(spec["bin_width_atr"]),',
    '"inv_thresh_atr": float(spec["inv_thresh_atr"]),\n                        "ready_min_bars": int(spec["ready_min_bars"]),',
)
text = text.replace(
    "f\"-I{int(spec['ptis_win'])}-D{spec['min_dev_atr']}\"",
    "f\"-I{int(spec['ptis_win'])}-T{spec['inv_thresh_atr']}\"",
)
# leftover BIN_WIDTH / MIN_EXCESS / bin_width
text = text.replace("BIN_WIDTH_ATR", "INV_THRESH_ATR")
text = text.replace("MIN_EXCESS_BINS", "READY_MIN_H1")
text = text.replace("bin_width_atr", "inv_thresh_atr")

out_v = ROOT / "lib/a6research/feature_interaction_ptis_x_ovn_htf_v1.py"
out_v.write_text(text, encoding="utf-8")
print("wrote", out_v)

cli = ROOT / "lib/a6research/scripts/run_feature_interaction_ptis_x_ovn_htf_v1.py"
cli.write_text(
    '''"""CLI: PTIS×OVN feature interaction (PXO) sealed 24-cell true screen."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.feature_interaction_ptis_x_ovn_htf_v1 import main

if __name__ == "__main__":
    summary = main()
    hit = bool((summary or {}).get("claimable_upgraded"))
    raise SystemExit(0 if hit else 1)
''',
    encoding="utf-8",
)
print("wrote", cli)
