"""One-shot: generate cross_dispersion_htf_v1.py + runner from cross-corr-break template."""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "cross_corr_break_htf_v1.py"
DST = REPO / "lib" / "a6research" / "cross_dispersion_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_cross_dispersion_htf_v1.py"


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("cross_corr_break_htf", "cross_dispersion_htf"),
        ("cross-corr-break-htf", "cross-dispersion-htf"),
        ("cross-corr-break ", "cross-dispersion "),
        ("CROSS_CORR_BREAK", "CROSS_DISPERSION"),
        ("CCBHTF", "CDSPHTF"),
        ("CcbBoth", "CdspBoth"),
        ("CcbClear", "CdspClear"),
        ("CcbFail", "CdspFail"),
        ("CCB_PAIR", "CDSP_PAIR"),
        ("ccb_pair", "cdsp_pair"),
        ("ccb_pairs", "cdsp_pairs"),
        ("no_ccb_pair", "no_cdsp_pair"),
        ("uses_cross_corr_break", "uses_cross_dispersion"),
        ("cross_corr_break_clear_fail_under_corr_max_gate", "cross_dispersion_clear_fail_under_disp_z_gate"),
        ("ccb_min_bars", "cdsp_min_bars"),
        ("CCB_MIN_H1", "CDSP_MIN_H1"),
        ("CCB_MIN_H4", "CDSP_MIN_H4"),
        ("assert_cross_corr_break_htf_geometry", "assert_cross_dispersion_htf_geometry"),
        ("register_cross_corr_break_htf_runners", "register_cross_dispersion_htf_runners"),
        (
            "thick_edge_cross_corr_break_htf_2026_12_10",
            "thick_edge_cross_dispersion_htf_2026_12_10",
        ),
        (
            "cross-vol / cross-beta / risk-on-off / xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag",
            "cross-corr / cross-vol / cross-beta / risk-on-off / xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag",
        ),
        ("CORR_MAX", "DISP_FLOOR"),
        ("corr_max", "disp_floor"),
        ("cross_corr_break_z_corr_max_gate_clear_fail", "cross_dispersion_z_disp_floor_gate_clear_fail"),
        ("break_z>=Z_HI and corr<=CORR_MAX", "disp_z>=Z_HI and disp_level>=DISP_FLOOR"),
        ("break_z≥Z_HI ∧ corr≤CORR_MAX", "disp_z≥Z_HI ∧ disp≥DISP_FLOOR"),
        ("break_z≥Z_HI ∧ corr≤DISP_FLOOR", "disp_z≥Z_HI ∧ disp≥DISP_FLOOR"),
        ("index signal-only corr-break residual factor", "index signal-only dispersion-shock residual factor"),
        (
            "Setup: break_z≥Z_HI ∧ corr≤CORR_MAX ×CcbMin → Clear/Fail/Both",
            "Setup: disp_z≥Z_HI ∧ disp≥DISP_FLOOR ×CdspMin → Clear/Fail/Both",
        ),
        (
            "Setup: break_z≥Z_HI ∧ corr≤DISP_FLOOR ×CdspMin → Clear/Fail/Both",
            "Setup: disp_z≥Z_HI ∧ disp≥DISP_FLOOR ×CdspMin → Clear/Fail/Both",
        ),
        ("CcbMin", "CdspMin"),
        ("H-CCBHTF-", "H-CDSPHTF-"),
        ("THICK_EDGE_CCBHTF", "THICK_EDGE_CDSPHTF"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Next after dispersion = cross-idio (idiosyncratic residual vs EW cross-section).
    text = text.replace(
        'NEXT_FAMILY = "cross-dispersion-htf"',
        'NEXT_FAMILY = "cross-idio-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "cross-dispersion-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "cross-idio-htf"',
    )
    text = text.replace('FAMILY = "cross-dispersion-htf"', 'FAMILY = "cross-dispersion-htf"')

    if "CROSS_CORR_EXHAUSTED" not in text:
        text = text.replace(
            "CROSS_VOL_EXHAUSTED = True\n",
            "CROSS_VOL_EXHAUSTED = True\n"
            "CROSS_CORR_EXHAUSTED = True\n",
        )

    imp_pat = re.compile(
        r"from a6research\.cross_dispersion_htf_strats_v1 import \(.*?\)",
        re.S,
    )
    new_imp = """from a6research.cross_dispersion_htf_strats_v1 import (  # type: ignore  # noqa: E402
    DISP_FLOOR,
    CDSP_MIN_H1,
    CDSP_MIN_H4,
    CDSP_PAIR,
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
    assert_cross_dispersion_htf_geometry,
    clear_ref_cache,
    register_cross_dispersion_htf_runners,
    set_ref_bars,
)"""
    if not imp_pat.search(text):
        raise SystemExit("import block not found after replace")
    text = imp_pat.sub(new_imp, text, count=1)

    # Fix leftover corr wording after CORR_MAX→DISP_FLOOR.
    text = text.replace("corr≤DISP_FLOOR", "disp≥DISP_FLOOR")
    text = text.replace("corr<=DISP_FLOOR", "disp>=DISP_FLOOR")
    text = text.replace("and corr<=", "and disp>=")
    text = text.replace("break_z>=Z_HI", "disp_z>=Z_HI")
    text = text.replace("break_z≥Z_HI", "disp_z≥Z_HI")
    text = text.replace("corr_max=", "disp_floor=")
    text = text.replace('"corr_max"', '"disp_floor"')
    text = text.replace('"disp_floor"', '"disp_floor"')

    text = text.replace(
        "（跨市離散衝擊殘差代理；≠ cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／",
        "（跨市特異殘差代理；≠ cross-dispersion／cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／",
    )
    text = text.replace(
        "（跨市離散衝擊殘差代理；≠ cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／pair 基差 z；",
        "（跨市特異殘差代理；≠ cross-dispersion／cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／pair 基差 z；",
    )

    if "cross_corr_exhausted" not in text:
        text = text.replace(
            '"cross_vol_exhausted": CROSS_VOL_EXHAUSTED,',
            '"cross_vol_exhausted": CROSS_VOL_EXHAUSTED,\n'
            '        "cross_corr_exhausted": CROSS_CORR_EXHAUSTED,',
        )

    text = re.sub(
        r'^"""[\s\S]*?Declared cells: 4 symbols × 6 TF-mode = 24\n"""',
        '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - cross-corr-break-htf 0/24 → FAMILY_EXHAUSTED (near≈0.018%/day)
  - cross-vol-shock-htf 0/24 → FAMILY_EXHAUSTED (near≈0.044%/day)
  - cross-beta-shock-htf 1/24 → PASS_BELOW_0P61 (passer≈0.059%/day)
  - risk-on-off-proxy-htf 0/24 → FAMILY_EXHAUSTED
  - xasset-basis-proxy-htf 0/24 → FAMILY_EXHAUSTED
  - CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity reopen
  - lead-lag EDGE_LIFT paused; SMT PASS_BELOW; basis / risk-on-off / cross-vol / cross-corr exhausted; cross-beta PASS_BELOW — no reopen
  - Next shortest non-paused mechanism = cross-dispersion-htf
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - ≠ cross-corr; ≠ cross-vol; ≠ cross-beta; ≠ risk-on-off; ≠ lead-lag; ≠ xasset-basis pair-z; ≠ SMT; ≠ calendar-open-liq

Declared before results (no post-hoc expand / no gate relax):
  Family: cross-dispersion-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  Refs: EUR/GBP→US30; XAU/XAG→USTEC (index signal-only dispersion-shock residual factor)
  TF: H1 (TS=48; look=24; cdsp_min=2; retest=48; mode∈{CdspFail,CdspClear,CdspBoth})
       H4 (TS=18; look=12; cdsp_min=1; retest=18; same modes)
  Setup: disp_z≥Z_HI ∧ disp≥DISP_FLOOR ×CdspMin → Clear/Fail/Both
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""''',
        text,
        count=1,
    )

    # Mechanism narrative patch in scope.
    text = text.replace(
        (
            "cross-dispersion: corr=Pearson(rb,rf); break_z=−z(corr); "
            "book_z=z(Σrb); "
            f"arm break_z≥Z_HI="
        ),
        (
            "cross-dispersion: disp=mean(|rb−rf|); disp_z=z(disp); "
            "rel_z=z(Σ(rb−rf)); "
            "arm disp_z≥Z_HI="
        ),
    )
    # The f-string above won't match because Z_HI is already expanded in source.
    text = re.sub(
        r'cross-dispersion: corr=Pearson\(rb,rf\); break_z=−z\(corr\);[\s\S]*?'
        r'≠ week/month/quarter-open liquidity; ≠ calendar / session-range / bar /[\s\S]*?'
        r'meanrev-stat / OPENING_GAP / BAR_OHLC / HCW / overlap / event / rollover"',
        (
            "cross-dispersion: disp=mean(|rb−rf|); disp_z=z(disp); "
            "rel_z=z(Σ(rb−rf)); "
            f"arm disp_z≥Z_HI={{Z_HI}} ∧ disp≥DISP_FLOOR={{DISP_FLOOR}} ×CdspMin "
            "(refs EUR/GBP→US30; XAU/XAG→USTEC); "
            "dir=sign(rel_z); "
            "CdspClear=disp_z extends >=EXT_Z; CdspFail=disp_z<=Z_FAIL dispersion-collapse fade; CdspBoth Clear first; "
            "≠ cross-corr Pearson-break; ≠ cross-vol abs-vol residual; ≠ cross-beta return-residual; "
            "≠ risk-on-off high-corr |idx_z|; "
            "≠ lead-lag return-sign copy; ≠ SMT swing; ≠ pair basis-z; "
            "≠ week/month/quarter-open liquidity; ≠ calendar / session-range / bar / "
            'meanrev-stat / OPENING_GAP / BAR_OHLC / HCW / overlap / event / rollover"'
        ),
        text,
        count=1,
    )
    # Fix the accidental literal braces from the f-string above.
    text = text.replace("{Z_HI}", '" + str(Z_HI) + "')  # noop-ish; better fix below
    # Simpler: rewrite mechanism string after generation via known constants.
    text = text.replace(
        "arm disp_z≥Z_HI={Z_HI} ∧ disp≥DISP_FLOOR={DISP_FLOOR} ×CdspMin ",
        "arm disp_z≥Z_HI=\" + str(Z_HI) + \" ∧ disp≥DISP_FLOOR=\" + str(DISP_FLOOR) + \" ×CdspMin ",
    )

    # Exhausted context: add corr-break.
    text = text.replace(
        "cross-vol-shock 0/24 exhausted; cross-beta-shock 1/24 PASS_BELOW; ",
        "cross-corr-break 0/24 exhausted; cross-vol-shock 0/24 exhausted; cross-beta-shock 1/24 PASS_BELOW; ",
    )

    # Hypothesis string leftovers.
    text = text.replace(
        "break_z>=Z_HI and disp>=DISP_FLOOR -> Clear/Fail ",
        "disp_z>=Z_HI and disp>=DISP_FLOOR -> Clear/Fail ",
    )
    text = text.replace(
        "(!= cross-beta / risk-on-off / lead-lag / basis-z / SMT / calendar-open-liq); ",
        "(!= cross-corr / cross-vol / cross-beta / risk-on-off / lead-lag / basis-z / SMT / calendar-open-liq); ",
    )
    text = text.replace(
        "title\": \"thick-edge candidate: cross-asset vol-shock residual HTF\"",
        "title\": \"thick-edge candidate: cross-asset dispersion-shock residual HTF\"",
    )
    text = text.replace(
        "look_bars={LOOK_H1} ccb_min_bars_h1=",
        "look_bars={LOOK_H1} cdsp_min_bars_h1=",
    )
    # print line may already be renamed for cdsp_min
    text = text.replace("ccb_min_bars_h1=", "cdsp_min_bars_h1=")
    text = text.replace("ccb_min_bars_h4=", "cdsp_min_bars_h4=")

    DST.write_text(text, encoding="utf-8")
    print("wrote", DST, "bytes", DST.stat().st_size)

    RUN_DST.write_text(
        '''"""CLI: thick-edge Cross-Dispersion (CdspFail / CdspClear / CdspBoth) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.cross_dispersion_htf_v1 import main  # noqa: E402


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
                "cross_corr_exhausted": summary.get("cross_corr_exhausted"),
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
