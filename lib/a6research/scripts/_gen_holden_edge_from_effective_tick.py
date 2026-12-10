"""One-shot generator: effective_tick_htf_v1.py -> holden_edge_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "effective_tick_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "holden_edge_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_holden_edge_htf_v1.py"


def main() -> None:
    src = SRC.read_text(encoding="utf-8")

    repls = [
        (
            '"""\n'
            "RESEARCH_ONLY — effective-tick-htf\n\n"
            "Upstream: pastor-stambaugh-liquidity 0/24 FAMILY_EXHAUSTED; claimable\n"
            "session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.\n"
            "ENABLE=false; no gate relax.\n\n"
            "Mechanism: Holden (2009) Effective Tick — price-clustering spread proxy\n"
            "from frequencies on odd 1/2/4-tick and 8-tick multiples; S=τ·(1U1+2U2+4U4+8U8)\n"
            "climax (>=CLIMAX_MULT*mean) then fade <=FADE_FRAC -> EtFade/With/Both.\n"
            "Not PS γ; not Amihud |r|/V; not FHT z×σ; not AR mid; not CS HL; not Roll;\n"
            "not VPIN; not Kyle |dP|/|sum_s|.\n\n"
            "Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.\n"
            '"""',
            '"""\n'
            "RESEARCH_ONLY — holden-edge-htf\n\n"
            "Upstream: effective-tick 0/24 FAMILY_EXHAUSTED; claimable\n"
            "session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.\n"
            "ENABLE=false; no gate relax.\n\n"
            "Mechanism: Holden (2009) EDGE — two-moment GMM efficient effective-spread\n"
            "proxy: blend Roll c²=max(−γ1,0) with variance-decomp c²=max((γ0−σ²_2)/2,0);\n"
            "S=2√(0.5·(c²_roll+c²_var)); climax (>=CLIMAX_MULT*mean) then fade\n"
            "<=FADE_FRAC -> EdgeFade/With/Both.\n"
            "Not Effective Tick clustering; not PS γ; not Amihud |r|/V; not FHT z×σ;\n"
            "not AR mid; not CS HL; not Roll-only; not VPIN; not Kyle |dP|/|sum_s|.\n\n"
            "Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.\n"
            '"""',
        ),
        (
            "from a6research.effective_tick_htf_strats_v1 import",  # noqa: E501
            "from a6research.holden_edge_htf_strats_v1 import",
        ),
        (
            "    ET_WIN,\n    TICK_LOOK,\n    MODE_NAMES,",
            "    EDGE_WIN,\n    MODE_NAMES,",
        ),
        (
            "    assert_effective_tick_htf_geometry,\n"
            "    register_effective_tick_htf_runners,\n",
            "    assert_holden_edge_htf_geometry,\n"
            "    register_holden_edge_htf_runners,\n",
        ),
        ('FAMILY = "effective-tick-htf"', 'FAMILY = "holden-edge-htf"'),
        (
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_effective_tick_htf_2026_12_10"',
            '    REPO_ROOT / "research" / "evidence" / "thick_edge_holden_edge_htf_2026_12_10"',
        ),
        (
            'NEXT_FAMILY = "holden-edge-htf"\n'
            "NEXT_FAMILY_NOTE = (\n"
            '    "Next shortest non-isomorphic microstructure / order-flow family after "\n'
            '    "effective-tick: holden-edge-htf — Holden EDGE (efficient daily effective-spread "\n'
            '    "GMM / return-based EDGE proxy) "\n'
            '    "(!= Effective Tick price-clustering; != PS γ; != Amihud |r|/V; != FHT z×σ; "\n'
            '    "!= AR mid-range S; != CS two-bar HL; != Roll serial-cov; != VPIN; != Kyle)"\n'
            ")",
            'NEXT_FAMILY = "hasbrouck-gibbs-htf"\n'
            "NEXT_FAMILY_NOTE = (\n"
            '    "Next shortest non-isomorphic microstructure / order-flow family after "\n'
            '    "holden-edge: hasbrouck-gibbs-htf — Hasbrouck Gibbs Bayesian effective-spread "\n'
            '    "proxy (return / latent quote-indicator MCMC) "\n'
            '    "(!= Holden EDGE two-moment GMM; != Effective Tick clustering; != PS γ; "\n'
            '    "!= Amihud |r|/V; != FHT z×σ; != AR mid-range S; != CS two-bar HL; "\n'
            '    "!= Roll serial-cov; != VPIN; != Kyle)"\n'
            ")",
        ),
        (
            "# A priori session for stacking (Effective Tick fade often clusters in London liquidity).",
            "# A priori session for stacking (EDGE fade often clusters in London liquidity).",
        ),
        (
            '        "et_win": ET_WIN,\n        "tick_look": TICK_LOOK,',
            '        "edge_win": EDGE_WIN,',
        ),
        (
            '                "et_win": int(_tf["et_win"]),\n'
            '                "tick_look": int(_tf["tick_look"]),\n'
            '                "mode_name": str(_mode),',
            '                "edge_win": int(_tf["edge_win"]),\n'
            '                "mode_name": str(_mode),',
        ),
        (
            '        f"-W{int(spec[\'et_win\'])}"\n'
            '        f"-TK{int(spec[\'tick_look\'])}"\n'
            '        f"-TS{int(spec[\'time_stop_bars\'])}"',
            '        f"-W{int(spec[\'edge_win\'])}"\n'
            '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        ),
        (
            'f"{symbol}-ETHTF-{spec[\'tf\']}"',
            'f"{symbol}-EDGEHTF-{spec[\'tf\']}"',
        ),
        ('"runner": "effective_tick_htf"', '"runner": "holden_edge_htf"'),
        (
            "UPSTREAM_AR = (",
            "UPSTREAM_ET = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_effective_tick_htf_2026_12_10"\n'
            ")\n"
            "UPSTREAM_AR = (",
        ),
    ]

    for a, b in repls:
        if a not in src:
            raise SystemExit(f"MISSING BLOCK:\n{a[:200]!r}")
        src = src.replace(a, b)

    simple = [
        ("assert_effective_tick_htf_geometry", "assert_holden_edge_htf_geometry"),
        ("register_effective_tick_htf_runners", "register_holden_edge_htf_runners"),
        ("effective_tick_htf", "holden_edge_htf"),
        ("effective-tick-htf", "holden-edge-htf"),
        ("effective-tick", "holden-edge"),
        ("EFFECTIVE_TICK", "HOLDEN_EDGE"),
        ("Effective Tick", "Holden EDGE"),
        ("THICK_EDGE_ETHTF", "THICK_EDGE_EDGEHTF"),
        ("THICK_EDGE_ET ", "THICK_EDGE_EDGE "),
        ("H-ET-", "H-EDGE-"),
        ("is_et_passer", "is_edge_passer"),
        ('f"et-{passer', 'f"edge-{passer'),
        ("et_win", "edge_win"),
        ("ET_WIN", "EDGE_WIN"),
        ("TICK_LOOK", "EDGE_WIN"),  # residual → same win; cleaned below
        ("tick_look", "edge_win"),
        (
            "ET price-clustering climax→fade",
            "EDGE two-moment GMM climax→fade",
        ),
        (
            "S=τ·(1U1+2U2+4U4+8U8)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> EtFade/With/Both",
            "S=2√(0.5·(c²_roll+c²_var))>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> EdgeFade/With/Both",
        ),
        ("EtFade/With/Both", "EdgeFade/With/Both"),
        ('"not_holden_edge": True', '"not_effective_tick": True'),
        (
            "entry_rule\": \"holden_edge_climax_then_fade\"",
            "entry_rule\": \"holden_edge_gmm_climax_then_fade\"",
        ),
    ]
    for a, b in simple:
        src = src.replace(a, b)

    # After tick_look→edge_win, duplicate edge_win keys may appear in params —
    # collapse "+ int(spec.get(\"edge_win\") or EDGE_WIN)" leftovers carefully.
    # Fix need= line that may double-count edge_win:
    src = src.replace(
        "            + int(spec[\"edge_win\"])\n"
        "            + int(spec.get(\"edge_win\") or EDGE_WIN)\n"
        "            + 30\n",
        "            + int(spec[\"edge_win\"])\n"
        "            + 30\n",
    )
    # Params dict may have duplicate edge_win from et_win + tick_look both renamed
    src = src.replace(
        '                        "edge_win": int(spec["edge_win"]),\n'
        '                        "edge_win": int(spec["edge_win"]),\n',
        '                        "edge_win": int(spec["edge_win"]),\n',
    )
    src = src.replace(
        '            "edge_win": int(spec["edge_win"]),\n'
        '            "edge_win": int(spec["edge_win"]),\n',
        '            "edge_win": int(spec["edge_win"]),\n',
    )
    # Row fields
    src = src.replace(
        '            "edge_win": int(spec["edge_win"]),\n'
        '            "edge_win": int(spec["edge_win"]),\n',
        '            "edge_win": int(spec["edge_win"]),\n',
    )
    # Scope keys
    src = src.replace(
        '        "edge_win": EDGE_WIN,\n        "edge_win": EDGE_WIN,\n',
        '        "edge_win": EDGE_WIN,\n',
    )
    # Mechanism: ensure ≠ Effective Tick called out; this family is EDGE
    src = src.replace(
        '"not_pastor_stambaugh_liquidity": True,\n'
        '        "not_effective_tick": True,',
        '"not_pastor_stambaugh_liquidity": True,\n'
        '        "not_effective_tick": True,',
    )
    if '"not_effective_tick": True' not in src:
        src = src.replace(
            '"not_pastor_stambaugh_liquidity": True,',
            '"not_pastor_stambaugh_liquidity": True,\n'
            '        "not_effective_tick": True,',
        )

    # Fix hypothesis / mechanism strings that still say clustering after rename
    src = src.replace(
        "holden-edge (Holden 2009 Holden EDGE S=",
        "holden-edge (Holden 2009 EDGE S=",
    )
    src = src.replace(
        "!= Roll serial-cov; != VPIN volume-bucket tau;",
        "!= Roll-only serial-cov; != Effective Tick clustering; "
        "!= VPIN volume-bucket tau;",
    )

    DST.write_text(src, encoding="utf-8")
    print(f"wrote {DST} lines={len(src.splitlines())}")

    RUNNER.write_text(
        '"""CLI: holden-edge HTF (Holden 2009 EDGE screen + ortho/AR stack lift)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        "sys.path.insert(0, str(ROOT / \"lib\"))\n\n"
        "from a6research.holden_edge_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
