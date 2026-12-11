"""Generate PXS (PTIS×SMT) from PXO strats+screen."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# --- strats ---
st = (ROOT / "lib/a6research/feature_interaction_ptis_x_ovn_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
for a, b in [
    ("feature_interaction_ptis_x_ovn_htf", "feature_interaction_ptis_x_smt_htf"),
    ("feature-interaction-ptis-x-ovn-htf", "feature-interaction-ptis-x-smt-htf"),
    ("overnight-inventory", "smt-divergence"),
    ("≠ PXE/ER; ≠ PXU/UA; ≠ PXV/VI; ≠ PXA; ≠ ops shells.",
     "≠ PXO/OVN; ≠ PXE/ER; ≠ PXU/UA; ≠ PXV/VI; ≠ PXA; ≠ ops shells."),
    ("PXO", "PXS"),
    ("PxoAgreeFade", "PxsAgreeFade"),
    ("PxoAgreeWith", "PxsAgreeWith"),
    ("PxoConflictFade", "PxsConflictFade"),
    ("pxo_side", "pxs_side"),
    ("ovn_side", "smt_side"),
    ("ovn_params", "smt_params"),
    ("ovn_trades", "smt_trades"),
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
        "from a6research.smt_divergence_htf_strats_v1 import (\n"
        "    ENTRY_MAX_H1,\n"
        "    ENTRY_MAX_H4,\n"
        "    SMT_PAIR,\n"
        "    SWING_LEN,\n"
        "    SYNC_MAX_H1,\n"
        "    SYNC_MAX_H4,\n"
        "    bind_wave2_helpers as bind_smt,\n"
        "    clear_ref_cache,\n"
        "    set_ref_bars,\n"
        "    strat_smt_divergence_htf,\n"
        ")",
    ),
    ("bind_ovn(w2)", "bind_smt(w2)"),
    ("strat_overnight_inventory_htf", "strat_smt_divergence_htf"),
    ('smt_params["mode_name"] = "InvBoth"', 'smt_params["mode_name"] = "SmtBoth"'),
    ("FEATURE_INTERACTION_PTIS_X_OVN_HTF", "FEATURE_INTERACTION_PTIS_X_SMT_HTF"),
    ("assert_feature_interaction_ptis_x_ovn_geometry",
     "assert_feature_interaction_ptis_x_smt_geometry"),
]:
    st = st.replace(a, b)

# Fix docstring leftover "PXS/ER" if any from PXO→PXS on "≠ PXO/ER"
st = st.replace("≠ PXS/ER;", "≠ PXO/OVN; ≠ PXE/ER;")

# Drop OVN-only constants from __all__ / re-exports; add SMT knobs
st = st.replace(
    """__all__ = [
    "FAMILY",
    "CODE",
    "MODE_NAMES",
    "LOOK_H1",
    "LOOK_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "CLIMAX_MULT",
    "FADE_FRAC",
    "PTISRC_WIN",
    "PTIS_WIN",
    "PERM_H_H1",
    "PERM_H_H4",
    "MIN_DEV_ATR",
    "TOUCH_BAND_ATR",
    "INV_THRESH_ATR",
    "READY_MIN_H1",
    "READY_MIN_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_feature_interaction_ptis_x_smt_geometry",
    "register_feature_interaction_ptis_x_smt_htf_runners",
    "strat_feature_interaction_ptis_x_smt_htf",
    "declare_24_cell_books",
    "grid_summary",
    "bind_wave2_helpers",
    "pxs_side",
]
""",
    """__all__ = [
    "FAMILY",
    "CODE",
    "MODE_NAMES",
    "LOOK_H1",
    "LOOK_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "CLIMAX_MULT",
    "FADE_FRAC",
    "PTISRC_WIN",
    "PTIS_WIN",
    "PERM_H_H1",
    "PERM_H_H4",
    "SWING_LEN",
    "ENTRY_MAX_H1",
    "ENTRY_MAX_H4",
    "SYNC_MAX_H1",
    "SYNC_MAX_H4",
    "SMT_PAIR",
    "clear_ref_cache",
    "set_ref_bars",
    "assert_feature_interaction_ptis_x_smt_geometry",
    "register_feature_interaction_ptis_x_smt_htf_runners",
    "strat_feature_interaction_ptis_x_smt_htf",
    "declare_24_cell_books",
    "grid_summary",
    "bind_wave2_helpers",
    "pxs_side",
]
""",
)

out_st = ROOT / "lib/a6research/feature_interaction_ptis_x_smt_htf_strats_v1.py"
out_st.write_text(st, encoding="utf-8")
print("wrote", out_st)

# --- v1 screen ---
text = (ROOT / "lib/a6research/feature_interaction_ptis_x_ovn_htf_v1.py").read_text(
    encoding="utf-8"
)
for a, b in [
    ("feature_interaction_ptis_x_ovn_htf", "feature_interaction_ptis_x_smt_htf"),
    ("feature-interaction-ptis-x-ovn-htf", "feature-interaction-ptis-x-smt-htf"),
    ("PTIS×OVN", "PTIS×SMT"),
    ("PXO", "PXS"),
    ("PxoAgreeFade", "PxsAgreeFade"),
    ("PxoAgreeWith", "PxsAgreeWith"),
    ("PxoConflictFade", "PxsConflictFade"),
    ("pxo-", "pxs-"),
    ("H-PXO-", "H-PXS-"),
    ("THICK_EDGE_PXO", "THICK_EDGE_PXS"),
    ("THICK_EDGE_PXOHTF", "THICK_EDGE_PXSHTF"),
    ("≠ OVN alone", "≠ SMT alone"),
    ("assert_feature_interaction_ptis_x_ovn_geometry",
     "assert_feature_interaction_ptis_x_smt_geometry"),
]:
    text = text.replace(a, b)

# Import block: OVN knobs → SMT knobs
text = text.replace(
    """from a6research.feature_interaction_ptis_x_smt_htf_strats_v1 import (  # noqa: E402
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
    assert_feature_interaction_ptis_x_smt_geometry,
    register_feature_interaction_ptis_x_smt_htf_runners,
)""",
    """from a6research.feature_interaction_ptis_x_smt_htf_strats_v1 import (  # noqa: E402
    CLIMAX_MULT,
    CODE,
    ENTRY_MAX_H1,
    ENTRY_MAX_H4,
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
    SMT_PAIR,
    SWING_LEN,
    SYNC_MAX_H1,
    SYNC_MAX_H4,
    assert_feature_interaction_ptis_x_smt_geometry,
    clear_ref_cache,
    register_feature_interaction_ptis_x_smt_htf_runners,
    set_ref_bars,
)""",
)

text = re.sub(
    r'NEXT_FAMILY = "[^"]+"',
    'NEXT_FAMILY = "feature-interaction-ptis-x-judas-htf"',
    text,
    count=1,
)
text = re.sub(
    r"NEXT_FAMILY_NOTE = \(\n(?:.*\n)*?\)",
    (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after PXS (PTIS×SMT dual-feature, true-edge): "\n'
        '    "feature-interaction-ptis-x-judas-htf — PTIS×judas-swing "\n'
        '    "(!= PXS/SMT; != PXO/OVN; Judas follows SMT PASS_BELOW queue)."\n'
        ")"
    ),
    text,
    count=1,
)

# TF_SPECS: replace OVN knobs with SMT knobs; keep PTIS knobs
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
        "entry_max": ENTRY_MAX_H1,
        "sync_max": SYNC_MAX_H1,
        "swing_len": SWING_LEN,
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
        "entry_max": ENTRY_MAX_H4,
        "sync_max": SYNC_MAX_H4,
        "swing_len": SWING_LEN,
        "modes": list(MODE_NAMES),"""
