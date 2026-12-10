"""One-shot generator: pin_ekop_htf_v1.py -> quote_slope_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "pin_ekop_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "quote_slope_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_quote_slope_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — quote-slope-htf

Upstream: pin-ekop 0/24 FAMILY_EXHAUSTED; claimable
session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: depth-proxy quote slope / HL-range vs volume elasticity;
λ=((H−L)/mid)/log1p(V); QS=mean(λ); climax (>=CLIMAX_MULT*mean) then fade
<=FADE_FRAC -> QsFade/With/Both.
Not PIN B/S counts; not ES−RS mid-horizon; not MRR unexpected-q |λ|;
not Huang–Stoll three-way; not Glosten–Harris λ/ψ; not Hasbrouck Gibbs;
not Holden EDGE; not Effective Tick; not PS γ; not Amihud |r|/V;
not FHT z×σ; not AR mid; not CS HL; not Roll; not VPIN volume-buckets;
not Kyle |dP|/|sum_s|; not OFI continuous Σs level.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY = "resilience-half-life-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "quote-slope: resilience-half-life-htf — HL-range recovery half-life after "
    "thin-book shock (≠ quote-slope level λ; ≠ PIN B/S; ≠ ES−RS; ≠ Amihud; "
    "≠ Kyle; ≠ VPIN; ≠ OFI continuous Σs; ≠ Roll/CS/AR)"
)'''


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("no future import")
    src = HEADER + raw[idx:]

    ordered = [
        (
            "from a6research.pin_ekop_htf_strats_v1 import",
            "from a6research.quote_slope_htf_strats_v1 import",
        ),
        ("assert_pin_ekop_htf_geometry", "assert_quote_slope_htf_geometry"),
        ("register_pin_ekop_htf_runners", "register_quote_slope_htf_runners"),
        ('FAMILY = "pin-ekop-htf"', 'FAMILY = "quote-slope-htf"'),
        (
            'REPO_ROOT / "research" / "evidence" / "thick_edge_pin_ekop_htf_2026_12_10"',
            'REPO_ROOT / "research" / "evidence" / "thick_edge_quote_slope_htf_2026_12_10"',
        ),
        ("UPSTREAM_ER = (", "UPSTREAM_PIN = ("),
        (
            '    / "thick_edge_espread_rspread_htf_2026_12_10"',
            '    / "thick_edge_pin_ekop_htf_2026_12_10"',
        ),
        ("PIN_WIN", "QS_WIN"),
        ("PIN_BLOCK", "QS_LAG"),
        ("pin_win", "qs_win"),
        ("pin_block", "qs_lag"),
        ('f"{symbol}-PINHTF-{spec[\'tf\']}"', 'f"{symbol}-QSHTF-{spec[\'tf\']}"'),
        ('"runner": "pin_ekop_htf"', '"runner": "quote_slope_htf"'),
        ("pin_ekop_htf", "quote_slope_htf"),
        ("pin-ekop-htf", "quote-slope-htf"),
        ("THICK_EDGE_PINHTF", "THICK_EDGE_QSHTF"),
        ("THICK_EDGE_PIN ", "THICK_EDGE_QS "),
        ("H-PIN-", "H-QS-"),
        ("is_pin_passer", "is_qs_passer"),
        ('f"pin-{passer', 'f"qs-{passer'),
        ("PinFade/With/Both", "QsFade/With/Both"),
        (
            'entry_rule": "pin_ekop_bs_count_climax_then_fade"',
            'entry_rule": "quote_slope_hl_range_vol_elasticity_climax_then_fade"',
        ),
        (
            "# A priori session for stacking (PIN fade often clusters in London liquidity).",
            "# A priori session for stacking (quote-slope fade often clusters in London liquidity).",
        ),
        (
            "PIN EKOP B/S-count climax→fade",
            "quote-slope HL-range/logV climax→fade",
        ),
        (
            "PIN=αμ/(αμ+2ε)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> QsFade/With/Both",
            "QS=mean(((H-L)/mid)/log1p(V))>=CLIMAX_MULT*mean then fade <=FADE_FRAC "
            "-> QsFade/With/Both",
        ),
        (
            "thick-edge candidate: PIN-EKOP HTF + ortho/AR stack lift",
            "thick-edge candidate: quote-slope HTF + ortho/AR stack lift",
        ),
        (
            'source": "pin_ekop_htf_resample_wf"',
            'source": "quote_slope_htf_resample_wf"',
        ),
        ("THICK_EDGE_PIN", "THICK_EDGE_QS"),
    ]
    for a, b in ordered:
        src = src.replace(a, b)

    # cell id: -W..-B.. -> -W..-G.. for lag (G=gap/lag)
    src = src.replace(
        "f\"-W{int(spec['qs_win'])}\"\n"
        "        f\"-B{int(spec['qs_lag'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"",
        "f\"-W{int(spec['qs_win'])}\"\n"
        "        f\"-G{int(spec['qs_lag'])}\"\n"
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

    src = src.replace(
        "UPSTREAM_PIN = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_quote_slope_htf_2026_12_10"\n'
        ")",
        "UPSTREAM_PIN = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_pin_ekop_htf_2026_12_10"\n'
        ")",
    )

    if '"not_pin_ekop": True' not in src:
        src = src.replace(
            '"not_espread_rspread": True,',
            '"not_espread_rspread": True,\n'
            '        "not_pin_ekop": True,',
        )

    src = src.replace(
        "admitted pin-ekop) >= 0.61%/day",
        "admitted quote-slope) >= 0.61%/day",
    )
    src = src.replace(
        "pin-ekop (EKOP PIN",
        "quote-slope (HL-range/logV",
    )
    src = src.replace(
        "PIN EKOP B/S-count climax→fade; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ VPIN;",
        "quote-slope HL-range/logV climax→fade; ≠ PIN; ≠ ES−RS; ≠ Amihud |r|/V; ≠ Kyle;",
    )
    src = src.replace(
        'f"qs_win={spec[\'qs_win\']} block={spec[\'qs_lag\']} '
        'mode={spec[\'mode_name\']}; "',
        'f"qs_win={spec[\'qs_win\']} lag={spec[\'qs_lag\']} '
        'mode={spec[\'mode_name\']}; "',
    )
    # Also catch residual pin wording in notes if still present
    src = src.replace(
        'f"qs_win={spec[\'qs_win\']} mode={spec[\'mode_name\']}; "',
        'f"qs_win={spec[\'qs_win\']} lag={spec[\'qs_lag\']} '
        'mode={spec[\'mode_name\']}; "',
    )

    DST.write_text(src, encoding="utf-8")
    RUNNER.write_text(
        '"""CLI: quote-slope HTF (HL-range/logV elasticity screen + ortho/AR stack lift)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n\n'
        "from a6research.quote_slope_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
