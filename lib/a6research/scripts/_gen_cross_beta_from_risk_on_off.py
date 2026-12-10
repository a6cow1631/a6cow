"""One-shot: generate cross_beta_shock_htf_v1.py + runner from risk-on-off template."""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "risk_on_off_proxy_htf_v1.py"
DST = REPO / "lib" / "a6research" / "cross_beta_shock_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_cross_beta_shock_htf_v1.py"


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("risk_on_off_proxy_htf", "cross_beta_shock_htf"),
        ("risk-on-off-proxy-htf", "cross-beta-shock-htf"),
        ("RISK_ON_OFF_PROXY", "CROSS_BETA_SHOCK"),
        ("ROOHTF", "CBSHTF"),
        ("RooBoth", "CbsBoth"),
        ("RooClear", "CbsClear"),
        ("RooFail", "CbsFail"),
        ("ROO_PAIR", "CBS_PAIR"),
        ("roo_pair", "cbs_pair"),
        ("roo_pairs", "cbs_pairs"),
        ("no_roo_pair", "no_cbs_pair"),
        ("uses_risk_on_off_proxy", "uses_cross_beta_shock"),
        ("risk_on_off_clear_fail_under_index_corr_gate", "cross_beta_shock_clear_fail_under_beta_gate"),
        ("roo_min_bars", "cbs_min_bars"),
        ("ROO_MIN_H1", "CBS_MIN_H1"),
        ("ROO_MIN_H4", "CBS_MIN_H4"),
        ("assert_risk_on_off_proxy_htf_geometry", "assert_cross_beta_shock_htf_geometry"),
        ("register_risk_on_off_proxy_htf_runners", "register_cross_beta_shock_htf_runners"),
        (
            "thick_edge_risk_on_off_proxy_htf_2026_12_10",
            "thick_edge_cross_beta_shock_htf_2026_12_10",
        ),
        (
            "xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag",
            "risk-on-off / xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag",
        ),
        ("CORR_HI", "BETA_MIN"),
        ("corr_hi", "beta_min"),
        ("polarity_for", "_unused_polarity_for"),  # removed below
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace(
        'NEXT_FAMILY = "cross-beta-shock-htf"',
        'NEXT_FAMILY = "cross-vol-shock-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "cross-beta-shock-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "cross-vol-shock-htf"',
    )
    text = text.replace('FAMILY = "cross-beta-shock-htf"', 'FAMILY = "cross-beta-shock-htf"')

    # Drop polarity; keep CBS_PAIR + BETA_MIN.
    if "RISK_ON_OFF_EXHAUSTED" not in text and "XASSET_BASIS_EXHAUSTED" in text:
        text = text.replace(
            "XASSET_BASIS_EXHAUSTED = True\n",
            "XASSET_BASIS_EXHAUSTED = True\n"
            "RISK_ON_OFF_EXHAUSTED = True\n",
        )

    imp_pat = re.compile(
        r"from a6research\.cross_beta_shock_htf_strats_v1 import \(.*?\)",
        re.S,
    )
    new_imp = """from a6research.cross_beta_shock_htf_strats_v1 import (  # type: ignore  # noqa: E402
    BETA_MIN,
    CBS_MIN_H1,
    CBS_MIN_H4,
    CBS_PAIR,
    EXT_Z,
    FADE_MAX_H1,
    FADE_MAX_H4,
    LOOK_H1,
    LOOK_H4,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    Z_FAIL,
    Z_HI,
    assert_cross_beta_shock_htf_geometry,
    clear_ref_cache,
    register_cross_beta_shock_htf_runners,
    set_ref_bars,
)"""
    if not imp_pat.search(text):
        raise SystemExit("import block not found after replace")
    text = imp_pat.sub(new_imp, text, count=1)

    tf_specs = """TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "look_bars": LOOK_H1,
        "cbs_min_bars": CBS_MIN_H1,
        "retest_max": RETEST_MAX_H1,
        "fade_max_bars": FADE_MAX_H1,
        "z_hi": Z_HI,
        "beta_min": BETA_MIN,
        "z_fail": Z_FAIL,
        "ext_z": EXT_Z,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "look_bars": LOOK_H4,
        "cbs_min_bars": CBS_MIN_H4,
        "retest_max": RETEST_MAX_H4,
        "fade_max_bars": FADE_MAX_H4,
        "z_hi": Z_HI,
        "beta_min": BETA_MIN,
        "z_fail": Z_FAIL,
        "ext_z": EXT_Z,
        "modes": list(MODE_NAMES),
    },
]
"""
    text = re.sub(
        r"TF_SPECS: List\[Dict\[str, Any\]\] = \[.*?\n\]\n",
        tf_specs,
        text,
        count=1,
        flags=re.S,
    )

    specs_build = """_SPECS_BUILD: List[Dict[str, Any]] = []
for _tf in TF_SPECS:
    for _mode in _tf["modes"]:
        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "look_bars": int(_tf["look_bars"]),
                "cbs_min_bars": int(_tf["cbs_min_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "fade_max_bars": int(_tf["fade_max_bars"]),
                "z_hi": float(_tf["z_hi"]),
                "beta_min": float(_tf["beta_min"]),
                "z_fail": float(_tf["z_fail"]),
                "ext_z": float(_tf["ext_z"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD
"""
    text = re.sub(
        r"_SPECS_BUILD: List\[Dict\[str, Any\]\] = \[\].*?SPECS: List\[Dict\[str, Any\]\] = _SPECS_BUILD\n",
        specs_build,
        text,
        count=1,
        flags=re.S,
    )

    cell_id = '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    ref = CBS_PAIR[symbol]
    return (
        f"{symbol}-CBSHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-L{int(spec['look_bars'])}-M{int(spec['cbs_min_bars'])}"
        f"-R{int(spec['retest_max'])}-TS{int(spec['time_stop_bars'])}"
        f"-REF{ref}"
    )
