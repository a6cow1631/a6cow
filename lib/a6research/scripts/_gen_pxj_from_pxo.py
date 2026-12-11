"""Generate PXJ (PTIS×Judas) from PXO strats+screen."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

st = (ROOT / "lib/a6research/feature_interaction_ptis_x_ovn_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
for a, b in [
    ("feature_interaction_ptis_x_ovn_htf", "feature_interaction_ptis_x_judas_htf"),
    ("feature-interaction-ptis-x-ovn-htf", "feature-interaction-ptis-x-judas-htf"),
    ("overnight-inventory", "judas-swing"),
    ("≠ PXE/ER; ≠ PXU/UA; ≠ PXV/VI; ≠ PXA; ≠ ops shells.",
     "≠ PXS/SMT; ≠ PXO/OVN; ≠ PXE/ER; ≠ ops shells."),
    ("PXO", "PXJ"),
    ("PxoAgreeFade", "PxjAgreeFade"),
    ("PxoAgreeWith", "PxjAgreeWith"),
    ("PxoConflictFade", "PxjConflictFade"),
    ("pxo_side", "pxj_side"),
    ("ovn_side", "judas_side"),
    ("ovn_params", "judas_params"),
    ("ovn_trades", "judas_trades"),
    (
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
        "from a6research.judas_swing_htf_strats_v1 import (\n"
        "    MIN_ASIA_BARS_H1,\n"
        "    MIN_ASIA_BARS_H4,\n"
        "    RECLAIM_MAX_H1,\n"
        "    RECLAIM_MAX_H4,\n"
        "    bind_wave2_helpers as bind_judas,\n"
        "    strat_judas_swing_htf,\n"
        ")",
    ),
    ("bind_ovn(w2)", "bind_judas(w2)"),
    ("strat_overnight_inventory_htf", "strat_judas_swing_htf"),
    ('judas_params["mode_name"] = "InvBoth"', 'judas_params["mode_name"] = "JudasBoth"'),
    ("FEATURE_INTERACTION_PTIS_X_OVN_HTF", "FEATURE_INTERACTION_PTIS_X_JUDAS_HTF"),
    ("assert_feature_interaction_ptis_x_ovn_geometry",
     "assert_feature_interaction_ptis_x_judas_geometry"),
]:
    st = st.replace(a, b)

old_all = '''__all__ = [
    "FAMILY",
    "CODE",
    "MODE_NAMES",
    "LOOK_H1",
    "LOOK_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "MIN_DEV_ATR",
    "TOUCH_BAND_ATR",
    "INV_THRESH_ATR",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "CLIMAX_MULT",
    "FADE_FRAC",
    "PERM_H_H1",
    "PERM_H_H4",
    "PTIS_WIN",
    "PTISRC_WIN",
    "assert_feature_interaction_ptis_x_judas_geometry",
    "declare_24_cell_books",
    "grid_summary",
    "bind_wave2_helpers",
    "pxj_side",
    "register_feature_interaction_ptis_x_judas_htf_runners",
    "strat_feature_interaction_ptis_x_judas_htf",
]
'''
new_all = '''__all__ = [
    "FAMILY",
    "CODE",
    "MODE_NAMES",
    "LOOK_H1",
    "LOOK_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "CLIMAX_MULT",
    "FADE_FRAC",
    "PERM_H_H1",
    "PERM_H_H4",
    "PTIS_WIN",
    "PTISRC_WIN",
    "RECLAIM_MAX_H1",
    "RECLAIM_MAX_H4",
    "MIN_ASIA_BARS_H1",
    "MIN_ASIA_BARS_H4",
    "assert_feature_interaction_ptis_x_judas_geometry",
    "declare_24_cell_books",
    "grid_summary",
    "bind_wave2_helpers",
    "pxj_side",
    "register_feature_interaction_ptis_x_judas_htf_runners",
    "strat_feature_interaction_ptis_x_judas_htf",
]
'''
if old_all not in st:
    raise SystemExit("strats __all__ not found after rename")
st = st.replace(old_all, new_all)
out_st = ROOT / "lib/a6research/feature_interaction_ptis_x_judas_htf_strats_v1.py"
out_st.write_text(st, encoding="utf-8")
print("wrote", out_st)

text = (ROOT / "lib/a6research/feature_interaction_ptis_x_ovn_htf_v1.py").read_text(
    encoding="utf-8"
)
for a, b in [
    ("feature_interaction_ptis_x_ovn_htf", "feature_interaction_ptis_x_judas_htf"),
    ("feature-interaction-ptis-x-ovn-htf", "feature-interaction-ptis-x-judas-htf"),
    ("PTIS×OVN", "PTIS×Judas"),
    ("PXO", "PXJ"),
    ("PxoAgreeFade", "PxjAgreeFade"),
    ("PxoAgreeWith", "PxjAgreeWith"),
    ("PxoConflictFade", "PxjConflictFade"),
    ("pxo-", "pxj-"),
    ("THICK_EDGE_PXO", "THICK_EDGE_PXJ"),
    ("THICK_EDGE_PXOHTF", "THICK_EDGE_PXJHTF"),
    ("≠ OVN alone", "≠ Judas alone"),
    ("assert_feature_interaction_ptis_x_ovn_geometry",
     "assert_feature_interaction_ptis_x_judas_geometry"),
]:
    text = text.replace(a, b)

text = text.replace(
    """from a6research.feature_interaction_ptis_x_judas_htf_strats_v1 import (  # noqa: E402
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
    assert_feature_interaction_ptis_x_judas_geometry,
    register_feature_interaction_ptis_x_judas_htf_runners,
)""",
    """from a6research.feature_interaction_ptis_x_judas_htf_strats_v1 import (  # noqa: E402
    CLIMAX_MULT,
    CODE,
    FADE_FRAC,
    FADE_MAX_H1,
    FADE_MAX_H4,
    FAMILY,
    LOOK_H1,
    LOOK_H4,
    MIN_ASIA_BARS_H1,
    MIN_ASIA_BARS_H4,
    MODE_NAMES,
    PERM_H_H1,
    PERM_H_H4,
    PTIS_WIN,
    PTISRC_WIN,
    RECLAIM_MAX_H1,
    RECLAIM_MAX_H4,
    assert_feature_interaction_ptis_x_judas_geometry,
    register_feature_interaction_ptis_x_judas_htf_runners,
)""",
)

text = re.sub(
    r'NEXT_FAMILY = "[^"]+"',
    'NEXT_FAMILY = "feature-interaction-ptis-x-silver-htf"',
    text,
    count=1,
)
text = re.sub(
    r"NEXT_FAMILY_NOTE = \(\n(?:.*\n)*?\)",
    (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after PXJ (PTIS×Judas dual-feature, true-edge): "\n'
        '    "feature-interaction-ptis-x-silver-htf — PTIS×silver-bullet "\n'
        '    "(!= PXJ/Judas; != PXS/SMT; silver follows Judas queue)."\n'
        ")"
    ),
    text,
    count=1,
)

old_tf_h1 = """        "retest_max": RETEST_MAX_H1,
        "look": LOOK_H1,
        "fade_max": FADE_MAX_H1,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "ptisrc_win": PTISRC_WIN,
        "ptis_win": PTIS_WIN,
        "perm_h": PERM_H_H1,
        "min_dev_atr": MIN_DEV_ATR,
        "touch_band_atr": TOUCH_BAND_ATR,
        "inv_thresh_atr": INV_THRESH_ATR,
        "ready_min_bars": READY_MIN_H1,
        "modes": list(MODE_NAMES),"""
new_tf_h1 = """        "look": LOOK_H1,
        "fade_max": FADE_MAX_H1,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "ptisrc_win": PTISRC_WIN,
        "ptis_win": PTIS_WIN,
        "perm_h": PERM_H_H1,
        "reclaim_max": RECLAIM_MAX_H1,
        "min_asia_bars": MIN_ASIA_BARS_H1,
        "modes": list(MODE_NAMES),"""
old_tf_h4 = """        "retest_max": RETEST_MAX_H4,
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
        "ready_min_bars": READY_MIN_H4,
        "modes": list(MODE_NAMES),"""
new_tf_h4 = """        "look": LOOK_H4,
        "fade_max": FADE_MAX_H4,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "ptisrc_win": PTISRC_WIN,
        "ptis_win": PTIS_WIN,
        "perm_h": PERM_H_H4,
        "reclaim_max": RECLAIM_MAX_H4,
        "min_asia_bars": MIN_ASIA_BARS_H4,
        "modes": list(MODE_NAMES),"""
if old_tf_h1 not in text or old_tf_h4 not in text:
    raise SystemExit("TF_SPECS not found")
text = text.replace(old_tf_h1, new_tf_h1).replace(old_tf_h4, new_tf_h4)

old_spec = """                "retest_max": int(_tf["retest_max"]),
                "look": int(_tf["look"]),
                "fade_max": int(_tf["fade_max"]),
                "climax_mult": float(_tf["climax_mult"]),
                "fade_frac": float(_tf["fade_frac"]),
                "ptisrc_win": int(_tf["ptisrc_win"]),
                "ptis_win": int(_tf["ptis_win"]),
                "perm_h": int(_tf["perm_h"]),
                "min_dev_atr": float(_tf["min_dev_atr"]),
                "touch_band_atr": float(_tf["touch_band_atr"]),
                "inv_thresh_atr": float(_tf["inv_thresh_atr"]),
                "ready_min_bars": int(_tf["ready_min_bars"]),
                "mode_name": str(_mode),"""
new_spec = """                "look": int(_tf["look"]),
                "fade_max": int(_tf["fade_max"]),
                "climax_mult": float(_tf["climax_mult"]),
                "fade_frac": float(_tf["fade_frac"]),
                "ptisrc_win": int(_tf["ptisrc_win"]),
                "ptis_win": int(_tf["ptis_win"]),
                "perm_h": int(_tf["perm_h"]),
                "reclaim_max": int(_tf["reclaim_max"]),
                "min_asia_bars": int(_tf["min_asia_bars"]),
                "mode_name": str(_mode),"""
if old_spec not in text:
    raise SystemExit("SPECS keys missing")
text = text.replace(old_spec, new_spec)

text = re.sub(
    r"def cell_id\(symbol: str, spec: Dict\[str, Any\]\) -> str:\n"
    r"    return \(\n"
    r'        f"\{symbol\}-PXJHTF-\{spec\[\'tf\'\]\}-\{spec\[\'mode_name\'\]\}"\n'
    r'        f"-L\{int\(spec\[\'look\'\]\)\}-F\{int\(spec\[\'fade_max\'\]\)\}"\n'
    r'        f"-I\{int\(spec\[\'ptis_win\'\]\)\}-T\{spec\[\'inv_thresh_atr\'\]\}"\n'
    r'        f"-TS\{int\(spec\[\'time_stop_bars\'\]\)\}"\n'
    r"    \)",
    (
        "def cell_id(symbol: str, spec: Dict[str, Any]) -> str:\n"
        "    return (\n"
        "        f\"{symbol}-PXJHTF-{spec['tf']}-{spec['mode_name']}\"\n"
        "        f\"-L{int(spec['look'])}-F{int(spec['fade_max'])}\"\n"
        "        f\"-I{int(spec['ptis_win'])}-RC{int(spec['reclaim_max'])}\"\n"
        "        f\"-A{int(spec['min_asia_bars'])}-TS{int(spec['time_stop_bars'])}\"\n"
        "    )"
    ),
    text,
    count=1,
)

old_books = '''                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "look": int(spec["look"]),
                        "fade_max": int(spec["fade_max"]),
                        "climax_mult": float(spec["climax_mult"]),
                        "fade_frac": float(spec["fade_frac"]),
                        "ptisrc_win": int(spec["ptisrc_win"]),
                        "ptis_win": int(spec["ptis_win"]),
                        "perm_h": int(spec["perm_h"]),
                        "min_dev_atr": float(spec["min_dev_atr"]),
                        "touch_band_atr": float(spec["touch_band_atr"]),
                        "inv_thresh_atr": float(spec["inv_thresh_atr"]),
                        "ready_min_bars": int(spec["ready_min_bars"]),
                        "retest_max": int(spec["retest_max"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} PXJ mode={spec['mode_name']}; "
                        "PTIS×Judas dual-feature climax→fade interaction; "
                        "≠ PTISRC alone; ≠ Judas alone; ≠ ops shells; ≠ day-rate sum"
                    ),'''
new_books = '''                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "look": int(spec["look"]),
                        "fade_max": int(spec["fade_max"]),
                        "climax_mult": float(spec["climax_mult"]),
                        "fade_frac": float(spec["fade_frac"]),
                        "ptisrc_win": int(spec["ptisrc_win"]),
                        "ptis_win": int(spec["ptis_win"]),
                        "perm_h": int(spec["perm_h"]),
                        "reclaim_max": int(spec["reclaim_max"]),
                        "min_asia_bars": int(spec["min_asia_bars"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} PXJ mode={spec['mode_name']}; "
                        "PTIS×Judas dual-feature climax→fade interaction; "
                        "≠ PTISRC alone; ≠ Judas alone; ≠ ops shells; ≠ day-rate sum"
                    ),'''
if old_books not in text:
    raise SystemExit("build_books params not found")
text = text.replace(old_books, new_books)

# materialize leftover OVN knobs
old_mat = '''            "perm_h": int(spec["perm_h"]),
            "min_dev_atr": float(spec["min_dev_atr"]),
                        "touch_band_atr": float(spec["touch_band_atr"]),
                        "inv_thresh_atr": float(spec["inv_thresh_atr"]),
                        "ready_min_bars": int(spec["ready_min_bars"]),
            "time_stop_bars": int(spec["time_stop_bars"]),'''
new_mat = '''            "perm_h": int(spec["perm_h"]),
            "reclaim_max": int(spec["reclaim_max"]),
            "min_asia_bars": int(spec["min_asia_bars"]),
            "time_stop_bars": int(spec["time_stop_bars"]),'''
if old_mat not in text:
    raise SystemExit("materialize params not found")
text = text.replace(old_mat, new_mat)

out_v = ROOT / "lib/a6research/feature_interaction_ptis_x_judas_htf_v1.py"
out_v.write_text(text, encoding="utf-8")
print("wrote", out_v)

cli = ROOT / "lib/a6research/scripts/run_feature_interaction_ptis_x_judas_htf_v1.py"
cli.write_text(
    '''"""CLI: PTIS×Judas feature interaction (PXJ) sealed 24-cell true screen."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.feature_interaction_ptis_x_judas_htf_v1 import main

if __name__ == "__main__":
    summary = main()
    hit = bool((summary or {}).get("claimable_upgraded"))
    raise SystemExit(0 if hit else 1)
''',
    encoding="utf-8",
)
print("wrote", cli)
