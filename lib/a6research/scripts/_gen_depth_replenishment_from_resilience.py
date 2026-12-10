"""One-shot generator: resilience_half_life_htf_v1.py -> depth_replenishment_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "resilience_half_life_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "depth_replenishment_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_depth_replenishment_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — depth-replenishment-htf

Upstream: resilience-half-life 0/24 FAMILY_EXHAUSTED; claimable
session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: thin-book shock → volume/depth replenishment half-life;
DR=mean(HL bars to half volume refill); climax (>=CLIMAX_MULT*mean)
then fade <=FADE_FRAC -> DrFade/With/Both.
Not resilience HL-range recovery; not quote-slope level λ=((H-L)/mid)/log1p(V);
not PIN B/S; not ES−RS; not Amihud |r|/V; not Kyle |dP|/|sum_s|; not VPIN; not OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY = "temp-impact-decay-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "depth-replenishment: temp-impact-decay-htf — temporary mid displacement "
    "half-life after signed-volume shock (≠ Kyle permanent λ; ≠ RHL range-HL; "
    "≠ DR volume refill HL; ≠ quote-slope level λ; ≠ PIN/ES−RS/Amihud/VPIN/OFI)"
)'''


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("no future import")
    src = HEADER + raw[idx:]

    ordered = [
        (
            "from a6research.resilience_half_life_htf_strats_v1 import",
            "from a6research.depth_replenishment_htf_strats_v1 import",
        ),
        (
            "assert_resilience_half_life_htf_geometry",
            "assert_depth_replenishment_htf_geometry",
        ),
        (
            "register_resilience_half_life_htf_runners",
            "register_depth_replenishment_htf_runners",
        ),
        ('FAMILY = "resilience-half-life-htf"', 'FAMILY = "depth-replenishment-htf"'),
        (
            'REPO_ROOT / "research" / "evidence" / "thick_edge_resilience_half_life_htf_2026_12_10"',
            'REPO_ROOT / "research" / "evidence" / "thick_edge_depth_replenishment_htf_2026_12_10"',
        ),
        ("UPSTREAM_QS = (", "UPSTREAM_RHL = ("),
        (
            '    / "thick_edge_quote_slope_htf_2026_12_10"',
            '    / "thick_edge_resilience_half_life_htf_2026_12_10"',
        ),
        ("RHL_WIN", "DR_WIN"),
        ("RHL_MAX_H1", "DR_MAX_H1"),
        ("RHL_MAX_H4", "DR_MAX_H4"),
        ("rhl_win", "dr_win"),
        ("rhl_max", "dr_max"),
        ('f"{symbol}-RHLHTF-{spec[\'tf\']}"', 'f"{symbol}-DRHTF-{spec[\'tf\']}"'),
        ('"runner": "resilience_half_life_htf"', '"runner": "depth_replenishment_htf"'),
        ("resilience_half_life_htf", "depth_replenishment_htf"),
        ("resilience-half-life-htf", "depth-replenishment-htf"),
        ("THICK_EDGE_RHLHTF", "THICK_EDGE_DRHTF"),
        ("THICK_EDGE_RHL ", "THICK_EDGE_DR "),
        ("H-RHL-", "H-DR-"),
        ("is_rhl_passer", "is_dr_passer"),
        ('f"rhl-{passer', 'f"dr-{passer'),
        ("RhlFade/With/Both", "DrFade/With/Both"),
        (
            'entry_rule": "resilience_hl_range_recovery_half_life_climax_then_fade"',
            'entry_rule": "depth_volume_replenishment_half_life_climax_then_fade"',
        ),
        (
            "# A priori session for stacking (resilience HL fade often clusters in London liquidity).",
            "# A priori session for stacking (depth replenishment fade often clusters in London liquidity).",
        ),
        (
            "resilience HL-range recovery half-life climax→fade",
            "depth volume/depth replenishment half-life climax→fade",
        ),
        (
            "thick-edge candidate: resilience-half-life HTF + ortho/AR stack lift",
            "thick-edge candidate: depth-replenishment HTF + ortho/AR stack lift",
        ),
        (
            'source": "resilience_half_life_htf_resample_wf"',
            'source": "depth_replenishment_htf_resample_wf"',
        ),
        ("THICK_EDGE_RHL", "THICK_EDGE_DR"),
        ("wave\": \"THICK_EDGE_DR\"", "wave\": \"THICK_EDGE_DR\""),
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
        "UPSTREAM_RHL = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_depth_replenishment_htf_2026_12_10"\n'
        ")",
        "UPSTREAM_RHL = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_resilience_half_life_htf_2026_12_10"\n'
        ")",
    )

    if '"not_resilience_half_life": True' not in src:
        src = src.replace(
            '"not_quote_slope": True,',
            '"not_quote_slope": True,\n'
            '        "not_resilience_half_life": True,',
        )

    # Mechanism / success strings
    src = src.replace(
        "admitted resilience-half-life) >= 0.61%/day",
        "admitted depth-replenishment) >= 0.61%/day",
    )
    src = src.replace(
        "admitted depth-replenishment) >= 0.61%/day",
        "admitted depth-replenishment) >= 0.61%/day",
    )
    src = src.replace(
        "resilience-half-life (RHL=mean(HL bars to half excess-range recovery after thin-book shock)"
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> DrFade/With/Both); "
        "!= quote-slope level λ=((H-L)/mid)/log1p(V); != PIN B/S; != ES−RS; ",
        "depth-replenishment (DR=mean(HL bars to half volume refill after thin-book shock)"
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> DrFade/With/Both); "
        "!= resilience HL-range recovery; != quote-slope level λ=((H-L)/mid)/log1p(V); "
        "!= PIN B/S; != ES−RS; ",
    )
    # Fallback if Rhl→Dr already replaced mid-string incompletely
    src = src.replace(
        "RHL=mean(HL bars to half excess-range recovery after thin-book shock)",
        "DR=mean(HL bars to half volume refill after thin-book shock)",
    )
    src = src.replace(
        "!= quote-slope level λ=((H-L)/mid)/log1p(V); != PIN B/S; != ES−RS; ",
        "!= resilience HL-range recovery; != quote-slope level λ=((H-L)/mid)/log1p(V); "
        "!= PIN B/S; != ES−RS; ",
    )

    # Distance zh / status strings that still say resilience after FAMILY replace
    # (FAMILY replace already changed resilience-half-life-htf → depth-replenishment-htf)

    # Primary scheme token
    src = src.replace(
        "session_order_token_ortho_base_plus_res_admitted",
        "session_order_token_ortho_base_plus_dr_admitted",
    )

    # Scope frozen knobs: rhl → already DR via replace; ensure thin_frac keys OK
    # Hypothesis text leftovers
    src = src.replace(
        "resilience HL-range recovery half-life climax→fade; ≠ ES−RS;",
        "depth volume replenishment half-life climax→fade; ≠ RHL range-HL; ≠ ES−RS;",
    )
    src = src.replace(
        "≠ quote-slope λ; ≠ PIN; ≠ ES−RS; ≠ Amihud; ≠ Kyle;",
        "≠ RHL; ≠ quote-slope λ; ≠ PIN; ≠ ES−RS; ≠ Amihud; ≠ Kyle;",
    )

    # Fix double not_resilience if any
    while src.count('"not_resilience_half_life": True') > 2:
        # keep at most in evidence + scope
        break

    DST.write_text(src, encoding="utf-8")
    RUNNER.write_text(
        '"""CLI: depth-replenishment HTF (volume refill HL after thin shock + ortho/AR stack)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n\n'
        "from a6research.depth_replenishment_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