if old_tf_h1 not in text or old_tf_h4 not in text:
    raise SystemExit("TF_SPECS blocks not found for replace")
text = text.replace(old_tf_h1, new_tf_h1).replace(old_tf_h4, new_tf_h4)

# SPECS builder keys
old_spec_keys = """                "retest_max": int(_tf["retest_max"]),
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
new_spec_keys = """                "look": int(_tf["look"]),
                "fade_max": int(_tf["fade_max"]),
                "climax_mult": float(_tf["climax_mult"]),
                "fade_frac": float(_tf["fade_frac"]),
                "ptisrc_win": int(_tf["ptisrc_win"]),
                "ptis_win": int(_tf["ptis_win"]),
                "perm_h": int(_tf["perm_h"]),
                "entry_max": int(_tf["entry_max"]),
                "sync_max": int(_tf["sync_max"]),
                "swing_len": int(_tf["swing_len"]),
                "mode_name": str(_mode),"""
if old_spec_keys not in text:
    raise SystemExit("SPECS keys block not found")
text = text.replace(old_spec_keys, new_spec_keys)

# cell_id
text = re.sub(
    r"def cell_id\(symbol: str, spec: Dict\[str, Any\]\) -> str:\n"
    r"    return \(\n"
    r'        f"\{symbol\}-PXSHTF-\{spec\[\'tf\'\]\}-\{spec\[\'mode_name\'\]\}"\n'
    r'        f"-L\{int\(spec\[\'look\'\]\)\}-F\{int\(spec\[\'fade_max\'\]\)\}"\n'
    r'        f"-I\{int\(spec\[\'ptis_win\'\]\)\}-T\{spec\[\'inv_thresh_atr\'\]\}"\n'
    r'        f"-TS\{int\(spec\[\'time_stop_bars\'\]\)\}"\n'
    r"    \)",
    (
        "def cell_id(symbol: str, spec: Dict[str, Any]) -> str:\n"
        "    ref = SMT_PAIR[symbol]\n"
        "    return (\n"
        "        f\"{symbol}-PXSHTF-{spec['tf']}-{spec['mode_name']}\"\n"
        "        f\"-L{int(spec['look'])}-F{int(spec['fade_max'])}\"\n"
        "        f\"-I{int(spec['ptis_win'])}-SW{int(spec['swing_len'])}\"\n"
        "        f\"-E{int(spec['entry_max'])}-TS{int(spec['time_stop_bars'])}\"\n"
        "        f\"-REF{ref}\"\n"
        "    )"
    ),
    text,
    count=1,
)

# build_books: inject ref + SMT params
old_books = '''def build_books(valid_symbols: List[str]) -> List[Dict[str, Any]]:
    books = []
    for symbol in valid_symbols:
        for spec in SPECS:
            books.append(
                {
                    "symbol": symbol,
                    "cell_id": cell_id(symbol, spec),
                    "family": FAMILY,
                    "runner": "feature_interaction_ptis_x_smt_htf",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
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
                        f"{symbol} {spec['tf']} PXS mode={spec['mode_name']}; "
                        "PTIS×SMT dual-feature climax→fade interaction; "
                        "≠ PTISRC alone; ≠ SMT alone; ≠ ops shells; ≠ day-rate sum"
                    ),
                }
            )
    return books'''

new_books = '''def build_books(valid_symbols: List[str]) -> List[Dict[str, Any]]:
    books = []
    for symbol in valid_symbols:
        ref = SMT_PAIR[symbol]
        for spec in SPECS:
            books.append(
                {
                    "symbol": symbol,
                    "ref_symbol": ref,
                    "cell_id": cell_id(symbol, spec),
                    "family": FAMILY,
                    "runner": "feature_interaction_ptis_x_smt_htf",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "look": int(spec["look"]),
                        "fade_max": int(spec["fade_max"]),
                        "climax_mult": float(spec["climax_mult"]),
                        "fade_frac": float(spec["fade_frac"]),
                        "ptisrc_win": int(spec["ptisrc_win"]),
                        "ptis_win": int(spec["ptis_win"]),
                        "perm_h": int(spec["perm_h"]),
                        "entry_max": int(spec["entry_max"]),
                        "sync_max": int(spec["sync_max"]),
                        "swing_len": int(spec["swing_len"]),
                        "ref_symbol": ref,
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} vs {ref} {spec['tf']} PXS mode={spec['mode_name']}; "
                        "PTIS×SMT dual-feature climax→fade interaction; "
                        "≠ PTISRC alone; ≠ SMT alone; ≠ ops shells; ≠ day-rate sum"
                    ),
                }
            )
    return books'''
if old_books not in text:
    raise SystemExit("build_books block not found (post-rename leftovers?)")
text = text.replace(old_books, new_books)

# run_book: load ref + set_ref_bars before WF
old_run = '''    symbol = book["symbol"]
    spec = book["spec"]
    try:
        if symbol not in bar_cache:
            bar_cache[symbol] = load_m5(mb, symbol)
        m5, m5_info = bar_cache[symbol]
        bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
        need = (
            int(spec["look"])
            + int(spec["atr_len"])
            + int(spec["fade_max"])
            + int(spec["ptisrc_win"])
            + int(spec["ptis_win"])
            + int(spec["perm_h"])
            + 8
            + 30
        )
        if len(bars) < need:
            raise RuntimeError(f"resampled bars too short: {len(bars)} need={need}")
        res = w19.run_simple_wf('''

new_run = '''    symbol = book["symbol"]
    ref = book["ref_symbol"]
    spec = book["spec"]
    try:
        if symbol not in bar_cache:
            bar_cache[symbol] = load_m5(mb, symbol)
        if ref not in bar_cache:
            bar_cache[ref] = load_m5(mb, ref)
        m5, m5_info = bar_cache[symbol]
        ref_m5, _ref_info = bar_cache[ref]
        bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
        ref_bars = resample_ohlc(
            ref_m5, int(spec["minutes"]), int(spec["min_children"])
        )
        need = (
            int(spec["look"])
            + int(spec["atr_len"])
            + int(spec["fade_max"])
            + int(spec["ptisrc_win"])
            + int(spec["ptis_win"])
            + int(spec["perm_h"])
            + int(spec["swing_len"]) * 2
            + int(spec["entry_max"])
            + 8
            + 30
        )
        if len(bars) < need or len(ref_bars) < need:
            raise RuntimeError(
                f"resampled bars too short: traded={len(bars)} ref={len(ref_bars)} need={need}"
            )
        clear_ref_cache()
        set_ref_bars(ref, str(spec["tf"]), ref_bars)
        res = w19.run_simple_wf('''
if old_run not in text:
    raise SystemExit("run_book preamble not found")
text = text.replace(old_run, new_run, 1)

# materialize_passer_trades: also set ref
old_mat = '''    symbol = str(passer["symbol"])
'''
# Find materialize body start more carefully — patch after load
mat_anchor = '''    if symbol not in bar_cache:
        bar_cache[symbol] = load_m5(mb, symbol)
    m5, m5_info = bar_cache[symbol]
'''
# Only first occurrence in materialize — there may be two; run_book already patched.
# Count occurrences
if text.count(mat_anchor) < 1:
    raise SystemExit("materialize load anchor missing")
# Replace the remaining unpatched load (materialize) — after run_book patch, one left
# Actually run_book still has `if symbol not in bar_cache` but different following lines.
# Find materialize-specific:
mat_old = '''def materialize_passer_trades(
    w19: Any,
    mb: Any,
    passer: Dict[str, Any],
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]],
    eur_atr_by_tf: Dict[str, float],
) -> Dict[str, Any]:
    symbol = str(passer["symbol"])
'''
# Read a bit more by searching - we'll inject after symbol =
if mat_old not in text:
    raise SystemExit("materialize header missing")
# Get the next chunk after materialize header for patching
idx = text.index(mat_old) + len(mat_old)
# Expect load block next
mat_load_old = '''    if symbol not in bar_cache:
        bar_cache[symbol] = load_m5(mb, symbol)
    m5, m5_info = bar_cache[symbol]
    bars = resample_ohlc(m5, int(passer["spec"]["minutes"]), int(passer["spec"]["min_children"]))
'''
# Check actual materialize content
snip = text[idx : idx + 500]
print("--- materialize snip ---")
print(snip[:500])

out_v = ROOT / "lib/a6research/feature_interaction_ptis_x_smt_htf_v1.py"
# Finish materialize patch after we see snip — write partial then fix in second pass
# For now write text and fix materialize with a follow-up script

# OUT_DIR already renamed via string replace of ovn→smt path
out_v.write_text(text, encoding="utf-8")
print("wrote", out_v)

cli = ROOT / "lib/a6research/scripts/run_feature_interaction_ptis_x_smt_htf_v1.py"
cli.write_text(
    '''"""CLI: PTIS×SMT feature interaction (PXS) sealed 24-cell true screen."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from a6research.feature_interaction_ptis_x_smt_htf_v1 import main

if __name__ == "__main__":
    summary = main()
    hit = bool((summary or {}).get("claimable_upgraded"))
    raise SystemExit(0 if hit else 1)
''',
    encoding="utf-8",
)
print("wrote", cli)
