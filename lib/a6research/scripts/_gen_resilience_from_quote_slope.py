"""One-shot generator: quote_slope_htf_v1.py -> resilience_half_life_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "quote_slope_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "resilience_half_life_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_resilience_half_life_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — resilience-half-life-htf

Upstream: quote-slope 0/24 FAMILY_EXHAUSTED; claimable
session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: thin-book shock → HL-range recovery half-life (resilience);
RHL=mean(HL bars to half excess-range recovery); climax (>=CLIMAX_MULT*mean)
then fade <=FADE_FRAC -> RhlFade/With/Both.
Not quote-slope level λ=((H-L)/mid)/log1p(V); not PIN B/S; not ES−RS;
not Amihud |r|/V; not Kyle |dP|/|sum_s|; not VPIN; not OFI; not OU half-life.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY = "depth-replenishment-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "resilience-half-life: depth-replenishment-htf — volume/depth refill rate "
    "after thin-book shock (≠ HL-range recovery half-life; ≠ quote-slope level λ; "
    "≠ PIN B/S; ≠ ES−RS; ≠ Amihud; ≠ Kyle; ≠ VPIN; ≠ OFI continuous Σs)"
)'''


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("no future import")
    src = HEADER + raw[idx:]

    ordered = [
        (
            "from a6research.quote_slope_htf_strats_v1 import",
            "from a6research.resilience_half_life_htf_strats_v1 import",
        ),
        ("assert_quote_slope_htf_geometry", "assert_resilience_half_life_htf_geometry"),
        ("register_quote_slope_htf_runners", "register_resilience_half_life_htf_runners"),
        ('FAMILY = "quote-slope-htf"', 'FAMILY = "resilience-half-life-htf"'),
        (
            'REPO_ROOT / "research" / "evidence" / "thick_edge_quote_slope_htf_2026_12_10"',
            'REPO_ROOT / "research" / "evidence" / "thick_edge_resilience_half_life_htf_2026_12_10"',
        ),
        ("UPSTREAM_PIN = (", "UPSTREAM_QS = ("),
        (
            '    / "thick_edge_pin_ekop_htf_2026_12_10"',
            '    / "thick_edge_quote_slope_htf_2026_12_10"',
        ),
        ("QS_WIN", "RHL_WIN"),
        ("QS_LAG", "RHL_MAX"),
        ("qs_win", "rhl_win"),
        ("qs_lag", "rhl_max"),
        ('f"{symbol}-QSHTF-{spec[\'tf\']}"', 'f"{symbol}-RHLHTF-{spec[\'tf\']}"'),
        ('"runner": "quote_slope_htf"', '"runner": "resilience_half_life_htf"'),
        ("quote_slope_htf", "resilience_half_life_htf"),
        ("quote-slope-htf", "resilience-half-life-htf"),
        ("THICK_EDGE_QSHTF", "THICK_EDGE_RHLHTF"),
        ("THICK_EDGE_QS ", "THICK_EDGE_RHL "),
        ("H-QS-", "H-RHL-"),
        ("is_qs_passer", "is_rhl_passer"),
        ('f"qs-{passer', 'f"rhl-{passer'),
        ("QsFade/With/Both", "RhlFade/With/Both"),
        (
            'entry_rule": "quote_slope_hl_range_vol_elasticity_climax_then_fade"',
            'entry_rule": "resilience_hl_range_recovery_half_life_climax_then_fade"',
        ),
        (
            "# A priori session for stacking (quote-slope fade often clusters in London liquidity).",
            "# A priori session for stacking (resilience HL fade often clusters in London liquidity).",
        ),
        (
            "quote-slope HL-range/logV climax→fade",
            "resilience HL-range recovery half-life climax→fade",
        ),
        (
            "QS=mean(((H-L)/mid)/log1p(V))>=CLIMAX_MULT*mean then fade <=FADE_FRAC "
            "-> QsFade/With/Both",
            "RHL=mean(HL bars to half excess-range recovery after thin shock)"
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> RhlFade/With/Both",
        ),
        (
            "thick-edge candidate: quote-slope HTF + ortho/AR stack lift",
            "thick-edge candidate: resilience-half-life HTF + ortho/AR stack lift",
        ),
        (
            'source": "quote_slope_htf_resample_wf"',
            'source": "resilience_half_life_htf_resample_wf"',
        ),
        ("THICK_EDGE_QS", "THICK_EDGE_RHL"),
        ("MODE_NAMES", "MODE_NAMES"),
        ("FADE_MAX_H1", "FADE_MAX_H1"),
        ("FADE_MAX_H4", "FADE_MAX_H4"),
        ("LOOK_H1", "LOOK_H1"),
        ("LOOK_H4", "LOOK_H4"),
        ("RETEST_MAX_H1", "RETEST_MAX_H1"),
        ("RETEST_MAX_H4", "RETEST_MAX_H4"),
        ("CLIMAX_MULT", "CLIMAX_MULT"),
        ("FADE_FRAC", "FADE_FRAC"),
    ]
    for a, b in ordered:
        src = src.replace(a, b)

    # Import extras from strats (RHL_MAX_H1/H4, THIN_FRAC)
    src = src.replace(
        "    RHL_WIN,\n"
        "    RHL_MAX,\n"
        "    assert_resilience_half_life_htf_geometry,\n",
        "    RHL_WIN,\n"
        "    RHL_MAX_H1,\n"
        "    RHL_MAX_H4,\n"
        "    THIN_FRAC,\n"
        "    assert_resilience_half_life_htf_geometry,\n",
    )

    # TF specs: H1/H4 use RHL_MAX_H1 / RHL_MAX_H4 (not a single QS_LAG)
    src = src.replace(
        '        "rhl_win": RHL_WIN,\n'
        '        "rhl_max": RHL_MAX,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
        '        "rhl_win": RHL_WIN,\n'
        '        "rhl_max": RHL_MAX_H1,\n'
        '        "thin_frac": THIN_FRAC,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
    )
    # Fix H4 block rhl_max (after first replace, both may still say RHL_MAX or H1)
    # Find H4 section and set RHL_MAX_H4
    h4_marker = '        "tf": "H4",\n'
    h4_idx = src.find(h4_marker)
    if h4_idx < 0:
        raise SystemExit("H4 tf block missing")
    h4_end = src.find("]\n\n_SPECS_BUILD", h4_idx)
    h4_block = src[h4_idx:h4_end]
    h4_block = h4_block.replace('"rhl_max": RHL_MAX_H1', '"rhl_max": RHL_MAX_H4')
    h4_block = h4_block.replace('"rhl_max": RHL_MAX,', '"rhl_max": RHL_MAX_H4,')
    if '"thin_frac": THIN_FRAC' not in h4_block:
        h4_block = h4_block.replace(
            '"rhl_max": RHL_MAX_H4,\n',
            '"rhl_max": RHL_MAX_H4,\n'
            '        "thin_frac": THIN_FRAC,\n',
        )
    src = src[:h4_idx] + h4_block + src[h4_end:]

    # Ensure H1 thin_frac present if first replace only hit modes
    if src.count('"thin_frac": THIN_FRAC') < 2:
        src = src.replace(
            '"rhl_max": RHL_MAX_H1,\n'
            '        "modes": list(MODE_NAMES),',
            '"rhl_max": RHL_MAX_H1,\n'
            '        "thin_frac": THIN_FRAC,\n'
            '        "modes": list(MODE_NAMES),',
        )

    # Specs build: add thin_frac
    src = src.replace(
        '                "rhl_win": int(_tf["rhl_win"]),\n'
        '                "rhl_max": int(_tf["rhl_max"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "rhl_win": int(_tf["rhl_win"]),\n'
        '                "rhl_max": int(_tf["rhl_max"]),\n'
        '                "thin_frac": float(_tf["thin_frac"]),\n'
        '                "mode_name": str(_mode),\n',
    )

    # cell id: -W..-G.. -> -W..-M.. for rhl_max (M=max search)
    src = src.replace(
        "f\"-W{int(spec['rhl_win'])}\"\n"
        "        f\"-G{int(spec['rhl_max'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"",
        "f\"-W{int(spec['rhl_win'])}\"\n"
        "        f\"-M{int(spec['rhl_max'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"",
    )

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

    # Fix UPSTREAM path (generator may have overwritten)
    src = src.replace(
        "UPSTREAM_QS = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_resilience_half_life_htf_2026_12_10"\n'
        ")",
        "UPSTREAM_QS = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_quote_slope_htf_2026_12_10"\n'
        ")",
    )

    if '"not_quote_slope": True' not in src:
        src = src.replace(
            '"not_pin_ekop": True,',
            '"not_pin_ekop": True,\n'
            '        "not_quote_slope": True,',
        )

    # Books / params: thin_frac
    src = src.replace(
        '                        "rhl_win": int(spec["rhl_win"]),\n'
        '                        "rhl_max": int(spec["rhl_max"]),\n'
        '                        "retest_max": int(spec["retest_max"]),\n',
        '                        "rhl_win": int(spec["rhl_win"]),\n'
        '                        "rhl_max": int(spec["rhl_max"]),\n'
        '                        "thin_frac": float(spec["thin_frac"]),\n'
        '                        "retest_max": int(spec["retest_max"]),\n',
    )
    src = src.replace(
        'f"rhl_win={spec[\'rhl_win\']} lag={spec[\'rhl_max\']} '
        'mode={spec[\'mode_name\']}; "',
        'f"rhl_win={spec[\'rhl_win\']} rhl_max={spec[\'rhl_max\']} '
        'thin={spec[\'thin_frac\']} mode={spec[\'mode_name\']}; "',
    )
    src = src.replace(
        'f"rhl_win={spec[\'rhl_win\']} mode={spec[\'mode_name\']}; "',
        'f"rhl_win={spec[\'rhl_win\']} rhl_max={spec[\'rhl_max\']} '
        'thin={spec[\'thin_frac\']} mode={spec[\'mode_name\']}; "',
    )

    src = src.replace(
        "admitted quote-slope) >= 0.61%/day",
        "admitted resilience-half-life) >= 0.61%/day",
    )
    src = src.replace(
        "quote-slope (HL-range/logV",
        "resilience-half-life (HL recovery",
    )
    src = src.replace(
        "quote-slope HL-range/logV climax→fade; ≠ PIN; ≠ ES−RS; ≠ Amihud |r|/V; ≠ Kyle;",
        "resilience HL recovery climax→fade; ≠ quote-slope λ; ≠ PIN; ≠ ES−RS; ≠ Amihud; ≠ Kyle;",
    )

    # Evidence / scope keys that still say qs_
    for old, new in [
        ('"qs_win"', '"rhl_win"'),
        ('"qs_lag"', '"rhl_max"'),
        ("row.get(\"qs_win\")", "row.get(\"rhl_win\")"),
        ("row.get(\"qs_lag\")", "row.get(\"rhl_max\")"),
        ("r.get(\"qs_win\")", "r.get(\"rhl_win\")"),
        ("r.get(\"qs_lag\")", "r.get(\"rhl_max\")"),
        ("spec.get(\"qs_win\")", "spec.get(\"rhl_win\")"),
        ("spec.get(\"qs_lag\")", "spec.get(\"rhl_max\")"),
    ]:
        src = src.replace(old, new)

    # Add thin_frac to scope frozen knobs if qs keys became rhl
    if '"thin_frac": THIN_FRAC' not in src.split("def main")[1][:2500]:
        src = src.replace(
            '"rhl_win": RHL_WIN,\n'
            '        "rhl_max": RHL_MAX,\n',
            '"rhl_win": RHL_WIN,\n'
            '        "rhl_max_h1": RHL_MAX_H1,\n'
            '        "rhl_max_h4": RHL_MAX_H4,\n'
            '        "thin_frac": THIN_FRAC,\n',
        )
    src = src.replace(
        '"rhl_win": RHL_WIN,\n'
        '        "rhl_max": RHL_MAX_H1,\n',
        '"rhl_win": RHL_WIN,\n'
        '        "rhl_max_h1": RHL_MAX_H1,\n'
        '        "rhl_max_h4": RHL_MAX_H4,\n'
        '        "thin_frac": THIN_FRAC,\n',
        1,
    )

    # warm calc uses rhl_win+rhl_max
    src = src.replace(
        "+ int(spec[\"rhl_win\"])\n"
        "            + int(spec[\"rhl_max\"])",
        "+ int(spec[\"rhl_win\"])\n"
        "            + int(spec[\"rhl_max\"])",
    )

    # Pass thin_frac into run params if present nearby
    if '"thin_frac": float(spec["thin_frac"])' not in src:
        src = src.replace(
            '"rhl_max": int(spec["rhl_max"]),\n'
            '            "retest_max":',
            '"rhl_max": int(spec["rhl_max"]),\n'
            '            "thin_frac": float(spec["thin_frac"]),\n'
            '            "retest_max":',
        )

    DST.write_text(src, encoding="utf-8")
    RUNNER.write_text(
        '"""CLI: resilience-half-life HTF (HL-range recovery HL after thin shock + ortho/AR stack)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n\n'
        "from a6research.resilience_half_life_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
