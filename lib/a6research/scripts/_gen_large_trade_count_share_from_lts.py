"""One-shot generator: large_trade_share_htf_* -> large_trade_count_share_htf_*."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "large_trade_share_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "large_trade_share_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "large_trade_count_share_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "large_trade_count_share_htf_v1.py"
DST_RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_large_trade_count_share_htf_v1.py"

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: large-trade-count-share HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ large-trade-share-htf — *volume* share sum(V|large)/sum(V)
    (here = *count* share n(large)/n(trades); geometric: one mega + many tiny
    → LTS≈1, LTCS≈1/n).
  - ≠ signed-large-trade-share-htf — *signed* volume net share ∈[-1,1].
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
    SIGNED_LARGE_TRADE_SHARE — exhausted; this is large-trade *count share*.

Mechanism (frozen before any cell result) — large-trade *count share*:
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Trade-event flag:
      trade_flag_t = 1 if V_t ≥ VOL_FLOOR else 0
    (VOL_FLOOR=1.0 a priori).
  - Rolling mean size μ_i over LTCS_WIN (a priori = 24) on trade-event bars.
  - Large flag: V_t ≥ LARGE_K · μ_i (LARGE_K=1.5 a priori; frozen).
  - Count share:
      LTCS_i = n(large in W) / n(trade-event in W)
      if no trade-event → NaN.
    Warm → NaN. Ratio in [0,1]; ≠ LTS volume share; ≠ SLTS signed; ≠ TS mean.
  - Direction d = sign(sum signed_volume over same window among trade bars)
    (s = V·(2·CLV−1)).
  - Climax when LTCS[j] ≥ CLIMAX_MULT · mean(LTCS[j−LOOK+1 … j]) and LTCS[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0) — large-count-share climax.
  - Fade: within FADE_MAX, LTCS[i] ≤ FADE_FRAC · climax_LTCS
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - LtcsFade → −d; LtcsWith → +d; LtcsBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — large-trade-count-share-htf

Upstream: signed-large-trade-share (SLTS) 0/24 FAMILY_EXHAUSTED; quote-timing +
trade-wait + size-mean + unsigned volume-share + signed volume-share layers done;
claimable session_order maintains ortho+AR ~0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: large-trade *count share*
LTCS=n(large)/n(trades) on trade-event bars in W;
climax then fade -> LtcsFade/With/Both.
Not SLTS signed volume net share; not LTS unsigned volume share; not TS mean;
not TD wait; not QD/QAR/TQR/QRI; not ITS/ICX/IAS/PTIS/TID; not Kyle; not RHL;
not DR; not quote-slope; not PIN/ES-RS/Amihud/VPIN/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after large-trade-count-share "
    "(quote-timing + trade-wait + size-mean + vol-share + signed-vol-share + count-share done): "
    "signed-large-trade-count-share-htf — (n(large buy)−n(large sell))/n(trades) "
    "(!= LTCS unsigned count share; != SLTS signed volume share; != LTS volume share; "
    "!= TS mean; != TD wait; != QD/QAR/TQR/QRI; != ITS/ICX/IAS/PTIS/TID; != Kyle; "
    "!= RHL; != DR; != QS; != PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "large-trade-count-share (LTCS=n(large)/n(trades) on trade-event bars in W; "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> LtcsFade/With/Both); "
            "!= SLTS signed volume net share; != LTS unsigned volume share sum(V|large)/sum(V); "
            "!= TS conditional mean V|event; != TD mean inter-trade wait; != QD mean inter-revision wait; != QAR sum(rev_flag)/W count rate; != TQR sum(V)/n_rev mix; != QRI |dmid|/mid size intensity; != ITS short/long pi gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
            "!= Kyle permanent lambda; != resilience HL-range recovery; != depth-replenishment volume HL; "
            "!= quote-slope level lambda=((H-L)/mid)/log1p(V); != PIN B/S; != ES-RS; "
            "!= Hasbrouck Gibbs; != EDGE; != ET; != PS gamma; != Amihud |r|/V; != FHT; "
            "!= AR; != CS; != Roll; != VPIN; != absorption; != VDE; "
            "!= OFI; != OU half-life-zscore; != cross-residual iso; then |rho|<=0.45 admit"
        ),'''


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
    pairs = [
        ("MODE_NAMES = (\"LtsFade\", \"LtsWith\", \"LtsBoth\")",
         "MODE_NAMES = (\"LtcsFade\", \"LtcsWith\", \"LtcsBoth\")"),
        ("# Large-trade-share window", "# Large-trade-count-share window"),
        ("LTS_WIN = 24", "LTCS_WIN = 24"),
        ("large_trade_share_htf", "large_trade_count_share_htf"),
        ("large_trade_share_series", "large_trade_count_share_series"),
        ("assert_large_trade_share_htf_geometry", "assert_large_trade_count_share_htf_geometry"),
        ("register_large_trade_share_htf_runners", "register_large_trade_count_share_htf_runners"),
        ("strat_large_trade_share_htf", "strat_large_trade_count_share_htf"),
        ("is_lts_climax", "is_ltcs_climax"),
        ("find_lts_fade", "find_ltcs_fade"),
        ("lts_side", "ltcs_side"),
        ("\"LtsWith\"", "\"LtcsWith\""),
        ("\"LtsFade\"", "\"LtcsFade\""),
        ("\"LtsBoth\"", "\"LtcsBoth\""),
        ("LtsFade", "LtcsFade"),
        ("LtsWith", "LtcsWith"),
        ("LtsBoth", "LtcsBoth"),
        ("lts win", "ltcs win"),
        ("LTS_WIN", "LTCS_WIN"),
        ("lts_win", "ltcs_win"),
        ("\"LARGE_TRADE_SHARE_HTF\"", "\"LARGE_TRADE_COUNT_SHARE_HTF\""),
        ("\"large_trade_share_htf\"", "\"large_trade_count_share_htf\""),
        ("\"LTS_WIN\"", "\"LTCS_WIN\""),
        ("LTS before", "LTCS before"),
        ("uniform-small LTS", "uniform-small LTCS"),
        ("mixed fat/small LTS", "mixed fat/small LTCS"),
        ("mixed LTS", "mixed LTCS"),
        ("expected lts fade", "expected ltcs fade"),
        ("lts climax", "ltcs climax"),
        ("lts fade", "ltcs fade"),
        ("large-share regime", "large-count-share regime"),
        ("LTS path", "LTCS path"),
        ("LTS must", "LTCS must"),
        ("LTS share", "LTCS share"),
        ("LTS vs TS", "LTCS vs TS"),
        ("LTS≈0", "LTCS≈0"),
        ("# Prefer mixed fat/small path", "# Prefer mixed fat/small path"),
        ("lts_mix_v", "ltcs_mix_v"),
        ("lts_small_v", "ltcs_small_v"),
        ("lts_dv", "ltcs_dv"),
        ("lts_d,", "ltcs_d,"),
        ("lts_m,", "ltcs_m,"),
        ("lts_mv", "ltcs_mv"),
        ("sh_small", "sh_small"),
        ("sh_mix", "sh_mix"),
        ("Causal large-trade volume *share*.", "Causal large-trade *count share*."),
        (
            "LTS = sum(V | V ≥ large_k · mean_size) / sum(V) on trade-event bars in W.",
            "LTCS = n(V ≥ large_k · mean_size) / n(trade-event) on trade-event bars in W.",
        ),
    ]
    text = _replace_pairs(text, pairs)
    # Fix leftover LTS comments that got half-replaced
    text = text.replace("large-trade volume *share*", "large-trade *count share*")
    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]
    pairs = [
        (
            "from a6research.large_trade_share_htf_strats_v1 import",
            "from a6research.large_trade_count_share_htf_strats_v1 import",
        ),
        ("assert_large_trade_share_htf_geometry", "assert_large_trade_count_share_htf_geometry"),
        ("register_large_trade_share_htf_runners", "register_large_trade_count_share_htf_runners"),
        ("LTS_WIN", "LTCS_WIN"),
        ("lts_win", "ltcs_win"),
        ('FAMILY = "large-trade-share-htf"', 'FAMILY = "large-trade-count-share-htf"'),
        (
            "thick_edge_large_trade_share_htf_2026_12_10",
            "thick_edge_large_trade_count_share_htf_2026_12_10",
        ),
        ("large_trade_share_htf", "large_trade_count_share_htf"),
        ("large-trade-share-htf", "large-trade-count-share-htf"),
        ("large-trade-share", "large-trade-count-share"),
        ("LTSHTF", "LTCSHTF"),
        ("THICK_EDGE_LTS", "THICK_EDGE_LTCS"),
        ("THICK_EDGE_LTSHTF", "THICK_EDGE_LTCSHTF"),
        ("H-LTS-", "H-LTCS-"),
        ("is_lts_passer", "is_ltcs_passer"),
        ("lts-", "ltcs-"),
        ("ortho_base_plus_lts_admitted", "ortho_base_plus_ltcs_admitted"),
        ("LtsFade", "LtcsFade"),
        ("LtsWith", "LtcsWith"),
        ("LtsBoth", "LtcsBoth"),
        (
            'NEXT_FAMILY = "signed-large-trade-share-htf"',
            'NEXT_FAMILY = "signed-large-trade-count-share-htf"',
        ),
        (
            "UPSTREAM_TS = (",
            "UPSTREAM_SLTS = (",
        ),
        (
            "thick_edge_trade_size_htf_2026_12_10",
            "thick_edge_signed_large_trade_share_htf_2026_12_10",
        ),
        ("\"lts_win\"", "\"ltcs_win\""),
        ("not_trade_size\": True,", "not_trade_size\": True,\n            \"not_large_trade_share\": True,\n            \"not_signed_large_trade_share\": True,"),
    ]
    text = _replace_pairs(text, pairs)
    # Replace NEXT_FAMILY_NOTE block
    start = text.find("NEXT_FAMILY_NOTE = (")
    end = text.find(")", start)
    # find closing paren of the tuple - may span lines
    if start >= 0:
        depth = 0
        i = start + len("NEXT_FAMILY_NOTE = ")
        while i < len(text):
            if text[i] == "(":
                depth += 1
            elif text[i] == ")":
                depth -= 1
                if depth == 0:
                    end = i
                    break
            i += 1
        text = text[:start] + NEXT_NOTE + text[end + 1 :]
    # Replace mechanism block in scope
    mstart = text.find('"mechanism": (')
    if mstart >= 0:
        depth = 0
        i = mstart + len('"mechanism": ')
        while i < len(text):
            if text[i] == "(":
                depth += 1
            elif text[i] == ")":
                depth -= 1
                if depth == 0:
                    # include trailing comma if present
                    j = i + 1
                    if j < len(text) and text[j] == ",":
                        j += 1
                    text = text[:mstart] + MECH + text[j:]
                    break
            i += 1
    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: large-trade-count-share HTF (LTCS count share + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.large_trade_count_share_htf_v1 import main  # noqa: E402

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


if __name__ == "__main__":
    main()
