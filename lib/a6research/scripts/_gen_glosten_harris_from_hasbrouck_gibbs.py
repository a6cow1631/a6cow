"""One-shot generator: hasbrouck_gibbs_htf_v1.py -> glosten_harris_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "hasbrouck_gibbs_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "glosten_harris_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_glosten_harris_htf_v1.py"


def main() -> None:
    src = SRC.read_text(encoding="utf-8")

    repls = [
        (
            '"""\n'
            "RESEARCH_ONLY — hasbrouck-gibbs-htf\n\n"
            "Upstream: hasbrouck-gibbs 0/24 FAMILY_EXHAUSTED; claimable\n"
            "session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.\n"
            "ENABLE=false; no gate relax.\n\n"
            "Mechanism: Hasbrouck (2009) Gibbs — Bayesian effective-spread via latent\n"
            "quote/trade indicators q∈{±1} in Roll structural model r=c·Δq+u;\n"
            "S=2·E[|c|] after Gibbs burn; climax (>=CLIMAX_MULT*mean) then fade\n"
            "<=FADE_FRAC -> HgFade/With/Both.\n"
            "Not Hasbrouck Gibbs two-moment GMM; not Effective Tick clustering; not PS γ;\n"
            "not Amihud |r|/V; not FHT z×σ; not AR mid; not CS HL; not Roll-only;\n"
            "not VPIN; not Kyle |dP|/|sum_s|.\n\n"
            "Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.\n"
            '"""',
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
        ),
        (
            "from a6research.hasbrouck_gibbs_htf_strats_v1 import",
            "from a6research.glosten_harris_htf_strats_v1 import",
        ),
        (
            "    GIBBS_WIN,\n    MODE_NAMES,",
            "    GH_WIN,\n    MODE_NAMES,",
        ),
        (
            "    assert_hasbrouck_gibbs_htf_geometry,\n"
            "    register_hasbrouck_gibbs_htf_runners,\n",
            "    assert_glosten_harris_htf_geometry,\n"
            "    register_glosten_harris_htf_runners,\n",
        ),
        ('FAMILY = "hasbrouck-gibbs-htf"', 'FAMILY = "glosten-harris-htf"'),
        # Rename UPSTREAM before OUT_DIR so path string is not double-replaced.
        (
            "UPSTREAM_HOLDEN = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_hasbrouck_gibbs_htf_2026_12_10"\n'
            ")\n"
            "UPSTREAM_AR = (",
            "UPSTREAM_GIBBS = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_hasbrouck_gibbs_htf_2026_12_10"\n'
            ")\n"
            "UPSTREAM_AR = (",
        ),
        (
            'NEXT_FAMILY = "glosten-harris-htf"\n'
            "NEXT_FAMILY_NOTE = (\n"
            '    "Next shortest non-isomorphic microstructure / order-flow family after "\n'
            '    "hasbrouck-gibbs: glosten-harris-htf — Glosten–Harris adverse-selection + "\n'
            '    "temporary impact decomposition (signed-volume regression components) "\n'
            '    "(!= Hasbrouck Gibbs latent-q MCMC; != Hasbrouck Gibbs two-moment GMM; "\n'
            '    "!= Effective Tick clustering; != PS γ; != Amihud |r|/V; != FHT z×σ; "\n'
            '    "!= AR mid-range S; != CS two-bar HL; != Roll serial-cov; != VPIN; != Kyle)"\n'
            ")",
            'NEXT_FAMILY = "huang-stoll-htf"\n'
            "NEXT_FAMILY_NOTE = (\n"
            '    "Next shortest non-isomorphic microstructure / order-flow family after "\n'
            '    "glosten-harris: huang-stoll-htf — Huang–Stoll three-way spread decomp "\n'
            '    "(adverse + inventory + order-processing; != GH two-component λ/ψ OLS; "\n'
            '    "!= Hasbrouck Gibbs latent-q MCMC; != Holden EDGE two-moment GMM; "\n'
            '    "!= Effective Tick clustering; != PS γ; != Amihud |r|/V; != FHT z×σ; "\n'
            '    "!= AR mid-range S; != CS two-bar HL; != Roll serial-cov; != VPIN; != Kyle)"\n'
            ")",
        ),
        (
            "OUT_DIR = (\n"
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_hasbrouck_gibbs_htf_2026_12_10"\n'
            ")",
            "OUT_DIR = (\n"
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_glosten_harris_htf_2026_12_10"\n'
            ")",
        ),
        (
            "# A priori session for stacking (HG fade often clusters in London liquidity).",
            "# A priori session for stacking (GH fade often clusters in London liquidity).",
        ),
        (
            '        "gibbs_win": GIBBS_WIN,',
            '        "gh_win": GH_WIN,',
        ),
        (
            '                "gibbs_win": int(_tf["gibbs_win"]),\n'
            '                "mode_name": str(_mode),',
            '                "gh_win": int(_tf["gh_win"]),\n'
            '                "mode_name": str(_mode),',
        ),
        (
            '        f"-W{int(spec[\'gibbs_win\'])}"\n'
            '        f"-TS{int(spec[\'time_stop_bars\'])}"',
            '        f"-W{int(spec[\'gh_win\'])}"\n'
            '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        ),
        (
            'f"{symbol}-HGHTF-{spec[\'tf\']}"',
            'f"{symbol}-GHHTF-{spec[\'tf\']}"',
        ),
        ('"runner": "hasbrouck_gibbs_htf"', '"runner": "glosten_harris_htf"'),
    ]

    for a, b in repls:
        if a not in src:
            raise SystemExit(f"MISSING BLOCK:\n{a[:240]!r}")
        src = src.replace(a, b)

    simple = [
        ("assert_hasbrouck_gibbs_htf_geometry", "assert_glosten_harris_htf_geometry"),
        ("register_hasbrouck_gibbs_htf_runners", "register_glosten_harris_htf_runners"),
        ("hasbrouck_gibbs_htf", "glosten_harris_htf"),
        ("hasbrouck-gibbs-htf", "glosten-harris-htf"),
        ("hasbrouck-gibbs", "glosten-harris"),
        ("HASBROUCK_GIBBS", "GLOSTEN_HARRIS"),
        ("Hasbrouck Gibbs", "Glosten–Harris"),
        ("THICK_EDGE_HGHTF", "THICK_EDGE_GHHTF"),
        ("THICK_EDGE_HG ", "THICK_EDGE_GH "),
        ("H-HG-", "H-GH-"),
        ("is_hg_passer", "is_gh_passer"),
        ('f"hg-{passer', 'f"gh-{passer'),
        ("gibbs_win", "gh_win"),
        ("GIBBS_WIN", "GH_WIN"),
        (
            "HG Bayesian latent-q Gibbs climax→fade",
            "GH adverse-selection+temporary OLS climax→fade",
        ),
        (
            "S=2·E[|c|] Gibbs>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> HgFade/With/Both",
            "S=2·(|λ|·mean(|s|)+|ψ|)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> GhFade/With/Both",
        ),
        ("HgFade/With/Both", "GhFade/With/Both"),
        (
            "entry_rule\": \"hasbrouck_gibbs_latent_q_climax_then_fade\"",
            "entry_rule\": \"glosten_harris_advsel_temp_climax_then_fade\"",
        ),
    ]
    for a, b in simple:
        src = src.replace(a, b)

    # Restore upstream evidence path (simple rename mangled hasbrouck_gibbs_htf in path).
    src = src.replace(
        'thick_edge_glosten_harris_htf_2026_12_10"\n'
        ")\n"
        "UPSTREAM_AR = (",
        'thick_edge_hasbrouck_gibbs_htf_2026_12_10"\n'
        ")\n"
        "UPSTREAM_AR = (",
    )
    # Only OUT_DIR should be glosten; UPSTREAM_GIBBS stays hasbrouck.
    # If both got mangled the block above fixed UPSTREAM; ensure OUT_DIR is glosten:
    if "thick_edge_glosten_harris_htf_2026_12_10" not in src:
        src = src.replace(
            'OUT_DIR = (\n'
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_hasbrouck_gibbs_htf_2026_12_10"\n'
            ")",
            'OUT_DIR = (\n'
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_glosten_harris_htf_2026_12_10"\n'
            ")",
        )

    # Ensure ≠ hasbrouck-gibbs / ≠ holden-edge flags
    if '"not_hasbrouck_gibbs": True' not in src:
        src = src.replace(
            '"not_holden_edge": True,',
            '"not_holden_edge": True,\n'
            '        "not_hasbrouck_gibbs": True,',
        )
    # Collapse accidental duplicate gh_win
    src = src.replace(
        '            + int(spec["gh_win"])\n'
        "            + int(spec.get(\"gh_win\") or GH_WIN)\n"
        "            + 30\n",
        '            + int(spec["gh_win"])\n'
        "            + 30\n",
    )
    src = src.replace(
        '                        "gh_win": int(spec["gh_win"]),\n'
        '                        "gh_win": int(spec["gh_win"]),\n',
        '                        "gh_win": int(spec["gh_win"]),\n',
    )
    src = src.replace(
        '        "gh_win": GH_WIN,\n        "gh_win": GH_WIN,\n',
        '        "gh_win": GH_WIN,\n',
    )
    # Hypothesis leftovers
    src = src.replace(
        "glosten-harris (Hasbrouck 2009 Glosten–Harris S=",
        "glosten-harris (Glosten–Harris 1988 S=",
    )
    src = src.replace(
        "glosten-harris (Glosten–Harris Glosten–Harris S=",
        "glosten-harris (Glosten–Harris 1988 S=",
    )
    src = src.replace(
        "!= Roll-only; ",
        "!= Roll-only; != Hasbrouck Gibbs; != Holden EDGE GMM; ",
    )
    src = src.replace(
        "≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ;",
        "≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ;",
    )

    DST.write_text(src, encoding="utf-8")
    print(f"wrote {DST} lines={len(src.splitlines())}")

    RUNNER.write_text(
        '"""CLI: glosten-harris HTF (Glosten–Harris 1988 screen + ortho/AR stack lift)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        "sys.path.insert(0, str(ROOT / \"lib\"))\n\n"
        "from a6research.glosten_harris_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
