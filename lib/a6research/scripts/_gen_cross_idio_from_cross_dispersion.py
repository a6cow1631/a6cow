"""One-shot: generate cross_idio_htf_v1.py + runner from cross-dispersion template."""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "cross_dispersion_htf_v1.py"
DST = REPO / "lib" / "a6research" / "cross_idio_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_cross_idio_htf_v1.py"


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("cross_dispersion_htf", "cross_idio_htf"),
        ("cross-dispersion-htf", "cross-idio-htf"),
        ("cross-dispersion ", "cross-idio "),
        ("CROSS_DISPERSION", "CROSS_IDIO"),
        ("CDSPHTF", "CIDIOHTF"),
        ("CdspBoth", "CidioBoth"),
        ("CdspClear", "CidioClear"),
        ("CdspFail", "CidioFail"),
        ("CDSP_PAIR", "CIDIO_PEER"),
        ("cdsp_pair", "cidio_peer"),
        ("cdsp_pairs", "cidio_peers"),
        ("no_cdsp_pair", "no_cidio_peer"),
        ("uses_cross_dispersion", "uses_cross_idio"),
        ("cross_dispersion_clear_fail_under_disp_z_gate", "cross_idio_clear_fail_under_idio_z_gate"),
        ("cdsp_min_bars", "cidio_min_bars"),
        ("CDSP_MIN_H1", "CIDIO_MIN_H1"),
        ("CDSP_MIN_H4", "CIDIO_MIN_H4"),
        ("assert_cross_dispersion_htf_geometry", "assert_cross_idio_htf_geometry"),
        ("register_cross_dispersion_htf_runners", "register_cross_idio_htf_runners"),
        (
            "thick_edge_cross_dispersion_htf_2026_12_10",
            "thick_edge_cross_idio_htf_2026_12_10",
        ),
        (
            "cross-corr / cross-vol / cross-beta / risk-on-off / xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag",
            "cross-dispersion / cross-corr / cross-vol / cross-beta / risk-on-off / xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag",
        ),
        ("DISP_FLOOR", "IDIO_FLOOR"),
        ("disp_floor", "idio_floor"),
        ("cross_dispersion_z_disp_floor_gate_clear_fail", "cross_idio_z_idio_floor_gate_clear_fail"),
        ("disp_z>=Z_HI and disp_level>=IDIO_FLOOR", "abs(idio_z)>=Z_HI and abs_level>=IDIO_FLOOR"),
        ("disp_z≥Z_HI ∧ disp≥IDIO_FLOOR", "|idio_z|≥Z_HI ∧ abs≥IDIO_FLOOR"),
        ("index signal-only dispersion-shock residual factor", "sleeve-peer EW idiosyncratic residual factor"),
        (
            "Setup: disp_z≥Z_HI ∧ disp≥IDIO_FLOOR ×CidioMin → Clear/Fail/Both",
            "Setup: |idio_z|≥Z_HI ∧ abs≥IDIO_FLOOR ×CidioMin → Clear/Fail/Both",
        ),
        ("CdspMin", "CidioMin"),
        ("H-CDSPHTF-", "H-CIDIOHTF-"),
        ("THICK_EDGE_CDSPHTF", "THICK_EDGE_CIDIOHTF"),
        ("disp_z>=Z_HI and disp>=IDIO_FLOOR", "|idio_z|>=Z_HI and abs>=IDIO_FLOOR"),
        ("disp_z≥Z_HI", "|idio_z|≥Z_HI"),
        ("disp_z>=Z_HI", "|idio_z|>=Z_HI"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace(
        'NEXT_FAMILY = "cross-idio-htf"',
        'NEXT_FAMILY = "cross-rank-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "cross-idio-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "cross-rank-htf"',
    )
    text = text.replace('FAMILY = "cross-idio-htf"', 'FAMILY = "cross-idio-htf"')

    if "CROSS_DISPERSION_EXHAUSTED" not in text:
        text = text.replace(
            "CROSS_CORR_EXHAUSTED = True\n",
            "CROSS_CORR_EXHAUSTED = True\n"
            "CROSS_DISPERSION_EXHAUSTED = True\n",
        )

    imp_pat = re.compile(
        r"from a6research\.cross_idio_htf_strats_v1 import \(.*?\)",
        re.S,
    )
    new_imp = """from a6research.cross_idio_htf_strats_v1 import (  # type: ignore  # noqa: E402
    IDIO_FLOOR,
    CIDIO_MIN_H1,
    CIDIO_MIN_H4,
    CIDIO_PEER,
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
    assert_cross_idio_htf_geometry,
    clear_ref_cache,
    register_cross_idio_htf_runners,
    set_ref_bars,
)"""
    if not imp_pat.search(text):
        raise SystemExit("import block not found after replace")
    text = imp_pat.sub(new_imp, text, count=1)

    text = text.replace(
        "（跨市特異殘差代理；≠ cross-dispersion／cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／",
        "（跨市截面排名衝擊代理；≠ cross-idio／cross-dispersion／cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／",
    )

    if "cross_dispersion_exhausted" not in text:
        text = text.replace(
            '"cross_corr_exhausted": CROSS_CORR_EXHAUSTED,',
            '"cross_corr_exhausted": CROSS_CORR_EXHAUSTED,\n'
            '        "cross_dispersion_exhausted": CROSS_DISPERSION_EXHAUSTED,',
        )

    text = re.sub(
        r'^"""[\s\S]*?Declared cells: 4 symbols × 6 TF-mode = 24\n"""',
        '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - cross-dispersion-htf 0/24 → FAMILY_EXHAUSTED (near≈0.070%/day)
  - cross-corr-break-htf 0/24 → FAMILY_EXHAUSTED (near≈0.018%/day)
  - cross-vol-shock-htf 0/24 → FAMILY_EXHAUSTED (near≈0.044%/day)
  - cross-beta-shock-htf 1/24 → PASS_BELOW_0P61 (passer≈0.059%/day)
  - risk-on-off-proxy-htf 0/24 → FAMILY_EXHAUSTED
  - xasset-basis-proxy-htf 0/24 → FAMILY_EXHAUSTED
  - CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity reopen
  - lead-lag EDGE_LIFT paused; SMT PASS_BELOW; basis / risk-on-off / cross-vol / cross-corr / cross-dispersion exhausted; cross-beta PASS_BELOW — no reopen
  - Next shortest non-paused mechanism = cross-idio-htf
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - ≠ cross-dispersion; ≠ cross-corr; ≠ cross-vol; ≠ cross-beta; ≠ risk-on-off; ≠ lead-lag; ≠ xasset-basis pair-z; ≠ SMT; ≠ calendar-open-liq

Declared before results (no post-hoc expand / no gate relax):
  Family: cross-idio-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  Peers: EUR↔GBP; XAU↔XAG (sleeve EW idiosyncratic residual; ≠ index factor)
  TF: H1 (TS=48; look=24; cidio_min=2; retest=48; mode∈{CidioFail,CidioClear,CidioBoth})
       H4 (TS=18; look=12; cidio_min=1; retest=18; same modes)
  Setup: |idio_z|≥Z_HI ∧ abs≥IDIO_FLOOR ×CidioMin → Clear/Fail/Both
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""''',
        text,
        count=1,
    )

    text = re.sub(
        r'cross-idio: disp=mean\(\|rb−rf\|\); disp_z=z\(disp\);[\s\S]*?'
        r'≠ week/month/quarter-open liquidity; ≠ calendar / session-range / bar /[\s\S]*?'
        r'meanrev-stat / OPENING_GAP / BAR_OHLC / HCW / overlap / event / rollover"',
        (
            "cross-idio: idio=r_book−0.5·(r_book+r_peer); idio_z=z(Σidio); "
            "abs_level=mean(|idio|); "
            "arm |idio_z|≥Z_HI=\" + str(Z_HI) + \" ∧ abs≥IDIO_FLOOR=\" + str(IDIO_FLOOR) + \" ×CidioMin "
            "(peers EUR↔GBP; XAU↔XAG); "
            "dir=sign(idio_z); "
            "CidioClear=|idio_z| extends >=EXT_Z; CidioFail=|idio_z|<=Z_FAIL idio-collapse fade; CidioBoth Clear first; "
            "≠ cross-dispersion |gap|; ≠ cross-corr Pearson-break; ≠ cross-vol abs-vol residual; ≠ cross-beta return-residual; "
            "≠ risk-on-off high-corr |idx_z|; "
            "≠ lead-lag return-sign copy; ≠ SMT swing; ≠ pair basis-z; "
            "≠ week/month/quarter-open liquidity; ≠ calendar / session-range / bar / "
            'meanrev-stat / OPENING_GAP / BAR_OHLC / HCW / overlap / event / rollover"'
        ),
        text,
        count=1,
    )

    text = text.replace(
        "cross-corr-break 0/24 exhausted; cross-vol-shock 0/24 exhausted; cross-beta-shock 1/24 PASS_BELOW; ",
        "cross-dispersion 0/24 exhausted; cross-corr-break 0/24 exhausted; cross-vol-shock 0/24 exhausted; cross-beta-shock 1/24 PASS_BELOW; ",
    )

    text = text.replace(
        "|idio_z|>=Z_HI and abs>=IDIO_FLOOR -> Clear/Fail ",
        "|idio_z|>=Z_HI and abs>=IDIO_FLOOR -> Clear/Fail ",
    )
    text = text.replace(
        "(!= cross-corr / cross-vol / cross-beta / risk-on-off / lead-lag / basis-z / SMT / calendar-open-liq); ",
        "(!= cross-dispersion / cross-corr / cross-vol / cross-beta / risk-on-off / lead-lag / basis-z / SMT / calendar-open-liq); ",
    )
    text = text.replace(
        'title": "thick-edge candidate: cross-asset dispersion-shock residual HTF"',
        'title": "thick-edge candidate: cross-asset idiosyncratic residual HTF"',
    )
    text = text.replace("cdsp_min_bars_h1=", "cidio_min_bars_h1=")
    text = text.replace("cdsp_min_bars_h4=", "cidio_min_bars_h4=")
    text = text.replace("Refs: EUR/GBP→US30; XAU/XAG→USTEC", "Peers: EUR↔GBP; XAU↔XAG")
    text = text.replace("ref_symbol", "ref_symbol")  # keep param name for set_ref_bars
    text = text.replace(
        "index signal-only",
        "sleeve-peer EW",
    )
    # Fix leftover "disp" wording in hypothesis if any.
    text = text.replace("cross-dispersion look=", "cross-idio look=")
    text = text.replace("disp_floor=", "idio_floor=")

    DST.write_text(text, encoding="utf-8")
    print("wrote", DST, "bytes", DST.stat().st_size)

    RUN_DST.write_text(
        '''"""CLI: thick-edge Cross-Idio (CidioFail / CidioClear / CidioBoth) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.cross_idio_htf_v1 import main  # noqa: E402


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
                "cross_dispersion_exhausted": summary.get("cross_dispersion_exhausted"),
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
