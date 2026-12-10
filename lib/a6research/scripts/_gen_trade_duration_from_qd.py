"""One-shot generator: quote_duration_htf_v1.py -> trade_duration_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "quote_duration_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "trade_duration_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_trade_duration_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — trade-duration-htf

Upstream: quote-duration 0/24 FAMILY_EXHAUSTED; quote-timing family
(QRI→TQR→QAR→QD) exhausted; claimable session_order maintains ortho+AR
~0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: mean inter-trade *waiting time* (bars between volume events);
TD=mean(completed gaps in W) else open wait; climax then fade -> TdFade/With/Both.
Not QD quote-revision wait; not QAR count arrival rate; not TQR trades/revision mix;
not QRI |dmid|/mid size; not ITS/ICX/IAS/PTIS/TID; not Kyle lambda; not RHL; not DR;
not quote-slope; not PIN/ES-RS/Amihud/VPIN/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after trade-duration "
    "(quote-timing exhausted; trade-wait layer done): trade-size-htf — mean "
    "trade *size* (mean V | trade-event bar; != TD wait; != QD quote wait; "
    "!= QAR count; != TQR mix; != QRI |dmid|/mid size; != ITS/ICX/IAS/PTIS/TID; "
    "!= Kyle; != RHL; != DR; != QS; != PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "trade-duration (TD=mean completed inter-trade gaps in W, else open wait; "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TdFade/With/Both); "
            "!= QD mean inter-revision wait; != QAR sum(rev_flag)/W count rate; != TQR sum(V)/n_rev mix; != QRI |dmid|/mid size intensity; != ITS short/long pi gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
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
            "from a6research.quote_duration_htf_strats_v1 import",
            "from a6research.trade_duration_htf_strats_v1 import",
        ),
        (
            "assert_quote_duration_htf_geometry",
            "assert_trade_duration_htf_geometry",
        ),
        (
            "register_quote_duration_htf_runners",
            "register_trade_duration_htf_runners",
        ),
        ("QD_WIN", "TD_WIN"),
        ("qd_win", "td_win"),
        ("REV_FLOOR", "VOL_FLOOR"),
        ("rev_floor", "vol_floor"),
        ('FAMILY = "quote-duration-htf"', 'FAMILY = "trade-duration-htf"'),
        (
            "thick_edge_quote_duration_htf_2026_12_10",
            "thick_edge_trade_duration_htf_2026_12_10",
        ),
        ("quote_duration_htf", "trade_duration_htf"),
        ("quote-duration-htf", "trade-duration-htf"),
        ("quote-duration", "trade-duration"),
        ("QUOTE_DURATION", "TRADE_DURATION"),
        ("QDHTF", "TDHTF"),
        ("THICK_EDGE_QDHTF", "THICK_EDGE_TDHTF"),
        ("THICK_EDGE_QD", "THICK_EDGE_TD"),
        ("H-QD-", "H-TD-"),
        ("is_qd_passer", "is_td_passer"),
        ('f"qd-{passer', 'f"td-{passer'),
        ("QdFade/With/Both", "TdFade/With/Both"),
        (
            "quote_duration_climax_then_fade",
            "trade_duration_climax_then_fade",
        ),
        (
            "mean inter-revision waiting time",
            "mean inter-trade waiting time",
        ),
        (
            "session_order_token_ortho_base_plus_qd_admitted",
            "session_order_token_ortho_base_plus_td_admitted",
        ),
        ("admitted quote-duration", "admitted trade-duration"),
        ('NEXT_FAMILY = "trade-duration-htf"', 'NEXT_FAMILY = "trade-size-htf"'),
        ("UPSTREAM_QAR", "UPSTREAM_QD"),
        (
            '    / "thick_edge_quote_arrival_rate_htf_2026_12_10"',
            '    / "thick_edge_quote_duration_htf_2026_12_10"',
        ),
        (
            "quote-duration fade often clusters",
            "trade-duration fade often clusters",
        ),
        ("Rf{spec['vol_floor']}", "Vf{spec['vol_floor']}"),
        ("-Rf", "-Vf"),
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

    needle = '"not_quote_arrival_rate": True,'
    flag = (
        '"not_quote_arrival_rate": True,\n'
        '            "not_quote_duration": True,\n'
        '            "quote_timing_pause_honored": True,'
    )
    if '"not_quote_duration"' not in text:
        text = text.replace(needle, flag)

    DST.write_text(text, encoding="utf-8")
    RUNNER.write_text(
        '''"""CLI: trade-duration HTF (mean inter-trade wait + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.trade_duration_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
''',
        encoding="utf-8",
    )
    print(f"wrote {DST}")
    print(f"wrote {RUNNER}")
    t = DST.read_text(encoding="utf-8")
    for must in (
        "trade-duration-htf",
        "TD_WIN",
        "VOL_FLOOR",
        "assert_trade_duration_htf_geometry",
        "trade-size-htf",
        "not_quote_duration",
        "td_win",
        "MODE_NAMES",
        "quote_timing_pause_honored",
    ):
        print(("ok" if must in t else "MISSING"), must)


if __name__ == "__main__":
    main()
