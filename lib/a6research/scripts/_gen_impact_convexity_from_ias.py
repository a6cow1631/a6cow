"""One-shot generator: impact_asymmetry_htf_v1.py -> impact_convexity_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "impact_asymmetry_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "impact_convexity_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_impact_convexity_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — impact-convexity-htf

Upstream: impact-asymmetry 0/24 FAMILY_EXHAUSTED; claimable
session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: signed-volume shock → permanent residual share vs shock-size
nonlinear curvature; ICX=|β2| from OLS π≈β0+β1x+β2x² (x=|s|/mean|s|);
κ=β2; climax (|κ|) then fade -> IcxFade/With/Both. Not IAS buy/sell
asymmetry; not PTIS level mean share; not TID temporary mid HL; not Kyle
linear λ; not resilience HL-range recovery; not depth-replenishment
volume refill HL; not quote-slope level λ; not PIN B/S; not ES−RS; not
Amihud |r|/V; not VPIN; not OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY = "impact-term-structure-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "impact-convexity: impact-term-structure-htf — short vs long horizon "
    "permanent residual share gap (term structure of permanent impact) "
    "(≠ ICX π-vs-size curvature; ≠ IAS buy/sell asymmetry; ≠ PTIS single-H "
    "level; ≠ TID temporary HL; ≠ Kyle linear λ; ≠ RHL; ≠ DR; ≠ QS; "
    "≠ PIN/ES−RS/Amihud/VPIN/OFI)"
)'''


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("no future import")
    src = HEADER + raw[idx:]

    ordered = [
        (
            "from a6research.impact_asymmetry_htf_strats_v1 import",
            "from a6research.impact_convexity_htf_strats_v1 import",
        ),
        (
            "assert_impact_asymmetry_htf_geometry",
            "assert_impact_convexity_htf_geometry",
        ),
        (
            "register_impact_asymmetry_htf_runners",
            "register_impact_convexity_htf_runners",
        ),
        ('FAMILY = "impact-asymmetry-htf"', 'FAMILY = "impact-convexity-htf"'),
        (
            'REPO_ROOT / "research" / "evidence" / "thick_edge_impact_asymmetry_htf_2026_12_10"',
            'REPO_ROOT / "research" / "evidence" / "thick_edge_impact_convexity_htf_2026_12_10"',
        ),
        ("UPSTREAM_PTIS = (", "UPSTREAM_IAS = ("),
        (
            '    / "thick_edge_perm_temp_impact_share_htf_2026_12_10"',
            '    / "thick_edge_impact_asymmetry_htf_2026_12_10"',
        ),
        ("IAS_WIN", "ICX_WIN"),
        ("ias_win", "icx_win"),
        ('f"{symbol}-IASHTF-{spec[\'tf\']}"', 'f"{symbol}-ICXHTF-{spec[\'tf\']}"'),
        ('"runner": "impact_asymmetry_htf"', '"runner": "impact_convexity_htf"'),
        ("impact_asymmetry_htf", "impact_convexity_htf"),
        ("impact-asymmetry-htf", "impact-convexity-htf"),
        ("THICK_EDGE_IASHTF", "THICK_EDGE_ICXHTF"),
        ("THICK_EDGE_IAS ", "THICK_EDGE_ICX "),
        ("H-IAS-", "H-ICX-"),
        ("is_ias_passer", "is_icx_passer"),
        ('f"ias-{passer', 'f"icx-{passer'),
        ("IasFade/With/Both", "IcxFade/With/Both"),
        (
            'entry_rule": "impact_asymmetry_climax_then_fade"',
            'entry_rule": "impact_convexity_climax_then_fade"',
        ),
        (
            "# A priori session for stacking (impact asymmetry fade often clusters in London liquidity).",
            "# A priori session for stacking (impact convexity fade often clusters in London liquidity).",
        ),
        (
            "buy/sell perm residual share asymmetry climax→fade",
            "perm residual share vs shock-size curvature climax→fade",
        ),
        (
            "thick-edge candidate: impact-asymmetry HTF + ortho/AR stack lift",
            "thick-edge candidate: impact-convexity HTF + ortho/AR stack lift",
        ),
        (
            'source": "impact_asymmetry_htf_resample_wf"',
            'source": "impact_convexity_htf_resample_wf"',
        ),
        ('"wave": "THICK_EDGE_IAS"', '"wave": "THICK_EDGE_ICX"'),
        ("THICK_EDGE_IAS", "THICK_EDGE_ICX"),
        ('role\": \"THICK_EDGE_IAS\"', 'role\": \"THICK_EDGE_ICX\"'),
    ]
    for a, b in ordered:
        src = src.replace(a, b)

    # Patch NEXT
    start = src.find("NEXT_FAMILY = ")
    if start < 0:
        raise SystemExit("NEXT_FAMILY missing")
    note_start = src.find("NEXT_FAMILY_NOTE = (", start)
    if note_start < 0:
        raise SystemExit("NEXT_FAMILY_NOTE missing")
    depth = 0
    i = note_start + len("NEXT_FAMILY_NOTE = ")
    end = None
    while i < len(src):
        ch = src[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
        i += 1
    if end is None:
        raise SystemExit("unclosed NEXT_FAMILY_NOTE")
    src = src[:start] + NEXT_NOTE + src[end:]

    # Fix UPSTREAM path if generator overwrote evidence dir
    src = src.replace(
        "UPSTREAM_IAS = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_impact_convexity_htf_2026_12_10"\n'
        ")",
        "UPSTREAM_IAS = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_impact_asymmetry_htf_2026_12_10"\n'
        ")",
    )

    if '"not_impact_asymmetry": True' not in src:
        src = src.replace(
            '"not_perm_temp_impact_share": True,',
            '"not_perm_temp_impact_share": True,\n'
            '        "not_impact_asymmetry": True,',
        )

    src = src.replace(
        "admitted impact-asymmetry) >= 0.61%/day",
        "admitted impact-convexity) >= 0.61%/day",
    )
    src = src.replace(
        "temp-impact-decay (IAS=|μ_buy−μ_sell| of clip((mid[j+H]-m0)/δ,0,2) after signed-volume shock"
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> IcxFade/With/Both); "
        "!= Kyle permanent λ; != resilience HL-range recovery; != depth-replenishment volume HL; "
        "!= quote-slope level λ=((H-L)/mid)/log1p(V); != PIN B/S; != ES−RS; ",
        "impact-convexity (ICX=|β2| of OLS π≈β0+β1x+β2x², x=|s|/mean|s|, after signed-volume shock)"
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> IcxFade/With/Both); "
        "!= IAS buy/sell asymmetry; != PTIS level mean share; != TID temporary mid HL; "
        "!= Kyle linear λ; != resilience HL-range recovery; != depth-replenishment volume HL; "
        "!= quote-slope level λ=((H-L)/mid)/log1p(V); != PIN B/S; != ES−RS; ",
    )
    src = src.replace(
        "IAS=|μ_buy−μ_sell| of clip((mid[j+H]-m0)/δ,0,2) after signed-volume shock",
        "ICX=|β2| of OLS π≈β0+β1x+β2x² (x=|s|/mean|s|) after signed-volume shock",
    )
    src = src.replace(
        "session_order_token_ortho_base_plus_ias_admitted",
        "session_order_token_ortho_base_plus_icx_admitted",
    )
    src = src.replace(
        "≠ PTIS level share; ≠ TID temporary HL; ≠ Kyle permanent λ; ≠ RHL range-HL; ≠ DR volume HL; ≠ quote-slope λ; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ VPIN; ≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; ",
        "≠ IAS buy/sell asymmetry; ≠ PTIS level share; ≠ TID temporary HL; ≠ Kyle linear λ; ≠ RHL range-HL; ≠ DR volume HL; ≠ quote-slope λ; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ VPIN; ≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; ",
    )
    src = src.replace('"ias_win"', '"icx_win"')
    src = src.replace("ias_win=", "icx_win=")
    src = src.replace('"ias_win":', '"icx_win":')
    src = src.replace(
        "impact asymmetry fade often clusters",
        "impact convexity fade often clusters",
    )

    DST.write_text(src, encoding="utf-8")
    RUNNER.write_text(
        '"""CLI: impact-convexity HTF (π-vs-size curvature + ortho/AR stack)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n\n'
        "from a6research.impact_convexity_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {DST}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
