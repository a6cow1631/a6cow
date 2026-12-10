"""One-shot: generate risk_on_off_proxy_htf_v1.py + runner from xasset-basis template."""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "xasset_basis_proxy_htf_v1.py"
DST = REPO / "lib" / "a6research" / "risk_on_off_proxy_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_risk_on_off_proxy_htf_v1.py"


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("xasset_basis_proxy_htf", "risk_on_off_proxy_htf"),
        ("xasset-basis-proxy-htf", "risk-on-off-proxy-htf"),
        ("XASSET_BASIS_PROXY", "RISK_ON_OFF_PROXY"),
        ("BPXHTF", "ROOHTF"),
        ("BpxBoth", "RooBoth"),
        ("BpxClear", "RooClear"),
        ("BpxFail", "RooFail"),
        ("BPX_PAIR", "ROO_PAIR"),
        ("bpx_pair", "roo_pair"),
        ("bpx_pairs", "roo_pairs"),
        ("no_bpx_pair", "no_roo_pair"),
        ("uses_xasset_basis_proxy", "uses_risk_on_off_proxy"),
        ("basis_proxy_clear_fail_under_corr_gate", "risk_on_off_clear_fail_under_index_corr_gate"),
        ("bpx_min_bars", "roo_min_bars"),
        ("BPX_MIN_H1", "ROO_MIN_H1"),
        ("BPX_MIN_H4", "ROO_MIN_H4"),
        ("assert_xasset_basis_proxy_htf_geometry", "assert_risk_on_off_proxy_htf_geometry"),
        ("register_xasset_basis_proxy_htf_runners", "register_risk_on_off_proxy_htf_runners"),
        (
            "thick_edge_xasset_basis_proxy_htf_2026_12_10",
            "thick_edge_risk_on_off_proxy_htf_2026_12_10",
        ),
        (
            "quarter-open / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW",
            "xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag",
        ),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Old template NEXT_FAMILY pointed at this family; retarget to next-shortest.
    text = text.replace(
        'NEXT_FAMILY = "risk-on-off-proxy-htf"',
        'NEXT_FAMILY = "cross-beta-shock-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "risk-on-off-proxy-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "cross-beta-shock-htf"',
    )
    text = text.replace('FAMILY = "risk-on-off-proxy-htf"', 'FAMILY = "risk-on-off-proxy-htf"')

    # Import ROO_POLARITY + polarity helpers.
    imp_pat = re.compile(
        r"from a6research\.risk_on_off_proxy_htf_strats_v1 import \(.*?\)",
        re.S,
    )
    new_imp = """from a6research.risk_on_off_proxy_htf_strats_v1 import (  # type: ignore  # noqa: E402
    CORR_HI,
    EXT_Z,
    FADE_MAX_H1,
    FADE_MAX_H4,
    LOOK_H1,
    LOOK_H4,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    ROO_MIN_H1,
    ROO_MIN_H4,
    ROO_PAIR,
    ROO_POLARITY,
    Z_FAIL,
    Z_HI,
    assert_risk_on_off_proxy_htf_geometry,
    clear_ref_cache,
    polarity_for,
    register_risk_on_off_proxy_htf_runners,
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
        "roo_min_bars": ROO_MIN_H1,
        "retest_max": RETEST_MAX_H1,
        "fade_max_bars": FADE_MAX_H1,
        "z_hi": Z_HI,
        "corr_hi": CORR_HI,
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
        "roo_min_bars": ROO_MIN_H4,
        "retest_max": RETEST_MAX_H4,
        "fade_max_bars": FADE_MAX_H4,
        "z_hi": Z_HI,
        "corr_hi": CORR_HI,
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
                "roo_min_bars": int(_tf["roo_min_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "fade_max_bars": int(_tf["fade_max_bars"]),
                "z_hi": float(_tf["z_hi"]),
                "corr_hi": float(_tf["corr_hi"]),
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

    # Exhaust flags: add basis exhausted
    if "XASSET_BASIS_EXHAUSTED" not in text:
        text = text.replace(
            "WEEK_OPEN_EXHAUSTED = True\n",
            "WEEK_OPEN_EXHAUSTED = True\n"
            "XASSET_BASIS_EXHAUSTED = True\n",
        )

    cell_id = '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    ref = ROO_PAIR[symbol]
    pol = ROO_POLARITY[symbol]
    return (
        f"{symbol}-ROOHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-L{int(spec['look_bars'])}-M{int(spec['roo_min_bars'])}"
        f"-R{int(spec['retest_max'])}-TS{int(spec['time_stop_bars'])}"
        f"-REF{ref}-P{pol:+d}"
    )
'''
    text = re.sub(
        r"def cell_id\(symbol: str, spec: Dict\[str, Any\]\) -> str:.*?return \(\n.*?\n    \)\n",
        cell_id,
        text,
        count=1,
        flags=re.S,
    )

    # resolve_universe: indices are signal-only — no a6cost required on ref
    resolve = '''def resolve_universe() -> Dict[str, Any]:
    keys = cost_keys()
    valid: List[str] = []
    skipped: List[Dict[str, str]] = []
    for sym in SYMBOLS_CANDIDATE:
        if sym in OIL_EXCLUDED or sym in OIL_LINKED_FX:
            skipped.append({"symbol": sym, "reason": "oil_excluded"})
            continue
        ref = ROO_PAIR.get(sym)
        if not ref:
            skipped.append({"symbol": sym, "reason": "no_roo_pair"})
            continue
        if sym not in ROO_POLARITY:
            skipped.append({"symbol": sym, "reason": "no_roo_polarity"})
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
        "roo_pairs": {s: ROO_PAIR[s] for s in valid},
        "roo_polarity": {s: ROO_POLARITY[s] for s in valid},
    }
'''
    text = re.sub(
        r"def resolve_universe\(\) -> Dict\[str, Any\]:.*?\n    return \{\n        \"valid_symbols\": valid,.*?    \}\n",
        resolve,
        text,
        count=1,
        flags=re.S,
    )

    books_params = '''                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "look_bars": int(spec["look_bars"]),
                        "roo_min_bars": int(spec["roo_min_bars"]),
                        "retest_max": int(spec["retest_max"]),
                        "fade_max_bars": int(spec["fade_max_bars"]),
                        "z_hi": float(spec["z_hi"]),
                        "corr_hi": float(spec["corr_hi"]),
                        "z_fail": float(spec["z_fail"]),
                        "ext_z": float(spec["ext_z"]),
                        "ref_symbol": ref,
                        "symbol": symbol,
                        "polarity": int(pol),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} vs {ref} pol={pol:+d} {spec['tf']} risk-on-off-proxy "
                        f"look={spec['look_bars']} z_hi={spec['z_hi']} corr_hi={spec['corr_hi']} "
                        f"mode={spec['mode_name']} "
                        f"|idx_z|>=Z_HI and corr>=CORR_HI -> Clear/Fail "
                        f"(!= lead-lag / basis-z / SMT / calendar-open-liq); "
                        f"clock hold~{hold_h:.0f}h; oil_mass=0"
                    ),
'''
    m = re.search(
        r'"params": \{.*?"hypothesis": \(\n.*?\),\n',
        text,
        flags=re.S,
    )
    if not m:
        raise SystemExit("books params block not found")
    text = text[: m.start()] + books_params + text[m.end() :]

    # build_books must set polarity
    text = text.replace(
        """    books = []
    for symbol in valid_symbols:
        ref = ROO_PAIR[symbol]
        for spec in SPECS:
            hold_h = int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0
            books.append(
                {
                    "symbol": symbol,
                    "ref_symbol": ref,
""",
        """    books = []
    for symbol in valid_symbols:
        ref = ROO_PAIR[symbol]
        pol = int(ROO_POLARITY[symbol])
        for spec in SPECS:
            hold_h = int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0
            books.append(
                {
                    "symbol": symbol,
                    "ref_symbol": ref,
                    "polarity": pol,
""",
    )

    text = text.replace(
        '"entry_rule": "basis_z_corr_proxy_clear_fail"',
        '"entry_rule": "index_risk_z_polarity_corr_clear_fail"',
    )

    text = re.sub(
        r'^"""[\s\S]*?Declared cells: 4 symbols × 6 TF-mode = 24\n"""',
        '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - xasset-basis-proxy-htf 0/24 → FAMILY_EXHAUSTED (near≈0.061%/day)
  - CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity reopen
  - lead-lag EDGE_LIFT paused; SMT PASS_BELOW; basis exhausted — no reopen
  - Next shortest non-paused mechanism = risk-on-off-proxy-htf
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - ≠ lead-lag; ≠ xasset-basis pair-z; ≠ SMT; ≠ calendar-open-liq

Declared before results (no post-hoc expand / no gate relax):
  Family: risk-on-off-proxy-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  Refs: EUR/GBP→US30; XAU/XAG→USTEC (index signal-only risk thermometer)
  Polarity: FX=+1 (risk-on); metal=−1 (haven)
  TF: H1 (TS=48; look=24; roo_min=2; retest=48; mode∈{RooFail,RooClear,RooBoth})
       H4 (TS=18; look=12; roo_min=1; retest=18; same modes)
  Setup: |idx_z|≥Z_HI ∧ corr(book, polarity·index)≥CORR_HI ×RooMin → Clear/Fail/Both
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""''',
        text,
        count=1,
    )

    # evidence knobs polarity
    text = text.replace(
        """            "look_bars": int(spec["look_bars"]),
            "roo_min_bars": int(spec["roo_min_bars"]),
            "retest_max": int(spec["retest_max"]),
            "z_hi": float(spec["z_hi"]),
            "corr_hi": float(spec["corr_hi"]),""",
        """            "look_bars": int(spec["look_bars"]),
            "roo_min_bars": int(spec["roo_min_bars"]),
            "retest_max": int(spec["retest_max"]),
            "z_hi": float(spec["z_hi"]),
            "corr_hi": float(spec["corr_hi"]),
            "polarity": int(book.get("polarity") or polarity_for(symbol)),""",
        1,
    )

    # status string rename leftovers
    text = text.replace("THICK_EDGE_ROOHTF_ZERO_FAMILY_EXHAUSTED", "THICK_EDGE_ROOHTF_ZERO_FAMILY_EXHAUSTED")
    text = text.replace(
        '"xasset_basis_exhausted"',
        '"xasset_basis_exhausted"',
    )
    if "xasset_basis_exhausted" not in text:
        text = text.replace(
            '"quarter_open_exhausted": QUARTER_OPEN_EXHAUSTED,',
            '"quarter_open_exhausted": QUARTER_OPEN_EXHAUSTED,\n'
            '        "xasset_basis_exhausted": XASSET_BASIS_EXHAUSTED,',
        )

    DST.write_text(text, encoding="utf-8")
    print("wrote", DST, "bytes", DST.stat().st_size)

    RUN_DST.write_text(
        '''"""CLI: thick-edge Risk-On/Off Proxy (RooFail / RooClear / RooBoth) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.risk_on_off_proxy_htf_v1 import main  # noqa: E402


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
