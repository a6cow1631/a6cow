"""One-shot generator: holden_edge_htf_v1.py -> hasbrouck_gibbs_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "holden_edge_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "hasbrouck_gibbs_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_hasbrouck_gibbs_htf_v1.py"


def main() -> None:
    src = SRC.read_text(encoding="utf-8")

    # Fix holden's mangled upstream header first via targeted replaces on copy.
    repls = [
        (
            '"""\n'
            "RESEARCH_ONLY — holden-edge-htf\n\n"
            "Upstream: holden-edge 0/24 FAMILY_EXHAUSTED; claimable\n"
            "session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.\n"
            "ENABLE=false; no gate relax.\n\n"
            "Mechanism: Holden (2009) EDGE — two-moment GMM efficient effective-spread\n"
            "proxy: blend Roll c²=max(−γ1,0) with variance-decomp c²=max((γ0−σ²_2)/2,0);\n"
            "S=2√(0.5·(c²_roll+c²_var)); climax (>=CLIMAX_MULT*mean) then fade\n"
            "<=FADE_FRAC -> EdgeFade/With/Both.\n"
            "Not Holden EDGE clustering; not PS γ; not Amihud |r|/V; not FHT z×σ;\n"
            "not AR mid; not CS HL; not Roll-only; not VPIN; not Kyle |dP|/|sum_s|.\n\n"
            "Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.\n"
            '"""',
            '"""\n'
            "RESEARCH_ONLY — hasbrouck-gibbs-htf\n\n"
            "Upstream: holden-edge 0/24 FAMILY_EXHAUSTED; claimable\n"
            "session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.\n"
            "ENABLE=false; no gate relax.\n\n"
            "Mechanism: Hasbrouck (2009) Gibbs — Bayesian effective-spread via latent\n"
            "quote/trade indicators q∈{±1} in Roll structural model r=c·Δq+u;\n"
            "S=2·E[|c|] after Gibbs burn; climax (>=CLIMAX_MULT*mean) then fade\n"
            "<=FADE_FRAC -> HgFade/With/Both.\n"
            "Not Holden EDGE two-moment GMM; not Effective Tick clustering; not PS γ;\n"
            "not Amihud |r|/V; not FHT z×σ; not AR mid; not CS HL; not Roll-only;\n"
            "not VPIN; not Kyle |dP|/|sum_s|.\n\n"
            "Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.\n"
            '"""',
        ),
        (
            "from a6research.holden_edge_htf_strats_v1 import",
            "from a6research.hasbrouck_gibbs_htf_strats_v1 import",
        ),
        (
            "    EDGE_WIN,\n    MODE_NAMES,",
            "    GIBBS_WIN,\n    MODE_NAMES,",
        ),
        (
            "    assert_holden_edge_htf_geometry,\n"
            "    register_holden_edge_htf_runners,\n",
            "    assert_hasbrouck_gibbs_htf_geometry,\n"
            "    register_hasbrouck_gibbs_htf_runners,\n",
        ),
        ('FAMILY = "holden-edge-htf"', 'FAMILY = "hasbrouck-gibbs-htf"'),
        (
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_holden_edge_htf_2026_12_10"',
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_hasbrouck_gibbs_htf_2026_12_10"',
        ),
        (
            'NEXT_FAMILY = "hasbrouck-gibbs-htf"\n'
            "NEXT_FAMILY_NOTE = (\n"
            '    "Next shortest non-isomorphic microstructure / order-flow family after "\n'
            '    "holden-edge: hasbrouck-gibbs-htf — Hasbrouck Gibbs Bayesian effective-spread "\n'
            '    "proxy (return / latent quote-indicator MCMC) "\n'
            '    "(!= Holden EDGE two-moment GMM; != Effective Tick clustering; != PS γ; "\n'
            '    "!= Amihud |r|/V; != FHT z×σ; != AR mid-range S; != CS two-bar HL; "\n'
            '    "!= Roll serial-cov; != VPIN; != Kyle)"\n'
            ")",
            'NEXT_FAMILY = "glosten-harris-htf"\n'
            "NEXT_FAMILY_NOTE = (\n"
            '    "Next shortest non-isomorphic microstructure / order-flow family after "\n'
            '    "hasbrouck-gibbs: glosten-harris-htf — Glosten–Harris adverse-selection + "\n'
            '    "temporary impact decomposition (signed-volume regression components) "\n'
            '    "(!= Hasbrouck Gibbs latent-q MCMC; != Holden EDGE two-moment GMM; "\n'
            '    "!= Effective Tick clustering; != PS γ; != Amihud |r|/V; != FHT z×σ; "\n'
            '    "!= AR mid-range S; != CS two-bar HL; != Roll serial-cov; != VPIN; != Kyle)"\n'
            ")",
        ),
        (
            "UPSTREAM_ET = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_holden_edge_htf_2026_12_10"\n'
            ")\n"
            "UPSTREAM_AR = (",
            "UPSTREAM_HOLDEN = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_holden_edge_htf_2026_12_10"\n'
            ")\n"
            "UPSTREAM_AR = (",
        ),
        (
            "# A priori session for stacking (EDGE fade often clusters in London liquidity).",
            "# A priori session for stacking (HG fade often clusters in London liquidity).",
        ),
        (
            '        "edge_win": EDGE_WIN,',
            '        "gibbs_win": GIBBS_WIN,',
        ),
        (
            '                "edge_win": int(_tf["edge_win"]),\n'
            '                "mode_name": str(_mode),',
            '                "gibbs_win": int(_tf["gibbs_win"]),\n'
            '                "mode_name": str(_mode),',
        ),
        (
            '        f"-W{int(spec[\'edge_win\'])}"\n'
            '        f"-TS{int(spec[\'time_stop_bars\'])}"',
            '        f"-W{int(spec[\'gibbs_win\'])}"\n'
            '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        ),
        (
            'f"{symbol}-EDGEHTF-{spec[\'tf\']}"',
            'f"{symbol}-HGHTF-{spec[\'tf\']}"',
        ),
        ('"runner": "holden_edge_htf"', '"runner": "hasbrouck_gibbs_htf"'),
    ]

    for a, b in repls:
        if a not in src:
            raise SystemExit(f"MISSING BLOCK:\n{a[:240]!r}")
        src = src.replace(a, b)

    simple = [
        ("assert_holden_edge_htf_geometry", "assert_hasbrouck_gibbs_htf_geometry"),
        ("register_holden_edge_htf_runners", "register_hasbrouck_gibbs_htf_runners"),
        ("holden_edge_htf", "hasbrouck_gibbs_htf"),
        ("holden-edge-htf", "hasbrouck-gibbs-htf"),
        ("holden-edge", "hasbrouck-gibbs"),
        ("HOLDEN_EDGE", "HASBROUCK_GIBBS"),
        ("Holden EDGE", "Hasbrouck Gibbs"),
        ("THICK_EDGE_EDGEHTF", "THICK_EDGE_HGHTF"),
        ("THICK_EDGE_EDGE ", "THICK_EDGE_HG "),
        ("H-EDGE-", "H-HG-"),
        ("is_edge_passer", "is_hg_passer"),
        ('f"edge-{passer', 'f"hg-{passer'),
        ("edge_win", "gibbs_win"),
        ("EDGE_WIN", "GIBBS_WIN"),
        (
            "EDGE two-moment GMM climax→fade",
            "HG Bayesian latent-q Gibbs climax→fade",
        ),
        (
            "S=2√(0.5·(c²_roll+c²_var))>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> EdgeFade/With/Both",
            "S=2·E[|c|] Gibbs>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> HgFade/With/Both",
        ),
        ("EdgeFade/With/Both", "HgFade/With/Both"),
        (
            "entry_rule\": \"holden_edge_gmm_climax_then_fade\"",
            "entry_rule\": \"hasbrouck_gibbs_latent_q_climax_then_fade\"",
        ),
        (
            "entry_rule\": \"hasbrouck_gibbs_gmm_climax_then_fade\"",
            "entry_rule\": \"hasbrouck_gibbs_latent_q_climax_then_fade\"",
        ),
    ]
    for a, b in simple:
        src = src.replace(a, b)

    # Ensure ≠ holden-edge / ≠ effective-tick flags
    if '"not_holden_edge": True' not in src:
        src = src.replace(
            '"not_effective_tick": True,',
            '"not_effective_tick": True,\n'
            '        "not_holden_edge": True,',
        )
    # Collapse accidental duplicate gibbs_win
    src = src.replace(
        '            + int(spec["gibbs_win"])\n'
        "            + int(spec.get(\"gibbs_win\") or GIBBS_WIN)\n"
        "            + 30\n",
        '            + int(spec["gibbs_win"])\n'
        "            + 30\n",
    )
    src = src.replace(
        '                        "gibbs_win": int(spec["gibbs_win"]),\n'
        '                        "gibbs_win": int(spec["gibbs_win"]),\n',
        '                        "gibbs_win": int(spec["gibbs_win"]),\n',
    )
    src = src.replace(
        '        "gibbs_win": GIBBS_WIN,\n        "gibbs_win": GIBBS_WIN,\n',
        '        "gibbs_win": GIBBS_WIN,\n',
    )
    # Hypothesis leftovers
    src = src.replace(
        "hasbrouck-gibbs (Hasbrouck 2009 Hasbrouck Gibbs S=",
        "hasbrouck-gibbs (Hasbrouck 2009 Gibbs S=",
    )
    src = src.replace(
        "!= Roll-only; ",
        "!= Roll-only; != Holden EDGE GMM; ",
    )
    # Fix passers field name in summary (edge_win already renamed)
    src = src.replace(
        '≠ Effective Tick; ≠ PS γ;',
        '≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ;',
    )

    DST.write_text(src, encoding="utf-8")
    print(f"wrote {DST} lines={len(src.splitlines())}")

    RUNNER.write_text(
        '"""CLI: hasbrouck-gibbs HTF (Hasbrouck 2009 Gibbs screen + ortho/AR stack lift)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        "sys.path.insert(0, str(ROOT / \"lib\"))\n\n"
        "from a6research.hasbrouck_gibbs_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
