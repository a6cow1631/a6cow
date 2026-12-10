"""One-shot generator: large_trade_share_htf_v1.py -> signed_large_trade_share_htf_v1.py."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "large_trade_share_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "signed_large_trade_share_htf_v1.py"
RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_signed_large_trade_share_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — signed-large-trade-share-htf

Upstream: unsigned LTS (large-trade-share) 0/24 FAMILY_EXHAUSTED; quote-timing + trade-wait +
conditional mean size + unsigned size-share layers done; claimable session_order
maintains ortho+AR ~0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: *signed* large-trade *net share* of volume
SLTS=sum(signed_V|V≥LARGE_K·rolling mean size)/sum(V) on trade-event bars in W
(= (buy−sell) large V / total); climax on |SLTS| then fade -> SltsFade/With/Both.
Not unsigned LTS gross share; not TS conditional mean size; not TD inter-trade wait;
not QD/QAR/TQR/QRI; not ITS/ICX/IAS/PTIS/TID; not Kyle; not RHL; not DR; not quote-slope;
not PIN/ES-RS/Amihud/VPIN/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after signed-large-trade-share "
    "(quote-timing + trade-wait + size-mean + unsigned share + signed share done): "
    "large-trade-count-share-htf — n(large)/n(trades) count share "
    "(!= SLTS signed volume net share; != LTS unsigned volume share; != TS mean; "
    "!= TD wait; != QD/QAR/TQR/QRI; != ITS/ICX/IAS/PTIS/TID; != Kyle; != RHL; != DR; "
    "!= QS; != PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "signed-large-trade-share (SLTS=sum(signed_V|V>=LARGE_K*roll_mean_size)/sum(V) "
            "on trade-event bars in W; |SLTS|>=CLIMAX_MULT*mean then fade <=FADE_FRAC "
            "-> SltsFade/With/Both); "
            "!= unsigned LTS sum(V|large)/sum(V); != TS conditional mean V|event; "
            "!= TD mean inter-trade wait; != QD mean inter-revision wait; != QAR sum(rev_flag)/W; "
            "!= TQR sum(V)/n_rev; != QRI |dmid|/mid; != ITS/ICX/IAS/PTIS/TID; "
            "!= Kyle permanent lambda; != resilience HL-range; != depth-replenishment; "
            "!= quote-slope; != PIN B/S; != ES-RS; != Hasbrouck Gibbs; != EDGE; != ET; "
            "!= PS gamma; != Amihud |r|/V; != FHT; != AR; != CS; != Roll; != VPIN; "
            "!= absorption; != VDE; != OFI (all-print signed ratio); "
            "!= OU half-life-zscore; != cross-residual iso; then |rho|<=0.45 admit"
        ),'''


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("no future import")
    text = HEADER + raw[idx:]

    # Exact non-overlapping first (safe strings that won't re-hit).
    exact = [
        (
            "from a6research.large_trade_share_htf_strats_v1 import",
            "from a6research.signed_large_trade_share_htf_strats_v1 import",
        ),
        (
            "session_order_token_ortho_base_plus_lts_admitted",
            "session_order_token_ortho_base_plus_slts_admitted",
        ),
        (
            "large_trade_share_climax_then_fade",
            "signed_large_trade_share_climax_then_fade",
        ),
        ("admitted large-trade-share", "admitted signed-large-trade-share"),
        (
            "large-trade-share fade often clusters",
            "signed-large-trade-share fade often clusters",
        ),
        ("large-trade volume share", "signed large-trade net volume share"),
        ("LtsFade/With/Both", "SltsFade/With/Both"),
        ("is_lts_passer", "is_slts_passer"),
        ('f"lts-{passer', 'f"slts-{passer'),
        ("H-LTS-", "H-SLTS-"),
        # Status tags: rename LTSHTF first; skip bare THICK_EDGE_LTS (would
        # re-hit inside THICK_EDGE_SLTSHTF → SSLTSHTF).
        ("THICK_EDGE_LTSHTF", "THICK_EDGE_SLTSHTF"),
        ("LTSHTF", "SLTSHTF"),
        ("LARGE_TRADE_SHARE", "SIGNED_LARGE_TRADE_SHARE"),
        ('NEXT_FAMILY = "signed-large-trade-share-htf"', 'NEXT_FAMILY = "large-trade-count-share-htf"'),
        ('FAMILY = "large-trade-share-htf"', 'FAMILY = "signed-large-trade-share-htf"'),
        (
            "thick_edge_large_trade_share_htf_2026_12_10",
            "thick_edge_signed_large_trade_share_htf_2026_12_10",
        ),
    ]
    for a, b in exact:
        text = text.replace(a, b)

    # Lookbehind-safe renames (won't re-prefix).
    text = re.sub(r"(?<!S)LTS_WIN", "SLTS_WIN", text)
    text = re.sub(r"(?<!s)lts_win", "slts_win", text)
    text = re.sub(r"(?<!signed_)large_trade_share_htf", "signed_large_trade_share_htf", text)
    text = re.sub(r"(?<!signed-)large-trade-share-htf", "signed-large-trade-share-htf", text)
    text = re.sub(r"(?<!signed-)large-trade-share", "signed-large-trade-share", text)

    # Upstream LTS evidence (unsigned) — retarget from trade_size.
    text = text.replace("UPSTREAM_TS", "UPSTREAM_LTS")
    text = text.replace(
        '    / "thick_edge_trade_size_htf_2026_12_10"',
        '    / "thick_edge_large_trade_share_htf_2026_12_10"',
    )
    # If UPSTREAM_LTS path was swept into signed OUT_DIR name, restore unsigned LTS.
    text = re.sub(
        r'(UPSTREAM_LTS\s*=\s*\(\s*REPO_ROOT\s*/\s*"research"\s*/\s*"evidence"\s*/\s*)'
        r'"thick_edge_signed_large_trade_share_htf_2026_12_10"',
        r'\1"thick_edge_large_trade_share_htf_2026_12_10"',
        text,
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

    needle = (
        '"not_trade_size": True,\n'
        '            "trade_size_pause_honored": True,'
    )
    flag = (
        '"not_trade_size": True,\n'
        '            "not_large_trade_share": True,\n'
        '            "trade_size_pause_honored": True,\n'
        '            "large_trade_share_exhausted_honored": True,'
    )
    if '"not_large_trade_share"' not in text:
        text = text.replace(needle, flag)

    text = text.replace(
        "signed large-trade net volume share climax→fade; ≠ TS conditional mean;",
        "signed large-trade net volume share climax→fade; ≠ unsigned LTS gross share; ≠ TS conditional mean;",
    )

    DST.write_text(text, encoding="utf-8")
    RUNNER.write_text(
        '''"""CLI: signed-large-trade-share HTF (SLTS net share + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.signed_large_trade_share_htf_v1 import main  # noqa: E402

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
        "signed-large-trade-share-htf",
        "SLTS_WIN",
        "LARGE_K",
        "VOL_FLOOR",
        "assert_signed_large_trade_share_htf_geometry",
        "register_signed_large_trade_share_htf_runners",
        "large-trade-count-share-htf",
        "not_large_trade_share",
        "slts_win",
        "MODE_NAMES",
        "large_trade_share_exhausted_honored",
        "SltsFade/With/Both",
        "thick_edge_signed_large_trade_share_htf_2026_12_10",
        'FAMILY = "signed-large-trade-share-htf"',
        'NEXT_FAMILY = "large-trade-count-share-htf"',
        "UPSTREAM_LTS",
        'thick_edge_large_trade_share_htf_2026_12_10',
    ):
        print(("ok" if must in t else "MISSING"), must)
    for bad in (
        "SSLTS_WIN",
        "signed-signed-",
        "assert_signed_signed_",
        'FAMILY = "signed-signed',
        'NEXT_FAMILY = "signed-large-trade-share-htf"',
    ):
        print(("BAD" if bad in t else "clean"), bad)


if __name__ == "__main__":
    main()
