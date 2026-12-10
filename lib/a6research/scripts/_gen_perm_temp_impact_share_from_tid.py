"""One-shot generator: temp_impact_decay_htf_v1.py -> perm_temp_impact_share_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "temp_impact_decay_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "perm_temp_impact_share_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_perm_temp_impact_share_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — perm-temp-impact-share-htf

Upstream: temp-impact-decay 0/24 FAMILY_EXHAUSTED; claimable
session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: signed-volume shock → permanent residual share of immediate mid
move after fixed horizon H; PTIS=mean(clip((mid[j+H]−m0)/δ,0,2));
climax (>=CLIMAX_MULT*mean) then fade <=FADE_FRAC -> PtsFade/With/Both.
Not TID temporary mid-displacement HL; not Kyle permanent λ=|dP|/|sum_s|;
not resilience HL-range recovery; not depth-replenishment volume refill HL;
not quote-slope level λ; not PIN B/S; not ES−RS; not Amihud |r|/V; not VPIN;
not OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY = "impact-asymmetry-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "perm-temp-impact-share: impact-asymmetry-htf — buy vs sell permanent "
    "residual share asymmetry after signed-volume shocks "
    "(≠ PTIS level share; ≠ TID temporary HL; ≠ Kyle permanent λ; ≠ RHL; "
    "≠ DR; ≠ QS; ≠ PIN/ES−RS/Amihud/VPIN/OFI)"
)'''


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("no future import")
    src = HEADER + raw[idx:]

    ordered = [
        (
            "from a6research.temp_impact_decay_htf_strats_v1 import",
            "from a6research.perm_temp_impact_share_htf_strats_v1 import",
        ),
        (
            "assert_temp_impact_decay_htf_geometry",
            "assert_perm_temp_impact_share_htf_geometry",
        ),
        (
            "register_temp_impact_decay_htf_runners",
            "register_perm_temp_impact_share_htf_runners",
        ),
        ('FAMILY = "temp-impact-decay-htf"', 'FAMILY = "perm-temp-impact-share-htf"'),
        (
            'REPO_ROOT / "research" / "evidence" / "thick_edge_temp_impact_decay_htf_2026_12_10"',
            'REPO_ROOT / "research" / "evidence" / "thick_edge_perm_temp_impact_share_htf_2026_12_10"',
        ),
        ("UPSTREAM_DR = (", "UPSTREAM_TID = ("),
        (
            '    / "thick_edge_depth_replenishment_htf_2026_12_10"',
            '    / "thick_edge_temp_impact_decay_htf_2026_12_10"',
        ),
        ("TID_WIN", "PTIS_WIN"),
        ("TID_MAX_H1", "PERM_H_H1"),
        ("TID_MAX_H4", "PERM_H_H4"),
        ("tid_win", "ptis_win"),
        ("tid_max", "perm_h"),
        ('f"{symbol}-TIDHTF-{spec[\'tf\']}"', 'f"{symbol}-PTISHTF-{spec[\'tf\']}"'),
        ('"runner": "temp_impact_decay_htf"', '"runner": "perm_temp_impact_share_htf"'),
        ("temp_impact_decay_htf", "perm_temp_impact_share_htf"),
        ("temp-impact-decay-htf", "perm-temp-impact-share-htf"),
        ("THICK_EDGE_TIDHTF", "THICK_EDGE_PTISHTF"),
        ("THICK_EDGE_TID ", "THICK_EDGE_PTIS "),
        ("H-TID-", "H-PTIS-"),
        ("is_tid_passer", "is_ptis_passer"),
        ('f"tid-{passer', 'f"ptis-{passer'),
        ("TidFade/With/Both", "PtsFade/With/Both"),
        (
            'entry_rule": "temp_mid_displacement_half_life_climax_then_fade"',
            'entry_rule": "perm_temp_impact_share_climax_then_fade"',
        ),
        (
            "# A priori session for stacking (temp-impact decay fade often clusters in London liquidity).",
            "# A priori session for stacking (perm-temp impact share fade often clusters in London liquidity).",
        ),
        (
            "temp mid-displacement half-life climax→fade",
            "perm residual mid-share climax→fade",
        ),
        (
            "thick-edge candidate: temp-impact-decay HTF + ortho/AR stack lift",
            "thick-edge candidate: perm-temp-impact-share HTF + ortho/AR stack lift",
        ),
        (
            'source": "temp_impact_decay_htf_resample_wf"',
            'source": "perm_temp_impact_share_htf_resample_wf"',
        ),
        ('"wave": "THICK_EDGE_TID"', '"wave": "THICK_EDGE_PTIS"'),
        ("THICK_EDGE_TID", "THICK_EDGE_PTIS"),
        ('role\": \"THICK_EDGE_TID\"', 'role\": \"THICK_EDGE_PTIS\"'),
        ("LOOK_H1,", "LOOK_H1,"),  # keep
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
        "UPSTREAM_TID = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_perm_temp_impact_share_htf_2026_12_10"\n'
        ")",
        "UPSTREAM_TID = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_temp_impact_decay_htf_2026_12_10"\n'
        ")",
    )

    if '"not_temp_impact_decay": True' not in src:
        src = src.replace(
            '"not_depth_replenishment": True,',
            '"not_depth_replenishment": True,\n'
            '        "not_temp_impact_decay": True,',
        )

    src = src.replace(
        "admitted temp-impact-decay) >= 0.61%/day",
        "admitted perm-temp-impact-share) >= 0.61%/day",
    )
    src = src.replace(
        "temp-impact-decay (TID=mean(HL bars until |mid-m0| halves after signed-volume shock)"
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> PtsFade/With/Both); "
        "!= Kyle permanent λ; != resilience HL-range recovery; != depth-replenishment volume HL; "
        "!= quote-slope level λ=((H-L)/mid)/log1p(V); != PIN B/S; != ES−RS; ",
        "perm-temp-impact-share (PTIS=mean(clip((mid[j+H]-m0)/δ,0,2)) after signed-volume shock)"
        ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> PtsFade/With/Both); "
        "!= TID temporary mid HL; != Kyle permanent λ; != resilience HL-range recovery; "
        "!= depth-replenishment volume HL; != quote-slope level λ=((H-L)/mid)/log1p(V); "
        "!= PIN B/S; != ES−RS; ",
    )
    src = src.replace(
        "TID=mean(HL bars until |mid-m0| halves after signed-volume shock)",
        "PTIS=mean(clip((mid[j+H]-m0)/δ,0,2)) after signed-volume shock",
    )
    src = src.replace(
        "session_order_token_ortho_base_plus_tid_admitted",
        "session_order_token_ortho_base_plus_ptis_admitted",
    )
    src = src.replace(
        "≠ Kyle permanent λ; ≠ RHL range-HL; ≠ DR volume HL; ≠ quote-slope λ; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ VPIN; ≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; ",
        "≠ TID temporary HL; ≠ Kyle permanent λ; ≠ RHL range-HL; ≠ DR volume HL; ≠ quote-slope λ; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ VPIN; ≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; ",
    )
    # Scope / print leftovers
    src = src.replace('"tid_win"', '"ptis_win"')
    src = src.replace('"tid_max"', '"perm_h"')
    src = src.replace("tid_win=", "ptis_win=")
    src = src.replace("tid_max=", "perm_h=")
    src = src.replace('"tid_win":', '"ptis_win":')
    src = src.replace('"tid_max":', '"perm_h":')
    src = src.replace("tid_max_h1", "perm_h_h1")
    src = src.replace("tid_max_h4", "perm_h_h4")
    # Import constants block: TID_* already renamed via ordered; ensure PTIS names
    src = src.replace(
        "    PTIS_WIN,\n"
        "    PERM_H_H1,\n"
        "    PERM_H_H4,\n"
        "    SHOCK_MULT,\n",
        "    PTIS_WIN,\n"
        "    PERM_H_H1,\n"
        "    PERM_H_H4,\n"
        "    SHOCK_MULT,\n",
    )
    # TF_SPECS keys after rename: tid_win->ptis_win, tid_max->perm_h already
    # Fix remaining "temp-impact-decay" prose leftovers that ordered missed
    src = src.replace(
        "temp-impact decay fade often clusters",
        "perm-temp impact share fade often clusters",
    )

    DST.write_text(src, encoding="utf-8")
    RUNNER.write_text(
        '"""CLI: perm-temp-impact-share HTF (perm residual mid share + ortho/AR stack)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n\n'
        "from a6research.perm_temp_impact_share_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
