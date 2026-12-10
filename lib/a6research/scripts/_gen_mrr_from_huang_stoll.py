"""One-shot generator: huang_stoll_htf_v1.py -> mrr_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "huang_stoll_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "mrr_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_mrr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — mrr-htf

Upstream: huang-stoll 0/24 FAMILY_EXHAUSTED; claimable
session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: Madhavan–Richardson–Roomans (1997) — unexpected-trade
information asymmetry λ via r=α+β1·q+β2·q_{t−1}+ε with ρ̂ from AR(1) of q;
Λ=|λ|; climax (>=CLIMAX_MULT*mean) then fade
<=FADE_FRAC -> MrrFade/With/Both.
Not Huang–Stoll three-way φ/θ/IH; not Glosten–Harris λ/ψ on continuous s;
not Hasbrouck Gibbs latent-q MCMC; not Holden EDGE two-moment GMM;
not Effective Tick clustering; not PS γ; not Amihud |r|/V; not FHT z×σ;
not AR mid; not CS HL; not Roll-only; not VPIN; not Kyle |dP|/|sum_s|.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY = "espread-rspread-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "mrr: espread-rspread-htf — Effective vs Realized spread adverse-selection "
    "(ES−RS; != MRR λ on unexpected q; != HS three-way φ/θ/IH; "
    "!= GH λ/ψ OLS on continuous s; != Hasbrouck Gibbs latent-q MCMC; "
    "!= Holden EDGE GMM; != Effective Tick; != PS γ; != Amihud |r|/V; "
    "!= FHT z×σ; != AR mid; != CS HL; != Roll; != VPIN; != Kyle)"
)'''


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    # Drop old docstring
    idx = raw.find('from __future__')
    if idx < 0:
        raise SystemExit("no future import")
    src = HEADER + raw[idx:]

    # Ordered structural replacements (longer / more specific first)
    ordered = [
        (
            "from a6research.huang_stoll_htf_strats_v1 import",
            "from a6research.mrr_htf_strats_v1 import",
        ),
        ("assert_huang_stoll_htf_geometry", "assert_mrr_htf_geometry"),
        ("register_huang_stoll_htf_runners", "register_mrr_htf_runners"),
        ('FAMILY = "huang-stoll-htf"', 'FAMILY = "mrr-htf"'),
        (
            'REPO_ROOT / "research" / "evidence" / "thick_edge_huang_stoll_htf_2026_12_10"',
            'REPO_ROOT / "research" / "evidence" / "thick_edge_mrr_htf_2026_12_10"',
        ),
        ("UPSTREAM_GH = (", "UPSTREAM_HS = ("),
        (
            '    / "thick_edge_glosten_harris_htf_2026_12_10"',
            '    / "thick_edge_huang_stoll_htf_2026_12_10"',
        ),
        ("HS_WIN", "MRR_WIN"),
        ("hs_win", "mrr_win"),
        ('f"{symbol}-HSHTF-{spec[\'tf\']}"', 'f"{symbol}-MRRHTF-{spec[\'tf\']}"'),
        ('"runner": "huang_stoll_htf"', '"runner": "mrr_htf"'),
        ("huang_stoll_htf", "mrr_htf"),
        ("huang-stoll-htf", "mrr-htf"),
        ("huang-stoll", "mrr"),
        ("HUANG_STOLL", "MRR"),
        ("THICK_EDGE_HSHTF", "THICK_EDGE_MRRHTF"),
        ("THICK_EDGE_HS ", "THICK_EDGE_MRR "),
        ("H-HS-", "H-MRR-"),
        ("is_hs_passer", "is_mrr_passer"),
        ('f"hs-{passer', 'f"mrr-{passer'),
        ("HsFade/With/Both", "MrrFade/With/Both"),
        (
            'entry_rule": "huang_stoll_threeway_climax_then_fade"',
            'entry_rule": "mrr_unexpected_lambda_climax_then_fade"',
        ),
        (
            "# A priori session for stacking (HS fade often clusters in London liquidity).",
            "# A priori session for stacking (MRR fade often clusters in London liquidity).",
        ),
        (
            "HS three-way φ/θ/IH climax→fade",
            "MRR unexpected-trade |λ| climax→fade",
        ),
        (
            "S=2·(|φ|+|θ|+|IH|)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> MrrFade/With/Both",
            "Λ=|λ|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> MrrFade/With/Both",
        ),
        (
            "stacked session_order OOS day-rate (ortho+AR base + admitted mrr) >= 0.61%/day",
            "stacked session_order OOS day-rate (ortho+AR base + admitted mrr) >= 0.61%/day",
        ),
        (
            "thick-edge candidate: mrr HTF + ortho/AR stack lift",
            "thick-edge candidate: MRR HTF + ortho/AR stack lift",
        ),
    ]
    for a, b in ordered:
        src = src.replace(a, b)

    # Patch NEXT_FAMILY block (after simple renames it still says mrr-htf as next)
    start = src.find('NEXT_FAMILY = "mrr-htf"')
    if start < 0:
        start = src.find('NEXT_FAMILY = "espread-rspread-htf"')
    if start < 0:
        raise SystemExit("NEXT_FAMILY block missing")
    end = src.find(")", start)
    # find closing paren of NEXT_FAMILY_NOTE
    end = src.find(")\n", start)
    # Walk to end of NEXT_FAMILY_NOTE = ( ... )
    note_start = src.find("NEXT_FAMILY_NOTE = (", start)
    if note_start < 0:
        raise SystemExit("NEXT_FAMILY_NOTE missing")
    depth = 0
    i = note_start + len("NEXT_FAMILY_NOTE = ")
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
    else:
        raise SystemExit("unclosed NEXT_FAMILY_NOTE")
    src = src[:start] + NEXT_NOTE + src[end:]

    # Ensure OUT_DIR points to mrr (first occurrence only after UPSTREAM fixes)
    # Restore UPSTREAM_HS path if mangled to mrr
    src = src.replace(
        "UPSTREAM_HS = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_mrr_htf_2026_12_10"\n'
        ")",
        "UPSTREAM_HS = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_huang_stoll_htf_2026_12_10"\n'
        ")",
    )

    if '"not_huang_stoll": True' not in src:
        src = src.replace(
            '"not_glosten_harris": True,',
            '"not_glosten_harris": True,\n'
            '        "not_huang_stoll": True,',
        )

    # Fix mechanism scope string if still HS-ish
    src = src.replace(
        "mrr (Madhavan–Richardson–Roomans 1997",
        "mrr (Madhavan–Richardson–Roomans 1997",
    )
    # Add ≠ HS / ≠ GH into mechanism if missing
    if "!= HS three-way" not in src:
        src = src.replace(
            "!= Hasbrouck Gibbs latent-q;",
            "!= HS three-way φ/θ/IH; != GH λ/ψ on continuous s; != Hasbrouck Gibbs latent-q;",
            1,
        )

    # Hypothesis: ensure ≠ HS present
    src = src.replace(
        "MRR unexpected-trade |λ| climax→fade; ≠ GH λ/ψ;",
        "MRR unexpected-trade |λ| climax→fade; ≠ HS φ/θ/IH; ≠ GH λ/ψ;",
    )

    DST.write_text(src, encoding="utf-8")
    RUNNER.write_text(
        '"""CLI: mrr HTF (Madhavan–Richardson–Roomans 1997 unexpected-λ screen + ortho/AR stack lift)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n\n'
        "from a6research.mrr_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
