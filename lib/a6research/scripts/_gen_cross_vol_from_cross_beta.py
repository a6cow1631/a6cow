"""One-shot: generate cross_vol_shock_htf_v1.py + runner from cross-beta template."""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "cross_beta_shock_htf_v1.py"
DST = REPO / "lib" / "a6research" / "cross_vol_shock_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_cross_vol_shock_htf_v1.py"


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("cross_beta_shock_htf", "cross_vol_shock_htf"),
        ("cross-beta-shock-htf", "cross-vol-shock-htf"),
        ("CROSS_BETA_SHOCK", "CROSS_VOL_SHOCK"),
        ("CBSHTF", "CVSHTF"),
        ("CbsBoth", "CvsBoth"),
        ("CbsClear", "CvsClear"),
        ("CbsFail", "CvsFail"),
        ("CBS_PAIR", "CVS_PAIR"),
        ("cbs_pair", "cvs_pair"),
        ("cbs_pairs", "cvs_pairs"),
        ("no_cbs_pair", "no_cvs_pair"),
        ("uses_cross_beta_shock", "uses_cross_vol_shock"),
        ("cross_beta_shock_clear_fail_under_beta_gate", "cross_vol_shock_clear_fail_under_vol_beta_gate"),
        ("cbs_min_bars", "cvs_min_bars"),
        ("CBS_MIN_H1", "CVS_MIN_H1"),
        ("CBS_MIN_H4", "CVS_MIN_H4"),
        ("assert_cross_beta_shock_htf_geometry", "assert_cross_vol_shock_htf_geometry"),
        ("register_cross_beta_shock_htf_runners", "register_cross_vol_shock_htf_runners"),
        (
            "thick_edge_cross_beta_shock_htf_2026_12_10",
            "thick_edge_cross_vol_shock_htf_2026_12_10",
        ),
        (
            "risk-on-off / xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag",
            "cross-beta / risk-on-off / xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag",
        ),
        ("BETA_MIN", "VOL_BETA_MIN"),
        ("beta_min", "vol_beta_min"),
        ("cross_beta_resid_z_beta_gate_clear_fail", "cross_vol_resid_z_vol_beta_gate_clear_fail"),
        ("|resid_z|>=Z_HI and |beta|>=BETA_MIN", "|vol_z|>=Z_HI and vol_beta>=VOL_BETA_MIN"),
        ("|resid_z|>=Z_HI and |beta|>=VOL_BETA_MIN", "|vol_z|>=Z_HI and vol_beta>=VOL_BETA_MIN"),
        ("cross-beta-shock ", "cross-vol-shock "),
        ("index signal-only beta factor", "index signal-only vol-beta factor"),
        ("Setup: |resid_z|≥Z_HI ∧ |β|≥VOL_BETA_MIN ×CvsMin → Clear/Fail/Both",
         "Setup: |vol_z|≥Z_HI ∧ β_v≥VOL_BETA_MIN ×CvsMin → Clear/Fail/Both"),
        ("Setup: |resid_z|≥Z_HI ∧ |β|≥BETA_MIN ×CbsMin → Clear/Fail/Both",
         "Setup: |vol_z|≥Z_HI ∧ β_v≥VOL_BETA_MIN ×CvsMin → Clear/Fail/Both"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Next after vol-shock = cross-corr-break (corr breakdown residual).
    text = text.replace(
        'NEXT_FAMILY = "cross-vol-shock-htf"',
        'NEXT_FAMILY = "cross-corr-break-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "cross-vol-shock-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "cross-corr-break-htf"',
    )
    text = text.replace('FAMILY = "cross-vol-shock-htf"', 'FAMILY = "cross-vol-shock-htf"')

    if "CROSS_BETA_PASS_BELOW" not in text and "RISK_ON_OFF_EXHAUSTED" in text:
        text = text.replace(
            "RISK_ON_OFF_EXHAUSTED = True\n",
            "RISK_ON_OFF_EXHAUSTED = True\n"
            "CROSS_BETA_PASS_BELOW = True\n",
        )

    imp_pat = re.compile(
        r"from a6research\.cross_vol_shock_htf_strats_v1 import \(.*?\)",
        re.S,
    )
    new_imp = """from a6research.cross_vol_shock_htf_strats_v1 import (  # type: ignore  # noqa: E402
    VOL_BETA_MIN,
    CVS_MIN_H1,
    CVS_MIN_H4,
    CVS_PAIR,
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
    assert_cross_vol_shock_htf_geometry,
    clear_ref_cache,
    register_cross_vol_shock_htf_runners,
    set_ref_bars,
)"""
    if not imp_pat.search(text):
        raise SystemExit("import block not found after replace")
    text = imp_pat.sub(new_imp, text, count=1)

    # Fix any leftover |beta| wording after BETA_MIN→VOL_BETA_MIN.
    text = text.replace("|β|≥VOL_BETA_MIN", "β_v≥VOL_BETA_MIN")
    text = text.replace("|beta|>=VOL_BETA_MIN", "vol_beta>=VOL_BETA_MIN")
    text = text.replace("and |beta|>=", "and vol_beta>=")

    # Status narrative: next = cross-corr-break.
    text = text.replace(
        "（跨市波動衝擊殘差代理；≠ cross-beta／risk-on-off／lead-lag／",
        "（跨市相關崩潰殘差代理；≠ cross-vol／cross-beta／risk-on-off／lead-lag／",
    )
    text = text.replace(
        "（跨市波動衝擊殘差代理；≠ cross-beta／risk-on-off／lead-lag／pair 基差 z；",
        "（跨市相關崩潰殘差代理；≠ cross-vol／cross-beta／risk-on-off／lead-lag／pair 基差 z；",
    )

    if "cross_beta_pass_below" not in text:
        text = text.replace(
            '"risk_on_off_exhausted": RISK_ON_OFF_EXHAUSTED,',
            '"risk_on_off_exhausted": RISK_ON_OFF_EXHAUSTED,\n'
            '        "cross_beta_pass_below": CROSS_BETA_PASS_BELOW,',
        )

    text = re.sub(
        r'^"""[\s\S]*?Declared cells: 4 symbols × 6 TF-mode = 24\n"""',
        '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - cross-beta-shock-htf 1/24 → PASS_BELOW_0P61 (passer≈0.059%/day)
  - risk-on-off-proxy-htf 0/24 → FAMILY_EXHAUSTED
  - xasset-basis-proxy-htf 0/24 → FAMILY_EXHAUSTED
  - CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity reopen
  - lead-lag EDGE_LIFT paused; SMT PASS_BELOW; basis / risk-on-off exhausted; cross-beta PASS_BELOW — no reopen
  - Next shortest non-paused mechanism = cross-vol-shock-htf
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - ≠ cross-beta; ≠ risk-on-off; ≠ lead-lag; ≠ xasset-basis pair-z; ≠ SMT; ≠ calendar-open-liq

Declared before results (no post-hoc expand / no gate relax):
  Family: cross-vol-shock-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  Refs: EUR/GBP→US30; XAU/XAG→USTEC (index signal-only vol-beta factor)
  TF: H1 (TS=48; look=24; cvs_min=2; retest=48; mode∈{CvsFail,CvsClear,CvsBoth})
       H4 (TS=18; look=12; cvs_min=1; retest=18; same modes)
  Setup: |vol_z|≥Z_HI ∧ β_v≥VOL_BETA_MIN ×CvsMin → Clear/Fail/Both
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""''',
        text,
        count=1,
    )

    DST.write_text(text, encoding="utf-8")
    print("wrote", DST, "bytes", DST.stat().st_size)

    RUN_DST.write_text(
        '''"""CLI: thick-edge Cross-Vol-Shock (CvsFail / CvsClear / CvsBoth) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.cross_vol_shock_htf_v1 import main  # noqa: E402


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
