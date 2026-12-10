"""One-shot generator: adapt premium_discount_htf_v1.py → bisi_sibi_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "premium_discount_htf_v1.py").read_text(encoding="utf-8")
out = src

old_doc = '''"""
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
         ≠ PD outer arrays±band WITH / OTE 0.62–0.79 / PHL / UA / VI / LV / meanrev-stat / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE/NWOG/Soup/POT/LV 0/24;
    VolumeImbalance 1/24 PASS_BELOW; UnfinishedAuction 2/24 PASS_BELOW; PoorHighLow 0/24 EXHAUSTED;
    ConsequentEncroachment 0/24 EXHAUSTED; PremiumDiscount 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG /
    TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance / UnfinishedAuction /
    PoorHighLow / ConsequentEncroachment / PremiumDiscount variants
  - Name lock: NOT mitigation-block (OB-mitigation collision)

Declared before results (no post-hoc expand / no gate relax):
  Family: bisi-sibi-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_body=0.80ATR; body_frac=0.60; mode∈{BsBoth,BsLong,BsShort})
       H4 (TS=18; retest_max=18; same body/modes)
  Setup: Strong close-through displacement candle → body zone as BISI/SIBI → first retest WITH
         ≠ PD outer fade / CE 50%±band / OTE / VI body-gap fill / 3-candle FVG / wick LV / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

if old_doc not in out:
    raise SystemExit("header docstring missing")
out = out.replace(old_doc, new_doc, 1)

pairs = [
    (
        "from a6research.premium_discount_htf_strats_v1 import",
        "from a6research.bisi_sibi_htf_strats_v1 import",
    ),
    (
        "OUTER_FRAC,\n    EQ_BAND_LO,\n    EQ_BAND_HI,\n    MIN_RANGE_ATR,\n"
        "    RANGE_LOOKBACK_H1,\n    RANGE_LOOKBACK_H4,\n"
        "    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n    assert_premium_discount_htf_geometry,\n"
        "    register_premium_discount_htf_runners,",
        "MIN_BODY_ATR,\n    BODY_RANGE_FRAC,\n"
        "    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n    assert_bisi_sibi_htf_geometry,\n"
        "    register_bisi_sibi_htf_runners,",
    ),
    ('FAMILY = "premium-discount-htf"', 'FAMILY = "bisi-sibi-htf"'),
    ('NEXT_FAMILY = "bisi-sibi-htf"', 'NEXT_FAMILY = "mmxm-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "bisi-sibi-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "mmxm-htf"',
    ),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_premium_discount_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_bisi_sibi_htf_2026_12_10"',
    ),
    ('"runner": "premium_discount_htf"', '"runner": "bisi_sibi_htf"'),
]

for a, b in pairs:
    if a not in out:
        raise SystemExit(f"missing pair A:\n{a[:240]}")
    out = out.replace(a, b)

old_flags = "CONSEQUENT_ENCROACHMENT_EXHAUSTED = True\n"
new_flags = (
    "CONSEQUENT_ENCROACHMENT_EXHAUSTED = True\n"
    "PREMIUM_DISCOUNT_EXHAUSTED = True\n"
)
if old_flags not in out:
    raise SystemExit("CE flag missing")
out = out.replace(old_flags, new_flags, 1)

old_tf = '''TF_SPECS: List[Dict[str, Any]] = [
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

new_tf = '''TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "min_body_atr": MIN_BODY_ATR,
        "body_range_frac": BODY_RANGE_FRAC,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "min_body_atr": MIN_BODY_ATR,
        "body_range_frac": BODY_RANGE_FRAC,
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

new_build = '''        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "min_body_atr": float(_tf["min_body_atr"]),
                "body_range_frac": float(_tf["body_range_frac"]),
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
        f"{symbol}-PDHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}-LB{int(spec['range_lookback'])}"
        f"-R{float(spec['min_range_atr']):.2f}"
        f"-O{float(spec['outer_frac']):.2f}"
        f"-EQ{float(spec['eq_band_lo']):.2f}-{float(spec['eq_band_hi']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )'''

