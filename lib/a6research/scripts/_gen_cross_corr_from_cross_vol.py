"""One-shot: generate cross_corr_break_htf_v1.py + runner from cross-vol template."""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "cross_vol_shock_htf_v1.py"
DST = REPO / "lib" / "a6research" / "cross_corr_break_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_cross_corr_break_htf_v1.py"


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("cross_vol_shock_htf", "cross_corr_break_htf"),
        ("cross-vol-shock-htf", "cross-corr-break-htf"),
        ("cross-vol-shock ", "cross-corr-break "),
        ("CROSS_VOL_SHOCK", "CROSS_CORR_BREAK"),
        ("CVSHTF", "CCBHTF"),
        ("CvsBoth", "CcbBoth"),
        ("CvsClear", "CcbClear"),
        ("CvsFail", "CcbFail"),
        ("CVS_PAIR", "CCB_PAIR"),
        ("cvs_pair", "ccb_pair"),
        ("cvs_pairs", "ccb_pairs"),
        ("no_cvs_pair", "no_ccb_pair"),
        ("uses_cross_vol_shock", "uses_cross_corr_break"),
        ("cross_vol_shock_clear_fail_under_vol_beta_gate", "cross_corr_break_clear_fail_under_corr_max_gate"),
        ("cvs_min_bars", "ccb_min_bars"),
        ("CVS_MIN_H1", "CCB_MIN_H1"),
        ("CVS_MIN_H4", "CCB_MIN_H4"),
        ("assert_cross_vol_shock_htf_geometry", "assert_cross_corr_break_htf_geometry"),
        ("register_cross_vol_shock_htf_runners", "register_cross_corr_break_htf_runners"),
        (
            "thick_edge_cross_vol_shock_htf_2026_12_10",
            "thick_edge_cross_corr_break_htf_2026_12_10",
        ),
        (
            "cross-beta / risk-on-off / xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag",
            "cross-vol / cross-beta / risk-on-off / xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag",
        ),
        ("VOL_BETA_MIN", "CORR_MAX"),
        ("vol_beta_min", "corr_max"),
        ("cross_vol_resid_z_vol_beta_gate_clear_fail", "cross_corr_break_z_corr_max_gate_clear_fail"),
        ("|vol_z|>=Z_HI and vol_beta>=CORR_MAX", "break_z>=Z_HI and corr<=CORR_MAX"),
        ("|vol_z|>=Z_HI and vol_beta>=VOL_BETA_MIN", "break_z>=Z_HI and corr<=CORR_MAX"),
        ("index signal-only vol-beta factor", "index signal-only corr-break residual factor"),
        (
            "Setup: |vol_z|≥Z_HI ∧ β_v≥CORR_MAX ×CcbMin → Clear/Fail/Both",
            "Setup: break_z≥Z_HI ∧ corr≤CORR_MAX ×CcbMin → Clear/Fail/Both",
        ),
        (
            "Setup: |vol_z|≥Z_HI ∧ β_v≥VOL_BETA_MIN ×CvsMin → Clear/Fail/Both",
            "Setup: break_z≥Z_HI ∧ corr≤CORR_MAX ×CcbMin → Clear/Fail/Both",
        ),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Next after corr-break = cross-dispersion (cross-sectional dispersion residual).
    text = text.replace(
        'NEXT_FAMILY = "cross-corr-break-htf"',
        'NEXT_FAMILY = "cross-dispersion-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "cross-corr-break-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "cross-dispersion-htf"',
    )
    text = text.replace('FAMILY = "cross-corr-break-htf"', 'FAMILY = "cross-corr-break-htf"')

    if "CROSS_VOL_EXHAUSTED" not in text and "CROSS_BETA_PASS_BELOW" in text:
        text = text.replace(
            "CROSS_BETA_PASS_BELOW = True\n",
            "CROSS_BETA_PASS_BELOW = True\n"
            "CROSS_VOL_EXHAUSTED = True\n",
        )

    imp_pat = re.compile(
        r"from a6research\.cross_corr_break_htf_strats_v1 import \(.*?\)",
        re.S,
    )
    new_imp = """from a6research.cross_corr_break_htf_strats_v1 import (  # type: ignore  # noqa: E402
    CORR_MAX,
    CCB_MIN_H1,
    CCB_MIN_H4,
    CCB_PAIR,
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
    assert_cross_corr_break_htf_geometry,
    clear_ref_cache,
    register_cross_corr_break_htf_runners,
    set_ref_bars,
)"""
    if not imp_pat.search(text):
        raise SystemExit("import block not found after replace")
    text = imp_pat.sub(new_imp, text, count=1)

    # Fix leftover vol wording after VOL_BETA_MIN→CORR_MAX.
    text = text.replace("β_v≥CORR_MAX", "corr≤CORR_MAX")
    text = text.replace("vol_beta>=CORR_MAX", "corr<=CORR_MAX")
    text = text.replace("and vol_beta>=", "and corr<=")
    text = text.replace("|vol_z|>=Z_HI", "break_z>=Z_HI")
    text = text.replace("|vol_z|≥Z_HI", "break_z≥Z_HI")
    text = text.replace("vol_beta_min=", "corr_max=")
    text = text.replace('"vol_beta_min"', '"corr_max"')

    # Status narrative: next = cross-dispersion.
    text = text.replace(
        "（跨市相關崩潰殘差代理；≠ cross-vol／cross-beta／risk-on-off／lead-lag／",
        "（跨市離散衝擊殘差代理；≠ cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／",
    )
    text = text.replace(
        "（跨市相關崩潰殘差代理；≠ cross-vol／cross-beta／risk-on-off／lead-lag／pair 基差 z；",
        "（跨市離散衝擊殘差代理；≠ cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／pair 基差 z；",
    )

    if "cross_vol_exhausted" not in text:
        text = text.replace(
            '"cross_beta_pass_below": CROSS_BETA_PASS_BELOW,',
            '"cross_beta_pass_below": CROSS_BETA_PASS_BELOW,\n'
            '        "cross_vol_exhausted": CROSS_VOL_EXHAUSTED,',
        )

    text = re.sub(
        r'^"""[\s\S]*?Declared cells: 4 symbols × 6 TF-mode = 24\n"""',
        '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - cross-vol-shock-htf 0/24 → FAMILY_EXHAUSTED (near≈0.044%/day)
  - cross-beta-shock-htf 1/24 → PASS_BELOW_0P61 (passer≈0.059%/day)
  - risk-on-off-proxy-htf 0/24 → FAMILY_EXHAUSTED
  - xasset-basis-proxy-htf 0/24 → FAMILY_EXHAUSTED
  - CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity reopen
  - lead-lag EDGE_LIFT paused; SMT PASS_BELOW; basis / risk-on-off / cross-vol exhausted; cross-beta PASS_BELOW — no reopen
  - Next shortest non-paused mechanism = cross-corr-break-htf
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - ≠ cross-vol; ≠ cross-beta; ≠ risk-on-off; ≠ lead-lag; ≠ xasset-basis pair-z; ≠ SMT; ≠ calendar-open-liq

Declared before results (no post-hoc expand / no gate relax):
  Family: cross-corr-break-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  Refs: EUR/GBP→US30; XAU/XAG→USTEC (index signal-only corr-break residual factor)
  TF: H1 (TS=48; look=24; ccb_min=2; retest=48; mode∈{CcbFail,CcbClear,CcbBoth})
       H4 (TS=18; look=12; ccb_min=1; retest=18; same modes)
  Setup: break_z≥Z_HI ∧ corr≤CORR_MAX ×CcbMin → Clear/Fail/Both
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""''',
        text,
        count=1,
    )

    DST.write_text(text, encoding="utf-8")
    print("wrote", DST, "bytes", DST.stat().st_size)

    RUN_DST.write_text(
        '''"""CLI: thick-edge Cross-Corr-Break (CcbFail / CcbClear / CcbBoth) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.cross_corr_break_htf_v1 import main  # noqa: E402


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
                "cross_beta_pass_below": summary.get("cross_beta_pass_below"),
                "cross_vol_exhausted": summary.get("cross_vol_exhausted"),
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
