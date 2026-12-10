"""One-shot generator: quote_revision_intensity_htf_v1.py -> trade_quote_ratio_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "quote_revision_intensity_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "trade_quote_ratio_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_trade_quote_ratio_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — trade-quote-ratio-htf

Upstream: quote-revision-intensity 0/24 FAMILY_EXHAUSTED; claimable session_order
maintains ortho+AR ~0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: Hasbrouck-style trade-to-quote activity mix (trades per mid revision);
TQR=sum(V)/max(count(rel mid revision),eps); climax then fade -> TqrFade/With/Both.
Not QRI |dmid|/mid size intensity; not ITS pi gap; not ICX/IAS/PTIS/TID;
not Kyle lambda; not RHL; not DR; not quote-slope; not PIN/ES-RS/Amihud/VPIN/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after trade-quote-"
    "ratio: quote-arrival-rate-htf — pure mid-revision *count* rate "
    "(revisions per bar; != TQR trades/revision mix; != QRI |dmid|/mid size; "
    "!= ITS pi gap; != ICX/IAS/PTIS/TID; != Kyle lambda; != RHL; != DR; != QS; "
    "!= PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "trade-quote-ratio (TQR=sum(V)/max(count(|dmid|/mid>=REV_FLOOR),eps) "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TqrFade/With/Both); "
            "!= QRI |dmid|/mid size intensity; != ITS short/long pi gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
            "!= Kyle permanent lambda; != resilience HL-range recovery; != depth-replenishment volume HL; "
            "!= quote-slope level lambda=((H-L)/mid)/log1p(V); != PIN B/S; != ES-RS; "
            "!= Hasbrouck Gibbs; != EDGE; != ET; != PS gamma; != Amihud |r|/V; != FHT; "
            "!= AR; != CS; != Roll; != VPIN; != absorption; != VDE; "
            "!= OFI; != OU half-life-zscore; != cross-residual iso; then |rho|<=0.45 admit"
        ),'''


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("no future import")
    text = HEADER + raw[idx:]

    pairs = [
        (
            "from a6research.quote_revision_intensity_htf_strats_v1 import",
            "from a6research.trade_quote_ratio_htf_strats_v1 import",
        ),
        (
            "assert_quote_revision_intensity_htf_geometry",
            "assert_trade_quote_ratio_htf_geometry",
        ),
        (
            "register_quote_revision_intensity_htf_runners",
            "register_trade_quote_ratio_htf_runners",
        ),
        ("QRI_WIN", "TQR_WIN"),
        ("FLOW_MULT", "REV_FLOOR"),
        ("qri_win", "tqr_win"),
        ("flow_mult", "rev_floor"),
        ('FAMILY = "quote-revision-intensity-htf"', 'FAMILY = "trade-quote-ratio-htf"'),
        (
            "thick_edge_quote_revision_intensity_htf_2026_12_10",
            "thick_edge_trade_quote_ratio_htf_2026_12_10",
        ),
        ("quote_revision_intensity_htf", "trade_quote_ratio_htf"),
        ("quote-revision-intensity-htf", "trade-quote-ratio-htf"),
        ("quote-revision-intensity", "trade-quote-ratio"),
        ("QUOTE_REVISION_INTENSITY", "TRADE_QUOTE_RATIO"),
        ("QRIHTF", "TQRHTF"),
        ("THICK_EDGE_QRIHTF", "THICK_EDGE_TQRHTF"),
        ("THICK_EDGE_QRI", "THICK_EDGE_TQR"),
        ("H-QRI-", "H-TQR-"),
        ("is_qri_passer", "is_tqr_passer"),
        ('f"qri-{passer', 'f"tqr-{passer'),
        ("QriFade/With/Both", "TqrFade/With/Both"),
        (
            "quote_revision_intensity_climax_then_fade",
            "trade_quote_ratio_climax_then_fade",
        ),
        (
            "Hasbrouck mid-quote revision intensity",
            "Hasbrouck trade-to-quote activity mix",
        ),
        (
            "session_order_token_ortho_base_plus_qri_admitted",
            "session_order_token_ortho_base_plus_tqr_admitted",
        ),
        ("admitted quote-revision-intensity", "admitted trade-quote-ratio"),
        ('NEXT_FAMILY = "trade-quote-ratio-htf"', 'NEXT_FAMILY = "quote-arrival-rate-htf"'),
        ("UPSTREAM_ITS", "UPSTREAM_QRI"),
        (
            '    / "thick_edge_impact_term_structure_htf_2026_12_10"',
            '    / "thick_edge_quote_revision_intensity_htf_2026_12_10"',
        ),
        (
            "quote-revision intensity fade often clusters",
            "trade-quote-ratio fade often clusters",
        ),
        ('f"-Fm{spec[\'rev_floor\']}"', 'f"-Rf{spec[\'rev_floor\']}"'),
        (
            'f"-Fm{spec[\'flow_mult\']}"',
            'f"-Rf{spec[\'rev_floor\']}"',
        ),
    ]
    for a, b in pairs:
        text = text.replace(a, b)

    # NEXT_FAMILY_NOTE
    start = text.find("NEXT_FAMILY_NOTE = (")
    end = text.find(")\n\nSYMBOLS_CANDIDATE", start)
    if start < 0 or end < 0:
        raise SystemExit("NEXT_FAMILY_NOTE block missing")
    text = text[:start] + NEXT_NOTE + text[end + 1 :]

    # mechanism in scope
    m0 = text.find('"mechanism": (')
    if m0 < 0:
        raise SystemExit("mechanism missing")
    # find end of that tuple assignment (next key after),
    m1 = text.find('"higher_moment_jump_pause_honored"', m0)
    if m1 < 0:
        raise SystemExit("mechanism end missing")
    text = text[:m0] + MECH + "\n        " + text[m1:]

    # add not_quote_revision_intensity flag near not_impact_term_structure
    needle = '"not_impact_term_structure": True,'
    flag = '"not_impact_term_structure": True,\n            "not_quote_revision_intensity": True,'
    if '"not_quote_revision_intensity"' not in text:
        text = text.replace(needle, flag)

    # Fix residual QRI wording in hypothesis / comments that slipped
    text = text.replace(
        "mean(|dmid|/mid | flow-gate",
        "sum(V)/max(n_rev",
    )
    text = text.replace(
        "qri_win={spec['tqr_win']} flow_mult={spec['rev_floor']}",
        "tqr_win={spec['tqr_win']} rev_floor={spec['rev_floor']}",
    )
    # after QRI_WIN->TQR_WIN the scope keys "tqr_win": TQR_WIN already ok
    # but "rev_floor": REV_FLOOR from FLOW_MULT->REV_FLOOR ok

    DST.write_text(text, encoding="utf-8")
    RUNNER.write_text(
        '''"""CLI: trade-quote-ratio HTF (Hasbrouck TQR + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.trade_quote_ratio_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
''',
        encoding="utf-8",
    )
    print(f"wrote {DST}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