new_cell = '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-BSHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}"
        f"-B{float(spec['min_body_atr']):.2f}"
        f"-F{float(spec['body_range_frac']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )'''
if old_cell not in out:
    raise SystemExit("cell_id missing")
out = out.replace(old_cell, new_cell, 1)

# Rewrite build_books params / hypothesis block
old_params = '''                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "retest_max": int(spec["retest_max"]),
                        "range_lookback": int(spec["range_lookback"]),
                        "min_range_atr": float(spec["min_range_atr"]),
                        "outer_frac": float(spec["outer_frac"]),
                        "eq_band_lo": float(spec["eq_band_lo"]),
                        "eq_band_hi": float(spec["eq_band_hi"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} premium-discount "
                        f"retest_max={spec['retest_max']} "
                        f"range_lb={spec['range_lookback']} "
                        f"min_range={spec['min_range_atr']} "
                        f"outer={spec['outer_frac']} "
                        f"eq=[{spec['eq_band_lo']},{spec['eq_band_hi']}] "
                        f"mode={spec['mode_name']} "
                        f"dealing-range → EQ-arm → outer PD fade toward EQ "
                        f"(≠ CE 50%±band WITH / OTE 0.62–0.79 / PHL / UA / VI / LV / "
                        f"3-candle FVG / SB / disp-leg / meanrev-stat); "
                        f"clock hold≈{hold_h:.0f}h; oil_mass=0; "
                        f"≠ consequent-encroachment / poor-high-low / unfinished-auction / "
                        f"volume-imbalance / liquidity-void / power-of-three / turtle-soup / "
                        f"nwog-reclaim / ote-reclaim / silver-bullet / judas-swing / "
                        f"smt-divergence / cisd-reclaim / rejection-block / propulsion-block / "
                        f"BPR-zone / IFVG / FVG-fill-fade / inducement-raid / eqh-eql-raid / "
                        f"choch-reclaim / mss-bos / displacement-leg / breaker / OB / LSR / "
                        f"failed-BO-fade / Donchian-BO-retest / MQ-ER / meanrev-stat / "
                        f"bar-pattern / session-range-break / ORB / calendar / overnight-gap / "
                        f"W33-FAILFADE-retune / xasset-leadlag / mitigation-block"
                    ),'''

new_params = '''                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "retest_max": int(spec["retest_max"]),
                        "min_body_atr": float(spec["min_body_atr"]),
                        "body_range_frac": float(spec["body_range_frac"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} bisi-sibi "
                        f"retest_max={spec['retest_max']} "
                        f"min_body={spec['min_body_atr']} "
                        f"body_frac={spec['body_range_frac']} "
                        f"mode={spec['mode_name']} "
                        f"close-through displacement body → BISI/SIBI retest WITH "
                        f"(≠ PD outer fade / CE 50%±band / OTE 0.62–0.79 / VI body-gap fill / "
                        f"3-candle FVG / wick LV / PHL / UA / SB / disp-leg / meanrev-stat); "
                        f"clock hold≈{hold_h:.0f}h; oil_mass=0; "
                        f"≠ premium-discount / consequent-encroachment / poor-high-low / "
                        f"unfinished-auction / volume-imbalance / liquidity-void / "
                        f"power-of-three / turtle-soup / nwog-reclaim / ote-reclaim / "
                        f"silver-bullet / judas-swing / smt-divergence / cisd-reclaim / "
                        f"rejection-block / propulsion-block / BPR-zone / IFVG / "
                        f"FVG-fill-fade / inducement-raid / eqh-eql-raid / choch-reclaim / "
                        f"mss-bos / displacement-leg / breaker / OB / LSR / failed-BO-fade / "
                        f"Donchian-BO-retest / MQ-ER / meanrev-stat / bar-pattern / "
                        f"session-range-break / ORB / calendar / overnight-gap / "
                        f"W33-FAILFADE-retune / xasset-leadlag / mitigation-block"
                    ),'''
if old_params not in out:
    raise SystemExit("build_books params block missing")
out = out.replace(old_params, new_params, 1)

