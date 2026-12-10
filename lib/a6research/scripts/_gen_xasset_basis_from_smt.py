"""One-shot: generate xasset_basis_proxy_htf_v1.py + runner from SMT template."""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "smt_divergence_htf_v1.py"
DST = REPO / "lib" / "a6research" / "xasset_basis_proxy_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_xasset_basis_proxy_htf_v1.py"


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("smt_divergence_htf", "xasset_basis_proxy_htf"),
        ("smt-divergence-htf", "xasset-basis-proxy-htf"),
        ("SMT_DIVERGENCE", "XASSET_BASIS_PROXY"),
        ("SMTHTF", "BPXHTF"),
        ("SmtBoth", "BpxBoth"),
        ("SmtLong", "BpxClear"),
        ("SmtShort", "BpxFail"),
        ("SMT_PAIR", "BPX_PAIR"),
        ("smt_pair", "bpx_pair"),
        ("smt_pairs", "bpx_pairs"),
        ("no_smt_pair", "no_bpx_pair"),
        ("uses_smt_divergence", "uses_xasset_basis_proxy"),
        ("continuation_after_smt_held_swing", "basis_proxy_clear_fail_under_corr_gate"),
        ("swing_len", "look_bars"),
        ("entry_max", "bpx_min_bars"),
        ("sync_max", "retest_max"),
        ("SWING_LEN", "LOOK_H1"),
        ("ENTRY_MAX_H1", "BPX_MIN_H1"),
        ("ENTRY_MAX_H4", "BPX_MIN_H4"),
        ("SYNC_MAX_H1", "RETEST_MAX_H1"),
        ("SYNC_MAX_H4", "RETEST_MAX_H4"),
        ("assert_smt_divergence_htf_geometry", "assert_xasset_basis_proxy_htf_geometry"),
        ("register_smt_divergence_htf_runners", "register_xasset_basis_proxy_htf_runners"),
        (
            "thick_edge_smt_divergence_htf_2026_12_10",
            "thick_edge_xasset_basis_proxy_htf_2026_12_10",
        ),
        ("judas-swing-htf", "risk-on-off-proxy-htf"),
        (
            "CISD / RB / PB",
            "quarter-open / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW",
        ),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    imp_pat = re.compile(
        r"from a6research\.xasset_basis_proxy_htf_strats_v1 import \(.*?\)",
        re.S,
    )
    new_imp = """from a6research.xasset_basis_proxy_htf_strats_v1 import (  # type: ignore  # noqa: E402
    BPX_MIN_H1,
    BPX_MIN_H4,
    BPX_PAIR,
    CORR_HI,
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
    assert_xasset_basis_proxy_htf_geometry,
    clear_ref_cache,
    register_xasset_basis_proxy_htf_runners,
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
        "bpx_min_bars": BPX_MIN_H1,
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
        "bpx_min_bars": BPX_MIN_H4,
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
                "bpx_min_bars": int(_tf["bpx_min_bars"]),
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

    cell_id = '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    ref = BPX_PAIR[symbol]
    return (
        f"{symbol}-BPXHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-L{int(spec['look_bars'])}-M{int(spec['bpx_min_bars'])}"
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

    books_params = '''                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "look_bars": int(spec["look_bars"]),
                        "bpx_min_bars": int(spec["bpx_min_bars"]),
                        "retest_max": int(spec["retest_max"]),
                        "fade_max_bars": int(spec["fade_max_bars"]),
                        "z_hi": float(spec["z_hi"]),
                        "corr_hi": float(spec["corr_hi"]),
                        "z_fail": float(spec["z_fail"]),
                        "ext_z": float(spec["ext_z"]),
                        "ref_symbol": ref,
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} vs {ref} {spec['tf']} xasset-basis-proxy "
                        f"look={spec['look_bars']} z_hi={spec['z_hi']} corr_hi={spec['corr_hi']} "
                        f"mode={spec['mode_name']} "
                        f"|z|>=Z_HI and corr>=CORR_HI -> Clear/Fail "
                        f"(!= lead-lag / SMT / bare pair-z MR / calendar-open-liq); "
                        f"clock hold~{hold_h:.0f}h; oil_mass=0"
                    ),
'''
    # Match original books params after replace (bpx_min/retest/look order may vary)
    m = re.search(
        r'"params": \{.*?"hypothesis": \(\n.*?\),\n',
        text,
        flags=re.S,
    )
    if not m:
        raise SystemExit("books params block not found")
    # Only replace first occurrence inside build_books
    text = text[: m.start()] + books_params + text[m.end() :]

    text = text.replace(
        """        need = (
            int(spec["atr_len"])
            + int(spec["look_bars"]) * 2
            + int(spec["bpx_min_bars"])
            + 8
        )""",
        """        need = (
            int(spec["atr_len"])
            + int(spec["look_bars"])
            + int(spec["retest_max"])
            + 8
        )""",
    )
    text = text.replace(
        '"entry_rule": "smt_ref_sweep_traded_hold_then_continue_past_held_swing"',
        '"entry_rule": "basis_z_corr_proxy_clear_fail"',
    )

    # evidence knobs after replace
    text = text.replace(
        """            "bpx_min_bars": int(spec["bpx_min_bars"]),
            "retest_max": int(spec["retest_max"]),
            "look_bars": int(spec["look_bars"]),""",
        """            "look_bars": int(spec["look_bars"]),
            "bpx_min_bars": int(spec["bpx_min_bars"]),
            "retest_max": int(spec["retest_max"]),
            "z_hi": float(spec["z_hi"]),
            "corr_hi": float(spec["corr_hi"]),""",
    )
    text = text.replace(
        """            "mode_name": str(spec["mode_name"]),
            "bpx_min_bars": int(spec["bpx_min_bars"]),
            "retest_max": int(spec["retest_max"]),
            "look_bars": int(spec["look_bars"]),""",
        """            "mode_name": str(spec["mode_name"]),
            "look_bars": int(spec["look_bars"]),
            "bpx_min_bars": int(spec["bpx_min_bars"]),
            "retest_max": int(spec["retest_max"]),
            "z_hi": float(spec["z_hi"]),
            "corr_hi": float(spec["corr_hi"]),""",
    )
    text = text.replace(
        """                "mode_name": row.get("mode_name"),
                "bpx_min_bars": row.get("bpx_min_bars"),
                "retest_max": row.get("retest_max"),
                "look_bars": row.get("look_bars"),""",
        """                "mode_name": row.get("mode_name"),
                "look_bars": row.get("look_bars"),
                "bpx_min_bars": row.get("bpx_min_bars"),
                "retest_max": row.get("retest_max"),
                "z_hi": row.get("z_hi"),
                "corr_hi": row.get("corr_hi"),""",
    )

    text = re.sub(
        r'^"""[\s\S]*?Declared cells: 4 symbols × 6 TF-mode = 24\n"""',
        '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - quarter-open-liquidity-htf 0/24 → FAMILY_EXHAUSTED (near≈0.022%/day)
  - CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity reopen
  - Next shortest non-paused mechanism = xasset-basis-proxy-htf
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - ≠ lead-lag (EDGE_LIFT); ≠ SMT (PASS_BELOW); ≠ calendar-open-liq; ≠ bare pair-z MR

Declared before results (no post-hoc expand / no gate relax):
  Family: xasset-basis-proxy-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  Pairs: EUR↔GBP; XAU↔XAG (correlated basis references)
  TF: H1 (TS=48; look=24; bpx_min=2; retest=48; mode∈{BpxFail,BpxClear,BpxBoth})
       H4 (TS=18; look=12; bpx_min=1; retest=18; same modes)
  Setup: |z(log Ct/Cr)|≥Z_HI ∧ rolling corr≥CORR_HI ×BpxMin → Clear/Fail/Both
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""''',
        text,
        count=1,
    )

    if "CALENDAR_OPEN_LIQ_PAUSED" not in text:
        text = text.replace(
            "MEANREV_STAT_PAUSED = True\n",
            "MEANREV_STAT_PAUSED = True\n"
            "CALENDAR_OPEN_LIQ_PAUSED = True\n"
            "LEADLAG_PAUSED = True\n"
            "SMT_PASS_BELOW = True\n"
            "QUARTER_OPEN_EXHAUSTED = True\n"
            "MONTH_OPEN_EXHAUSTED = True\n"
            "WEEK_OPEN_EXHAUSTED = True\n",
        )

    DST.write_text(text, encoding="utf-8")
    print("wrote", DST, "bytes", DST.stat().st_size)

    RUN_DST.write_text(
        '''"""CLI: thick-edge XAsset Basis Proxy (BpxFail / BpxClear / BpxBoth) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.xasset_basis_proxy_htf_v1 import main  # noqa: E402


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
                "quarter_open_exhausted": summary.get("quarter_open_exhausted"),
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
