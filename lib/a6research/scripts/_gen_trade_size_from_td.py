"""One-shot generator: trade_duration_htf_v1.py -> trade_size_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "trade_duration_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "trade_size_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_trade_size_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — trade-size-htf

Upstream: trade-duration 0/24 FAMILY_EXHAUSTED; quote-timing family
(QRI→TQR→QAR→QD) exhausted; trade-wait layer done; claimable session_order
maintains ortho+AR ~0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: conditional mean trade *size* (mean V | trade-event bars);
TS=mean(V on V≥VOL_FLOOR bars in W); climax then fade -> TsFade/With/Both.
Not TD inter-trade wait; not QD quote-revision wait; not QAR count arrival;
not TQR trades/revision mix; not QRI |dmid|/mid size; not ITS/ICX/IAS/PTIS/TID;
not Kyle lambda; not RHL; not DR; not quote-slope; not PIN/ES-RS/Amihud/VPIN/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after trade-size "
    "(quote-timing + trade-wait exhausted; size layer done): large-trade-share-htf "
    "— share of volume from large prints (V≥k·rolling mean size; != TS conditional "
    "mean size; != TD wait; != QD/QAR/TQR/QRI; != ITS/ICX/IAS/PTIS/TID; != Kyle; "
    "!= RHL; != DR; != QS; != PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "trade-size (TS=mean V | trade-event bars in W; "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TsFade/With/Both); "
            "!= TD mean inter-trade wait; != QD mean inter-revision wait; != QAR sum(rev_flag)/W count rate; != TQR sum(V)/n_rev mix; != QRI |dmid|/mid size intensity; != ITS short/long pi gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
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
            "from a6research.trade_duration_htf_strats_v1 import",
            "from a6research.trade_size_htf_strats_v1 import",
        ),
        (
            "assert_trade_duration_htf_geometry",
            "assert_trade_size_htf_geometry",
        ),
        (
            "register_trade_duration_htf_runners",
            "register_trade_size_htf_runners",
        ),
        ("TD_WIN", "TS_WIN"),
        ("td_win", "ts_win"),
        ('FAMILY = "trade-duration-htf"', 'FAMILY = "trade-size-htf"'),
        (
            "thick_edge_trade_duration_htf_2026_12_10",
            "thick_edge_trade_size_htf_2026_12_10",
        ),
        ("trade_duration_htf", "trade_size_htf"),
        ("trade-duration-htf", "trade-size-htf"),
        ("trade-duration", "trade-size"),
        ("TRADE_DURATION", "TRADE_SIZE"),
        ("TDHTF", "TSHTF"),
        ("THICK_EDGE_TDHTF", "THICK_EDGE_TSHTF"),
        ("THICK_EDGE_TD", "THICK_EDGE_TS"),
        ("H-TD-", "H-TS-"),
        ("is_td_passer", "is_ts_passer"),
        ('f"td-{passer', 'f"ts-{passer'),
        ("TdFade/With/Both", "TsFade/With/Both"),
        (
            "trade_duration_climax_then_fade",
            "trade_size_climax_then_fade",
        ),
        (
            "mean inter-trade waiting time",
            "conditional mean trade size",
        ),
        (
            "session_order_token_ortho_base_plus_td_admitted",
            "session_order_token_ortho_base_plus_ts_admitted",
        ),
        ("admitted trade-duration", "admitted trade-size"),
        ('NEXT_FAMILY = "trade-size-htf"', 'NEXT_FAMILY = "large-trade-share-htf"'),
        (
            "trade-duration fade often clusters",
            "trade-size fade often clusters",
        ),
        ("UPSTREAM_QD", "UPSTREAM_TD"),
        (
            '    / "thick_edge_quote_duration_htf_2026_12_10"',
            '    / "thick_edge_trade_duration_htf_2026_12_10"',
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

    # Honor trade-duration pause + quote-timing pause flags.
    needle = '"not_quote_duration": True,'
    flag = (
        '"not_quote_duration": True,\n'
        '            "not_trade_duration": True,\n'
        '            "trade_duration_pause_honored": True,'
    )
    if '"not_trade_duration"' not in text:
        text = text.replace(needle, flag, 1)
        # also in scope block if present a second time
        if text.count('"not_quote_duration": True,') >= 1 and (
            '"not_trade_duration"' not in text.split('"not_quote_duration": True,')[-1][:200]
        ):
            # replace remaining occurrence in scope if needed
            parts = text.split('"not_quote_duration": True,')
            if len(parts) >= 3 and '"not_trade_duration"' not in parts[2][:80]:
                text = (
                    '"not_quote_duration": True,'.join(parts[:2])
                    + flag
                    + '"not_quote_duration": True,'.join(parts[2:])
                )

    DST.write_text(text, encoding="utf-8")
    RUNNER.write_text(
        '''"""CLI: trade-size HTF (conditional mean V|trade + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.trade_size_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    main()
    raise SystemExit(0)
''',
        encoding="utf-8",
    )
    print(f"wrote {DST}")
    print(f"wrote {RUNNER}")
    t = DST.read_text(encoding="utf-8")
    for must in (
        "trade-size-htf",
        "TS_WIN",
        "VOL_FLOOR",
        "assert_trade_size_htf_geometry",
        "large-trade-share-htf",
        "not_trade_duration",
        "ts_win",
        "MODE_NAMES",
        "trade_duration_pause_honored",
        "TsFade/With/Both",
    ):
        print(("ok" if must in t else "MISSING"), must)


if __name__ == "__main__":
    main()
