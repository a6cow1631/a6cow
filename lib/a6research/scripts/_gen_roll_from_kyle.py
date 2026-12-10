"""One-shot: generate roll_effective_spread_htf_v1.py from kyle template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "kyle_lambda_proxy_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "roll_effective_spread_htf_v1.py"

NEW_DOC = """
RESEARCH_ONLY — roll-effective-spread-htf

Upstream: vpin-toxicity 0/24 FAMILY_EXHAUSTED; stack still ~0.239%/day (ortho base).
Still order-flow / microstructure family (not amihud unsigned |r|/V).
ENABLE=false; no gate relax.

Mechanism: Roll (1984) serial-cov effective spread S=2*sqrt(max(-Cov(dp_t,dp_{t-1}),0))
over COV_WIN climax (>=CLIMAX_MULT*rolling mean) then fade <=FADE_FRAC -> RollFade/With/Both.
Not VPIN volume-bucket tau; not Kyle |dP|/|sum_s|; not amihud |r|/V; not absorption; not VDE/OFI/CDD/SVP/RVOL.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""

NEXT_BLOCK = '''NEXT_FAMILY = "corwin-schultz-spread-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after roll-effective-spread: "
    "corwin-schultz-spread-htf — Corwin-Schultz high-low effective-spread proxy then fade "
    "(!= Roll serial-cov S; != VPIN volume-bucket tau; != Kyle |dP|/|sum_s|; != amihud |r|/V)"
)
'''


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("kyle-lambda-proxy-htf", "roll-effective-spread-htf"),
        ("kyle_lambda_proxy_htf", "roll_effective_spread_htf"),
        ("KYLE_LAMBDA_PROXY", "ROLL_EFFECTIVE_SPREAD"),
        ("KyleFade", "RollFade"),
        ("KyleWith", "RollWith"),
        ("KyleBoth", "RollBoth"),
        ("IMPACT_WIN", "COV_WIN"),
        ("impact_win", "cov_win"),
        ("H-KLP-", "H-RES-"),
        ("klp-", "res-"),
        ("is_klp_passer", "is_res_passer"),
        ("is_kyle_passer", "is_res_passer"),
        ("THICK_EDGE_KLP", "THICK_EDGE_RES"),
        ("THICK_EDGE_KYLE", "THICK_EDGE_ROLL"),
    ]
    for a, b in repls:
        text = text.replace(a, b)
    # Remaining bare "Kyle" in comments/strings after mode renames
    text = text.replace("Kyle λ", "Roll S")
    text = text.replace("Kyle ", "Roll ")
    text = text.replace("(Kyle ", "(Roll ")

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

    # Add not_vpin flag next to not_kyle if present
    if '"not_vpin_toxicity_proxy"' not in text:
        text = text.replace(
            '"not_kyle_lambda_proxy": True,',
            '"not_kyle_lambda_proxy": True,\n            "not_vpin_toxicity_proxy": True,',
        )

    text = text.replace(
        "kyle_lambda_climax_then_fade", "roll_effective_spread_climax_then_fade"
    )
    text = text.replace(
        "A priori session for stacking (Roll S fade often clusters in London liquidity).",
        "A priori session for stacking (Roll spread fade often clusters in London liquidity).",
    )
    # Hypothesis wording: replace leftover kyle-ish magnitude
    text = text.replace("|ΔP|/|Σs|", "Roll serial-cov S")
    text = text.replace("|dP|/|sum_s|", "Roll serial-cov S")
    text = text.replace("λ=", "S=")

    # Fix TF_SPECS key if still impact after rename (should be cov_win)
    text = text.replace('"bucket_bars"', '"cov_win"')  # no-op if absent

    # Ensure COV_WIN imported and used in TF_SPECS - kyle had impact_win: IMPACT_WIN
    # After rename: cov_win: COV_WIN — already done via IMPACT_WIN->COV_WIN and impact_win->cov_win

    # Scope mechanism string cleanup for VPIN distinction
    if "not_vpin_toxicity_proxy" not in text.split("scope = {", 1)[-1][:2500]:
        text = text.replace(
            '"not_kyle_lambda_proxy": True,\n        "not_amihud_illiquidity": True,',
            '"not_kyle_lambda_proxy": True,\n        "not_vpin_toxicity_proxy": True,\n        "not_amihud_illiquidity": True,',
        )

    DST.write_text(text, encoding="utf-8")
    leaks = []
    for needle in (
        "kyle_lambda_proxy_htf",
        "IMPACT_WIN",
        "impact_win",
        "H-KLP",
        "is_klp",
        "vpin-toxicity-proxy-htf",
    ):
        if needle in text and needle != "vpin-toxicity-proxy-htf":
            # vpin may appear in not_vpin comments — check carefully
            leaks.append(needle)
        elif needle == "vpin-toxicity-proxy-htf" and "NEXT_FAMILY" in text:
            # only leak if NEXT_FAMILY still points to vpin
            m = re.search(r'NEXT_FAMILY = "([^"]+)"', text)
            if m and m.group(1) == "vpin-toxicity-proxy-htf":
                leaks.append("NEXT_FAMILY still vpin")
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    if leaks:
        print("LEAKS:", leaks)
    else:
        print("no critical leaks")
    m = re.search(r'NEXT_FAMILY = "([^"]+)"', text)
    print("NEXT_FAMILY=", m.group(1) if m else None)
    assert "thick_edge_roll_effective_spread_htf_2026_12_10" in text
    assert "COV_WIN" in text
    assert "register_roll_effective_spread_htf_runners" in text


if __name__ == "__main__":
    main()
