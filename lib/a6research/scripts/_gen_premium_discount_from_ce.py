"""One-shot generator: adapt consequent_encroachment_htf_v1.py → premium_discount_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "consequent_encroachment_htf_v1.py").read_text(encoding="utf-8")
out = src

old_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE/NWOG/Soup/POT/LV 0/24;
    VolumeImbalance 1/24 PASS_BELOW; UnfinishedAuction 2/24 PASS_BELOW; PoorHighLow 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG /
    TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance / UnfinishedAuction /
    PoorHighLow variants
  - Name lock: NOT mitigation-block (OB-mitigation collision)

Declared before results (no post-hoc expand / no gate relax):
  Family: consequent-encroachment-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; leg_lookback=24; CE 0.50±0.05; mode∈{CeBoth,CeLong,CeShort})
       H4 (TS=18; retest_max=18; leg_lookback=12; same CE/modes)
  Setup: Completed impulse leg → CE 50%±band first touch WITH impulse continuation
         ≠ OTE 0.62–0.79 / 3-candle FVG / PHL fade / UA / VI / LV / SB / disp-leg / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE/NWOG/Soup/POT/LV 0/24;
    VolumeImbalance 1/24 PASS_BELOW; UnfinishedAuction 2/24 PASS_BELOW; PoorHighLow 0/24 EXHAUSTED;
    ConsequentEncroachment 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG /
    TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance / UnfinishedAuction /
    PoorHighLow / ConsequentEncroachment variants
  - Name lock: NOT mitigation-block (OB-mitigation collision)

Declared before results (no post-hoc expand / no gate relax):
  Family: premium-discount-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; range_lookback=24; outer=0.30; EQ[0.35,0.65]; mode∈{PdBoth,PdLong,PdShort})
       H4 (TS=18; retest_max=18; range_lookback=12; same PD/modes)
  Setup: Dealing range → EQ-armed → first outer premium/discount touch FADE toward EQ
         ≠ CE 50%±band WITH / OTE 0.62–0.79 / PHL / UA / VI / LV / meanrev-stat / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

if old_doc not in out:
    raise SystemExit("header docstring missing")
out = out.replace(old_doc, new_doc, 1)

pairs = [
    (
        "from a6research.consequent_encroachment_htf_strats_v1 import",
        "from a6research.premium_discount_htf_strats_v1 import",
    ),
    (
        "CE_FIB,\n    CE_BAND_FRAC,\n    MIN_LEG_ATR,\n    LEG_LOOKBACK_H1,\n"
        "    LEG_LOOKBACK_H4,\n    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n    assert_consequent_encroachment_htf_geometry,\n"
        "    register_consequent_encroachment_htf_runners,",
        "OUTER_FRAC,\n    EQ_BAND_LO,\n    EQ_BAND_HI,\n    MIN_RANGE_ATR,\n"
        "    RANGE_LOOKBACK_H1,\n    RANGE_LOOKBACK_H4,\n"
        "    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n    assert_premium_discount_htf_geometry,\n"
        "    register_premium_discount_htf_runners,",
    ),
    ('FAMILY = "consequent-encroachment-htf"', 'FAMILY = "premium-discount-htf"'),
    ('NEXT_FAMILY = "premium-discount-htf"', 'NEXT_FAMILY = "bisi-sibi-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "premium-discount-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "bisi-sibi-htf"',
    ),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_consequent_encroachment_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_premium_discount_htf_2026_12_10"',
    ),
    ('"runner": "consequent_encroachment_htf"', '"runner": "premium_discount_htf"'),
]

for a, b in pairs:
    if a not in out:
        raise SystemExit(f"missing pair A:\n{a[:240]}")
    out = out.replace(a, b)

# Inject CE exhausted flag
old_flags = "POOR_HIGH_LOW_EXHAUSTED = True\n"
new_flags = (
    "POOR_HIGH_LOW_EXHAUSTED = True\n"
    "CONSEQUENT_ENCROACHMENT_EXHAUSTED = True\n"
)
if old_flags not in out:
    raise SystemExit("POOR_HIGH_LOW flag missing")
out = out.replace(old_flags, new_flags, 1)

# TF_SPECS rewrite
old_tf = '''TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "leg_lookback": LEG_LOOKBACK_H1,
        "min_leg_atr": MIN_LEG_ATR,
        "ce_fib": CE_FIB,
        "ce_band_frac": CE_BAND_FRAC,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "leg_lookback": LEG_LOOKBACK_H4,
        "min_leg_atr": MIN_LEG_ATR,
        "ce_fib": CE_FIB,
        "ce_band_frac": CE_BAND_FRAC,
        "modes": list(MODE_NAMES),
    },
]'''

new_tf = '''TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "range_lookback": RANGE_LOOKBACK_H1,
        "min_range_atr": MIN_RANGE_ATR,
        "outer_frac": OUTER_FRAC,
        "eq_band_lo": EQ_BAND_LO,
        "eq_band_hi": EQ_BAND_HI,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "range_lookback": RANGE_LOOKBACK_H4,
        "min_range_atr": MIN_RANGE_ATR,
        "outer_frac": OUTER_FRAC,
        "eq_band_lo": EQ_BAND_LO,
        "eq_band_hi": EQ_BAND_HI,
        "modes": list(MODE_NAMES),
    },
]'''
if old_tf not in out:
    raise SystemExit("TF_SPECS block missing")
out = out.replace(old_tf, new_tf, 1)

old_build = '''        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "leg_lookback": int(_tf["leg_lookback"]),
                "min_leg_atr": float(_tf["min_leg_atr"]),
                "ce_fib": float(_tf["ce_fib"]),
                "ce_band_frac": float(_tf["ce_band_frac"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )'''

new_build = '''        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "range_lookback": int(_tf["range_lookback"]),
                "min_range_atr": float(_tf["min_range_atr"]),
                "outer_frac": float(_tf["outer_frac"]),
                "eq_band_lo": float(_tf["eq_band_lo"]),
                "eq_band_hi": float(_tf["eq_band_hi"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )'''
if old_build not in out:
    raise SystemExit("SPECS_BUILD block missing")
out = out.replace(old_build, new_build, 1)

old_cell = '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-CEHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}-LB{int(spec['leg_lookback'])}"
        f"-L{float(spec['min_leg_atr']):.2f}"
        f"-CE{float(spec['ce_fib']):.2f}B{float(spec['ce_band_frac']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )'''

new_cell = '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-PDHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}-LB{int(spec['range_lookback'])}"
        f"-R{float(spec['min_range_atr']):.2f}"
        f"-O{float(spec['outer_frac']):.2f}"
        f"-EQ{float(spec['eq_band_lo']):.2f}-{float(spec['eq_band_hi']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )'''
if old_cell not in out:
    raise SystemExit("cell_id missing")
out = out.replace(old_cell, new_cell, 1)

# Bulk text renames (order matters)
text_pairs = [
    ("consequent_encroachment_htf", "premium_discount_htf"),
    ("CONSEQUENT_ENCROACHMENT_HTF", "PREMIUM_DISCOUNT_HTF"),
    ("consequent-encroachment", "premium-discount"),
    ("thick_edge_consequent_encroachment_htf", "thick_edge_premium_discount_htf"),
    ("THICK_EDGE_CEHTF", "THICK_EDGE_PDHTF"),
    ("THICK_EDGE_CONSEQUENT_ENCROACHMENT_HTF", "THICK_EDGE_PREMIUM_DISCOUNT_HTF"),
    ("CEHTF", "PDHTF"),
    ("CeBoth", "PdBoth"),
    ("CeLong", "PdLong"),
    ("CeShort", "PdShort"),
    ("assert_consequent_encroachment_htf_geometry", "assert_premium_discount_htf_geometry"),
    (
        "register_consequent_encroachment_htf_runners",
        "register_premium_discount_htf_runners",
    ),
    ("uses_consequent_encroachment", "uses_premium_discount"),
    ("consequent_encroachment_fill", "premium_discount_fill"),
]
for a, b in text_pairs:
    out = out.replace(a, b)

# Param key renames remaining from CE
out = out.replace('"leg_lookback"', '"range_lookback"')
out = out.replace("'leg_lookback'", "'range_lookback'")
out = out.replace('"min_leg_atr"', '"min_range_atr"')
out = out.replace("'min_leg_atr'", "'min_range_atr'")
out = out.replace('"ce_fib"', '"outer_frac"')
out = out.replace("'ce_fib'", "'outer_frac'")
out = out.replace('"ce_band_frac"', '"eq_band_lo"')  # temporary — fix dual
# After ce_band_frac → eq_band_lo, we need eq_band_hi as second key.
# The CE file had paired ce_fib + ce_band_frac; after rename outer_frac + eq_band_lo.
# Inject eq_band_hi wherever outer_frac+eq_band_lo appear as a pair in params.

# Fix hypothesis / params narrative strings
out = out.replace(
    "impulse_leg_ce_50pct_retest_with_impulse",
    "dealing_range_pd_outer_fade_to_eq",
)
out = out.replace(
    "ce_zone_touch_with_impulse",
    "pd_outer_array_fade_touch",
)
out = out.replace(
    "Completed impulse leg → CE 50%±band first touch WITH impulse continuation",
    "Dealing range → EQ-armed → outer PD first touch FADE toward EQ",
)
out = out.replace(
    "CE 50%±0.05 band",
    "PD outer=0.30 EQ[0.35,0.65]",
)
out = out.replace(
    "CE 50%",
    "PD outer arrays",
)
out = out.replace(
    "50% equilibrium encroachment",
    "premium/discount dealing-range fade",
)
out = out.replace(
    "Consequent Encroachment (CE 50%) HTF",
    "Premium / Discount dealing-range HTF",
)

# Scope / CE constants leftovers
out = out.replace("CE_FIB", "OUTER_FRAC")
out = out.replace("CE_BAND_FRAC", "EQ_BAND_LO")
out = out.replace("MIN_LEG_ATR", "MIN_RANGE_ATR")
out = out.replace("LEG_LOOKBACK_H1", "RANGE_LOOKBACK_H1")
out = out.replace("LEG_LOOKBACK_H4", "RANGE_LOOKBACK_H4")

# After CE_BAND_FRAC→EQ_BAND_LO, scope may lack EQ_BAND_HI — inject in key places
# Fix mechanism string that may say OUTER_FRAC±EQ_BAND_LO
out = out.replace(
    'f"(CE {OUTER_FRAC}±{EQ_BAND_LO} of leg) "',
    'f"(PD outer={OUTER_FRAC} EQ[{EQ_BAND_LO},{EQ_BAND_HI}] of range) "',
)
out = out.replace(
    "CE HTF: completed impulse leg → 50%±band",
    "PD HTF: dealing range → EQ-arm → outer fade",
)

# Inject eq_band_hi into params dicts that have outer_frac + eq_band_lo
# Pattern after renames: "outer_frac": float(...), "eq_band_lo": float(...),
# Need adjacent eq_band_hi.
needle_pair = '"outer_frac": float(spec["outer_frac"]),\n                        "eq_band_lo": float(spec["eq_band_lo"]),'
inject_pair = (
    '"outer_frac": float(spec["outer_frac"]),\n'
    '                        "eq_band_lo": float(spec["eq_band_lo"]),\n'
    '                        "eq_band_hi": float(spec["eq_band_hi"]),'
)
if needle_pair in out:
    out = out.replace(needle_pair, inject_pair)

needle_pair2 = '"outer_frac": float(spec["outer_frac"]),\n            "eq_band_lo": float(spec["eq_band_lo"]),'
inject_pair2 = (
    '"outer_frac": float(spec["outer_frac"]),\n'
    '            "eq_band_lo": float(spec["eq_band_lo"]),\n'
    '            "eq_band_hi": float(spec["eq_band_hi"]),'
)
if needle_pair2 in out:
    out = out.replace(needle_pair2, inject_pair2)

# Evidence / row fields that still only have eq_band_lo from ce_band_frac
# Add eq_band_hi next to eq_band_lo in summary row builders if missing
if '"eq_band_hi"' not in out.split("def build_books")[1][:2000]:
    pass  # build_books handled above

# Scope top-level keys
out = out.replace(
    '"outer_frac": OUTER_FRAC,\n        "eq_band_lo": EQ_BAND_LO,',
    '"outer_frac": OUTER_FRAC,\n        "eq_band_lo": EQ_BAND_LO,\n        "eq_band_hi": EQ_BAND_HI,',
)

# Hypothesis string ce= → pd=
out = out.replace(
    'f"ce={spec[\'outer_frac\']}±{spec[\'eq_band_lo\']} "',
    'f"outer={spec[\'outer_frac\']} eq=[{spec[\'eq_band_lo\']},{spec[\'eq_band_hi\']}] "',
)
out = out.replace(
    'f"ce={spec["outer_frac"]}±{spec["eq_band_lo"]} "',
    'f"outer={spec["outer_frac"]} eq=[{spec["eq_band_lo"]},{spec["eq_band_hi"]}] "',
)

# Add CE exhausted to status maps
if '"consequent_encroachment_status"' not in out:
    needle = '"poor_high_low_status": "FAMILY_EXHAUSTED",'
    inject = (
        '"poor_high_low_status": "FAMILY_EXHAUSTED",\n'
        '        "consequent_encroachment_status": "FAMILY_EXHAUSTED",'
    )
    if needle in out:
        out = out.replace(needle, inject, 1)

if '"no_consequent_encroachment_restart"' not in out:
    needle = '"no_poor_high_low_restart": True,'
    inject = (
        '"no_poor_high_low_restart": True,\n'
        '            "no_consequent_encroachment_restart": True,'
    )
    if needle in out:
        out = out.replace(needle, inject, 1)

# Summary flag
snippet = '"consequent_encroachment_exhausted": CONSEQUENT_ENCROACHMENT_EXHAUSTED,'
if snippet not in out:
    mark = '"poor_high_low_exhausted": POOR_HIGH_LOW_EXHAUSTED,'
    if mark in out:
        out = out.replace(mark, mark + "\n        " + snippet, 1)

# Honor flags
for honor in [
    '"consequent_encroachment_exhausted_honored": CONSEQUENT_ENCROACHMENT_EXHAUSTED,',
    '"not_consequent_encroachment": True,',
    '"not_ote_reclaim": True,',
    '"uses_premium_discount": True,',
    '"premium_discount_fill": True,',
]:
    if honor not in out:
        mark = '"poor_high_low_exhausted_honored": POOR_HIGH_LOW_EXHAUSTED,'
        if mark in out:
            out = out.replace(mark, mark + "\n            " + honor, 1)
        else:
            mark2 = '"silver_bullet_exhausted_honored": SILVER_BULLET_EXHAUSTED,'
            if mark2 in out:
                out = out.replace(mark2, mark2 + "\n            " + honor, 1)

# Exhausted context append CE
out = out.replace(
    "poor-high-low-htf (FAMILY_EXHAUSTED)\"",
    "poor-high-low-htf (FAMILY_EXHAUSTED); consequent-encroachment-htf (FAMILY_EXHAUSTED)\"",
)

# Next-step Chinese: exclude PD self and include CE; next = bisi-sibi
# After renames, strings that said 非 CE＝`premium-discount` became circular — fix.
out = out.replace(
    "非 PoorHighLow／非 CE＝`",
    "非 PoorHighLow／非 CE／非 PD＝`",
)
out = out.replace(
    "非 PoorHighLow／非 CE＝`",
    "非 PoorHighLow／非 CE／非 PD＝`",
)
# Broader pattern used in next_step
out = out.replace(
    "非 UnfinishedAuction／非 PoorHighLow／非 CE＝`",
    "非 UnfinishedAuction／非 PoorHighLow／非 CE／非 PD＝`",
)

# Blurb for next family
out = out.replace(
    "（premium-discount dealing-range；≠ CE／PHL",
    "（bisi-sibi buy/sell-side imbalance；≠ PD／CE／PHL",
)
out = out.replace(
    "(premium-discount dealing-range；≠ CE／PHL",
    "(bisi-sibi buy/sell-side imbalance；≠ PD／CE／PHL",
)
# If still naming premium-discount as NEXT content after NEXT_FAMILY already bisi-sibi
out = out.replace(
    "（premium-discount dealing-range 溢價／折價陣",
    "（bisi-sibi buy/sell-side imbalance 陣",
)

# Distance family name
out = out.replace(
    "厚邊族 premium-discount-htf",
    "厚邊族 premium-discount-htf",
)

# Fix next_step bodies that still describe PD mechanism as the NEXT family
# Replace long PD description when it appears as next_shortest after family fail
old_next_desc_markers = [
    (
        "＝`bisi-sibi-htf`（premium-discount dealing-range",
        "＝`bisi-sibi-htf`（bisi-sibi buy/sell-side imbalance",
    ),
    (
        "＝`bisi-sibi-htf`（premium-discount",
        "＝`bisi-sibi-htf`（bisi-sibi",
    ),
]
for a, b in old_next_desc_markers:
    out = out.replace(a, b)

# Ensure next_step Chinese lists 非 PD when pointing to bisi-sibi
for token in [
    "非 PoorHighLow／非 CE＝`bisi-sibi-htf`",
    "非 PoorHighLow／非 CE＝`{NEXT_FAMILY}`",
    "非 PoorHighLow／非 CE＝`{NEXT_FAMILY_IF_PASS_BELOW}`",
]:
    fixed = token.replace("非 CE＝", "非 CE／非 PD＝")
    if token in out:
        out = out.replace(token, fixed)

# CLI runner flag for CE exhausted
# (handled in generated CLI below)

# Leftover checks
bad = []
if "from a6research.consequent_encroachment_htf_strats_v1" in out:
    bad.append("still imports CE strats")
if 'FAMILY = "consequent-encroachment-htf"' in out:
    bad.append("FAMILY still CE")
if "register_consequent_encroachment_htf_runners" in out:
    bad.append("still registers CE")
if "assert_consequent_encroachment_htf_geometry" in out:
    bad.append("still asserts CE")
if "thick_edge_consequent_encroachment_htf_2026_12_10" in out:
    bad.append("OUT_DIR still CE")
if "CeBoth" in out or "CeLong" in out or "CeShort" in out:
    bad.append("Ce mode names leftover")
if "CE_FIB" in out or "CE_BAND_FRAC" in out:
    bad.append("CE_FIB leftover")
if 'NEXT_FAMILY = "premium-discount-htf"' in out:
    bad.append("NEXT_FAMILY still self")
if bad:
    raise SystemExit("leftover active CE refs: " + "; ".join(bad))

for need in [
    "OUTER_FRAC",
    "EQ_BAND_LO",
    "EQ_BAND_HI",
    "MIN_RANGE_ATR",
    "assert_premium_discount_htf_geometry",
    "register_premium_discount_htf_runners",
    "CONSEQUENT_ENCROACHMENT_EXHAUSTED",
    "bisi-sibi-htf",
    "PdBoth",
    "EQ_BAND_HI",
]:
    if need not in out:
        raise SystemExit(f"missing required token: {need}")

dst = ROOT / "premium_discount_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print(f"wrote {dst} ({len(out)} chars)")

cli = '''"""CLI: thick-edge Premium / Discount dealing-range IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.premium_discount_htf_v1 import main  # noqa: E402


