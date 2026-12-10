"""One-shot generator: mrr_htf_v1.py -> espread_rspread_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "mrr_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "espread_rspread_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_espread_rspread_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — espread-rspread-htf

Upstream: mrr 0/24 FAMILY_EXHAUSTED; claimable
session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: Effective vs Realized spread adverse-selection (ES−RS);
Λ=mean(|ES−RS|) over ER_WIN with ER_TAU mid horizon; climax (>=CLIMAX_MULT*mean)
then fade <=FADE_FRAC -> ErFade/With/Both.
Not MRR unexpected-q |λ|; not Huang–Stoll three-way φ/θ/IH;
not Glosten–Harris λ/ψ on continuous s; not Hasbrouck Gibbs latent-q MCMC;
not Holden EDGE two-moment GMM; not Effective Tick clustering; not PS γ;
not Amihud |r|/V; not FHT z×σ; not AR mid; not CS HL; not Roll-only;
not VPIN; not Kyle |dP|/|sum_s|.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY = "pin-ekop-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "espread-rspread: pin-ekop-htf — Easley–Kiefer–O'Hara–Paperman PIN "
    "(informed-trade probability from B/S counts; != ES−RS adverse-selection; "
    "!= MRR λ on unexpected q; != HS three-way φ/θ/IH; "
    "!= GH λ/ψ OLS on continuous s; != Hasbrouck Gibbs latent-q MCMC; "
    "!= Holden EDGE GMM; != Effective Tick; != PS γ; != Amihud |r|/V; "
    "!= FHT z×σ; != AR mid; != CS HL; != Roll; != VPIN; != Kyle)"
)'''


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("no future import")
    src = HEADER + raw[idx:]

    ordered = [
        (
            "from a6research.mrr_htf_strats_v1 import",
            "from a6research.espread_rspread_htf_strats_v1 import",
        ),
        ("assert_mrr_htf_geometry", "assert_espread_rspread_htf_geometry"),
        ("register_mrr_htf_runners", "register_espread_rspread_htf_runners"),
        ('FAMILY = "mrr-htf"', 'FAMILY = "espread-rspread-htf"'),
        (
            'REPO_ROOT / "research" / "evidence" / "thick_edge_mrr_htf_2026_12_10"',
            'REPO_ROOT / "research" / "evidence" / "thick_edge_espread_rspread_htf_2026_12_10"',
        ),
        ("UPSTREAM_HS = (", "UPSTREAM_MRR = ("),
        (
            '    / "thick_edge_huang_stoll_htf_2026_12_10"',
            '    / "thick_edge_mrr_htf_2026_12_10"',
        ),
        ("MRR_WIN", "ER_WIN"),
        ("mrr_win", "er_win"),
        ('f"{symbol}-MRRHTF-{spec[\'tf\']}"', 'f"{symbol}-ERHTF-{spec[\'tf\']}"'),
        ('"runner": "mrr_htf"', '"runner": "espread_rspread_htf"'),
        ("mrr_htf", "espread_rspread_htf"),
        ("mrr-htf", "espread-rspread-htf"),
        # avoid mangling NEXT before we patch it; use careful order
        ("THICK_EDGE_MRRHTF", "THICK_EDGE_ERHTF"),
        ("THICK_EDGE_MRR ", "THICK_EDGE_ER "),
        ("H-MRR-", "H-ER-"),
        ("is_mrr_passer", "is_er_passer"),
        ('f"mrr-{passer', 'f"er-{passer'),
        ("MrrFade/With/Both", "ErFade/With/Both"),
        (
            'entry_rule": "mrr_unexpected_lambda_climax_then_fade"',
            'entry_rule": "es_rs_adverse_selection_climax_then_fade"',
        ),
        (
            "# A priori session for stacking (MRR fade often clusters in London liquidity).",
            "# A priori session for stacking (ES−RS fade often clusters in London liquidity).",
        ),
        (
            "MRR unexpected-trade |λ| climax→fade",
            "ES−RS |ES−RS| adverse-selection climax→fade",
        ),
        (
            "Λ=|λ|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> ErFade/With/Both",
            "Λ=mean(|ES−RS|)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> ErFade/With/Both",
        ),
        (
            "thick-edge candidate: MRR HTF + ortho/AR stack lift",
            "thick-edge candidate: ES−RS HTF + ortho/AR stack lift",
        ),
        (
            "source\": \"mrr_htf_resample_wf\"",
            "source\": \"espread_rspread_htf_resample_wf\"",
        ),
        (
            "source\": \"espread_rspread_htf_resample_wf\"",
            "source\": \"espread_rspread_htf_resample_wf\"",
        ),
    ]
    for a, b in ordered:
        src = src.replace(a, b)

    # Fix import constants: ER_WIN already renamed from MRR_WIN; add ER_TAU
    src = src.replace(
        "    ER_WIN,\n    MODE_NAMES,",
        "    ER_WIN,\n    ER_TAU,\n    MODE_NAMES,",
    )

    # Add er_tau into TF_SPECS / SPECS / cell_id / params
    if '"er_tau"' not in src:
        src = src.replace(
            '        "er_win": ER_WIN,\n        "modes": list(MODE_NAMES),',
            '        "er_win": ER_WIN,\n'
            '        "er_tau": ER_TAU,\n'
            '        "modes": list(MODE_NAMES),',
        )
        src = src.replace(
            '                "er_win": int(_tf["er_win"]),\n'
            '                "mode_name": str(_mode),',
            '                "er_win": int(_tf["er_win"]),\n'
            '                "er_tau": int(_tf["er_tau"]),\n'
            '                "mode_name": str(_mode),',
        )
        src = src.replace(
            "f\"-W{int(spec['er_win'])}\"\n"
            "        f\"-TS{int(spec['time_stop_bars'])}\"",
            "f\"-W{int(spec['er_win'])}\"\n"
            "        f\"-T{int(spec['er_tau'])}\"\n"
            "        f\"-TS{int(spec['time_stop_bars'])}\"",
        )

    # Patch NEXT_FAMILY block
    start = src.find('NEXT_FAMILY = "espread-rspread-htf"')
    if start < 0:
        start = src.find('NEXT_FAMILY = "pin-ekop-htf"')
    if start < 0:
        # after renames, mrr next became espread; find that
        start = src.find("NEXT_FAMILY = ")
    if start < 0:
        raise SystemExit("NEXT_FAMILY block missing")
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

    # Restore UPSTREAM_MRR path if mangled to espread
    src = src.replace(
        "UPSTREAM_MRR = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_espread_rspread_htf_2026_12_10"\n'
        ")",
        "UPSTREAM_MRR = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_mrr_htf_2026_12_10"\n'
        ")",
    )

    if '"not_mrr": True' not in src and '"not_mrr_unexpected_lambda": True' not in src:
        src = src.replace(
            '"not_huang_stoll": True,',
            '"not_huang_stoll": True,\n'
            '        "not_mrr_unexpected_lambda": True,',
        )

    # Ensure params carry er_tau when scanning
    if '"er_tau": int(spec["er_tau"])' not in src:
        src = src.replace(
            '"er_win": int(spec["er_win"]),\n'
            '                        f"er_win={spec[\'er_win\']} mode={spec[\'mode_name\']}; "',
            '"er_win": int(spec["er_win"]),\n'
            '                        "er_tau": int(spec["er_tau"]),\n'
            '                        f"er_win={spec[\'er_win\']} tau={spec[\'er_tau\']} '
            'mode={spec[\'mode_name\']}; "',
        )
        # looser fallback if format differs
        src = src.replace(
            '"er_win": int(spec["er_win"]),',
            '"er_win": int(spec["er_win"]),\n'
            '                        "er_tau": int(spec["er_tau"]),',
            1,
        )

    # Safe prose renames only (never touch identifiers with unicode minus)
    src = src.replace("Madhavan–Richardson–Roomans", "Effective vs Realized spread")
    src = src.replace("unexpected-λ screen", "ES-RS screen")
    src = src.replace("unexpected-trade |λ|", "|ES-RS|")
    src = src.replace("THICK_EDGE_MRR", "THICK_EDGE_ER")
    src = src.replace(
        "admitted mrr) >= 0.61%/day",
        "admitted espread-rspread) >= 0.61%/day",
    )
    src = src.replace(
        "mrr (Huang–Stoll 1997",
        "espread-rspread (ES-RS",
    )
    src = src.replace(
        "mrr (Madhavan",
        "espread-rspread (ES-RS",
    )
    # If mechanism still references old MRR formula after ER_WIN rename
    src = src.replace(
        "Λ=|λ|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> ErFade/With/Both",
        "Λ=mean(|ES-RS|)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> ErFade/With/Both",
    )
    src = src.replace(
        "ES−RS |ES−RS| adverse-selection climax→fade; ≠ HS φ/θ/IH; ≠ GH λ/ψ;",
        "ES-RS adverse-selection climax→fade; ≠ MRR |λ|; ≠ HS φ/θ/IH; ≠ GH λ/ψ;",
    )
    src = src.replace(
        "ES−RS |ES−RS| adverse-selection climax→fade; ≠ MRR |λ|; ≠ HS φ/θ/IH; ≠ GH λ/ψ;",
        "ES-RS adverse-selection climax→fade; ≠ MRR |λ|; ≠ HS φ/θ/IH; ≠ GH λ/ψ;",
    )

    DST.write_text(src, encoding="utf-8")
    RUNNER.write_text(
        '"""CLI: espread-rspread HTF (ES−RS adverse-selection screen + ortho/AR stack lift)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n\n'
        "from a6research.espread_rspread_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