# Bulk renames
text_pairs = [
    ("premium_discount_htf", "bisi_sibi_htf"),
    ("PREMIUM_DISCOUNT_HTF", "BISI_SIBI_HTF"),
    ("premium-discount", "bisi-sibi"),
    ("thick_edge_premium_discount_htf", "thick_edge_bisi_sibi_htf"),
    ("THICK_EDGE_PDHTF", "THICK_EDGE_BSHTF"),
    ("THICK_EDGE_PREMIUM_DISCOUNT_HTF", "THICK_EDGE_BISI_SIBI_HTF"),
    ("PDHTF", "BSHTF"),
    ("PdBoth", "BsBoth"),
    ("PdLong", "BsLong"),
    ("PdShort", "BsShort"),
    ("assert_premium_discount_htf_geometry", "assert_bisi_sibi_htf_geometry"),
    (
        "register_premium_discount_htf_runners",
        "register_bisi_sibi_htf_runners",
    ),
    ("uses_premium_discount", "uses_bisi_sibi"),
    ("premium_discount_fill", "bisi_sibi_fill"),
]
for a, b in text_pairs:
    out = out.replace(a, b)

# Mechanism narrative leftovers
out = out.replace(
    "dealing_range_pd_outer_fade_to_eq",
    "bisi_sibi_body_imbalance_retest_with",
)
out = out.replace(
    "pd_outer_array_fade_touch",
    "bisi_sibi_body_retest_with",
)
out = out.replace(
    "Dealing range → EQ-armed → outer PD first touch FADE toward EQ",
    "Close-through displacement body → BISI/SIBI first retest WITH impulse",
)
out = out.replace(
    "PD outer=0.30 EQ[0.35,0.65]",
    "BISI/SIBI body≥0.80ATR frac≥0.60",
)
out = out.replace(
    "PD outer arrays",
    "BISI/SIBI body arrays",
)
out = out.replace(
    "premium/discount dealing-range fade",
    "BISI/SIBI buy/sell-side imbalance WITH",
)
out = out.replace(
    "Premium / Discount dealing-range HTF",
    "BISI / SIBI buy/sell-side imbalance HTF",
)
out = out.replace(
    "PD HTF: dealing range → EQ-arm → outer fade",
    "BISI/SIBI HTF: displacement body → retest WITH",
)

# Remove leftover PD geometry constant refs in scope / evidence rows
# After renames some OUTER_FRAC etc may remain — map to body knobs where needed.
out = out.replace("OUTER_FRAC", "MIN_BODY_ATR")
out = out.replace("EQ_BAND_LO", "MIN_BODY_ATR")  # temporary dual — fix below
out = out.replace("EQ_BAND_HI", "BODY_RANGE_FRAC")
out = out.replace("MIN_RANGE_ATR", "MIN_BODY_ATR")
out = out.replace("RANGE_LOOKBACK_H1", "RETEST_MAX_H1")
out = out.replace("RANGE_LOOKBACK_H4", "RETEST_MAX_H4")

# Fix duplicated MIN_BODY_ATR from EQ_BAND_LO remap in paired dicts
# Pattern: "min_body_atr" from outer + "min_body_atr" from eq_band_lo — need body_range_frac
# Scope top-level after bad remap may look like:
# "min_body_atr": MIN_BODY_ATR, "min_body_atr": MIN_BODY_ATR, "body_range_frac": BODY_RANGE_FRAC
# Clean common broken patterns.

# Evidence row field names that still use PD keys
for old_k, new_k in [
    ('"range_lookback"', '"retest_max_dup"'),  # mark then scrub
    ('"min_range_atr"', '"min_body_atr"'),
    ('"outer_frac"', '"min_body_atr"'),
    ('"eq_band_lo"', '"min_body_atr"'),
    ('"eq_band_hi"', '"body_range_frac"'),
]:
    out = out.replace(old_k, new_k)

# Scrub accidental retest_max_dup — drop those lines when they appear as leftover lookback
import re

out = re.sub(
    r'\n\s*"retest_max_dup":[^,\n]+,?',
    "",
    out,
)

