"""Fix PXS leftovers after gen: __all__ + materialize ref bars."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

st_path = ROOT / "lib/a6research/feature_interaction_ptis_x_smt_htf_strats_v1.py"
st = st_path.read_text(encoding="utf-8")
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
    "assert_feature_interaction_ptis_x_smt_geometry",
    "declare_24_cell_books",
    "grid_summary",
    "bind_wave2_helpers",
    "pxs_side",
    "register_feature_interaction_ptis_x_smt_htf_runners",
    "strat_feature_interaction_ptis_x_smt_htf",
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
    "SWING_LEN",
    "ENTRY_MAX_H1",
    "ENTRY_MAX_H4",
    "SYNC_MAX_H1",
    "SYNC_MAX_H4",
    "SMT_PAIR",
    "clear_ref_cache",
    "set_ref_bars",
    "assert_feature_interaction_ptis_x_smt_geometry",
    "declare_24_cell_books",
    "grid_summary",
    "bind_wave2_helpers",
    "pxs_side",
    "register_feature_interaction_ptis_x_smt_htf_runners",
    "strat_feature_interaction_ptis_x_smt_htf",
]
'''
if old_all not in st:
    raise SystemExit("__all__ block not found")
st_path.write_text(st.replace(old_all, new_all), encoding="utf-8")
print("fixed strats __all__")

v_path = ROOT / "lib/a6research/feature_interaction_ptis_x_smt_htf_v1.py"
text = v_path.read_text(encoding="utf-8")
old_mat = '''    symbol = str(passer["symbol"])
    spec = dict(passer["spec"])
    tf = str(passer["timeframe"])
    if symbol not in bar_cache:
        bar_cache[symbol] = load_m5(mb, symbol)
    m5, m5_info = bar_cache[symbol]
    bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
    params = {
        k: v
        for k, v in (passer.get("params_used") or {}).items()
        if not str(k).startswith("_")
    }
    params.update(
        {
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
            "time_stop_bars": int(spec["time_stop_bars"]),
            "rr_overlay": float(spec.get("rr") or RR),
            "atr_len": int(spec.get("atr_len") or ATR_LEN),
            "stop_atr_mult": float(spec.get("stop_atr_mult") or STOP_ATR),
            "timeframe": tf,
        }
    )
'''
new_mat = '''    symbol = str(passer["symbol"])
    ref = str(passer.get("ref_symbol") or SMT_PAIR[symbol])
    spec = dict(passer["spec"])
    tf = str(passer["timeframe"])
    if symbol not in bar_cache:
        bar_cache[symbol] = load_m5(mb, symbol)
    if ref not in bar_cache:
        bar_cache[ref] = load_m5(mb, ref)
    m5, m5_info = bar_cache[symbol]
    ref_m5, _ref_info = bar_cache[ref]
    bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
    ref_bars = resample_ohlc(ref_m5, int(spec["minutes"]), int(spec["min_children"]))
    clear_ref_cache()
    set_ref_bars(ref, tf, ref_bars)
    params = {
        k: v
        for k, v in (passer.get("params_used") or {}).items()
        if not str(k).startswith("_")
    }
    params.update(
        {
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
            "time_stop_bars": int(spec["time_stop_bars"]),
            "rr_overlay": float(spec.get("rr") or RR),
            "atr_len": int(spec.get("atr_len") or ATR_LEN),
            "stop_atr_mult": float(spec.get("stop_atr_mult") or STOP_ATR),
            "timeframe": tf,
        }
    )
'''
if old_mat not in text:
    raise SystemExit("materialize block not found")
text = text.replace(old_mat, new_mat)

# Ensure run_book evidence includes ref_symbol
if '"ref_symbol": ref,' not in text.split("def run_book")[1].split("def materialize")[0]:
    text = text.replace(
        '            "mode_name": spec["mode_name"],\n            "params_used": deepcopy(book["params"]),',
        '            "mode_name": spec["mode_name"],\n            "ref_symbol": ref,\n            "params_used": deepcopy(book["params"]),',
        1,
    )

v_path.write_text(text, encoding="utf-8")
print("fixed v1 materialize + evidence ref")
