"""One-shot: signed_large_trade_share_htf_* -> signed_large_trade_count_share_htf_*."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "signed_large_trade_share_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "signed_large_trade_share_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "signed_large_trade_count_share_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "signed_large_trade_count_share_htf_v1.py"
DST_RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_signed_large_trade_count_share_htf_v1.py"

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: signed-large-trade-count-share HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ large-trade-count-share-htf — *unsigned* count share n(large)/n(trades)
    (here = *signed* count net share (n(large buy)−n(large sell))/n(trades)).
  - ≠ signed-large-trade-share-htf — *signed volume* net share
    sum(signed_V|large)/sum(V) (geometric: one mega buy + many mid sells of
    equal total V → SLTS≈0 while SLTCS count can stay net-buy).
  - ≠ large-trade-share-htf — unsigned volume share sum(V|large)/sum(V).
  - ≠ trade-size-htf — conditional *mean* V | trade-event bars.
  - ≠ trade-duration-htf — mean inter-trade *waiting time*.
  - ≠ quote-duration / quote-arrival-rate / trade-quote-ratio /
    quote-revision-intensity.
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN / OFI /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE /
    SIGNED_LARGE_TRADE_SHARE / LARGE_TRADE_COUNT_SHARE — exhausted;
    this is signed large-trade *count* net share.

Mechanism (frozen before any cell result) — signed large-trade *count* net share:
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Trade-event flag:
      trade_flag_t = 1 if V_t ≥ VOL_FLOOR else 0
    (VOL_FLOOR=1.0 a priori).
  - Rolling mean size μ_i over SLTCS_WIN (a priori = 24) on trade-event bars.
  - Large flag: V_t ≥ LARGE_K · μ_i (LARGE_K=1.5 a priori; frozen).
  - Signed count share:
      SLTCS_i = (n(large buy) − n(large sell)) / n(trade-event in W)
      buy:= large & signed_V>0; sell:= large & signed_V<0; signed≈0 ignored.
      if no trade-event → NaN.
    Warm → NaN. Ratio in [-1,1]; ≠ LTCS unsigned count; ≠ SLTS signed volume;
    ≠ LTS unsigned volume; ≠ TS mean; ≠ OFI all-print volume ratio.
  - Direction d = sign(SLTCS).
  - Climax when |SLTCS|[j] ≥ CLIMAX_MULT · mean(|SLTCS|[j−LOOK+1 … j])
    and |SLTCS|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |SLTCS|[i] ≤ FADE_FRAC · climax_|SLTCS|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - SltcsFade → −d; SltcsWith → +d; SltcsBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — signed-large-trade-count-share-htf

Upstream: large-trade-count-share (LTCS) 0/24 FAMILY_EXHAUSTED; quote-timing +
trade-wait + size-mean + unsigned/signed volume-share + unsigned count-share
layers done; claimable session_order maintains ortho+AR ~0.2565%/day.
Still microstructure family. ENABLE=false; no gate relax.

Mechanism: *signed* large-trade *count* net share
SLTCS=(n(large buy)−n(large sell))/n(trades) on trade-event bars in W;
climax on |SLTCS| then fade -> SltcsFade/With/Both.
Not LTCS unsigned count share; not SLTS signed volume net share; not LTS
unsigned volume share; not TS mean; not TD wait; not QD/QAR/TQR/QRI;
not ITS/ICX/IAS/PTIS/TID; not Kyle; not RHL; not DR; not quote-slope;
not PIN/ES-RS/Amihud/VPIN/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after signed-large-trade-"
    "count-share (quote-timing + trade-wait + size-mean + vol-share + signed-vol-"
    "share + count-share + signed-count-share done — large-trade-share family "
    "exhausted): trade-size-dispersion-htf — CV=std(V|event)/mean(V|event) "
    "(!= SLTCS signed count net; != LTCS unsigned count; != SLTS signed vol; "
    "!= LTS vol share; != TS mean; != TD wait; != QD/QAR/TQR/QRI; "
    "!= ITS/ICX/IAS/PTIS/TID; != Kyle; != RHL; != DR; != QS; "
    "!= PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "signed-large-trade-count-share "
            "(SLTCS=(n(large buy)-n(large sell))/n(trades) on trade-event bars in W; "
            "|SLTCS|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> SltcsFade/With/Both); "
            "!= LTCS unsigned count n(large)/n(trades); "
            "!= SLTS signed volume net sum(signed_V|large)/sum(V); "
            "!= LTS unsigned volume share sum(V|large)/sum(V); "
            "!= TS conditional mean V|event; != TD mean inter-trade wait; "
            "!= QD mean inter-revision wait; != QAR sum(rev_flag)/W count rate; "
            "!= TQR sum(V)/n_rev mix; != QRI |dmid|/mid size intensity; "
            "!= ITS short/long pi gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
            "!= Kyle permanent lambda; != resilience HL-range recovery; "
            "!= depth-replenishment volume HL; "
            "!= quote-slope level lambda=((H-L)/mid)/log1p(V); != PIN B/S; != ES-RS; "
            "!= Hasbrouck Gibbs; != EDGE; != ET; != PS gamma; != Amihud |r|/V; != FHT; "
            "!= AR; != CS; != Roll; != VPIN; != absorption; != VDE; "
            "!= OFI all-print signed volume ratio; != OU half-life-zscore; "
            "!= cross-residual iso; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def signed_large_trade_count_share_series(
    bars: np.ndarray,
    win: int = SLTCS_WIN,
    vol_floor: float = VOL_FLOOR,
    large_k: float = LARGE_K,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal *signed* large-trade *count* net share.

    SLTCS = (n(large buy) − n(large sell)) / n(trade-event) on trade-event bars in W.
    buy := large & signed_V > 0; sell := large & signed_V < 0.

    Returns
    -------
    share : ratio in [-1,1]; warm / empty → NaN
    shock_signs : sign(SLTCS) at i (0 if |SLTCS|≈0 or NaN)
    """
    if win < 4:
        raise ValueError("sltcs win must be >= 4")
    if large_k <= 1.0 + EPS:
        raise ValueError("large_k must be > 1 (else share collapses)")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    trade_flag = (vol >= float(vol_floor) - EPS).astype(np.float64)

    share = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        mask = trade_flag[start : i + 1] > 0.5
        if not np.any(mask):
            share[i] = np.nan
            shock_signs[i] = 0
            continue
        vv = vol[start : i + 1][mask]
        ss = signed[start : i + 1][mask]
        n_trades = int(np.sum(mask))
        if n_trades < 1:
            share[i] = np.nan
            shock_signs[i] = 0
            continue
        mu = float(np.mean(vv))
        if not np.isfinite(mu) or mu <= EPS:
            share[i] = np.nan
            shock_signs[i] = 0
            continue
        thr = float(large_k) * mu
        large_mask = vv >= thr - EPS
        if not np.any(large_mask):
            net_count = 0.0
        else:
            ss_l = ss[large_mask]
            n_buy = int(np.sum(ss_l > EPS))
            n_sell = int(np.sum(ss_l < -EPS))
            net_count = float(n_buy - n_sell)
        share[i] = net_count / float(n_trades)
        if abs(share[i]) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if share[i] > 0 else -1
    return share, shock_signs
