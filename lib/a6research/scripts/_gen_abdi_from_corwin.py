"""One-shot: generate abdi_ranaldo_spread_htf_v1.py from corwin-schultz template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "corwin_schultz_spread_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "abdi_ranaldo_spread_htf_v1.py"

NEW_DOC = """
RESEARCH_ONLY — abdi-ranaldo-spread-htf

Upstream: corwin-schultz-spread 0/24 FAMILY_EXHAUSTED; claimable ortho≈0.239%/day
(roll lift ≈0.253% reported separately, not frozen into base). Still microstructure.
ENABLE=false; no gate relax.

Mechanism: Abdi-Ranaldo (2017) mid-range vs close effective spread
S=2√max((c−η_t)(c−η_{t−1}),0) climax (>=CLIMAX_MULT*rolling mean) then fade
<=FADE_FRAC -> ARFade/With/Both. Not CS two-bar HL α; not Roll serial-cov;
not VPIN; not Kyle; not amihud.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""

NEXT_BLOCK = '''NEXT_FAMILY = "fht-zero-return-spread-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after abdi-ranaldo-spread: "
    "fht-zero-return-spread-htf — FHT zero-return latent liquidity spread then fade "
    "(!= Abdi-Ranaldo mid-range S; != Corwin-Schultz two-bar HL; != Roll serial-cov; "
    "!= VPIN; != Kyle; != amihud)"
)
'''


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("corwin-schultz-spread-htf", "abdi-ranaldo-spread-htf"),
        ("corwin_schultz_spread_htf", "abdi_ranaldo_spread_htf"),
        ("CORWIN_SCHULTZ_SPREAD", "ABDI_RANALDO_SPREAD"),
        ("CSFade", "ARFade"),
        ("CSWith", "ARWith"),
        ("CSBoth", "ARBoth"),
        ("CS_PAIR", "AR_PAIR"),
        ("cs_pair", "ar_pair"),
        ("H-CS-", "H-AR-"),
        ("-CSHTF-", "-ARHTF-"),
        ("CSHTF", "ARHTF"),
        ("is_cs_passer", "is_ar_passer"),
        ("THICK_EDGE_CS", "THICK_EDGE_AR"),
        ("THICK_EDGE_CORWIN", "THICK_EDGE_ABDI"),
        ("cand_cs-", "cand_ar-"),
        ("thick_edge_corwin_schultz_spread_htf_2026_12_10", "thick_edge_abdi_ranaldo_spread_htf_2026_12_10"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Leftover CS / Corwin wording
    text = text.replace("Corwin-Schultz two-bar HL S", "Abdi-Ranaldo mid-range S")
    text = text.replace("Corwin-Schultz HL S", "Abdi-Ranaldo mid-range S")
    text = text.replace("CS HL-spread fade", "AR mid-range-spread fade")
    text = text.replace("CS spread fade", "AR spread fade")
    text = text.replace("CS S", "AR S")
    text = text.replace("(CS ", "(AR ")
    text = text.replace("CS ", "AR ")
    text = text.replace("corwin-schultz", "abdi-ranaldo")
    text = text.replace("Corwin–Schultz", "Abdi–Ranaldo")
    text = text.replace("Corwin-Schultz", "Abdi-Ranaldo")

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

    # Ensure not_corwin flag
    if '"not_corwin_schultz_spread"' not in text:
        text = text.replace(
            '"not_roll_effective_spread": True,',
            '"not_roll_effective_spread": True,\n            "not_corwin_schultz_spread": True,',
        )
        text = text.replace(
            '"not_roll_effective_spread": True,\n        "not_amihud_illiquidity": True,',
            '"not_roll_effective_spread": True,\n        "not_corwin_schultz_spread": True,\n        "not_amihud_illiquidity": True,',
        )

    text = text.replace(
        "abdi_ranaldo_spread_climax_then_fade",
        "abdi_ranaldo_spread_climax_then_fade",
    )
    # After renames, entry_rule may still say corwin path if missed
    text = text.replace(
        "corwin_schultz_spread_climax_then_fade",
        "abdi_ranaldo_spread_climax_then_fade",
    )

    text = text.replace(
        "A priori session for stacking (AR mid-range-spread fade often clusters in London liquidity).",
        "A priori session for stacking (AR mid-range-spread fade often clusters in London liquidity).",
    )

    text = text.replace(
        "Abdi-Ranaldo mid-range S climax→fade",
        "Abdi-Ranaldo mid-range S climax→fade",
    )
    text = text.replace(
        "Abdi-Ranaldo mid-range S>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> ARFade/With/Both",
        "Abdi-Ranaldo mid-range S>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> ARFade/With/Both",
    )

    # Fix leftover roll title if any
    text = text.replace(
        "thick-edge candidate: roll-effective-spread HTF + ortho stack lift",
        "thick-edge candidate: abdi-ranaldo-spread HTF + ortho stack lift",
    )
    text = text.replace(
        "roll-effective-spread (Abdi-Ranaldo mid-range S>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> ARFade/With/Both); ",
        "abdi-ranaldo-spread (Abdi-Ranaldo mid-range S>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> ARFade/With/Both); ",
    )
    text = text.replace(
        "stacked session_order OOS day-rate (ortho base + admitted roll-effective-spread) >= 0.61%/day",
        "stacked session_order OOS day-rate (ortho base + admitted abdi-ranaldo-spread) >= 0.61%/day",
    )

    DST.write_text(text, encoding="utf-8")
    leaks = []
    for needle in (
        "corwin_schultz_spread_htf",
        "CS_PAIR",
        "cs_pair",
        "CSFade",
        "is_cs_passer",
        "CSHTF",
        "abdi-ranaldo-spread-htf",  # should be present as FAMILY string — skip
    ):
        if needle in (
            "corwin_schultz_spread_htf",
            "CS_PAIR",
            "cs_pair",
            "CSFade",
            "is_cs_passer",
            "CSHTF",
        ) and needle in text:
            leaks.append(needle)
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    if leaks:
        print("LEAKS:", leaks)
    else:
        print("no critical leaks")
    m = re.search(r'NEXT_FAMILY = "([^"]+)"', text)
    print("NEXT_FAMILY=", m.group(1) if m else None)
    assert "thick_edge_abdi_ranaldo_spread_htf_2026_12_10" in text
    assert "AR_PAIR" in text
    assert "register_abdi_ranaldo_spread_htf_runners" in text
    assert "fht-zero-return-spread-htf" in text
    assert "not_corwin_schultz_spread" in text


if __name__ == "__main__":
    main()
