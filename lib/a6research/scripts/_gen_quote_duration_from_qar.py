"""One-shot generator: quote_arrival_rate_htf_v1.py -> quote_duration_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "quote_arrival_rate_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "quote_duration_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_quote_duration_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — quote-duration-htf

Upstream: quote-arrival-rate 0/24 FAMILY_EXHAUSTED; claimable session_order
maintains ortho+AR ~0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: mean inter-revision *waiting time* (bars between mid revisions);
QD=mean(completed gaps in W) else open wait; climax then fade -> QdFade/With/Both.
Not QAR count arrival rate; not TQR trades/revision mix; not QRI |dmid|/mid size;
not ITS pi gap; not ICX/IAS/PTIS/TID; not Kyle lambda; not RHL; not DR;
not quote-slope; not PIN/ES-RS/Amihud/VPIN/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after quote-duration "
    "(quote-timing family exhausted): trade-duration-htf — mean inter-trade "
    "*waiting time* (bars between volume events; != QD quote wait; != QAR count; "
    "!= TQR mix; != QRI |dmid|/mid size; != ITS/ICX/IAS/PTIS/TID; != Kyle; "
    "!= RHL; != DR; != QS; != PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "quote-duration (QD=mean completed inter-revision gaps in W, else open wait; "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> QdFade/With/Both); "
            "!= QAR sum(rev_flag)/W count rate; != TQR sum(V)/n_rev mix; != QRI |dmid|/mid size intensity; != ITS short/long pi gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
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
            "from a6research.quote_arrival_rate_htf_strats_v1 import",
            "from a6research.quote_duration_htf_strats_v1 import",
        ),
        (
            "assert_quote_arrival_rate_htf_geometry",
            "assert_quote_duration_htf_geometry",
        ),
        (
            "register_quote_arrival_rate_htf_runners",
            "register_quote_duration_htf_runners",
        ),
        ("QAR_WIN", "QD_WIN"),
        ("qar_win", "qd_win"),
        ('FAMILY = "quote-arrival-rate-htf"', 'FAMILY = "quote-duration-htf"'),
        (
            "thick_edge_quote_arrival_rate_htf_2026_12_10",
            "thick_edge_quote_duration_htf_2026_12_10",
        ),
        ("quote_arrival_rate_htf", "quote_duration_htf"),
        ("quote-arrival-rate-htf", "quote-duration-htf"),
        ("quote-arrival-rate", "quote-duration"),
        ("QUOTE_ARRIVAL_RATE", "QUOTE_DURATION"),
        ("QARHTF", "QDHTF"),
        ("THICK_EDGE_QARHTF", "THICK_EDGE_QDHTF"),
        ("THICK_EDGE_QAR", "THICK_EDGE_QD"),
        ("H-QAR-", "H-QD-"),
        ("is_qar_passer", "is_qd_passer"),
        ('f"qar-{passer', 'f"qd-{passer'),
        ("QarFade/With/Both", "QdFade/With/Both"),
        (
            "quote_arrival_rate_climax_then_fade",
            "quote_duration_climax_then_fade",
        ),
        (
            "pure mid-revision count arrival rate",
            "mean inter-revision waiting time",
        ),
        (
            "session_order_token_ortho_base_plus_qar_admitted",
            "session_order_token_ortho_base_plus_qd_admitted",
        ),
        ("admitted quote-arrival-rate", "admitted quote-duration"),
        ('NEXT_FAMILY = "quote-duration-htf"', 'NEXT_FAMILY = "trade-duration-htf"'),
        ("UPSTREAM_TQR", "UPSTREAM_QAR"),
        (
            '    / "thick_edge_trade_quote_ratio_htf_2026_12_10"',
            '    / "thick_edge_quote_arrival_rate_htf_2026_12_10"',
        ),
        (
            "quote-arrival-rate fade often clusters",
            "quote-duration fade often clusters",
        ),
    ]
    for a, b in pairs:
        text = text.replace(a, b)

    start = text.find("NEXT_FAMILY_NOTE = (")
    end = text.find(")\n\nSYMBOLS_CANDIDATE", start)
    if start < 0 or end < 0:
        raise SystemExit("NEXT_FAMILY_NOTE block missing")
    text = text[:start] + NEXT_NOTE + text[end + 1 :]

    m0 = text.find('"mechanism": (')
    m1 = text.find('"higher_moment_jump_pause_honored"', m0)
    if m0 < 0 or m1 < 0:
        raise SystemExit("mechanism missing")
    text = text[:m0] + MECH + "\n        " + text[m1:]

    needle = '"not_trade_quote_ratio": True,'
    flag = (
        '"not_trade_quote_ratio": True,\n'
        '            "not_quote_arrival_rate": True,'
    )
    if '"not_quote_arrival_rate"' not in text:
        text = text.replace(needle, flag)

    # Only rewrite QAR-legacy hypothesis fragments; leave MECH QAR contrast intact.
    text = text.replace(
        "mean(completed inter-rev gaps)/open-wait count rate",
        "sum(rev_flag)/W count rate",
    )

    DST.write_text(text, encoding="utf-8")
    RUNNER.write_text(
        '''"""CLI: quote-duration HTF (mean inter-revision wait + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.quote_duration_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
''',
        encoding="utf-8",
    )
    print(f"wrote {DST}")
    print(f"wrote {RUNNER}")
    t = DST.read_text(encoding="utf-8")
    for must in (
        "quote-duration-htf",
        "QD_WIN",
        "assert_quote_duration_htf_geometry",
        "trade-duration-htf",
        "not_quote_arrival_rate",
        "qd_win",
        "MODE_NAMES",
    ):
        print(("ok" if must in t else "MISSING"), must)


if __name__ == "__main__":
    main()
