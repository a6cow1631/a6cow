"""One-shot generator: trade_size_htf_v1.py -> large_trade_share_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "trade_size_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "large_trade_share_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_large_trade_share_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — large-trade-share-htf

Upstream: trade-size 0/24 FAMILY_EXHAUSTED; quote-timing + trade-wait +
conditional mean size layers done; claimable session_order maintains
ortho+AR ~0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: large-trade *share* of volume
LTS=sum(V|V≥LARGE_K·rolling mean size)/sum(V) on trade-event bars in W;
climax then fade -> LtsFade/With/Both.
Not TS conditional mean size; not TD inter-trade wait; not QD/QAR/TQR/QRI;
not ITS/ICX/IAS/PTIS/TID; not Kyle; not RHL; not DR; not quote-slope;
not PIN/ES-RS/Amihud/VPIN/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after large-trade-share "
    "(quote-timing + trade-wait + size-mean + size-share done): "
    "signed-large-trade-share-htf — net (buy−sell) large volume / total "
    "(!= unsigned LTS gross share; != TS mean; != TD wait; != QD/QAR/TQR/QRI; "
    "!= ITS/ICX/IAS/PTIS/TID; != Kyle; != RHL; != DR; != QS; != PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "large-trade-share (LTS=sum(V|V>=LARGE_K*roll_mean_size)/sum(V) on trade-event bars in W; "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> LtsFade/With/Both); "
            "!= TS conditional mean V|event; != TD mean inter-trade wait; != QD mean inter-revision wait; != QAR sum(rev_flag)/W count rate; != TQR sum(V)/n_rev mix; != QRI |dmid|/mid size intensity; != ITS short/long pi gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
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
            "from a6research.trade_size_htf_strats_v1 import",
            "from a6research.large_trade_share_htf_strats_v1 import",
        ),
        (
            "assert_trade_size_htf_geometry",
            "assert_large_trade_share_htf_geometry",
        ),
        (
            "register_trade_size_htf_runners",
            "register_large_trade_share_htf_runners",
        ),
        ("TS_WIN", "LTS_WIN"),
        ("ts_win", "lts_win"),
        ("VOL_FLOOR", "VOL_FLOOR"),
        ('FAMILY = "trade-size-htf"', 'FAMILY = "large-trade-share-htf"'),
        (
            "thick_edge_trade_size_htf_2026_12_10",
            "thick_edge_large_trade_share_htf_2026_12_10",
        ),
        ("trade_size_htf", "large_trade_share_htf"),
        ("trade-size-htf", "large-trade-share-htf"),
        ("trade-size", "large-trade-share"),
        ("TRADE_SIZE", "LARGE_TRADE_SHARE"),
        ("TSHTF", "LTSHTF"),
        ("THICK_EDGE_TSHTF", "THICK_EDGE_LTSHTF"),
        ("THICK_EDGE_TS", "THICK_EDGE_LTS"),
        ("H-TS-", "H-LTS-"),
        ("is_ts_passer", "is_lts_passer"),
        ('f"ts-{passer', 'f"lts-{passer'),
        ("TsFade/With/Both", "LtsFade/With/Both"),
        (
            "trade_size_climax_then_fade",
            "large_trade_share_climax_then_fade",
        ),
        (
            "conditional mean trade size",
            "large-trade volume share",
        ),
        (
            "session_order_token_ortho_base_plus_ts_admitted",
            "session_order_token_ortho_base_plus_lts_admitted",
        ),
        ("admitted trade-size", "admitted large-trade-share"),
        (
            'NEXT_FAMILY = "large-trade-share-htf"',
            'NEXT_FAMILY = "signed-large-trade-share-htf"',
        ),
        (
            "trade-size fade often clusters",
            "large-trade-share fade often clusters",
        ),
        ("UPSTREAM_TD", "UPSTREAM_TS"),
        (
            '    / "thick_edge_trade_duration_htf_2026_12_10"',
            '    / "thick_edge_trade_size_htf_2026_12_10"',
        ),
    ]
    for a, b in pairs:
        text = text.replace(a, b)

    # Import LARGE_K from strats
    text = text.replace(
        "    LTS_WIN,\n    VOL_FLOOR,\n    MODE_NAMES,",
        "    LTS_WIN,\n    VOL_FLOOR,\n    LARGE_K,\n    MODE_NAMES,",
    )

    # cell_id / TF_SPECS must carry large_k
    text = text.replace(
        '        "lts_win": LTS_WIN,\n        "vol_floor": VOL_FLOOR,\n        "modes": list(MODE_NAMES),',
        '        "lts_win": LTS_WIN,\n        "vol_floor": VOL_FLOOR,\n'
        '        "large_k": LARGE_K,\n        "modes": list(MODE_NAMES),',
    )
    text = text.replace(
        '                "lts_win": int(_tf["lts_win"]),\n'
        '                "vol_floor": float(_tf["vol_floor"]),\n'
        '                "mode_name": str(_mode),',
        '                "lts_win": int(_tf["lts_win"]),\n'
        '                "vol_floor": float(_tf["vol_floor"]),\n'
        '                "large_k": float(_tf["large_k"]),\n'
        '                "mode_name": str(_mode),',
    )
    text = text.replace(
        '        f"-W{int(spec[\'lts_win\'])}"\n'
        '        f"-Vf{spec[\'vol_floor\']}"\n',
        '        f"-W{int(spec[\'lts_win\'])}"\n'
        '        f"-K{spec[\'large_k\']}"\n'
        '        f"-Vf{spec[\'vol_floor\']}"\n',
    )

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

    # Honor trade-size pause (+ prior pauses)
    needle = '"not_trade_duration": True,'
    flag = (
        '"not_trade_duration": True,\n'
        '            "not_trade_size": True,\n'
        '            "trade_size_pause_honored": True,'
    )
    if '"not_trade_size"' not in text:
        text = text.replace(needle, flag)

    # scope knobs
    text = text.replace(
        '        "lts_win": LTS_WIN,\n        "vol_floor": VOL_FLOOR,\n        "modes": list(MODE_NAMES),',
        '        "lts_win": LTS_WIN,\n        "vol_floor": VOL_FLOOR,\n'
        '        "large_k": LARGE_K,\n        "modes": list(MODE_NAMES),',
    )

    DST.write_text(text, encoding="utf-8")
    RUNNER.write_text(
        '''"""CLI: large-trade-share HTF (LTS volume share + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.large_trade_share_htf_v1 import main  # noqa: E402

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
        "large-trade-share-htf",
        "LTS_WIN",
        "LARGE_K",
        "VOL_FLOOR",
        "assert_large_trade_share_htf_geometry",
        "signed-large-trade-share-htf",
        "not_trade_size",
        "lts_win",
        "MODE_NAMES",
        "trade_size_pause_honored",
        "LtsFade/With/Both",
    ):
        print(("ok" if must in t else "MISSING"), must)


if __name__ == "__main__":
    main()