'''


def _replace_pairs(text: str, pairs: list[tuple[str, str]]) -> str:
    for a, b in pairs:
        text = text.replace(a, b)
    return text


def gen_strats() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("strats: no future import")
    text = STRATS_HEADER + raw[idx:]

    # Order matters: longer / more specific first.
    pairs = [
        ("MODE_NAMES = (\"SltsFade\", \"SltsWith\", \"SltsBoth\")",
         "MODE_NAMES = (\"SltcsFade\", \"SltcsWith\", \"SltcsBoth\")"),
        ("# Large-trade-share window / volume event floor",
         "# Signed-large-trade-count-share window / volume event floor"),
        ("SLTS_WIN = 24", "SLTCS_WIN = 24"),
        ("signed_large_trade_share_htf", "signed_large_trade_count_share_htf"),
        ("signed_large_trade_share_series", "signed_large_trade_count_share_series"),
        ("assert_signed_large_trade_share_htf_geometry",
         "assert_signed_large_trade_count_share_htf_geometry"),
        ("register_signed_large_trade_share_htf_runners",
         "register_signed_large_trade_count_share_htf_runners"),
        ("strat_signed_large_trade_share_htf", "strat_signed_large_trade_count_share_htf"),
        ("is_slts_climax", "is_sltcs_climax"),
        ("find_slts_fade", "find_sltcs_fade"),
        ("slts_side", "sltcs_side"),
        ("\"SltsWith\"", "\"SltcsWith\""),
        ("\"SltsFade\"", "\"SltcsFade\""),
        ("\"SltsBoth\"", "\"SltcsBoth\""),
        ("SltsFade", "SltcsFade"),
        ("SltsWith", "SltcsWith"),
        ("SltsBoth", "SltcsBoth"),
        ("slts win", "sltcs win"),
        ("SLTS_WIN", "SLTCS_WIN"),
        ("slts_win", "sltcs_win"),
        ("\"SIGNED_LARGE_TRADE_SHARE_HTF\"", "\"SIGNED_LARGE_TRADE_COUNT_SHARE_HTF\""),
        ("\"signed_large_trade_share_htf\"", "\"signed_large_trade_count_share_htf\""),
        ("\"SLTS_WIN\"", "\"SLTCS_WIN\""),
        ("SLTS before", "SLTCS before"),
        ("uniform-small SLTS", "uniform-small SLTCS"),
        ("one-sided fat-buy SLTS", "one-sided fat-buy SLTCS"),
        ("expected slts fade", "expected sltcs fade"),
        ("slts climax", "sltcs climax"),
        ("slts fade", "sltcs fade"),
        ("signed-large-share regime", "signed-large-count-share regime"),
        ("SLTS path", "SLTCS path"),
        ("SLTS must", "SLTCS must"),
        ("SLTS |share|", "SLTCS |share|"),
        ("SLTS≈0", "SLTCS≈0"),
        ("|SLTS|", "|SLTCS|"),
        ("SLTS ", "SLTCS "),
        (" SLTS", " SLTCS"),
        ("(SLTS)", "(SLTCS)"),
        ("|SLTS|", "|SLTCS|"),
        ("Causal *signed* large-trade volume *net share*.",
         "Causal *signed* large-trade *count* net share."),
        (
            "SLTS = sum(signed_V | V ≥ large_k · mean_size) / sum(V) on trade-event bars in W.\n"
            "    (= (buy−sell) large volume / total volume).",
            "SLTCS = (n(large buy) − n(large sell)) / n(trade-event) on trade-event bars in W.\n"
            "    buy := large & signed_V > 0; sell := large & signed_V < 0.",
        ),
        ("share : ratio in [-1,1]; warm / empty → NaN\n"
         "    shock_signs : sign(SLTS) at i (0 if |SLTS|≈0 or NaN)",
         "share : ratio in [-1,1]; warm / empty → NaN\n"
         "    shock_signs : sign(SLTCS) at i (0 if |SLTCS|≈0 or NaN)"),
        ("Climax on |SLTS| magnitude.", "Climax on |SLTCS| magnitude."),
        ("\"Climax on |SLTCS| magnitude.\"", "\"Climax on |SLTCS| magnitude.\""),
    ]
    text = _replace_pairs(text, pairs)

    # Replace series function body with count formula.
    start = text.find("def signed_large_trade_count_share_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    # Patch geometry: after renames, SLTS imports still needed for ≠ asserts.
    # Fix leftover broken SLTS→SLTCS inside import of sibling.
    text = text.replace(
        "from a6research.large_trade_share_htf_strats_v1 import large_trade_share_series",
        "from a6research.large_trade_share_htf_strats_v1 import large_trade_share_series",
    )

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    exact = [
        (
            "from a6research.signed_large_trade_share_htf_strats_v1 import",
            "from a6research.signed_large_trade_count_share_htf_strats_v1 import",
        ),
        (
            "session_order_token_ortho_base_plus_slts_admitted",
            "session_order_token_ortho_base_plus_sltcs_admitted",
        ),
        (
            "signed_large_trade_share_climax_then_fade",
            "signed_large_trade_count_share_climax_then_fade",
        ),
        ("admitted signed-large-trade-share", "admitted signed-large-trade-count-share"),
        (
            "signed-large-trade-share fade often clusters",
            "signed-large-trade-count-share fade often clusters",
        ),
        ("signed large-trade net volume share", "signed large-trade count net share"),
        ("SltsFade/With/Both", "SltcsFade/With/Both"),
        ("is_slts_passer", "is_sltcs_passer"),
        ('f"slts-{passer', 'f"sltcs-{passer'),
        ("H-SLTS-", "H-SLTCS-"),
        ("THICK_EDGE_SLTSHTF", "THICK_EDGE_SLTCSHTF"),
        ("SLTSHTF", "SLTCSHTF"),
        ("SIGNED_LARGE_TRADE_SHARE", "SIGNED_LARGE_TRADE_COUNT_SHARE"),
        (
            'NEXT_FAMILY = "large-trade-count-share-htf"',
            'NEXT_FAMILY = "trade-size-dispersion-htf"',
        ),
        (
            'FAMILY = "signed-large-trade-share-htf"',
            'FAMILY = "signed-large-trade-count-share-htf"',
        ),
        (
            "thick_edge_signed_large_trade_share_htf_2026_12_10",
            "thick_edge_signed_large_trade_count_share_htf_2026_12_10",
        ),
        ("SLTS_WIN", "SLTCS_WIN"),
        ("slts_win", "sltcs_win"),
        ("SltcsFade", "SltcsFade"),  # already if from Slts→ via later
        ("SltsFade", "SltcsFade"),
        ("SltsWith", "SltcsWith"),
        ("SltsBoth", "SltcsBoth"),
    ]
    for a, b in exact:
        text = text.replace(a, b)

    # Remaining module name renames (lookbehind-safe).
    text = re.sub(
        r"(?<!count_)signed_large_trade_share_htf",
        "signed_large_trade_count_share_htf",
        text,
    )
    text = re.sub(
        r"(?<!count-)signed-large-trade-share-htf",
        "signed-large-trade-count-share-htf",
        text,
    )
    text = re.sub(
        r"(?<!count-)signed-large-trade-share",
        "signed-large-trade-count-share",
        text,
    )

    # Upstream: point to LTCS evidence (not re-signed path).
    text = text.replace("UPSTREAM_LTS", "UPSTREAM_LTCS")
    text = text.replace(
        '    / "thick_edge_large_trade_share_htf_2026_12_10"',
        '    / "thick_edge_large_trade_count_share_htf_2026_12_10"',
    )
    # Restore if OUT_DIR rename swept UPSTREAM path wrongly.
    text = re.sub(
        r'(UPSTREAM_LTCS\s*=\s*\(\s*REPO_ROOT\s*/\s*"research"\s*/\s*"evidence"\s*/\s*)'
        r'"thick_edge_signed_large_trade_count_share_htf_2026_12_10"',
        r'\1"thick_edge_large_trade_count_share_htf_2026_12_10"',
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

    # Honor flags for exhausted large-share layers.
    needle = (
        '"not_trade_size": True,\n'
        '            "not_large_trade_share": True,\n'
        '            "trade_size_pause_honored": True,\n'
        '            "large_trade_share_exhausted_honored": True,'
    )
    flag = (
        '"not_trade_size": True,\n'
        '            "not_large_trade_share": True,\n'
        '            "not_signed_large_trade_share": True,\n'
        '            "not_large_trade_count_share": True,\n'
        '            "trade_size_pause_honored": True,\n'
        '            "large_trade_share_exhausted_honored": True,\n'
        '            "signed_large_trade_share_exhausted_honored": True,\n'
        '            "large_trade_count_share_exhausted_honored": True,'
    )
    if '"not_large_trade_count_share"' not in text:
        if needle in text:
            text = text.replace(needle, flag)
        else:
            # Fallback for partially-rewritten v1.
            alt = (
                '"not_trade_size": True,\n'
                '            "trade_size_pause_honored": True,'
            )
            text = text.replace(alt, flag)

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: signed-large-trade-count-share HTF (SLTCS count net + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.signed_large_trade_count_share_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    main()
    raise SystemExit(0)
''',
        encoding="utf-8",
    )
    print(f"wrote {DST_RUNNER}")


def main() -> None:
    gen_strats()
    gen_v1()
    gen_runner()
    t = DST_STRATS.read_text(encoding="utf-8")
    v = DST_V1.read_text(encoding="utf-8")
    for must in (
        "signed_large_trade_count_share_series",
        "SLTCS_WIN",
        "SltcsFade",
        "n(large buy)",
        "assert_signed_large_trade_count_share_htf_geometry",
    ):
        print(("ok" if must in t else "MISSING"), "strats", must)
    for must in (
        'FAMILY = "signed-large-trade-count-share-htf"',
        'NEXT_FAMILY = "trade-size-dispersion-htf"',
        "thick_edge_signed_large_trade_count_share_htf_2026_12_10",
        "UPSTREAM_LTCS",
        "SltcsFade/With/Both",
    ):
        print(("ok" if must in v else "MISSING"), "v1", must)
    for bad in ("SSLTS", "signed-signed-", "SSLTCS_WIN", "assert_signed_signed_"):
        print(("BAD" if bad in t or bad in v else "clean"), bad)


if __name__ == "__main__":
    main()