# Scope leftover lookback keys from RANGE_LOOKBACK_* rename
out = re.sub(
    r'\n\s*"range_lookback_h1":[^,\n]+,?',
    "",
    out,
)
out = re.sub(
    r'\n\s*"range_lookback_h4":[^,\n]+,?',
    "",
    out,
)
# Also drop any leftover outer/eq/min_range scope keys if still present as renamed duplicates
out = re.sub(
    r'\n\s*"outer_frac":[^,\n]+,?',
    "",
    out,
)
out = re.sub(
    r'\n\s*"eq_band_lo":[^,\n]+,?',
    "",
    out,
)
out = re.sub(
    r'\n\s*"eq_band_hi":[^,\n]+,?',
    "",
    out,
)
out = re.sub(
    r'\n\s*"min_range_atr":[^,\n]+,?',
    "",
    out,
)

# Fix duplicate min_body_atr keys in same dict by converting 2nd occurrence patterns
# Common: "min_body_atr": float(spec["min_body_atr"]),\n "min_body_atr": float(spec["min_body_atr"]),
out = out.replace(
    '"min_body_atr": float(spec["min_body_atr"]),\n'
    '                        "min_body_atr": float(spec["min_body_atr"]),\n'
    '                        "body_range_frac": float(spec["body_range_frac"]),',
    '"min_body_atr": float(spec["min_body_atr"]),\n'
    '                        "body_range_frac": float(spec["body_range_frac"]),',
)
out = out.replace(
    '"min_body_atr": float(spec["min_body_atr"]),\n'
    '            "min_body_atr": float(spec["min_body_atr"]),\n'
    '            "body_range_frac": float(spec["body_range_frac"]),',
    '"min_body_atr": float(spec["min_body_atr"]),\n'
    '            "body_range_frac": float(spec["body_range_frac"]),',
)

# Scope constants block
out = out.replace(
    '"min_body_atr": MIN_BODY_ATR,\n        "min_body_atr": MIN_BODY_ATR,\n        "body_range_frac": BODY_RANGE_FRAC,',
    '"min_body_atr": MIN_BODY_ATR,\n        "body_range_frac": BODY_RANGE_FRAC,',
)

# Add PD exhausted status maps
if '"premium_discount_status"' not in out:
    needle = '"consequent_encroachment_status": "FAMILY_EXHAUSTED",'
    inject = (
        '"consequent_encroachment_status": "FAMILY_EXHAUSTED",\n'
        '        "premium_discount_status": "FAMILY_EXHAUSTED",'
    )
    if needle in out:
        out = out.replace(needle, inject, 1)

if '"no_premium_discount_restart"' not in out:
    needle = '"no_consequent_encroachment_restart": True,'
    inject = (
        '"no_consequent_encroachment_restart": True,\n'
        '            "no_premium_discount_restart": True,'
    )
    if needle in out:
        out = out.replace(needle, inject, 1)

snippet = '"premium_discount_exhausted": PREMIUM_DISCOUNT_EXHAUSTED,'
if snippet not in out:
    mark = '"consequent_encroachment_exhausted": CONSEQUENT_ENCROACHMENT_EXHAUSTED,'
    if mark in out:
        out = out.replace(mark, mark + "\n        " + snippet, 1)

for honor in [
    '"premium_discount_exhausted_honored": PREMIUM_DISCOUNT_EXHAUSTED,',
    '"not_premium_discount": True,',
    '"not_consequent_encroachment": True,',
    '"uses_bisi_sibi": True,',
    '"bisi_sibi_fill": True,',
]:
    if honor not in out:
        mark = '"consequent_encroachment_exhausted_honored": CONSEQUENT_ENCROACHMENT_EXHAUSTED,'
        if mark in out:
            out = out.replace(mark, mark + "\n            " + honor, 1)

out = out.replace(
    "consequent-encroachment-htf (FAMILY_EXHAUSTED)\"",
    "consequent-encroachment-htf (FAMILY_EXHAUSTED); premium-discount-htf (FAMILY_EXHAUSTED)\"",
)

# Next-step Chinese: exclude BISI self and include PD; next = mmxm
out = out.replace(
    "非 PoorHighLow／非 CE／非 PD＝`",
    "非 PoorHighLow／非 CE／非 PD／非 BISI＝`",
)
out = out.replace(
    "非 UnfinishedAuction／非 PoorHighLow／非 CE／非 PD＝`",
    "非 UnfinishedAuction／非 PoorHighLow／非 CE／非 PD／非 BISI＝`",
)

