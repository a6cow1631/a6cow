"""One-shot generator: espread_rspread_htf_v1.py -> pin_ekop_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "espread_rspread_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "pin_ekop_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_pin_ekop_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — pin-ekop-htf

Upstream: espread-rspread 0/24 FAMILY_EXHAUSTED; claimable
session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: Easley–Kiefer–O'Hara–Paperman PIN from B/S counts on time blocks;
PIN=αμ/(αμ+2ε); climax (>=CLIMAX_MULT*mean) then fade <=FADE_FRAC
-> PinFade/With/Both.
Not ES−RS mid-horizon; not MRR unexpected-q |λ|; not Huang–Stoll three-way;
not Glosten–Harris λ/ψ; not Hasbrouck Gibbs; not Holden EDGE; not Effective Tick;
not PS γ; not Amihud |r|/V; not FHT z×σ; not AR mid; not CS HL; not Roll;
not VPIN volume-buckets; not Kyle |dP|/|sum_s|; not OFI continuous Σs level.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY = "quote-slope-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "pin-ekop: quote-slope-htf — depth-proxy quote slope / HL-range vs volume "
    "elasticity (≠ PIN B/S counts; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ Gibbs; "
    "≠ EDGE; ≠ ET; ≠ PS; ≠ Amihud; ≠ FHT; ≠ AR; ≠ CS; ≠ Roll; ≠ VPIN; ≠ Kyle; "
    "≠ OFI continuous Σs)"
)'''


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("no future import")
    src = HEADER + raw[idx:]

    ordered = [
        (
            "from a6research.espread_rspread_htf_strats_v1 import",
            "from a6research.pin_ekop_htf_strats_v1 import",
        ),
        ("assert_espread_rspread_htf_geometry", "assert_pin_ekop_htf_geometry"),
        ("register_espread_rspread_htf_runners", "register_pin_ekop_htf_runners"),
        ('FAMILY = "espread-rspread-htf"', 'FAMILY = "pin-ekop-htf"'),
        (
            'REPO_ROOT / "research" / "evidence" / "thick_edge_espread_rspread_htf_2026_12_10"',
            'REPO_ROOT / "research" / "evidence" / "thick_edge_pin_ekop_htf_2026_12_10"',
        ),
        ("UPSTREAM_MRR = (", "UPSTREAM_ER = ("),
        (
            '    / "thick_edge_mrr_htf_2026_12_10"',
            '    / "thick_edge_espread_rspread_htf_2026_12_10"',
        ),
        ("ER_WIN", "PIN_WIN"),
        ("ER_TAU", "PIN_BLOCK"),
        ("er_win", "pin_win"),
        ("er_tau", "pin_block"),
        ('f"{symbol}-ERHTF-{spec[\'tf\']}"', 'f"{symbol}-PINHTF-{spec[\'tf\']}"'),
        ('"runner": "espread_rspread_htf"', '"runner": "pin_ekop_htf"'),
        ("espread_rspread_htf", "pin_ekop_htf"),
        ("espread-rspread-htf", "pin-ekop-htf"),
        ("THICK_EDGE_ERHTF", "THICK_EDGE_PINHTF"),
        ("THICK_EDGE_ER ", "THICK_EDGE_PIN "),
        ("H-ER-", "H-PIN-"),
        ("is_er_passer", "is_pin_passer"),
        ('f"er-{passer', 'f"pin-{passer'),
        ("ErFade/With/Both", "PinFade/With/Both"),
        (
            'entry_rule": "es_rs_adverse_selection_climax_then_fade"',
            'entry_rule": "pin_ekop_bs_count_climax_then_fade"',
        ),
        (
            "# A priori session for stacking (ES−RS fade often clusters in London liquidity).",
            "# A priori session for stacking (PIN fade often clusters in London liquidity).",
        ),
        (
            "ES−RS |ES−RS| adverse-selection climax→fade",
            "PIN EKOP B/S-count climax→fade",
        ),
        (
            "Λ=mean(|ES−RS|)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> PinFade/With/Both",
            "PIN=αμ/(αμ+2ε)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> PinFade/With/Both",
        ),
        (
            "thick-edge candidate: ES−RS HTF + ortho/AR stack lift",
            "thick-edge candidate: PIN-EKOP HTF + ortho/AR stack lift",
        ),
        (
            'source": "espread_rspread_htf_resample_wf"',
            'source": "pin_ekop_htf_resample_wf"',
        ),
        ("THICK_EDGE_ER", "THICK_EDGE_PIN"),
    ]
    for a, b in ordered:
        src = src.replace(a, b)

    # cell id: -W..-T.. -> -W..-B.. for block
    src = src.replace(
        "f\"-W{int(spec['pin_win'])}\"\n"
        "        f\"-T{int(spec['pin_block'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"",
        "f\"-W{int(spec['pin_win'])}\"\n"
        "        f\"-B{int(spec['pin_block'])}\"\n"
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
        "UPSTREAM_ER = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_pin_ekop_htf_2026_12_10"\n'
        ")",
        "UPSTREAM_ER = (\n"
        "    REPO_ROOT\n"
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_espread_rspread_htf_2026_12_10"\n'
        ")",
    )

    if '"not_espread_rspread": True' not in src:
        src = src.replace(
            '"not_mrr_unexpected_lambda": True,',
            '"not_mrr_unexpected_lambda": True,\n'
            '        "not_espread_rspread": True,',
        )

    src = src.replace(
        "admitted espread-rspread) >= 0.61%/day",
        "admitted pin-ekop) >= 0.61%/day",
    )
    src = src.replace(
        "espread-rspread (ES-RS",
        "pin-ekop (EKOP PIN",
    )
    src = src.replace(
        "ES-RS adverse-selection climax→fade; ≠ MRR |λ|; ≠ HS φ/θ/IH; ≠ GH λ/ψ;",
        "PIN EKOP B/S-count climax→fade; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ VPIN;",
    )
    src = src.replace(
        'f"pin_win={spec[\'pin_win\']} mode={spec[\'mode_name\']}; "',
        'f"pin_win={spec[\'pin_win\']} block={spec[\'pin_block\']} '
        'mode={spec[\'mode_name\']}; "',
    )

    DST.write_text(src, encoding="utf-8")
    RUNNER.write_text(
        '"""CLI: pin-ekop HTF (EKOP PIN B/S-count screen + ortho/AR stack lift)."""\n'
        "from __future__ import annotations\n\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n\n'
        "from a6research.pin_ekop_htf_v1 import main  # noqa: E402\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
