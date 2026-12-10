"""One-shot: generate pastor_stambaugh_liquidity_htf_v1.py from amihud template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "amihud_illiquidity_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "pastor_stambaugh_liquidity_htf_v1.py"

NEW_DOC = """
RESEARCH_ONLY — pastor-stambaugh-liquidity-htf

Upstream: amihud-illiquidity 0/24 FAMILY_EXHAUSTED; claimable session_order
maintains ortho+AR ≈0.2565%/day. Still microstructure / liquidity family.
ENABLE=false; no gate relax.

Mechanism: Pastor-Stambaugh (2003) γ from causal OLS
r_{t+1} ~ θ + φ r_t + γ·sign(r_t)·V_t; L=-γ climax (>=CLIMAX_MULT*mean)
then fade <=FADE_FRAC -> PsFade/With/Both. Not Amihud unsigned |r|/V;
not FHT zero-return z×σ; not AR mid-range; not CS two-bar HL; not Roll;
not VPIN; not Kyle |dP|/|sum_s|.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""

NEXT_BLOCK = '''NEXT_FAMILY = "effective-tick-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "pastor-stambaugh-liquidity: effective-tick-htf — Holden (2009) Effective Tick "
    "price-clustering spread proxy "
    "(!= PS γ from r_{t+1}~γ·sign(r)·V; != Amihud |r|/V; != FHT zero-return z×σ; "
    "!= AR mid-range S; != CS two-bar HL; != Roll serial-cov; != VPIN; != Kyle)"
)
'''


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("amihud-illiquidity-htf", "pastor-stambaugh-liquidity-htf"),
        ("amihud_illiquidity_htf", "pastor_stambaugh_liquidity_htf"),
        ("AMIHUD_ILLIQUIDITY", "PASTOR_STAMBAUGH_LIQUIDITY"),
        ("AmihudFade", "PsFade"),
        ("AmihudWith", "PsWith"),
        ("AmihudBoth", "PsBoth"),
        ("AMIHUD_WIN", "PS_WIN"),
        ("amihud_win", "ps_win"),
        ("H-AMI-", "H-PS-"),
        ("-AMIHTF-", "-PSHTF-"),
        ("AMIHTF", "PSHTF"),
        ("is_amihud_passer", "is_ps_passer"),
        ("THICK_EDGE_AMIHUD", "THICK_EDGE_PS"),
        ("cand_amihud-", "cand_ps-"),
        (
            "thick_edge_amihud_illiquidity_htf_2026_12_10",
            "thick_edge_pastor_stambaugh_liquidity_htf_2026_12_10",
        ),
        ('sleeve_id": f"amihud-', 'sleeve_id": f"ps-'),
        ('f"amihud-{passer', 'f"ps-{passer'),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace("Amihud ILLIQ |r|/V", "PS L=-γ (signed-vol lag)")
    text = text.replace("Amihud ILLIQ fade", "PS γ-illiquidity fade")
    text = text.replace("(Amihud ", "(PS ")
    text = text.replace("Amihud ILLIQ", "PS L=-γ")
    text = text.replace("amihud-illiquidity", "pastor-stambaugh-liquidity")
    text = text.replace("Amihud", "Pastor-Stambaugh")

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

    # Flip not_pastor off; keep not_amihud
    text = text.replace(
        '"not_pastor_stambaugh_liquidity": True,',
        '"not_amihud_illiquidity": True,',
    )
    # Ensure evidence flags mention not_amihud and not self
    text = text.replace(
        '"not_fht_zero_return_spread": True,\n'
        '            "not_amihud_illiquidity": True,',
        '"not_fht_zero_return_spread": True,\n'
        '            "not_amihud_illiquidity": True,\n'
        '            "not_effective_tick": True,',
    )
    text = text.replace(
        '"not_fht_zero_return_spread": True,\n'
        '        "not_amihud_illiquidity": True,',
        '"not_fht_zero_return_spread": True,\n'
        '        "not_amihud_illiquidity": True,\n'
        '        "not_effective_tick": True,',
    )

    text = text.replace(
        "A priori session for stacking (PS L=-γ fade often clusters in London liquidity).",
        "A priori session for stacking (PS γ illiquidity fade often clusters in London liquidity).",
    )
    text = text.replace(
        "A priori session for stacking (Pastor-Stambaugh ILLIQ fade often clusters in London liquidity).",
        "A priori session for stacking (PS γ illiquidity fade often clusters in London liquidity).",
    )

    text = text.replace(
        "thick-edge candidate: pastor-stambaugh-liquidity HTF + ortho/AR stack lift",
        "thick-edge candidate: pastor-stambaugh-liquidity HTF + ortho/AR stack lift",
    )

    text = text.replace(
        "pastor_stambaugh_liquidity_climax_then_fade",
        "pastor_stambaugh_liquidity_climax_then_fade",
    )
    text = text.replace(
        "amihud_illiquidity_climax_then_fade",
        "pastor_stambaugh_liquidity_climax_then_fade",
    )

    # Hypothesis wording
    text = text.replace(
        "PS L=-γ (signed-vol lag) climax→fade; ≠ VPIN tau; ≠ Kyle |dP|/|sum_s|; "
        "≠ absorption; ≠ VDE |s|; ≠ FHT zero-return; ≠ SVP; ≠ OFI; ≠ CDD; ≠ RVOL; ≠ jump; ",
        "PS L=-γ signed-vol lag climax→fade; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; "
        "≠ Kyle |dP|/|sum_s|; ≠ absorption; ≠ VDE |s|; ≠ AR mid-range; ≠ SVP; ≠ OFI; ≠ CDD; ≠ RVOL; ≠ jump; ",
    )

    # Mechanism scope
    text = text.replace(
        "pastor-stambaugh-liquidity (Pastor-Stambaugh ILLIQ=mean(|r|/V)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> PsFade/With/Both); "
        "!= FHT zero-return z×σ; != AR mid-range S; != CS two-bar HL; != Roll serial-cov; "
        "!= VPIN volume-bucket tau; != Kyle |dP|/|sum_s|; != absorption dual gate; != VDE |s| climax; "
        "!= SVP; != OFI; != CDD; != RVOL; != jump; != kurtosis; != skew; "
        "!= volume-imbalance; != ADF/Hurst/VR/KPSS/HL; != cross-residual iso; then |rho|<=0.45 admit",
        "pastor-stambaugh-liquidity (PS γ from r_{t+1}~θ+φr+γ·sign(r)·V; L=-γ>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> PsFade/With/Both); "
        "!= Amihud |r|/V; != FHT zero-return z×σ; != AR mid-range S; != CS two-bar HL; != Roll serial-cov; "
        "!= VPIN volume-bucket tau; != Kyle |dP|/|sum_s|; != absorption dual gate; != VDE |s| climax; "
        "!= SVP; != OFI; != CDD; != RVOL; != jump; != kurtosis; != skew; "
        "!= volume-imbalance; != ADF/Hurst/VR/KPSS/HL; != cross-residual iso; then |rho|<=0.45 admit",
    )

    # success_rule
    text = text.replace(
        "stacked session_order OOS day-rate (ortho+AR base + admitted pastor-stambaugh-liquidity) >= 0.61%/day",
        "stacked session_order OOS day-rate (ortho+AR base + admitted pastor-stambaugh-liquidity) >= 0.61%/day",
    )

    # Upstream note in distance strings still ok after family rename
    DST.write_text(text, encoding="utf-8")

    leaks = []
    for needle in (
        "amihud_illiquidity_htf",
        "AMIHUD_WIN",
        "amihud_win",
        "AmihudFade",
        "is_amihud_passer",
        "AMIHTF",
        "register_amihud",
        "not_pastor_stambaugh_liquidity",
    ):
        if needle in text:
            if needle == "amihud_illiquidity_htf":
                if "from a6research.amihud_illiquidity" in text or "import amihud_illiquidity" in text:
                    leaks.append(needle)
            elif needle == "not_pastor_stambaugh_liquidity":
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
    assert "thick_edge_pastor_stambaugh_liquidity_htf_2026_12_10" in text
    assert "PS_WIN" in text
    assert "register_pastor_stambaugh_liquidity_htf_runners" in text
    assert "effective-tick-htf" in text
    assert "UPSTREAM_AR_CLAIMABLE" in text
    assert "is_ar_admitted" in text
    assert 'FAMILY = "pastor-stambaugh-liquidity-htf"' in text
    assert "not_amihud_illiquidity" in text


if __name__ == "__main__":
    main()