out = out.replace(
    "（bisi-sibi buy/sell-side imbalance；≠ PD／CE／PHL",
    "（mmxm market-maker buy/sell model；≠ BISI／PD／CE／PHL",
)
out = out.replace(
    "(bisi-sibi buy/sell-side imbalance；≠ PD／CE／PHL",
    "(mmxm market-maker buy/sell model；≠ BISI／PD／CE／PHL",
)
out = out.replace(
    "（bisi-sibi buy/sell-side imbalance 陣",
    "（mmxm market-maker buy/sell model 陣",
)

old_next_desc_markers = [
    (
        "＝`mmxm-htf`（bisi-sibi buy/sell-side imbalance",
        "＝`mmxm-htf`（mmxm market-maker buy/sell model",
    ),
    (
        "＝`mmxm-htf`（bisi-sibi",
        "＝`mmxm-htf`（mmxm",
    ),
]
for a, b in old_next_desc_markers:
    out = out.replace(a, b)

# Distance family name — keep bisi-sibi for THIS family distance strings
# (already renamed premium-discount → bisi-sibi globally — OK for this family)

# Debug leftovers before hard fail
_debug = ROOT / "_bisi_gen_debug.txt"
_lines = []
for tok in [
    "range_lookback",
    "outer_frac",
    "eq_band",
    "OUTER_FRAC",
    "EQ_BAND",
    "min_range_atr",
    "premium_discount_htf_strats",
    'FAMILY = "premium-discount-htf"',
    "PdBoth",
    'NEXT_FAMILY = "bisi-sibi-htf"',
]:
    hits = [f"{i}:{l}" for i, l in enumerate(out.splitlines(), 1) if tok in l]
    if hits:
        _lines.append(f"== {tok} ==")
        _lines.extend(hits[:30])
_debug.write_text("\n".join(_lines) if _lines else "clean", encoding="utf-8")

bad = []
if "from a6research.premium_discount_htf_strats_v1" in out:
    bad.append("still imports PD strats")
if 'FAMILY = "premium-discount-htf"' in out:
    bad.append("FAMILY still PD")
if "register_premium_discount_htf_runners" in out:
    bad.append("still registers PD")
if "assert_premium_discount_htf_geometry" in out:
    bad.append("still asserts PD")
if "thick_edge_premium_discount_htf_2026_12_10" in out:
    bad.append("OUT_DIR still PD")
if "PdBoth" in out or "PdLong" in out or "PdShort" in out:
    bad.append("Pd mode names leftover")
if 'NEXT_FAMILY = "bisi-sibi-htf"' in out:
    bad.append("NEXT_FAMILY still self")
if "OUTER_FRAC" in out or "EQ_BAND_LO" in out or "EQ_BAND_HI" in out:
    bad.append("PD geometry constants leftover")
if "range_lookback" in out or "outer_frac" in out or "eq_band" in out:
    bad.append("PD param keys leftover")
if bad:
    raise SystemExit("leftover active PD refs: " + "; ".join(bad) + f" (see {_debug})")

for need in [
    "MIN_BODY_ATR",
    "BODY_RANGE_FRAC",
    "assert_bisi_sibi_htf_geometry",
    "register_bisi_sibi_htf_runners",
    "PREMIUM_DISCOUNT_EXHAUSTED",
    "mmxm-htf",
    "BsBoth",
]:
    if need not in out:
        raise SystemExit(f"missing required token: {need}")

dst = ROOT / "bisi_sibi_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print(f"wrote {dst} ({len(out)} chars)")

cli = '''"""CLI: thick-edge BISI / SIBI buy/sell-side imbalance IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.bisi_sibi_htf_v1 import main  # noqa: E402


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
                "premium_discount_exhausted": summary.get("premium_discount_exhausted"),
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
cli_path = ROOT / "scripts" / "run_bisi_sibi_htf_v1.py"
cli_path.write_text(cli, encoding="utf-8")
print(f"wrote {cli_path}")