if __name__ == "__main__":
    summary = main()
    print(
        json.dumps(
            {
                "ok": True,
                "status": summary.get("status"),
                "n_pass": summary.get("headline", {}).get("n_pass"),
                "n_scanned": summary.get("headline", {}).get("n_scanned"),
                "near_0p61_claim": summary.get("near_0p61_claim"),
                "calendar_pause": summary.get("calendar_pause"),
                "session_range_pause": summary.get("session_range_pause"),
                "bar_pattern_pause": summary.get("bar_pattern_pause"),
                "meanrev_stat_pause": summary.get("meanrev_stat_pause"),
                "mq_exhausted": summary.get("mq_exhausted"),
                "bo_retest_exhausted": summary.get("bo_retest_exhausted"),
                "failed_bo_fade_exhausted": summary.get("failed_bo_fade_exhausted"),
                "lsr_exhausted": summary.get("lsr_exhausted"),
                "fvg_pass_below": summary.get("fvg_pass_below"),
                "ob_exhausted": summary.get("ob_exhausted"),
                "breaker_exhausted": summary.get("breaker_exhausted"),
                "displacement_exhausted": summary.get("displacement_exhausted"),
                "mss_bos_exhausted": summary.get("mss_bos_exhausted"),
                "choch_exhausted": summary.get("choch_exhausted"),
                "eqh_eql_exhausted": summary.get("eqh_eql_exhausted"),
                "inducement_exhausted": summary.get("inducement_exhausted"),
                "ifvg_pass_below": summary.get("ifvg_pass_below"),
                "bpr_exhausted": summary.get("bpr_exhausted"),
                "pb_exhausted": summary.get("pb_exhausted"),
                "rb_exhausted": summary.get("rb_exhausted"),
                "cisd_exhausted": summary.get("cisd_exhausted"),
                "smt_pass_below": summary.get("smt_pass_below"),
                "judas_exhausted": summary.get("judas_exhausted"),
                "silver_bullet_exhausted": summary.get("silver_bullet_exhausted"),
                "ote_exhausted": summary.get("ote_exhausted"),
                "nwog_exhausted": summary.get("nwog_exhausted"),
                "turtle_soup_exhausted": summary.get("turtle_soup_exhausted"),
                "power_of_three_exhausted": summary.get("power_of_three_exhausted"),
                "liquidity_void_exhausted": summary.get("liquidity_void_exhausted"),
                "volume_imbalance_pass_below": summary.get("volume_imbalance_pass_below"),
                "unfinished_auction_pass_below": summary.get("unfinished_auction_pass_below"),
                "poor_high_low_exhausted": summary.get("poor_high_low_exhausted"),
                "consequent_encroachment_exhausted": summary.get("consequent_encroachment_exhausted"),
                "success_claim_3y_100x": summary.get("success_claim_3y_100x"),
                "ENABLE": summary.get("ENABLE"),
                "capability_gap": summary.get("capability_gap"),
                "distance_zh": summary.get("distance_zh"),
                "next_shortest_step": summary.get("next_shortest_step"),
                "next_family": summary.get("next_family"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
'''
cli_path = ROOT / "scripts" / "run_premium_discount_htf_v1.py"
cli_path.write_text(cli, encoding="utf-8")
print(f"wrote {cli_path}")