'''
    text = re.sub(
        r"def cell_id\(symbol: str, spec: Dict\[str, Any\]\) -> str:.*?return \(\n.*?\n    \)\n",
        cell_id,
        text,
        count=1,
        flags=re.S,
    )

    resolve = '''def resolve_universe() -> Dict[str, Any]:
    keys = cost_keys()
    valid: List[str] = []
    skipped: List[Dict[str, str]] = []
    for sym in SYMBOLS_CANDIDATE:
        if sym in OIL_EXCLUDED or sym in OIL_LINKED_FX:
            skipped.append({"symbol": sym, "reason": "oil_excluded"})
            continue
        ref = CBS_PAIR.get(sym)
        if not ref:
            skipped.append({"symbol": sym, "reason": "no_cbs_pair"})
            continue
        cache_ok = has_m5_cache(sym)
        ref_ok = has_m5_cache(ref)
        cost_ok = sym in keys
        # Index refs are signal-only (may lack a6cost); still require M5 cache.
        if cache_ok and ref_ok and cost_ok:
            valid.append(sym)
        else:
            reasons = []
            if not cache_ok:
                reasons.append("no_m5_cache")
            if not ref_ok:
                reasons.append("no_ref_m5_cache")
            if not cost_ok:
                reasons.append("no_a6cost_key")
            skipped.append({"symbol": sym, "reason": "+".join(reasons) or "unknown"})
    return {
        "valid_symbols": valid,
        "skipped_symbols": skipped,
        "declared_n": len(valid) * len(SPECS),
        "n_specs": len(SPECS),
        "cost_keys_n": len(keys),
        "cbs_pairs": {s: CBS_PAIR[s] for s in valid},
    }
'''
    text = re.sub(
        r"def resolve_universe\(\) -> Dict\[str, Any\]:.*?\n    return \{\n        \"valid_symbols\": valid,.*?    \}\n",
        resolve,
        text,
        count=1,
        flags=re.S,
    )

    books = '''def build_books(valid_symbols: List[str]) -> List[Dict[str, Any]]:
    books = []
    for symbol in valid_symbols:
        ref = CBS_PAIR[symbol]
        for spec in SPECS:
            hold_h = int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0
            books.append(
                {
                    "symbol": symbol,
                    "ref_symbol": ref,
                    "cell_id": cell_id(symbol, spec),
                    "family": FAMILY,
                    "runner": "cross_beta_shock_htf",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "look_bars": int(spec["look_bars"]),
                        "cbs_min_bars": int(spec["cbs_min_bars"]),
                        "retest_max": int(spec["retest_max"]),
                        "fade_max_bars": int(spec["fade_max_bars"]),
                        "z_hi": float(spec["z_hi"]),
                        "beta_min": float(spec["beta_min"]),
                        "z_fail": float(spec["z_fail"]),
                        "ext_z": float(spec["ext_z"]),
                        "ref_symbol": ref,
                        "symbol": symbol,
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} vs {ref} {spec['tf']} cross-beta-shock "
                        f"look={spec['look_bars']} z_hi={spec['z_hi']} beta_min={spec['beta_min']} "
                        f"mode={spec['mode_name']} "
                        f"|resid_z|>=Z_HI and |beta|>=BETA_MIN -> Clear/Fail "
                        f"(!= risk-on-off / lead-lag / basis-z / SMT / calendar-open-liq); "
                        f"clock hold~{hold_h:.0f}h; oil_mass=0"
                    ),
                }
            )
    return books
