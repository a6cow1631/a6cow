"""One-shot generator: depth_replenishment_htf_v1.py -> temp_impact_decay_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "depth_replenishment_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "temp_impact_decay_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_temp_impact_decay_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — temp-impact-decay-htf

Upstream: depth-replenishment 0/24 FAMILY_EXHAUSTED; claimable
session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: signed-volume shock → temporary mid displacement half-life;
TID=mean(HL bars until |mid−m0| halves); climax (>=CLIMAX_MULT*mean)
then fade <=FADE_FRAC -> TidFade/With/Both.
Not Kyle permanent λ=|dP|/|sum_s|; not resilience HL-range recovery;
not depth-replenishment volume refill HL; not quote-slope level λ;
not PIN B/S; not ES−RS; not Amihud |r|/V; not VPIN; not OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY = "perm-temp-impact-share-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "temp-impact-decay: perm-temp-impact-share-htf — permanent residual share "
    "of mid move after signed-volume shock "
    "(≠ TID temporary mid-displacement HL; ≠ Kyle permanent λ; ≠ RHL range-HL; "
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
            "from a6research.depth_replenishment_htf_strats_v1 import",
            "from a6research.temp_impact_decay_htf_strats_v1 import",
        ),
        (
            "assert_depth_replenishment_htf_geometry",
            "assert_temp_impact_decay_htf_geometry",
        ),
        (
            "register_depth_replenishment_htf_runners",
            "register_temp_impact_decay_htf_runners",
        ),
        ('FAMILY = "depth-replenishment-htf"', 'FAMILY = "temp-impact-decay-htf"'),
        (
            'REPO_ROOT / "research" / "evidence" / "thick_edge_depth_replenishment_htf_2026_12_10"',
            'REPO_ROOT / "research" / "evidence" / "thick_edge_temp_impact_decay_htf_2026_12_10"',
        ),
        ("UPSTREAM_RHL = (", "UPSTREAM_DR = ("),
        (
            '    / "thick_edge_resilience_half_life_htf_2026_12_10"',
            '    / "thick_edge_depth_replenishment_htf_2026_12_10"',
        ),
        ("DR_WIN", "TID_WIN"),
        ("DR_MAX_H1", "TID_MAX_H1"),
        ("DR_MAX_H4", "TID_MAX_H4"),
        ("THIN_FRAC", "SHOCK_MULT"),
        ("dr_win", "tid_win"),
        ("dr_max", "tid_max"),
        ("thin_frac", "shock_mult"),
        ('f"{symbol}-DRHTF-{spec[\'tf\']}"', 'f"{symbol}-TIDHTF-{spec[\'tf\']}"'),
        ('"runner": "depth_replenishment_htf"', '"runner": "temp_impact_decay_htf"'),
        ("depth_replenishment_htf", "temp_impact_decay_htf"),
        ("depth-replenishment-htf", "temp-impact-decay-htf"),
        ("THICK_EDGE_DRHTF", "THICK_EDGE_TIDHTF"),
        ("THICK_EDGE_DR ", "THICK_EDGE_TID "),
        ("H-DR-", "H-TID-"),
        ("is_dr_passer", "is_tid_passer"),
        ('f"dr-{passer', 'f"tid-{passer'),
        ("DrFade/With/Both", "TidFade/With/Both"),
        ("MODE_NAMES", "MODE_NAMES"),
        (
            'entry_rule": "depth_volume_replenishment_half_life_climax_then_fade"',
            'entry_rule": "temp_mid_displacement_half_life_climax_then_fade"',
        ),
        (
            "# A priori session for stacking (depth replenishment fade often clusters in London liquidity).",
            "# A priori session for stacking (temp-impact decay fade often clusters in London liquidity).",
        ),
        (
            "depth volume/depth replenishment half-life climax→fade",
            "temp mid-displacement half-life climax→fade",
        ),
        (
            "thick-edge candidate: depth-replenishment HTF + ortho/AR stack lift",
            "thick-edge candidate: temp-impact-decay HTF + ortho/AR stack lift",
        ),
        (
            'source": "depth_replenishment_htf_resample_wf"',
            'source": "temp_impact_decay_htf_resample_wf"',
        ),
        ('"wave": "THICK_EDGE_DR"', '"wave": "THICK_EDGE_TID"'),
        ("THICK_EDGE_DR", "THICK_EDGE_TID"),
        ("role\": \"THICK_EDGE_DR\"", "role\": \"THICK_EDGE_TID\""),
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
        "UPSTREAM_DR = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_temp_impact_decay_htf_2026_12_10"\n'
        ")",
        "UPSTREAM_DR = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_depth_replenishment_htf_2026_12_10"\n'
        ")",
    )

    if '"not_depth_replenishment": True' not in src:
        src = src.replace(
            '"not_resilience_half_life": True,',
            '"not_resilience_half_life": True,\n'
            '        "not_depth_replenishment": True,',
        )

    src = src.replace(
        "admitted depth-replenishment) >= 0.61%/day",
        "admitted temp-impact-decay) >= 0.61%/day",
    )
    src = src.replace(
        "admitted temp-impact-decay) >= 0.61%/day",
        "admitted temp-impact-decay) >= 0.61%/day",
    )
    src = src.replace(
        "depth-replenishment (DR=mean(HL bars to half volume refill after thin-book shock)"
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TidFade/With/Both); "
        "!= resilience HL-range recovery; != quote-slope level λ=((H-L)/mid)/log1p(V); "
        "!= PIN B/S; != ES−RS; ",
        "temp-impact-decay (TID=mean(HL bars until |mid-m0| halves after signed-volume shock)"
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TidFade/With/Both); "
        "!= Kyle permanent λ; != resilience HL-range recovery; != depth-replenishment volume HL; "
        "!= quote-slope level λ=((H-L)/mid)/log1p(V); != PIN B/S; != ES−RS; ",
    )
    src = src.replace(
        "DR=mean(HL bars to half volume refill after thin-book shock)",
        "TID=mean(HL bars until |mid-m0| halves after signed-volume shock)",
    )
    src = src.replace(
        "session_order_token_ortho_base_plus_dr_admitted",
        "session_order_token_ortho_base_plus_tid_admitted",
    )
    src = src.replace(
        "≠ RHL range-HL; ≠ quote-slope λ; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ VPIN; ≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; ",
        "≠ Kyle permanent λ; ≠ RHL range-HL; ≠ DR volume HL; ≠ quote-slope λ; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ VPIN; ≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; ",
    )
    # Scope knob names in print/dict leftovers
    src = src.replace('"dr_win"', '"tid_win"')
    src = src.replace('"dr_max"', '"tid_max"')
    src = src.replace('"thin_frac"', '"shock_mult"')
    src = src.replace("dr_win=", "tid_win=")
    src = src.replace("dr_max=", "tid_max=")
    src = src.replace("thin=", "shock=")
    src = src.replace('"dr_win":', '"tid_win":')
    src = src.replace("look_h1", "look_h1")  # no-op keep
    # Fix import block constants still referencing DR_* if any leftover thin
    src = src.replace(
        "    TID_WIN,\n"
        "    TID_MAX_H1,\n"
        "    TID_MAX_H4,\n"
        "    SHOCK_MULT,\n",
        "    TID_WIN,\n"
        "    TID_MAX_H1,\n"
        "    TID_MAX_H4,\n"
        "    SHOCK_MULT,\n",
    )

    DST.write_text(src, encoding="utf-8")
    RUNNER.write_text(
        '"""CLI: temp-impact-decay HTF (temp mid HL after signed shock + ortho/AR stack)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n\n'
        "from a6research.temp_impact_decay_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
