"""One-shot generator: trade_quote_ratio_htf_v1.py -> quote_arrival_rate_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "trade_quote_ratio_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "quote_arrival_rate_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_quote_arrival_rate_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — quote-arrival-rate-htf

Upstream: trade-quote-ratio 0/24 FAMILY_EXHAUSTED; claimable session_order
maintains ortho+AR ~0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: pure mid-revision *count* arrival rate (revisions per bar);
QAR=sum(rev_flag)/W; climax then fade -> QarFade/With/Both.
Not TQR trades/revision mix; not QRI |dmid|/mid size intensity;
not ITS pi gap; not ICX/IAS/PTIS/TID; not Kyle lambda; not RHL; not DR;
not quote-slope; not PIN/ES-RS/Amihud/VPIN/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after quote-arrival-"
    "rate: quote-duration-htf — mean inter-revision *waiting time* "
    "(bars between mid revisions; != QAR count rate; != TQR trades/revision mix; "
    "!= QRI |dmid|/mid size; != ITS pi gap; != ICX/IAS/PTIS/TID; != Kyle lambda; "
    "!= RHL; != DR; != QS; != PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "quote-arrival-rate (QAR=sum(rev_flag)/W "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> QarFade/With/Both); "
            "!= TQR sum(V)/n_rev mix; != QRI |dmid|/mid size intensity; != ITS short/long pi gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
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
            "from a6research.trade_quote_ratio_htf_strats_v1 import",
            "from a6research.quote_arrival_rate_htf_strats_v1 import",
        ),
        (
            "assert_trade_quote_ratio_htf_geometry",
            "assert_quote_arrival_rate_htf_geometry",
        ),
        (
            "register_trade_quote_ratio_htf_runners",
            "register_quote_arrival_rate_htf_runners",
        ),
        ("TQR_WIN", "QAR_WIN"),
        ("tqr_win", "qar_win"),
        ('FAMILY = "trade-quote-ratio-htf"', 'FAMILY = "quote-arrival-rate-htf"'),
        (
            "thick_edge_trade_quote_ratio_htf_2026_12_10",
            "thick_edge_quote_arrival_rate_htf_2026_12_10",
        ),
        ("trade_quote_ratio_htf", "quote_arrival_rate_htf"),
        ("trade-quote-ratio-htf", "quote-arrival-rate-htf"),
        ("trade-quote-ratio", "quote-arrival-rate"),
        ("TRADE_QUOTE_RATIO", "QUOTE_ARRIVAL_RATE"),
        ("TQRHTF", "QARHTF"),
        ("THICK_EDGE_TQRHTF", "THICK_EDGE_QARHTF"),
        ("THICK_EDGE_TQR", "THICK_EDGE_QAR"),
        ("H-TQR-", "H-QAR-"),
        ("is_tqr_passer", "is_qar_passer"),
        ('f"tqr-{passer', 'f"qar-{passer'),
        ("TqrFade/With/Both", "QarFade/With/Both"),
        (
            "trade_quote_ratio_climax_then_fade",
            "quote_arrival_rate_climax_then_fade",
        ),
        (
            "Hasbrouck trade-to-quote activity mix",
            "pure mid-revision count arrival rate",
        ),
        (
            "session_order_token_ortho_base_plus_tqr_admitted",
            "session_order_token_ortho_base_plus_qar_admitted",
        ),
        ("admitted trade-quote-ratio", "admitted quote-arrival-rate"),
        ('NEXT_FAMILY = "quote-arrival-rate-htf"', 'NEXT_FAMILY = "quote-duration-htf"'),
        ("UPSTREAM_QRI", "UPSTREAM_TQR"),
        (
            '    / "thick_edge_quote_revision_intensity_htf_2026_12_10"',
            '    / "thick_edge_trade_quote_ratio_htf_2026_12_10"',
        ),
        (
            "trade-quote-ratio fade often clusters",
            "quote-arrival-rate fade often clusters",
        ),
        ("REV_FLOOR", "REV_FLOOR"),  # keep same knob name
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
    m1 = text.find('"higher_moment_jump_pause_honored"', m0)
    if m1 < 0:
        raise SystemExit("mechanism end missing")
    text = text[:m0] + MECH + "\n        " + text[m1:]

    # add not_trade_quote_ratio flag near not_quote_revision_intensity
    needle = '"not_quote_revision_intensity": True,'
    flag = (
        '"not_quote_revision_intensity": True,\n'
        '            "not_trade_quote_ratio": True,'
    )
    if '"not_trade_quote_ratio"' not in text:
        if needle in text:
            text = text.replace(needle, flag)
        else:
            # TQR may already have not_quote_revision; after rename check
            alt = '"not_impact_term_structure": True,'
            alt_flag = (
                '"not_impact_term_structure": True,\n'
                '            "not_quote_revision_intensity": True,\n'
                '            "not_trade_quote_ratio": True,'
            )
            if '"not_trade_quote_ratio"' not in text:
                text = text.replace(alt, alt_flag, 1)

    text = text.replace(
        "sum(V)/max(n_rev",
        "sum(rev_flag)/W",
    )
    text = text.replace(
        "qar_win={spec['qar_win']} rev_floor={spec['rev_floor']}",
        "qar_win={spec['qar_win']} rev_floor={spec['rev_floor']}",
    )
    # cell_id: after TQR_WIN->QAR_WIN the Rf tag stays; ensure W uses qar_win
    text = text.replace(
        'f"-W{int(spec[\'tqr_win\'])}"',
        'f"-W{int(spec[\'qar_win\'])}"',
    )

    DST.write_text(text, encoding="utf-8")
    RUNNER.write_text(
        '''"""CLI: quote-arrival-rate HTF (pure mid-revision count + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.quote_arrival_rate_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
''',
        encoding="utf-8",
    )
    print(f"wrote {DST}")
    print(f"wrote {RUNNER}")


if __name__ == "__main__":
    main()
