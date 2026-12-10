"""One-shot: generate corwin_schultz_spread_htf_v1.py from roll template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "roll_effective_spread_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "corwin_schultz_spread_htf_v1.py"

NEW_DOC = """
RESEARCH_ONLY — corwin-schultz-spread-htf

Upstream: roll-effective-spread 2/24 PASS_BELOW; session_order≈0.253%/day
(ortho base≈0.239%; lift +0.014pp). Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: Corwin-Schultz (2012) two-bar high-low effective spread
S=2(e^α−1)/(1+e^α) climax (>=CLIMAX_MULT*rolling mean) then fade <=FADE_FRAC
-> CSFade/With/Both. Not Roll serial-cov; not VPIN; not Kyle; not amihud.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""

NEXT_BLOCK = '''NEXT_FAMILY = "abdi-ranaldo-spread-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after corwin-schultz-spread: "
    "abdi-ranaldo-spread-htf — Abdi-Ranaldo mid-range effective-spread proxy then fade "
    "(!= Corwin-Schultz two-bar HL; != Roll serial-cov S; != VPIN; != Kyle; != amihud)"
)
'''


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("roll-effective-spread-htf", "corwin-schultz-spread-htf"),
        ("roll_effective_spread_htf", "corwin_schultz_spread_htf"),
        ("ROLL_EFFECTIVE_SPREAD", "CORWIN_SCHULTZ_SPREAD"),
        ("RollFade", "CSFade"),
        ("RollWith", "CSWith"),
        ("RollBoth", "CSBoth"),
        ("COV_WIN", "CS_PAIR"),
        ("cov_win", "cs_pair"),
        ("H-RES-", "H-CS-"),
        ("-RESHTF-", "-CSHTF-"),
        ("RESHTF", "CSHTF"),
        ("is_res_passer", "is_cs_passer"),
        ("THICK_EDGE_RES", "THICK_EDGE_CS"),
        ("THICK_EDGE_ROLL", "THICK_EDGE_CORWIN"),
        ("cand_res-", "cand_cs-"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Leftover Roll wording
    text = text.replace("Roll serial-cov S", "Corwin-Schultz HL S")
    text = text.replace("Roll S", "CS S")
    text = text.replace("Roll ", "CS ")
    text = text.replace("(Roll ", "(CS ")
    text = text.replace("roll spread fade", "CS spread fade")
    text = text.replace("Roll spread fade", "CS spread fade")

    parts = text.split('"""', 2)
    if len(parts) < 3:
        raise RuntimeError("docstring split failed")
    text = '"""' + NEW_DOC + '"""' + parts[2]

    text = re.sub(
        r"NEXT_FAMILY = \".*?\"\nNEXT_FAMILY_NOTE = \(\n(?:.*\n)*?\)\n",
        NEXT_BLOCK,
        text,
        count=1,
    )

    # Upstream note: this layer stacks on roll-lifted base ≈0.253
    text = text.replace(
        "UPSTREAM_ORTHO_OOS = 0.002390",
        "UPSTREAM_ORTHO_OOS = 0.002390  # ortho sleeve base; roll lift reported separately",
    )

    # Ensure not_roll flag
    if '"not_roll_effective_spread"' not in text:
        text = text.replace(
            '"not_vpin_toxicity_proxy": True,',
            '"not_vpin_toxicity_proxy": True,\n            "not_roll_effective_spread": True,',
        )
        text = text.replace(
            '"not_vpin_toxicity_proxy": True,\n        "not_amihud_illiquidity": True,',
            '"not_vpin_toxicity_proxy": True,\n        "not_roll_effective_spread": True,\n        "not_amihud_illiquidity": True,',
        )

    text = text.replace(
        "roll_effective_spread_climax_then_fade",
        "corwin_schultz_spread_climax_then_fade",
    )
    text = text.replace(
        "A priori session for stacking (CS spread fade often clusters in London liquidity).",
        "A priori session for stacking (CS HL-spread fade often clusters in London liquidity).",
    )

    # Hypothesis: replace leftover Roll cov wording after renames
    text = text.replace(
        "S=2*sqrt(max(-Cov(dp,dp_lag),0)) climax→fade",
        "Corwin-Schultz two-bar HL S climax→fade",
    )
    text = text.replace(
        "S=2*sqrt(max(-Cov(dp,dp_lag),0)) >=CLIMAX_MULT*mean then fade <=FADE_FRAC -> CSFade/With/Both",
        "Corwin-Schultz HL S>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> CSFade/With/Both",
    )

    # Import block: COV_WIN was renamed to CS_PAIR already via COV_WIN->CS_PAIR
    # Mode names MODE_NAMES already from strats

    DST.write_text(text, encoding="utf-8")
    leaks = []
    for needle in (
        "roll_effective_spread_htf",
        "COV_WIN",
        "cov_win",
        "RollFade",
        "is_res_passer",
        "RESHTF",
    ):
        if needle in text:
            leaks.append(needle)
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    if leaks:
        print("LEAKS:", leaks)
    else:
        print("no critical leaks")
    m = re.search(r'NEXT_FAMILY = "([^"]+)"', text)
    print("NEXT_FAMILY=", m.group(1) if m else None)
    assert "thick_edge_corwin_schultz_spread_htf_2026_12_10" in text
    assert "CS_PAIR" in text
    assert "register_corwin_schultz_spread_htf_runners" in text
    assert "abdi-ranaldo-spread-htf" in text


if __name__ == "__main__":
    main()
