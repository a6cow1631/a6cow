"""One-shot generator: adapt ote_reclaim_htf_v1.py → consequent_encroachment_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "ote_reclaim_htf_v1.py").read_text(encoding="utf-8")
phl = (ROOT / "poor_high_low_htf_v1.py").read_text(encoding="utf-8")
out = src

old_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet variants

Declared before results (no post-hoc expand / no gate relax):
  Family: ote-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; leg_lookback=24; OTE fib 0.62–0.79; mode∈{OteBoth,OteLong,OteShort})
       H4 (TS=18; retest_max=18; leg_lookback=12; same OTE/modes)
  Setup: Completed impulse leg → OTE fib [0.62,0.79] first touch WITH impulse continuation
         ≠ SB killzone-FVG / disp-leg reclaim / FVG-fill / IFVG / Judas / SMT / CISD / RB
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

new_doc = '''"""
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

if old_doc not in out:
    raise SystemExit("header docstring missing")
out = out.replace(old_doc, new_doc, 1)

# Import / constants block
pairs = [
    (
        "from a6research.ote_reclaim_htf_strats_v1 import",
        "from a6research.consequent_encroachment_htf_strats_v1 import",
    ),
    (
        "OTE_FIB_LO,\n    OTE_FIB_HI,\n    MIN_LEG_ATR,\n    LEG_LOOKBACK_H1,\n"
        "    LEG_LOOKBACK_H4,\n    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n    assert_ote_reclaim_htf_geometry,\n"
        "    register_ote_reclaim_htf_runners,",
        "CE_FIB,\n    CE_BAND_FRAC,\n    MIN_LEG_ATR,\n    LEG_LOOKBACK_H1,\n"
        "    LEG_LOOKBACK_H4,\n    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n    assert_consequent_encroachment_htf_geometry,\n"
        "    register_consequent_encroachment_htf_runners,",
    ),
    ('FAMILY = "ote-reclaim-htf"', 'FAMILY = "consequent-encroachment-htf"'),
    ('NEXT_FAMILY = "nwog-reclaim-htf"', 'NEXT_FAMILY = "premium-discount-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "nwog-reclaim-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "premium-discount-htf"',
    ),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_ote_reclaim_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_consequent_encroachment_htf_2026_12_10"',
    ),
    ('"ote_fib_lo": OTE_FIB_LO,', '"ce_fib": CE_FIB,'),
    ('"ote_fib_hi": OTE_FIB_HI,', '"ce_band_frac": CE_BAND_FRAC,'),
    ('"ote_fib_lo": float(_tf["ote_fib_lo"]),', '"ce_fib": float(_tf["ce_fib"]),'),
    (
        '"ote_fib_hi": float(_tf["ote_fib_hi"]),',
        '"ce_band_frac": float(_tf["ce_band_frac"]),',
    ),
    (
        'f"{symbol}-OTEHTF-{spec[\'tf\']}"\n'
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-RT{int(spec[\'retest_max\'])}-LB{int(spec[\'leg_lookback\'])}"\n'
        '        f"-L{float(spec[\'min_leg_atr\']):.2f}"\n'
        '        f"-F{float(spec[\'ote_fib_lo\']):.2f}-{float(spec[\'ote_fib_hi\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        'f"{symbol}-CEHTF-{spec[\'tf\']}"\n'
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-RT{int(spec[\'retest_max\'])}-LB{int(spec[\'leg_lookback\'])}"\n'
        '        f"-L{float(spec[\'min_leg_atr\']):.2f}"\n'
        '        f"-CE{float(spec[\'ce_fib\']):.2f}B{float(spec[\'ce_band_frac\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
    ),
    ('"runner": "ote_reclaim_htf"', '"runner": "consequent_encroachment_htf"'),
]

for a, b in pairs:
    if a not in out:
        raise SystemExit(f"missing pair A:\n{a[:240]}")
    out = out.replace(a, b)

# Inject exhausted flags after SILVER_BULLET (OTE source stops early)
old_flags = "SILVER_BULLET_EXHAUSTED = True\n"
new_flags = (
    "SILVER_BULLET_EXHAUSTED = True\n"
    "OTE_EXHAUSTED = True\n"
    "NWOG_EXHAUSTED = True\n"
    "TURTLE_SOUP_EXHAUSTED = True\n"
    "POWER_OF_THREE_EXHAUSTED = True\n"
    "LIQUIDITY_VOID_EXHAUSTED = True\n"
    "VOLUME_IMBALANCE_PASS_BELOW = True\n"
    "UNFINISHED_AUCTION_PASS_BELOW = True\n"
    "POOR_HIGH_LOW_EXHAUSTED = True\n"
)
if old_flags not in out:
    raise SystemExit("SILVER_BULLET flag missing")
# Only first occurrence (module-level)
out = out.replace(old_flags, new_flags, 1)

# Hypothesis / books params
old_h = (
    "f\"{symbol} {spec['tf']} ote-reclaim \"\n"
    "                        f\"retest_max={spec['retest_max']} \"\n"
    "                        f\"leg_lookback={spec['leg_lookback']} \"\n"
    "                        f\"min_leg={spec['min_leg_atr']} \"\n"
    "                        f\"ote={spec['ote_fib_lo']}-{spec['ote_fib_hi']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
)
# Find actual hypothesis in OTE file
import re

m = re.search(
    r'("hypothesis": \(\s*)(f\"\{symbol\}.*?mitigation-block\"\s*)\)',
    out,
    flags=re.S,
)
if not m:
    # try without mitigation-block
    m = re.search(
        r'("hypothesis": \(\s*)(f\"\{symbol\}.*?)(\s*\),)',
        out,
        flags=re.S,
    )
    if not m:
        raise SystemExit("hypothesis block not found")

# Build new hypothesis from known OTE structure by reading current after partial replace
# Safer: locate params block and rewrite ote_fib keys first
out = out.replace('"ote_fib_lo": float(spec["ote_fib_lo"]),', '"ce_fib": float(spec["ce_fib"]),')
out = out.replace(
    '"ote_fib_hi": float(spec["ote_fib_hi"]),',
    '"ce_band_frac": float(spec["ce_band_frac"]),',
)
out = out.replace(
    '"ote_fib_lo": float(spec.get("ote_fib_lo") or OTE_FIB_LO)',
    '"ce_fib": float(spec.get("ce_fib") or CE_FIB)',
)

# Replace remaining ote_fib references in params/evidence
out = out.replace("ote_fib_lo", "ce_fib")
out = out.replace("ote_fib_hi", "ce_band_frac")
# Undo accidental OTE_FIB_LO/HI leftovers in imports already handled
if "OTE_FIB" in out:
    # may remain in comments — scrub
    out = out.replace("OTE_FIB_LO", "CE_FIB")
    out = out.replace("OTE_FIB_HI", "CE_BAND_FRAC")

# String content replacements
text_pairs = [
    ("ote-reclaim", "consequent-encroachment"),
    ("ote_reclaim_htf", "consequent_encroachment_htf"),
    ("OTE_RECLAIM_HTF", "CONSEQUENT_ENCROACHMENT_HTF"),
    ("OTEHTF", "CEHTF"),
    ("OteBoth", "CeBoth"),
    ("OteLong", "CeLong"),
    ("OteShort", "CeShort"),
    ("assert_ote_reclaim_htf_geometry", "assert_consequent_encroachment_htf_geometry"),
    (
        "register_ote_reclaim_htf_runners",
        "register_consequent_encroachment_htf_runners",
    ),
    ("thick_edge_ote_reclaim_htf", "thick_edge_consequent_encroachment_htf"),
    ("THICK_EDGE_OTE_RECLAIM_HTF", "THICK_EDGE_CONSEQUENT_ENCROACHMENT_HTF"),
    ("THICK_EDGE_OTEHTF", "THICK_EDGE_CEHTF"),
    ("H-OTEHTF-", "H-CEHTF-"),
    ("uses_ote_reclaim", "uses_consequent_encroachment"),
    ("ote_reclaim_fill", "consequent_encroachment_fill"),
    ("not_ote_reclaim", "not_ote_reclaim"),  # keep as True distinction
]

for a, b in text_pairs:
    out = out.replace(a, b)

# Fix double-renames that broke intended keepers
out = out.replace(
    "not_consequent_encroachment",
    "not_ote_reclaim",
)  # if any accidental

# Mechanism / titles specific
out = out.replace(
    "Completed impulse leg → OTE fib [0.62,0.79] first touch WITH impulse continuation",
    "Completed impulse leg → CE 50%±band first touch WITH impulse continuation",
)
out = out.replace(
    "OTE fib 0.62–0.79",
    "CE 50%±0.05 band",
)
out = out.replace(
    "OTE fib",
    "CE 50%",
)
out = out.replace(
    "deep fib pullback",
    "50% equilibrium encroachment",
)

# Evidence entry_rule
out = out.replace(
    "impulse_leg_ote_fib_retest_with_impulse",
    "impulse_leg_ce_50pct_retest_with_impulse",
)
out = out.replace(
    "ote_zone_touch_with_impulse",
    "ce_zone_touch_with_impulse",
)

# Next-step narrative: replace nwog with premium-discount
out = out.replace("nwog-reclaim-htf", "premium-discount-htf")
out = out.replace("nwog-reclaim", "premium-discount")
out = out.replace("（nwog", "（premium-discount")
out = out.replace("(nwog", "(premium-discount")

# Expand exhausted context / flags in scope from PHL patterns
# After silver_bullet_status, inject later statuses if missing
if '"ote_status"' not in out and '"ote_exhausted"' not in out.lower():
    needle = '"silver_bullet_status": "FAMILY_EXHAUSTED",'
    inject = (
        '"silver_bullet_status": "FAMILY_EXHAUSTED",\n'
        '        "ote_status": "FAMILY_EXHAUSTED",\n'
        '        "nwog_status": "FAMILY_EXHAUSTED",\n'
        '        "turtle_soup_status": "FAMILY_EXHAUSTED",\n'
        '        "power_of_three_status": "FAMILY_EXHAUSTED",\n'
        '        "liquidity_void_status": "FAMILY_EXHAUSTED",\n'
        '        "volume_imbalance_status": "PASS_BELOW_0P61",\n'
        '        "unfinished_auction_status": "PASS_BELOW_0P61",\n'
        '        "poor_high_low_status": "FAMILY_EXHAUSTED",'
    )
    if needle in out:
        out = out.replace(needle, inject, 1)

# no_*_restart flags
if '"no_ote_restart"' not in out:
    needle = '"no_silver_bullet_restart": True,'
    inject = (
        '"no_silver_bullet_restart": True,\n'
        '            "no_ote_restart": True,\n'
        '            "no_nwog_restart": True,\n'
        '            "no_turtle_soup_restart": True,\n'
        '            "no_power_of_three_restart": True,\n'
        '            "no_liquidity_void_restart": True,\n'
        '            "no_volume_imbalance_restart": True,\n'
        '            "no_unfinished_auction_restart": True,\n'
        '            "no_poor_high_low_restart": True,'
    )
    if needle in out:
        out = out.replace(needle, inject, 1)

# Summary keys — pull from PHL if OTE summary lacks them
for key_flag in [
    ("ote_exhausted", "OTE_EXHAUSTED"),
    ("nwog_exhausted", "NWOG_EXHAUSTED"),
    ("turtle_soup_exhausted", "TURTLE_SOUP_EXHAUSTED"),
    ("power_of_three_exhausted", "POWER_OF_THREE_EXHAUSTED"),
    ("liquidity_void_exhausted", "LIQUIDITY_VOID_EXHAUSTED"),
    ("volume_imbalance_pass_below", "VOLUME_IMBALANCE_PASS_BELOW"),
    ("unfinished_auction_pass_below", "UNFINISHED_AUCTION_PASS_BELOW"),
    ("poor_high_low_exhausted", "POOR_HIGH_LOW_EXHAUSTED"),
]:
    k, const = key_flag
    snippet = f'"{k}": {const},'
    if snippet not in out and f'"{k}":' not in out:
        # insert after silver_bullet_exhausted in summary dict
        mark = '"silver_bullet_exhausted": SILVER_BULLET_EXHAUSTED,'
        if mark in out:
            out = out.replace(mark, mark + "\n        " + snippet, 1)

# Evidence honor flags
for honor in [
    ('"ote_exhausted_honored": OTE_EXHAUSTED,', True),
    ('"nwog_exhausted_honored": NWOG_EXHAUSTED,', True),
    ('"turtle_soup_exhausted_honored": TURTLE_SOUP_EXHAUSTED,', True),
    ('"power_of_three_exhausted_honored": POWER_OF_THREE_EXHAUSTED,', True),
    ('"liquidity_void_exhausted_honored": LIQUIDITY_VOID_EXHAUSTED,', True),
    ('"volume_imbalance_pass_below_honored": VOLUME_IMBALANCE_PASS_BELOW,', True),
    ('"unfinished_auction_pass_below_honored": UNFINISHED_AUCTION_PASS_BELOW,', True),
    ('"poor_high_low_exhausted_honored": POOR_HIGH_LOW_EXHAUSTED,', True),
    ('"not_poor_high_low": True,', True),
    ('"not_unfinished_auction": True,', True),
    ('"not_volume_imbalance": True,', True),
    ('"not_liquidity_void": True,', True),
    ('"not_power_of_three": True,', True),
    ('"not_turtle_soup": True,', True),
    ('"not_nwog_reclaim": True,', True),
    ('"not_ote_reclaim": True,', True),
    ('"uses_consequent_encroachment": True,', True),
    ('"consequent_encroachment_fill": True,', True),
]:
    if honor[0] not in out:
        mark = '"silver_bullet_exhausted_honored": SILVER_BULLET_EXHAUSTED,'
        if mark in out:
            out = out.replace(mark, mark + "\n            " + honor[0], 1)

# Next-step Chinese strings — ensure PHL/UA/VI listed and premium-discount named
out = out.replace(
    "非 SilverBullet＝`",
    "非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／"
    "非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction／非 PoorHighLow＝`",
)
# Avoid double-injection
while "非 OTE／非 OTE" in out:
    out = out.replace("非 OTE／非 OTE", "非 OTE")

# Specific next-family blurbs
for old_blurb, new_blurb in [
    (
        "（premium-discount；≠ SB／Judas",
        "（premium-discount dealing-range；≠ CE／PHL／UA／VI／LV／OTE／SB／Judas",
    ),
    (
        "(premium-discount；≠ SB／Judas",
        "(premium-discount dealing-range；≠ CE／PHL／UA／VI／LV／OTE／SB／Judas",
    ),
]:
    if old_blurb in out:
        out = out.replace(old_blurb, new_blurb)

# Family name in distance_zh
out = out.replace("厚邊族 ote-reclaim-htf", "厚邊族 consequent-encroachment-htf")
out = out.replace("厚邊族 consequent-encroachment-htf", "厚邊族 consequent-encroachment-htf")

# Scope mechanism string
out = out.replace(
    "OTE reclaim HTF: completed impulse leg → fib",
    "CE HTF: completed impulse leg → 50%±band",
)
out = out.replace(
    'f"(fib [{OTE_FIB_LO},{OTE_FIB_HI}] of leg) "',
    'f"(CE {CE_FIB}±{CE_BAND_FRAC} of leg) "',
)
# After renames CE_FIB may already be in mechanism — also handle original form
out = out.replace(
    'f"(fib [{CE_FIB},{CE_BAND_FRAC}] of leg) "',
    'f"(CE {CE_FIB}±{CE_BAND_FRAC} of leg) "',
)

# Exhausted context append
if "poor-high-low-htf" not in out.split("exhausted_context")[1][:2500] if "exhausted_context" in out else True:
    out = out.replace(
        'silver-bullet-htf (FAMILY_EXHAUSTED)"',
        'silver-bullet-htf (FAMILY_EXHAUSTED); ote-reclaim-htf (FAMILY_EXHAUSTED); '
        'nwog-reclaim-htf (FAMILY_EXHAUSTED); turtle-soup-htf (FAMILY_EXHAUSTED); '
        'power-of-three-htf (FAMILY_EXHAUSTED); liquidity-void-htf (FAMILY_EXHAUSTED); '
        'volume-imbalance-htf (PASS_BELOW_0P61); unfinished-auction-htf (PASS_BELOW_0P61); '
        'poor-high-low-htf (FAMILY_EXHAUSTED)"',
    )

# Title
out = out.replace(
    "Optimal Trade Entry (OTE) reclaim HTF",
    "Consequent Encroachment (CE 50%) HTF",
)
out = out.replace(
    "OTE fib reclaim HTF",
    "Consequent Encroachment (CE 50%) HTF",
)

# Params in build_books — ensure ce keys in params dict
out = out.replace(
    '"ote_fib_lo": float(spec["ce_fib"]),',
    '"ce_fib": float(spec["ce_fib"]),',
)
out = out.replace(
    '"ote_fib_hi": float(spec["ce_band_frac"]),',
    '"ce_band_frac": float(spec["ce_band_frac"]),',
)

# Leftover checks
bad = []
if "from a6research.ote_reclaim_htf_strats_v1" in out:
    bad.append("still imports OTE strats")
if 'FAMILY = "ote-reclaim-htf"' in out:
    bad.append("FAMILY still OTE")
if "register_ote_reclaim_htf_runners" in out:
    bad.append("still registers OTE")
if "assert_ote_reclaim_htf_geometry" in out:
    bad.append("still asserts OTE")
if "thick_edge_ote_reclaim_htf_2026_12_10" in out:
    bad.append("OUT_DIR still OTE")
if "OTE_FIB_LO" in out or "OTE_FIB_HI" in out:
    bad.append("OTE_FIB leftover")
if "OteBoth" in out or "OteLong" in out or "OteShort" in out:
    bad.append("Ote mode names leftover")
if bad:
    raise SystemExit("leftover active OTE refs: " + "; ".join(bad))

# Sanity: required CE symbols present
for need in [
    "CE_FIB",
    "CE_BAND_FRAC",
    "assert_consequent_encroachment_htf_geometry",
    "register_consequent_encroachment_htf_runners",
    "POOR_HIGH_LOW_EXHAUSTED",
    "premium-discount-htf",
    "CeBoth",
]:
    if need not in out:
        raise SystemExit(f"missing required token: {need}")

dst = ROOT / "consequent_encroachment_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print(f"wrote {dst} ({len(out)} chars)")

cli = '''"""CLI: thick-edge Consequent Encroachment (CE 50%) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.consequent_encroachment_htf_v1 import main  # noqa: E402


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
cli_path = ROOT / "scripts" / "run_consequent_encroachment_htf_v1.py"
cli_path.write_text(cli, encoding="utf-8")
print(f"wrote {cli_path}")