'''
    text = re.sub(
        r"def build_books\(valid_symbols: List\[str\]\) -> List\[Dict\[str, Any\]\]:.*?return books\n",
        books,
        text,
        count=1,
        flags=re.S,
    )

    text = text.replace(
        '"entry_rule": "index_risk_z_polarity_corr_clear_fail"',
        '"entry_rule": "cross_beta_resid_z_beta_gate_clear_fail"',
    )

    text = re.sub(
        r'^"""[\s\S]*?Declared cells: 4 symbols × 6 TF-mode = 24\n"""',
        '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - risk-on-off-proxy-htf 0/24 → FAMILY_EXHAUSTED (near≈0.019%/day)
  - xasset-basis-proxy-htf 0/24 → FAMILY_EXHAUSTED
  - CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity reopen
  - lead-lag EDGE_LIFT paused; SMT PASS_BELOW; basis / risk-on-off exhausted — no reopen
  - Next shortest non-paused mechanism = cross-beta-shock-htf
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - ≠ risk-on-off; ≠ lead-lag; ≠ xasset-basis pair-z; ≠ SMT; ≠ calendar-open-liq

Declared before results (no post-hoc expand / no gate relax):
  Family: cross-beta-shock-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  Refs: EUR/GBP→US30; XAU/XAG→USTEC (index signal-only beta factor)
  TF: H1 (TS=48; look=24; cbs_min=2; retest=48; mode∈{CbsFail,CbsClear,CbsBoth})
       H4 (TS=18; look=12; cbs_min=1; retest=18; same modes)
  Setup: |resid_z|≥Z_HI ∧ |β|≥BETA_MIN ×CbsMin → Clear/Fail/Both
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""''',
        text,
        count=1,
    )

    # Remove leftover polarity / ROO_POLARITY references in evidence knobs.
    text = text.replace(
        '            "polarity": int(book.get("polarity") or _unused_polarity_for(symbol)),\n',
        "",
    )
    text = text.replace("ROO_POLARITY", "CBS_PAIR")  # safety; should be gone
    text = text.replace("_unused_polarity_for", "CBS_PAIR.get")  # should not remain

    # Status codes already renamed via ROOHTF→CBSHTF.
    if "risk_on_off_exhausted" not in text:
        text = text.replace(
            '"xasset_basis_exhausted": XASSET_BASIS_EXHAUSTED,',
            '"xasset_basis_exhausted": XASSET_BASIS_EXHAUSTED,\n'
            '        "risk_on_off_exhausted": RISK_ON_OFF_EXHAUSTED,',
        )

    # Fix evidence knobs that still say corr_hi after beta_min replace on TF — already beta_min.
    # Ensure register/assert calls in main path still work (names already replaced).

    DST.write_text(text, encoding="utf-8")
    print("wrote", DST, "bytes", DST.stat().st_size)

    RUN_DST.write_text(
        '''"""CLI: thick-edge Cross-Beta-Shock (CbsFail / CbsClear / CbsBoth) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.cross_beta_shock_htf_v1 import main  # noqa: E402


if __name__ == "__main__":
    summary = main()
    print(
        json.dumps(
            {
                "ok": True,
                "status": summary.get("status"),
                "n_pass": summary.get("headline", {}).get("n_pass"),
                "n_scanned": summary.get("headline", {}).get("n_scanned"),
                "near_0p61_claim": summary.get("near_0p61_claim"),
                "success_claim_3y_100x": summary.get("success_claim_3y_100x"),
                "ENABLE": summary.get("ENABLE"),
                "capability_gap": summary.get("capability_gap"),
                "distance_zh": summary.get("distance_zh"),
                "next_shortest_step": summary.get("next_shortest_step"),
                "next_family": summary.get("next_family"),
                "calendar_open_liq_pause": summary.get("calendar_open_liq_pause"),
                "leadlag_paused": summary.get("leadlag_paused"),
                "smt_pass_below": summary.get("smt_pass_below"),
                "xasset_basis_exhausted": summary.get("xasset_basis_exhausted"),
                "risk_on_off_exhausted": summary.get("risk_on_off_exhausted"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
''',
        encoding="utf-8",
    )
    print("wrote", RUN_DST)


if __name__ == "__main__":
    main()
