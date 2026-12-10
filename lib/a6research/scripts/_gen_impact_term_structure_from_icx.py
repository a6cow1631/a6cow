"""One-shot generator: impact_convexity_htf_v1.py -> impact_term_structure_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "impact_convexity_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "impact_term_structure_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_impact_term_structure_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — impact-term-structure-htf

Upstream: impact-convexity 0/24 FAMILY_EXHAUSTED; claimable
session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: signed-volume shock → short vs long horizon permanent residual
share gap; ITS=|mean(π_S−π_L)| (H1 H_S=4／H_L=12; H4 H_S=2／H_L=6);
climax (|τ|) then fade -> ItsFade/With/Both. Not ICX π-vs-size curvature;
not IAS buy/sell asymmetry; not PTIS single-H level share; not TID
temporary mid HL; not Kyle linear λ; not resilience HL-range recovery;
not depth-replenishment volume refill HL; not quote-slope level λ; not
PIN B/S; not ES−RS; not Amihud |r|/V; not VPIN; not OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY = "quote-revision-intensity-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after impact-term-"
    "structure (impact share geometry exhausted: TID/PTIS/IAS/ICX/ITS): "
    "quote-revision-intensity-htf — Hasbrouck-style mid-quote revision "
    "intensity after signed flow (≠ ITS short/long π gap; ≠ ICX curvature; "
    "≠ IAS; ≠ PTIS level; ≠ TID HL; ≠ Kyle λ; ≠ RHL; ≠ DR; ≠ QS; "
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
            "from a6research.impact_convexity_htf_strats_v1 import",
            "from a6research.impact_term_structure_htf_strats_v1 import",
        ),
        (
            "assert_impact_convexity_htf_geometry",
            "assert_impact_term_structure_htf_geometry",
        ),
        (
            "register_impact_convexity_htf_runners",
            "register_impact_term_structure_htf_runners",
        ),
        ('FAMILY = "impact-convexity-htf"', 'FAMILY = "impact-term-structure-htf"'),
        (
            'REPO_ROOT / "research" / "evidence" / "thick_edge_impact_convexity_htf_2026_12_10"',
            'REPO_ROOT / "research" / "evidence" / "thick_edge_impact_term_structure_htf_2026_12_10"',
        ),
        ("UPSTREAM_IAS = (", "UPSTREAM_ICX = ("),
        (
            '    / "thick_edge_impact_asymmetry_htf_2026_12_10"',
            '    / "thick_edge_impact_convexity_htf_2026_12_10"',
        ),
        ("ICX_WIN", "ITS_WIN"),
        ("icx_win", "its_win"),
        ("PERM_H_H1", "H_LONG_H1"),
        ("PERM_H_H4", "H_LONG_H4"),
        ('f"{symbol}-ICXHTF-{spec[\'tf\']}"', 'f"{symbol}-ITSHTF-{spec[\'tf\']}"'),
        ('"runner": "impact_convexity_htf"', '"runner": "impact_term_structure_htf"'),
        ("impact_convexity_htf", "impact_term_structure_htf"),
        ("impact-convexity-htf", "impact-term-structure-htf"),
        ("THICK_EDGE_ICXHTF", "THICK_EDGE_ITSHTF"),
        ("THICK_EDGE_ICX ", "THICK_EDGE_ITS "),
        ("H-ICX-", "H-ITS-"),
        ("is_icx_passer", "is_its_passer"),
        ('f"icx-{passer', 'f"its-{passer'),
        ("IcxFade/With/Both", "ItsFade/With/Both"),
        (
            'entry_rule": "impact_convexity_climax_then_fade"',
            'entry_rule": "impact_term_structure_climax_then_fade"',
        ),
        (
            "# A priori session for stacking (impact convexity fade often clusters in London liquidity).",
            "# A priori session for stacking (impact term-structure fade often clusters in London liquidity).",
        ),
        (
            "perm residual share vs shock-size curvature climax→fade",
            "short/long permanent residual share gap climax→fade",
        ),
        (
            "thick-edge candidate: impact-convexity HTF + ortho/AR stack lift",
            "thick-edge candidate: impact-term-structure HTF + ortho/AR stack lift",
        ),
        (
            'source": "impact_convexity_htf_resample_wf"',
            'source": "impact_term_structure_htf_resample_wf"',
        ),
        ('"wave": "THICK_EDGE_ICX"', '"wave": "THICK_EDGE_ITS"'),
        ("THICK_EDGE_ICX", "THICK_EDGE_ITS"),
        ('role\": \"THICK_EDGE_ICX\"', 'role\": \"THICK_EDGE_ITS\"'),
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
        "UPSTREAM_ICX = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_impact_term_structure_htf_2026_12_10"\n'
        ")",
        "UPSTREAM_ICX = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_impact_convexity_htf_2026_12_10"\n'
        ")",
    )

    # Import dual-horizon constants
    src = src.replace(
        "    ITS_WIN,\n"
        "    H_LONG_H1,\n"
        "    H_LONG_H4,\n"
        "    SHOCK_MULT,\n",
        "    ITS_WIN,\n"
        "    H_SHORT_H1,\n"
        "    H_LONG_H1,\n"
        "    H_SHORT_H4,\n"
        "    H_LONG_H4,\n"
        "    SHOCK_MULT,\n",
    )

    # TF_SPECS: replace perm_h with h_short/h_long
    src = src.replace(
        '        "its_win": ITS_WIN,\n'
        '        "perm_h": H_LONG_H1,\n'
        '        "shock_mult": SHOCK_MULT,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n'
        '        "minutes": 240,\n'
        '        "min_children": 8,\n'
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "look": LOOK_H4,\n'
        '        "fade_max": FADE_MAX_H4,\n'
        '        "climax_mult": CLIMAX_MULT,\n'
        '        "fade_frac": FADE_FRAC,\n'
        '        "its_win": ITS_WIN,\n'
        '        "perm_h": H_LONG_H4,\n'
        '        "shock_mult": SHOCK_MULT,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
        '        "its_win": ITS_WIN,\n'
        '        "h_short": H_SHORT_H1,\n'
        '        "h_long": H_LONG_H1,\n'
        '        "shock_mult": SHOCK_MULT,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n'
        '        "minutes": 240,\n'
        '        "min_children": 8,\n'
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "look": LOOK_H4,\n'
        '        "fade_max": FADE_MAX_H4,\n'
        '        "climax_mult": CLIMAX_MULT,\n'
        '        "fade_frac": FADE_FRAC,\n'
        '        "its_win": ITS_WIN,\n'
        '        "h_short": H_SHORT_H4,\n'
        '        "h_long": H_LONG_H4,\n'
        '        "shock_mult": SHOCK_MULT,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
    )

    src = src.replace(
        '                "its_win": int(_tf["its_win"]),\n'
        '                "perm_h": int(_tf["perm_h"]),\n'
        '                "shock_mult": float(_tf["shock_mult"]),\n',
        '                "its_win": int(_tf["its_win"]),\n'
        '                "h_short": int(_tf["h_short"]),\n'
        '                "h_long": int(_tf["h_long"]),\n'
        '                "shock_mult": float(_tf["shock_mult"]),\n',
    )

    src = src.replace(
        "f\"-W{int(spec['its_win'])}\"\n"
        "        f\"-M{int(spec['perm_h'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"\n",
        "f\"-W{int(spec['its_win'])}\"\n"
        "        f\"-S{int(spec['h_short'])}\"\n"
        "        f\"-L{int(spec['h_long'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"\n",
    )

    # Avoid colliding with LOOK L{look} in cell_id — use Hs/Hl markers instead
    # The replace above still has L for h_long which collides with look L.
    # Fix cell_id to Hs/Hl.
    src = src.replace(
        "f\"-W{int(spec['its_win'])}\"\n"
        "        f\"-S{int(spec['h_short'])}\"\n"
        "        f\"-L{int(spec['h_long'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"\n",
        "f\"-W{int(spec['its_win'])}\"\n"
        "        f\"-Hs{int(spec['h_short'])}\"\n"
        "        f\"-Hl{int(spec['h_long'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"\n",
    )

    if '"not_impact_convexity": True' not in src:
        src = src.replace(
            '"not_impact_asymmetry": True,',
            '"not_impact_asymmetry": True,\n'
            '        "not_impact_convexity": True,',
        )

    src = src.replace(
        "admitted impact-convexity) >= 0.61%/day",
        "admitted impact-term-structure) >= 0.61%/day",
    )
    src = src.replace(
        "impact-convexity (ICX=|β2| of OLS π≈β0+β1x+β2x², x=|s|/mean|s|, after signed-volume shock)"
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> ItsFade/With/Both); "
        "!= IAS buy/sell asymmetry; != PTIS level mean share; != TID temporary mid HL; "
        "!= Kyle linear λ; != resilience HL-range recovery; != depth-replenishment volume HL; "
        "!= quote-slope level λ=((H-L)/mid)/log1p(V); != PIN B/S; != ES−RS; ",
        "impact-term-structure (ITS=|mean(π_S−π_L)| after signed-volume shock; "
        "H1 Hs=4/Hl=12 H4 Hs=2/Hl=6)"
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> ItsFade/With/Both); "
        "!= ICX π-vs-size curvature; != IAS buy/sell asymmetry; != PTIS single-H level; "
        "!= TID temporary mid HL; != Kyle linear λ; != resilience HL-range recovery; "
        "!= depth-replenishment volume HL; "
        "!= quote-slope level λ=((H-L)/mid)/log1p(V); != PIN B/S; != ES−RS; ",
    )
    # Fallback if prior ICX summary string differs
    src = src.replace(
        "ICX=|β2| of OLS π≈β0+β1x+β2x² (x=|s|/mean|s|) after signed-volume shock",
        "ITS=|mean(π_S−π_L)| (Hs/Hl dual horizon) after signed-volume shock",
    )
    src = src.replace(
        "session_order_token_ortho_base_plus_icx_admitted",
        "session_order_token_ortho_base_plus_its_admitted",
    )
    src = src.replace(
        "≠ IAS buy/sell asymmetry; ≠ PTIS level share; ≠ TID temporary HL; ≠ Kyle linear λ; ≠ RHL range-HL; ≠ DR volume HL; ≠ quote-slope λ; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ VPIN; ≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; ",
        "≠ ICX π-vs-size curvature; ≠ IAS buy/sell asymmetry; ≠ PTIS single-H level; ≠ TID temporary HL; ≠ Kyle linear λ; ≠ RHL range-HL; ≠ DR volume HL; ≠ quote-slope λ; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ VPIN; ≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; ",
    )
    src = src.replace('"icx_win"', '"its_win"')
    src = src.replace("icx_win=", "its_win=")
    src = src.replace('"icx_win":', '"its_win":')
    src = src.replace(
        "impact convexity fade often clusters",
        "impact term-structure fade often clusters",
    )

    # Params dict for runner: map h_short/h_long (perm_h remnants)
    src = src.replace('"perm_h"', '"h_long"')  # leftover keys if any
    src = src.replace("perm_h=", "h_long=")

    # Scope JSON keys for dual horizon
    for old, new in [
        ('"perm_h_h1": H_LONG_H1', '"h_short_h1": H_SHORT_H1,\n        "h_long_h1": H_LONG_H1'),
        ('"perm_h_h4": H_LONG_H4', '"h_short_h4": H_SHORT_H4,\n        "h_long_h4": H_LONG_H4'),
        ('"icx_win": ITS_WIN', '"its_win": ITS_WIN'),
    ]:
        src = src.replace(old, new)

    DST.write_text(src, encoding="utf-8")
    RUNNER.write_text(
        '"""CLI: impact-term-structure HTF (short/long π gap + ortho/AR stack)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n\n'
        "from a6research.impact_term_structure_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {DST}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
