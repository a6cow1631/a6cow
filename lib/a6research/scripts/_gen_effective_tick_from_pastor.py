"""One-shot: generate effective_tick_htf_v1.py from pastor-stambaugh template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "pastor_stambaugh_liquidity_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "effective_tick_htf_v1.py"

NEW_DOC = """
RESEARCH_ONLY — effective-tick-htf

Upstream: pastor-stambaugh-liquidity 0/24 FAMILY_EXHAUSTED; claimable
session_order maintains ortho+AR ≈0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: Holden (2009) Effective Tick — price-clustering spread proxy
from frequencies on odd 1/2/4-tick and 8-tick multiples; S=τ·(1U1+2U2+4U4+8U8)
climax (>=CLIMAX_MULT*mean) then fade <=FADE_FRAC -> EtFade/With/Both.
Not PS γ; not Amihud |r|/V; not FHT z×σ; not AR mid; not CS HL; not Roll;
not VPIN; not Kyle |dP|/|sum_s|.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""

NEXT_BLOCK = '''NEXT_FAMILY = "holden-edge-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure / order-flow family after "
    "effective-tick: holden-edge-htf — Holden EDGE (efficient daily effective-spread "
    "GMM / return-based EDGE proxy) "
    "(!= Effective Tick price-clustering; != PS γ; != Amihud |r|/V; != FHT z×σ; "
    "!= AR mid-range S; != CS two-bar HL; != Roll serial-cov; != VPIN; != Kyle)"
)
'''


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("pastor-stambaugh-liquidity-htf", "effective-tick-htf"),
        ("pastor_stambaugh_liquidity_htf", "effective_tick_htf"),
        ("PASTOR_STAMBAUGH_LIQUIDITY", "EFFECTIVE_TICK"),
        ("PsFade", "EtFade"),
        ("PsWith", "EtWith"),
        ("PsBoth", "EtBoth"),
        ("PS_WIN", "ET_WIN"),
        ("ps_win", "et_win"),
        ("H-PS-", "H-ET-"),
        ("-PSHTF-", "-ETHTF-"),
        ("PSHTF", "ETHTF"),
        ("is_ps_passer", "is_et_passer"),
        ("THICK_EDGE_PS", "THICK_EDGE_ET"),
        ("cand_ps-", "cand_et-"),
        (
            "thick_edge_pastor_stambaugh_liquidity_htf_2026_12_10",
            "thick_edge_effective_tick_htf_2026_12_10",
        ),
        ('sleeve_id": f"ps-', 'sleeve_id": f"et-'),
        ('f"ps-{passer', 'f"et-{passer'),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace("PS L=-γ (signed-vol lag)", "Holden Effective Tick clustering")
    text = text.replace("PS γ-illiquidity fade", "Effective Tick fade")
    text = text.replace("(PS ", "(ET ")
    text = text.replace("PS L=-γ", "ET S")
    text = text.replace("pastor-stambaugh-liquidity", "effective-tick")
    text = text.replace("Pastor-Stambaugh", "Effective-Tick")
    text = text.replace("PS γ", "ET S")

    parts = text.split('"""', 2)
    if len(parts) < 3:
        raise RuntimeError("docstring split failed")
    text = '"""' + NEW_DOC + '"""' + parts[2]

    text = re.sub(
        r"NEXT_FAMILY = \".*?\"\nNEXT_FAMILY_NOTE = \(\n(?:.*\n)*?\)\n",
        NEXT_BLOCK,
        text,
        count=1,
    )

    # Import block: add TICK_LOOK; keep geometry/register names already replaced
    text = text.replace(
        "    ET_WIN,\n"
        "    MODE_NAMES,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    assert_effective_tick_htf_geometry,\n"
        "    register_effective_tick_htf_runners,\n"
        ")",
        "    ET_WIN,\n"
        "    TICK_LOOK,\n"
        "    MODE_NAMES,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    assert_effective_tick_htf_geometry,\n"
        "    register_effective_tick_htf_runners,\n"
        ")",
    )

    # TF specs: et_win + tick_look
    text = text.replace(
        '        "et_win": ET_WIN,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
        '        "et_win": ET_WIN,\n'
        '        "tick_look": TICK_LOOK,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
    )
    # Second TF block (H4) — after first replacement the H4 block still needs tick_look
    text = text.replace(
        '        "et_win": ET_WIN,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]\n",
        '        "et_win": ET_WIN,\n'
        '        "tick_look": TICK_LOOK,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]\n",
    )

    text = text.replace(
        '                "et_win": int(_tf["et_win"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "et_win": int(_tf["et_win"]),\n'
        '                "tick_look": int(_tf["tick_look"]),\n'
        '                "mode_name": str(_mode),\n',
    )

    text = text.replace(
        "f\"-W{int(spec['et_win'])}\"\n"
        "f\"-TS{int(spec['time_stop_bars'])}\"",
        "f\"-W{int(spec['et_win'])}\"\n"
        "f\"-TK{int(spec['tick_look'])}\"\n"
        "f\"-TS{int(spec['time_stop_bars'])}\"",
    )

    # Flip not_effective_tick → not_pastor; keep not_amihud
    text = text.replace(
        '"not_effective_tick": True,',
        '"not_pastor_stambaugh_liquidity": True,',
    )
    # Add not_holden_edge alongside not_pastor in evidence flags
    text = text.replace(
        '"not_amihud_illiquidity": True,\n'
        '            "not_pastor_stambaugh_liquidity": True,',
        '"not_amihud_illiquidity": True,\n'
        '            "not_pastor_stambaugh_liquidity": True,\n'
        '            "not_holden_edge": True,',
    )
    text = text.replace(
        '"not_amihud_illiquidity": True,\n'
        '        "not_pastor_stambaugh_liquidity": True,',
        '"not_amihud_illiquidity": True,\n'
        '        "not_pastor_stambaugh_liquidity": True,\n'
        '        "not_holden_edge": True,',
    )

    text = text.replace(
        "A priori session for stacking (ET S illiquidity fade often clusters in London liquidity).",
        "A priori session for stacking (Effective Tick clustering fade often clusters in London liquidity).",
    )
    text = text.replace(
        "A priori session for stacking (PS γ illiquidity fade often clusters in London liquidity).",
        "A priori session for stacking (Effective Tick clustering fade often clusters in London liquidity).",
    )

    text = text.replace(
        "pastor_stambaugh_liquidity_climax_then_fade",
        "effective_tick_climax_then_fade",
    )
    text = text.replace(
        "effective_tick_climax_then_fade",
        "effective_tick_climax_then_fade",
    )

    # Hypothesis / mechanism wording
    text = text.replace(
        "ET S signed-vol lag climax→fade; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; "
        "≠ Kyle |dP|/|sum_s|; ≠ absorption; ≠ VDE |s|; ≠ AR mid-range; ≠ SVP; ≠ OFI; ≠ CDD; ≠ RVOL; ≠ jump; ",
        "ET price-clustering climax→fade; ≠ PS γ; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; "
        "≠ Kyle |dP|/|sum_s|; ≠ absorption; ≠ VDE |s|; ≠ AR mid-range; ≠ SVP; ≠ OFI; ≠ CDD; ≠ RVOL; ≠ jump; ",
    )

    text = text.replace(
        "effective-tick (PS γ from r_{t+1}~θ+φr+γ·sign(r)·V; L=-γ>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> EtFade/With/Both); "
        "!= Amihud |r|/V; != FHT zero-return z×σ; != AR mid-range S; != CS two-bar HL; != Roll serial-cov; "
        "!= VPIN volume-bucket tau; != Kyle |dP|/|sum_s|; != absorption dual gate; != VDE |s| climax; "
        "!= SVP; != OFI; != CDD; != RVOL; != jump; != kurtosis; != skew; "
        "!= volume-imbalance; != ADF/Hurst/VR/KPSS/HL; != cross-residual iso; then |rho|<=0.45 admit",
        "effective-tick (Holden 2009 Effective Tick S=τ·(1U1+2U2+4U4+8U8)>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> EtFade/With/Both); "
        "!= PS γ; != Amihud |r|/V; != FHT zero-return z×σ; != AR mid-range S; != CS two-bar HL; != Roll serial-cov; "
        "!= VPIN volume-bucket tau; != Kyle |dP|/|sum_s|; != absorption dual gate; != VDE |s| climax; "
        "!= SVP; != OFI; != CDD; != RVOL; != jump; != kurtosis; != skew; "
        "!= volume-imbalance; != ADF/Hurst/VR/KPSS/HL; != cross-residual iso; then |rho|<=0.45 admit",
    )

    # scope dict may still reference ps_win key from missed replace — force
    text = text.replace('"ps_win"', '"et_win"')
    text = text.replace("'ps_win'", "'et_win'")

    # Add tick_look into scope blobs if present near et_win
    text = text.replace(
        '"et_win": ET_WIN,\n',
        '"et_win": ET_WIN,\n        "tick_look": TICK_LOOK,\n',
    )
    # Avoid double tick_look in TF_SPECS already handled — clean accidental doubles in OUT scope
    while '"tick_look": TICK_LOOK,\n        "tick_look": TICK_LOOK,' in text:
        text = text.replace(
            '"tick_look": TICK_LOOK,\n        "tick_look": TICK_LOOK,',
            '"tick_look": TICK_LOOK,',
        )

    DST.write_text(text, encoding="utf-8")

    leaks = []
    for needle in (
        "pastor_stambaugh_liquidity_htf",
        "PS_WIN",
        "ps_win",
        "PsFade",
        "is_ps_passer",
        "PSHTF",
        "register_pastor",
        "not_effective_tick",
        "NEXT_FAMILY = \"effective-tick-htf\"",
    ):
        if needle in text:
            leaks.append(needle)

    print(f"wrote {DST} bytes={DST.stat().st_size}")
    if leaks:
        print("LEAKS:", leaks)
    else:
        print("no critical leaks")
    m = re.search(r'NEXT_FAMILY = "([^"]+)"', text)
    print("NEXT_FAMILY=", m.group(1) if m else None)
    assert "thick_edge_effective_tick_htf_2026_12_10" in text
    assert "ET_WIN" in text
    assert "TICK_LOOK" in text
    assert "register_effective_tick_htf_runners" in text
    assert "holden-edge-htf" in text
    assert "UPSTREAM_AR_CLAIMABLE" in text
    assert "is_ar_admitted" in text
    assert 'FAMILY = "effective-tick-htf"' in text
    assert "not_pastor_stambaugh_liquidity" in text
    assert "EtFade" in text


if __name__ == "__main__":
    main()
