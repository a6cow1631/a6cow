"""One-shot: generate amihud_illiquidity_htf_v1.py from fht-zero-return template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "fht_zero_return_spread_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "amihud_illiquidity_htf_v1.py"

NEW_DOC = """
RESEARCH_ONLY — amihud-illiquidity-htf

Upstream: fht-zero-return-spread 0/24 FAMILY_EXHAUSTED; claimable session_order
maintains ortho+AR ≈0.2565%/day. Still microstructure / illiquidity family.
ENABLE=false; no gate relax.

Mechanism: Amihud (2002) unsigned |r|/V illiquidity ILLIQ=mean(|r|/V) over
AMIHUD_WIN climax (>=CLIMAX_MULT*rolling mean) then fade <=FADE_FRAC
-> AmihudFade/With/Both. Not FHT zero-return z×σ; not AR mid-range; not CS
two-bar HL; not Roll serial-cov; not VPIN; not Kyle |dP|/|sum_s|.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""

NEXT_BLOCK = '''NEXT_FAMILY = "pastor-stambaugh-liquidity-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "amihud-illiquidity: pastor-stambaugh-liquidity-htf — Pastor-Stambaugh (2003) "
    "liquidity innovation γ from r_{t+1} ~ γ·sign(r_t)·V_t lagged interaction "
    "(!= Amihud unsigned |r|/V; != FHT zero-return z×σ; != AR mid-range S; "
    "!= CS two-bar HL; != Roll serial-cov; != VPIN; != Kyle |dP|/|sum_s|)"
)
'''


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("fht-zero-return-spread-htf", "amihud-illiquidity-htf"),
        ("fht_zero_return_spread_htf", "amihud_illiquidity_htf"),
        ("FHT_ZERO_RETURN_SPREAD", "AMIHUD_ILLIQUIDITY"),
        ("FHTFade", "AmihudFade"),
        ("FHTWith", "AmihudWith"),
        ("FHTBoth", "AmihudBoth"),
        ("FHT_WIN", "AMIHUD_WIN"),
        ("fht_win", "amihud_win"),
        ("H-FHT-", "H-AMI-"),
        ("-FHTHTF-", "-AMIHTF-"),
        ("FHTHTF", "AMIHTF"),
        ("is_fht_passer", "is_amihud_passer"),
        ("THICK_EDGE_FHT", "THICK_EDGE_AMIHUD"),
        ("cand_fht-", "cand_amihud-"),
        (
            "thick_edge_fht_zero_return_spread_htf_2026_12_10",
            "thick_edge_amihud_illiquidity_htf_2026_12_10",
        ),
        ("sleeve_id\": f\"fht-", "sleeve_id\": f\"amihud-"),
        ("f\"fht-{passer", "f\"amihud-{passer"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace("Fong-Holden-Trzcinka", "Amihud")
    text = text.replace("Fong–Holden–Trzcinka", "Amihud")
    text = text.replace("FHT zero-return latent S", "Amihud ILLIQ |r|/V")
    text = text.replace("FHT zero-return-spread fade", "Amihud ILLIQ fade")
    text = text.replace("FHT spread fade", "Amihud ILLIQ fade")
    text = text.replace("(FHT ", "(Amihud ")
    text = text.replace("FHT S", "Amihud ILLIQ")
    text = text.replace("fht-zero-return", "amihud-illiquidity")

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

    # Red-line flags: this family IS amihud — flip not_amihud off; add not_fht
    text = text.replace(
        '"not_amihud_illiquidity": True,',
        '"not_fht_zero_return_spread": True,\n'
        '            "not_pastor_stambaugh_liquidity": True,',
    )
    # scope-level may still have not_amihud — fix remaining at 8-space indent in scope
    text = text.replace(
        '"not_abdi_ranaldo_spread": True,\n'
        '        "not_amihud_illiquidity": True,',
        '"not_abdi_ranaldo_spread": True,\n'
        '        "not_fht_zero_return_spread": True,\n'
        '        "not_pastor_stambaugh_liquidity": True,',
    )
    # If first replace already ate scope's not_amihud via 12-space, ensure scope has not_fht
    if '"not_fht_zero_return_spread": True,' not in text:
        text = text.replace(
            '"not_abdi_ranaldo_spread": True,',
            '"not_abdi_ranaldo_spread": True,\n'
            '            "not_fht_zero_return_spread": True,',
        )

    text = text.replace(
        "A priori session for stacking (Amihud ILLIQ fade often clusters in London liquidity).",
        "A priori session for stacking (Amihud ILLIQ fade often clusters in London liquidity).",
    )
    text = text.replace(
        "A priori session for stacking (FHT zero-return-spread fade often clusters in London liquidity).",
        "A priori session for stacking (Amihud ILLIQ fade often clusters in London liquidity).",
    )

    text = text.replace(
        "thick-edge candidate: amihud-illiquidity HTF + ortho/AR stack lift",
        "thick-edge candidate: amihud-illiquidity HTF + ortho/AR stack lift",
    )
    text = text.replace(
        "thick-edge candidate: fht-zero-return-spread HTF + ortho/AR stack lift",
        "thick-edge candidate: amihud-illiquidity HTF + ortho/AR stack lift",
    )

    # Hypothesis: remove "≠ amihud" self-negation; assert ≠ FHT / Kyle etc.
    text = text.replace(
        "Amihud ILLIQ |r|/V climax→fade; ≠ VPIN tau; ≠ Kyle |dP|/|sum_s|; "
        "≠ absorption; ≠ VDE |s|; ≠ amihud |r|/V; ≠ SVP; ≠ OFI; ≠ CDD; ≠ RVOL; ≠ jump; ",
        "Amihud ILLIQ |r|/V climax→fade; ≠ FHT z×σ; ≠ VPIN tau; ≠ Kyle |dP|/|sum_s|; "
        "≠ absorption; ≠ VDE |s|; ≠ AR mid-range; ≠ SVP; ≠ OFI; ≠ CDD; ≠ RVOL; ≠ jump; ",
    )
    # After renames the hypothesis may still say FHT wording partially
    text = text.replace(
        "fht-zero-return-spread-htf ",
        "amihud-illiquidity-htf ",
    )
    text = text.replace(
        "≠ amihud |r|/V; ",
        "≠ FHT zero-return; ",
    )

    # Mechanism scope string
    text = text.replace(
        "amihud_illiquidity_climax_then_fade",
        "amihud_illiquidity_climax_then_fade",
    )
    text = text.replace(
        "fht_zero_return_spread_climax_then_fade",
        "amihud_illiquidity_climax_then_fade",
    )

    DST.write_text(text, encoding="utf-8")

    leaks = []
    for needle in (
        "fht_zero_return_spread_htf",
        "FHT_WIN",
        "fht_win",
        "FHTFade",
        "is_fht_passer",
        "FHTHTF",
        "register_fht",
        "not_amihud_illiquidity",
    ):
        if needle in text:
            # Allow upstream evidence path mentions of FHT / intentional next notes
            if needle == "fht_zero_return_spread_htf":
                # should only appear if leftover import — evidence paths use thick_edge_fht...
                if "from a6research.fht_zero_return" in text or "import fht_zero" in text:
                    leaks.append(needle)
            elif needle == "not_amihud_illiquidity":
                leaks.append(needle)
            else:
                leaks.append(needle)

    print(f"wrote {DST} bytes={DST.stat().st_size}")
    if leaks:
        print("LEAKS:", leaks)
    else:
        print("no critical leaks")
    m = re.search(r'NEXT_FAMILY = "([^"]+)"', text)
    print("NEXT_FAMILY=", m.group(1) if m else None)
    assert "thick_edge_amihud_illiquidity_htf_2026_12_10" in text
    assert "AMIHUD_WIN" in text
    assert "register_amihud_illiquidity_htf_runners" in text
    assert "pastor-stambaugh-liquidity-htf" in text
    assert "UPSTREAM_AR_CLAIMABLE" in text
    assert "is_ar_admitted" in text
    assert FAMILY_OK(text)


def FAMILY_OK(text: str) -> bool:
    return 'FAMILY = "amihud-illiquidity-htf"' in text


if __name__ == "__main__":
    main()
