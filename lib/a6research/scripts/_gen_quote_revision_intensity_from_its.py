"""One-shot generator: impact_term_structure_htf_v1.py -> quote_revision_intensity_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "impact_term_structure_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "quote_revision_intensity_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_quote_revision_intensity_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — quote-revision-intensity-htf

Upstream: impact-term-structure 0/24 FAMILY_EXHAUSTED; impact share geometry
(TID→PTIS→IAS→ICX→ITS) exhausted; claimable session_order maintains
ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: Hasbrouck-style mid-quote revision intensity after signed flow;
QRI=mean(|Δmid|/mid | flow-gate); climax then fade -> QriFade/With/Both.
Not ITS short/long π gap; not ICX curvature; not IAS; not PTIS level;
not TID HL; not Kyle λ; not RHL; not DR; not quote-slope level λ;
not PIN/ES−RS/Amihud/VPIN/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY = "trade-quote-ratio-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after quote-revision-"
    "intensity: trade-quote-ratio-htf — Hasbrouck-style trade-to-quote activity "
    "mix (trades per mid revision; ≠ QRI |Δmid|/mid intensity; ≠ ITS π gap; "
    "≠ ICX/IAS/PTIS/TID; ≠ Kyle λ; ≠ RHL; ≠ DR; ≠ QS; "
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
            "from a6research.impact_term_structure_htf_strats_v1 import",
            "from a6research.quote_revision_intensity_htf_strats_v1 import",
        ),
        (
            "assert_impact_term_structure_htf_geometry",
            "assert_quote_revision_intensity_htf_geometry",
        ),
        (
            "register_impact_term_structure_htf_runners",
            "register_quote_revision_intensity_htf_runners",
        ),
        (
            'FAMILY = "impact-term-structure-htf"',
            'FAMILY = "quote-revision-intensity-htf"',
        ),
        (
            'REPO_ROOT / "research" / "evidence" / "thick_edge_impact_term_structure_htf_2026_12_10"',
            'REPO_ROOT / "research" / "evidence" / "thick_edge_quote_revision_intensity_htf_2026_12_10"',
        ),
        ("UPSTREAM_ICX = (", "UPSTREAM_ITS = ("),
        (
            '    / "thick_edge_impact_convexity_htf_2026_12_10"',
            '    / "thick_edge_impact_term_structure_htf_2026_12_10"',
        ),
        ("ITS_WIN", "QRI_WIN"),
        ("its_win", "qri_win"),
        ("H_SHORT_H1", "FLOW_MULT"),  # will fix imports carefully below
        ("H_LONG_H1", "FLOW_MULT"),
        ("H_SHORT_H4", "FLOW_MULT"),
        ("H_LONG_H4", "FLOW_MULT"),
        ("SHOCK_MULT", "FLOW_MULT"),
        ('f"{symbol}-ITSHTF-{spec[\'tf\']}"', 'f"{symbol}-QRIHTF-{spec[\'tf\']}"'),
        (
            '"runner": "impact_term_structure_htf"',
            '"runner": "quote_revision_intensity_htf"',
        ),
        ("impact_term_structure_htf", "quote_revision_intensity_htf"),
        ("impact-term-structure-htf", "quote-revision-intensity-htf"),
        ("THICK_EDGE_ITSHTF", "THICK_EDGE_QRIHTF"),
        ("THICK_EDGE_ITS ", "THICK_EDGE_QRI "),
        ("H-ITS-", "H-QRI-"),
        ("is_its_passer", "is_qri_passer"),
        ('f"its-{passer', 'f"qri-{passer'),
        ("ItsFade/With/Both", "QriFade/With/Both"),
        (
            'entry_rule": "impact_term_structure_climax_then_fade"',
            'entry_rule": "quote_revision_intensity_climax_then_fade"',
        ),
        (
            "# A priori session for stacking (impact term-structure fade often clusters in London liquidity).",
            "# A priori session for stacking (quote-revision intensity fade often clusters in London liquidity).",
        ),
        (
            "short/long permanent residual share gap climax→fade",
            "Hasbrouck mid-quote revision intensity climax→fade",
        ),
        (
            "thick-edge candidate: impact-term-structure HTF + ortho/AR stack lift",
            "thick-edge candidate: quote-revision-intensity HTF + ortho/AR stack lift",
        ),
        (
            'source": "impact_term_structure_htf_resample_wf"',
            'source": "quote_revision_intensity_htf_resample_wf"',
        ),
        ('"wave": "THICK_EDGE_ITS"', '"wave": "THICK_EDGE_QRI"'),
        ("THICK_EDGE_ITS", "THICK_EDGE_QRI"),
        ('role\": \"THICK_EDGE_ITS\"', 'role\": \"THICK_EDGE_QRI\"'),
        (
            "session_order_token_ortho_base_plus_its_admitted",
            "session_order_token_ortho_base_plus_qri_admitted",
        ),
        (
            "admitted impact-term-structure) >= 0.61%/day",
            "admitted quote-revision-intensity) >= 0.61%/day",
        ),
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
        "UPSTREAM_ITS = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_quote_revision_intensity_htf_2026_12_10"\n'
        ")",
        "UPSTREAM_ITS = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_impact_term_structure_htf_2026_12_10"\n'
        ")",
    )

    # Rebuild import block for QRI constants (remove dual-horizon / shock)
    old_import = (
        "from a6research.quote_revision_intensity_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    LOOK_H1,\n"
        "    LOOK_H4,\n"
        "    FADE_MAX_H1,\n"
        "    FADE_MAX_H4,\n"
        "    CLIMAX_MULT,\n"
        "    FADE_FRAC,\n"
        "    QRI_WIN,\n"
        "    FLOW_MULT,\n"
        "    FLOW_MULT,\n"
        "    FLOW_MULT,\n"
        "    FLOW_MULT,\n"
        "    FLOW_MULT,\n"
        "    MODE_NAMES,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    assert_quote_revision_intensity_htf_geometry,\n"
        "    register_quote_revision_intensity_htf_runners,\n"
        ")"
    )
    new_import = (
        "from a6research.quote_revision_intensity_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    LOOK_H1,\n"
        "    LOOK_H4,\n"
        "    FADE_MAX_H1,\n"
        "    FADE_MAX_H4,\n"
        "    CLIMAX_MULT,\n"
        "    FADE_FRAC,\n"
        "    QRI_WIN,\n"
        "    FLOW_MULT,\n"
        "    MODE_NAMES,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    assert_quote_revision_intensity_htf_geometry,\n"
        "    register_quote_revision_intensity_htf_runners,\n"
        ")"
    )
    if old_import not in src:
        # Try alternate: maybe H_SHORT etc still partially renamed
        raise SystemExit("import block reshape failed — inspect generated imports")
    src = src.replace(old_import, new_import)

    # TF_SPECS: drop h_short/h_long/shock; keep qri_win + flow_mult
    src = src.replace(
        '        "qri_win": QRI_WIN,\n'
        '        "h_short": FLOW_MULT,\n'
        '        "h_long": FLOW_MULT,\n'
        '        "shock_mult": FLOW_MULT,\n'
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
        '        "qri_win": QRI_WIN,\n'
        '        "h_short": FLOW_MULT,\n'
        '        "h_long": FLOW_MULT,\n'
        '        "shock_mult": FLOW_MULT,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
        '        "qri_win": QRI_WIN,\n'
        '        "flow_mult": FLOW_MULT,\n'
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
        '        "qri_win": QRI_WIN,\n'
        '        "flow_mult": FLOW_MULT,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
    )

    src = src.replace(
        '                "qri_win": int(_tf["qri_win"]),\n'
        '                "h_short": int(_tf["h_short"]),\n'
        '                "h_long": int(_tf["h_long"]),\n'
        '                "shock_mult": float(_tf["shock_mult"]),\n',
        '                "qri_win": int(_tf["qri_win"]),\n'
        '                "flow_mult": float(_tf["flow_mult"]),\n',
    )

    # cell_id: drop Hs/Hl; add Flow marker
    src = src.replace(
        "f\"-W{int(spec['qri_win'])}\"\n"
        "        f\"-Hs{int(spec['h_short'])}\"\n"
        "        f\"-Hl{int(spec['h_long'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"\n",
        "f\"-W{int(spec['qri_win'])}\"\n"
        "        f\"-Fm{spec['flow_mult']}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"\n",
    )

    # Params in books / materialize
    src = src.replace(
        '"qri_win": int(spec["qri_win"]),\n'
        '                        "h_short": int(spec["h_short"]),\n'
        '                        "h_long": int(spec["h_long"]),\n'
        '                        "shock_mult": float(spec["shock_mult"]),\n',
        '"qri_win": int(spec["qri_win"]),\n'
        '                        "flow_mult": float(spec["flow_mult"]),\n',
    )
    src = src.replace(
        '"qri_win": int(spec["qri_win"]),\n'
        '            "h_short": int(spec["h_short"]),\n'
        '            "h_long": int(spec["h_long"]),\n'
        '            "shock_mult": float(spec["shock_mult"]),\n',
        '"qri_win": int(spec["qri_win"]),\n'
        '            "flow_mult": float(spec["flow_mult"]),\n',
    )

    # need bars: drop h_long
    src = src.replace(
        "            + int(spec[\"qri_win\"])\n"
        "            + int(spec[\"h_long\"])\n"
        "            + 30\n",
        "            + int(spec[\"qri_win\"])\n"
        "            + 30\n",
    )

    # hypothesis string cleanup leftovers
    src = src.replace(
        "qri_win={spec['qri_win']} h_short={spec['h_short']} h_long={spec['h_long']} shock={spec['shock_mult']}",
        "qri_win={spec['qri_win']} flow_mult={spec['flow_mult']}",
    )

    # Scope keys
    src = src.replace(
        '"qri_win": QRI_WIN,\n'
        '        "h_short_h1": FLOW_MULT,\n'
        '        "h_long_h1": FLOW_MULT,\n'
        '        "h_short_h4": FLOW_MULT,\n'
        '        "h_long_h4": FLOW_MULT,\n'
        '        "shock_mult": FLOW_MULT,\n',
        '"qri_win": QRI_WIN,\n'
        '        "flow_mult": FLOW_MULT,\n',
    )
    # Alternate if ITS-style keys survived
    src = src.replace(
        '"qri_win": QRI_WIN,\n'
        '        "h_short_h1": H_SHORT_H1,\n'
        '        "h_long_h1": H_LONG_H1,\n'
        '        "h_short_h4": H_SHORT_H4,\n'
        '        "h_long_h4": H_LONG_H4,\n'
        '        "shock_mult": SHOCK_MULT,\n',
        '"qri_win": QRI_WIN,\n'
        '        "flow_mult": FLOW_MULT,\n',
    )

    # Mechanism string in scope
    src = src.replace(
        "temp-impact-decay (ITS=|mean(π_S−π_L)| (Hs/Hl dual horizon) after signed-volume shock"
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> QriFade/With/Both); "
        "!= Kyle permanent λ; != resilience HL-range recovery; != depth-replenishment volume HL; "
        "!= quote-slope level λ=((H-L)/mid)/log1p(V); != PIN B/S; != ES−RS; ",
        "quote-revision-intensity (QRI=mean(|Δmid|/mid | flow-gate FLOW_MULT) "
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> QriFade/With/Both); "
        "!= ITS short/long π gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
        "!= Kyle permanent λ; != resilience HL-range recovery; != depth-replenishment volume HL; "
        "!= quote-slope level λ=((H-L)/mid)/log1p(V); != PIN B/S; != ES−RS; ",
    )

    if '"not_impact_term_structure": True' not in src:
        src = src.replace(
            '"not_impact_convexity": True,',
            '"not_impact_convexity": True,\n'
            '        "not_impact_term_structure": True,',
        )

    # Seal name
    src = src.replace('"seal": "THICK_EDGE_QRI"', '"seal": "THICK_EDGE_QRI"')

    # Drop leftover h_short/h_long/shock keys in row dumps if present
    for dead in (
        '"h_short": int(spec["h_short"]),\n',
        '"h_long": int(spec["h_long"]),\n',
        '"shock_mult": float(spec["shock_mult"]),\n',
        '"h_short": int(spec.get("h_short") or 0),\n',
        '"h_long": int(spec.get("h_long") or 0),\n',
        '"shock_mult": float(spec.get("shock_mult") or 0.0),\n',
    ):
        src = src.replace(dead, "")

    DST.write_text(src, encoding="utf-8")
    RUNNER.write_text(
        '"""CLI: quote-revision-intensity HTF (Hasbrouck mid QRI + ortho/AR stack)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n\n'
        "from a6research.quote_revision_intensity_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {DST}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
