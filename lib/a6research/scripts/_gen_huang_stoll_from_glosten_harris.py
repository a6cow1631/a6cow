"""One-shot generator: glosten_harris_htf_v1.py -> huang_stoll_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "glosten_harris_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "huang_stoll_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_huang_stoll_htf_v1.py"


def main() -> None:
    src = SRC.read_text(encoding="utf-8")

    repls = [
        (
            '"""\n'
            "RESEARCH_ONLY — glosten-harris-htf\n\n"
            "Upstream: hasbrouck-gibbs 0/24 FAMILY_EXHAUSTED; claimable\n"
            "session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.\n"
            "ENABLE=false; no gate relax.\n\n"
            "Mechanism: Glosten–Harris (1988) — adverse-selection λ + temporary impact ψ\n"
            "via same-bar signed-volume regression r=α+λ·s+ψ·Δq+ε;\n"
            "S=2·(|λ|·mean(|s|)+|ψ|); climax (>=CLIMAX_MULT*mean) then fade\n"
            "<=FADE_FRAC -> GhFade/With/Both.\n"
            "Not Hasbrouck Gibbs latent-q MCMC; not Holden EDGE two-moment GMM;\n"
            "not Effective Tick clustering; not PS γ; not Amihud |r|/V; not FHT z×σ;\n"
            "not AR mid; not CS HL; not Roll-only; not VPIN; not Kyle |dP|/|sum_s|.\n\n"
            "Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.\n"
            '"""',
            '"""\n'
            "RESEARCH_ONLY — huang-stoll-htf\n\n"
            "Upstream: glosten-harris 0/24 FAMILY_EXHAUSTED; claimable\n"
            "session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.\n"
            "ENABLE=false; no gate relax.\n\n"
            "Mechanism: Huang–Stoll (1997) — three-way spread decomp φ/θ/IH via\n"
            "r=α+β1·q+β2·q_{t−1}+ε with ρ̂ from AR(1) of q;\n"
            "S=2·(|φ|+|θ|+|IH|); climax (>=CLIMAX_MULT*mean) then fade\n"
            "<=FADE_FRAC -> HsFade/With/Both.\n"
            "Not Glosten–Harris two-component λ/ψ OLS on continuous s;\n"
            "not Hasbrouck Gibbs latent-q MCMC; not Holden EDGE two-moment GMM;\n"
            "not Effective Tick clustering; not PS γ; not Amihud |r|/V; not FHT z×σ;\n"
            "not AR mid; not CS HL; not Roll-only; not VPIN; not Kyle |dP|/|sum_s|.\n\n"
            "Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.\n"
            '"""',
        ),
        (
            "from a6research.glosten_harris_htf_strats_v1 import",
            "from a6research.huang_stoll_htf_strats_v1 import",
        ),
        (
            "    GH_WIN,\n    MODE_NAMES,",
            "    HS_WIN,\n    MODE_NAMES,",
        ),
        (
            "    assert_glosten_harris_htf_geometry,\n"
            "    register_glosten_harris_htf_runners,\n",
            "    assert_huang_stoll_htf_geometry,\n"
            "    register_huang_stoll_htf_runners,\n",
        ),
        ('FAMILY = "glosten-harris-htf"', 'FAMILY = "huang-stoll-htf"'),
        (
            "UPSTREAM_GIBBS = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_hasbrouck_gibbs_htf_2026_12_10"\n'
            ")\n"
            "UPSTREAM_AR = (",
            "UPSTREAM_GH = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_glosten_harris_htf_2026_12_10"\n'
            ")\n"
            "UPSTREAM_AR = (",
        ),
        (
            'NEXT_FAMILY = "huang-stoll-htf"\n'
            "NEXT_FAMILY_NOTE = (\n"
            '    "Next shortest non-isomorphic microstructure / order-flow family after "\n'
            '    "glosten-harris: huang-stoll-htf — Huang–Stoll three-way spread decomp "\n'
            '    "(adverse + inventory + order-processing; != GH two-component λ/ψ OLS; "\n'
            '    "!= Hasbrouck Gibbs latent-q MCMC; != Holden EDGE two-moment GMM; "\n'
            '    "!= Effective Tick clustering; != PS γ; != Amihud |r|/V; != FHT z×σ; "\n'
            '    "!= AR mid-range S; != CS two-bar HL; != Roll serial-cov; != VPIN; != Kyle)"\n'
            ")",
            'NEXT_FAMILY = "mrr-htf"\n'
            "NEXT_FAMILY_NOTE = (\n"
            '    "Next shortest non-isomorphic microstructure / order-flow family after "\n'
            '    "huang-stoll: mrr-htf — Madhavan–Richardson–Roomans unexpected-trade "\n'
            '    "information asymmetry (φ,θ,λ on unanticipated q; != HS three-way φ/θ/IH; "\n'
            '    "!= GH λ/ψ OLS on continuous s; != Hasbrouck Gibbs latent-q MCMC; "\n'
            '    "!= Holden EDGE GMM; != Effective Tick; != PS γ; != Amihud |r|/V; "\n'
            '    "!= FHT z×σ; != AR mid; != CS HL; != Roll; != VPIN; != Kyle)"\n'
            ")",
        ),
        (
            "OUT_DIR = (\n"
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_glosten_harris_htf_2026_12_10"\n'
            ")",
            "OUT_DIR = (\n"
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_huang_stoll_htf_2026_12_10"\n'
            ")",
        ),
        (
            "# A priori session for stacking (GH fade often clusters in London liquidity).",
            "# A priori session for stacking (HS fade often clusters in London liquidity).",
        ),
        (
            '        "gh_win": GH_WIN,',
            '        "hs_win": HS_WIN,',
        ),
        (
            '                "gh_win": int(_tf["gh_win"]),\n'
            '                "mode_name": str(_mode),',
            '                "hs_win": int(_tf["hs_win"]),\n'
            '                "mode_name": str(_mode),',
        ),
        (
            '        f"-W{int(spec[\'gh_win\'])}"\n'
            '        f"-TS{int(spec[\'time_stop_bars\'])}"',
            '        f"-W{int(spec[\'hs_win\'])}"\n'
            '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        ),
        (
            'f"{symbol}-GHHTF-{spec[\'tf\']}"',
            'f"{symbol}-HSHTF-{spec[\'tf\']}"',
        ),
        ('"runner": "glosten_harris_htf"', '"runner": "huang_stoll_htf"'),
    ]

    for a, b in repls:
        if a not in src:
            raise SystemExit(f"MISSING BLOCK:\n{a[:240]!r}")
        src = src.replace(a, b)

    simple = [
        ("assert_glosten_harris_htf_geometry", "assert_huang_stoll_htf_geometry"),
        ("register_glosten_harris_htf_runners", "register_huang_stoll_htf_runners"),
        ("glosten_harris_htf", "huang_stoll_htf"),
        ("glosten-harris-htf", "huang-stoll-htf"),
        ("glosten-harris", "huang-stoll"),
        ("GLOSTEN_HARRIS", "HUANG_STOLL"),
        ("Glosten–Harris", "Huang–Stoll"),
        ("THICK_EDGE_GHHTF", "THICK_EDGE_HSHTF"),
        ("THICK_EDGE_GH ", "THICK_EDGE_HS "),
        ("H-GH-", "H-HS-"),
        ("is_gh_passer", "is_hs_passer"),
        ('f"gh-{passer', 'f"hs-{passer'),
        ("gh_win", "hs_win"),
        ("GH_WIN", "HS_WIN"),
        (
            "GH adverse-selection+temporary OLS climax→fade",
            "HS three-way φ/θ/IH climax→fade",
        ),
        (
            "S=2·(|λ|·mean(|s|)+|ψ|)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> GhFade/With/Both",
            "S=2·(|φ|+|θ|+|IH|)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> HsFade/With/Both",
        ),
        ("GhFade/With/Both", "HsFade/With/Both"),
        (
            "entry_rule\": \"glosten_harris_advsel_temp_climax_then_fade\"",
            "entry_rule\": \"huang_stoll_threeway_climax_then_fade\"",
        ),
    ]
    for a, b in simple:
        src = src.replace(a, b)

    # Restore upstream GH evidence path (simple rename mangled glosten_harris in path).
    src = src.replace(
        'thick_edge_huang_stoll_htf_2026_12_10"\n'
        ")\n"
        "UPSTREAM_AR = (",
        'thick_edge_glosten_harris_htf_2026_12_10"\n'
        ")\n"
        "UPSTREAM_AR = (",
    )
    if "thick_edge_huang_stoll_htf_2026_12_10" not in src:
        src = src.replace(
            'OUT_DIR = (\n'
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_glosten_harris_htf_2026_12_10"\n'
            ")",
            'OUT_DIR = (\n'
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_huang_stoll_htf_2026_12_10"\n'
            ")",
        )

    # Ensure ≠ glosten-harris / ≠ hasbrouck-gibbs flags
    if '"not_glosten_harris": True' not in src:
        src = src.replace(
            '"not_hasbrouck_gibbs": True,',
            '"not_hasbrouck_gibbs": True,\n'
            '        "not_glosten_harris": True,',
        )
    # Collapse accidental duplicate hs_win
    src = src.replace(
        '            + int(spec["hs_win"])\n'
        "            + int(spec.get(\"hs_win\") or HS_WIN)\n"
        "            + 30\n",
        '            + int(spec["hs_win"])\n'
        "            + 30\n",
    )
    src = src.replace(
        '                        "hs_win": int(spec["hs_win"]),\n'
        '                        "hs_win": int(spec["hs_win"]),\n',
        '                        "hs_win": int(spec["hs_win"]),\n',
    )
    src = src.replace(
        '        "hs_win": HS_WIN,\n        "hs_win": HS_WIN,\n',
        '        "hs_win": HS_WIN,\n',
    )
    # Hypothesis leftovers
    src = src.replace(
        "huang-stoll (Glosten–Harris 1988 S=",
        "huang-stoll (Huang–Stoll 1997 S=",
    )
    src = src.replace(
        "huang-stoll (Huang–Stoll Huang–Stoll S=",
        "huang-stoll (Huang–Stoll 1997 S=",
    )
    src = src.replace(
        "≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ;",
        "≠ GH λ/ψ; ≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ;",
    )
    # Fix mode names that may have been mangled in SPECS (Gh* already Hs* via MODE_NAMES)
    # Ensure not_holden_edge still present
    if '"not_holden_edge": True' not in src:
        src = src.replace(
            '"not_effective_tick": True,',
            '"not_effective_tick": True,\n'
            '        "not_holden_edge": True,',
        )

    DST.write_text(src, encoding="utf-8")
    print(f"wrote {DST} lines={len(src.splitlines())}")

    RUNNER.write_text(
        '"""CLI: huang-stoll HTF (Huang–Stoll 1997 three-way screen + ortho/AR stack lift)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        "sys.path.insert(0, str(ROOT / \"lib\"))\n\n"
        "from a6research.huang_stoll_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
