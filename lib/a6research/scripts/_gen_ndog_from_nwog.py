"""One-shot generator: adapt nwog_reclaim_htf_v1.py → ndog_reclaim_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "nwog_reclaim_htf_v1.py").read_text(encoding="utf-8")
out = src

old_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE variants

Declared before results (no post-hoc expand / no gate relax):
  Family: nwog-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_gap=0.50·ATR; mode∈{NwogBoth,NwogLong,NwogShort})
       H4 (TS=18; retest_max=18; min_gap=0.50·ATR; same modes)
  Setup: Weekend NWOG (≥48h hole) → arm gap zone → retest_max first touch WITH reclaim fill
         ≠ overnight immediate same-sign / OTE fib / SB / Judas / SMT / CISD / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; … IPDA 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG /
    TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance / UnfinishedAuction /
    PoorHighLow / CE / PD / BISI / MMXM / IPDA variants

Declared before results (no post-hoc expand / no gate relax):
  Family: ndog-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_gap=0.50·ATR; mode∈{NdogBoth,NdogLong,NdogShort})
       H4 (TS=18; retest_max=18; min_gap=0.50·ATR; same modes)
  Setup: Overnight day hole (6h≤Δt<48h) → arm NDOG zone → retest_max first touch WITH reclaim
         ≠ weekend NWOG / overnight immediate same-sign / IPDA data H/L / MMXM / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''
if old_doc not in out:
    raise SystemExit("header docstring missing")
out = out.replace(old_doc, new_doc, 1)

pairs = [
    (
        "from a6research.nwog_reclaim_htf_strats_v1 import",
        "from a6research.ndog_reclaim_htf_strats_v1 import",
    ),
    ("assert_nwog_reclaim_htf_geometry", "assert_ndog_reclaim_htf_geometry"),
    ("register_nwog_reclaim_htf_runners", "register_ndog_reclaim_htf_runners"),
    ('FAMILY = "nwog-reclaim-htf"', 'FAMILY = "ndog-reclaim-htf"'),
    ('NEXT_FAMILY = "turtle-soup-htf"', 'NEXT_FAMILY = "nmog-reclaim-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "turtle-soup-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "nmog-reclaim-htf"',
    ),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_nwog_reclaim_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_ndog_reclaim_htf_2026_12_10"',
    ),
    ('f"{symbol}-NWOGHTF-{spec[\'tf\']}"', 'f"{symbol}-NDOGHTF-{spec[\'tf\']}"'),
    ('"runner": "nwog_reclaim_htf"', '"runner": "ndog_reclaim_htf"'),
    ('"kind": "NWOG_RECLAIM_HTF_COARSE_WF"', '"kind": "NDOG_RECLAIM_HTF_COARSE_WF"'),
    (
        '"entry_rule": "weekend_nwog_zone_touch_with_reclaim_fill"',
        '"entry_rule": "overnight_ndog_zone_touch_with_reclaim_fill"',
    ),
    ('"wave": "THICK_EDGE_NWOG_RECLAIM_HTF"', '"wave": "THICK_EDGE_NDOG_RECLAIM_HTF"'),
    (
        '"uses_nwog_reclaim": True',
        '"uses_ndog_reclaim": True,\n            "not_nwog_weekend": True',
    ),
    ('"nwog_reclaim_continuation": True', '"ndog_reclaim_continuation": True'),
    (
        '"source": "nwog_reclaim_htf_resample_wf"',
        '"source": "ndog_reclaim_htf_resample_wf"',
    ),
    ('"seal": "THICK_EDGE_NWOG_RECLAIM_HTF"', '"seal": "THICK_EDGE_NDOG_RECLAIM_HTF"'),
    (
        '"title": "thick-edge candidate: ICT New Week Opening Gap reclaim HTF"',
        '"title": "thick-edge candidate: ICT New Day Opening Gap reclaim HTF"',
    ),
    ("THICK_EDGE_NWOGHTF", "THICK_EDGE_NDOGHTF"),
    ("H-NWOGHTF-", "H-NDOGHTF-"),
    ("thick-edge-nwog-reclaim-htf", "thick-edge-ndog-reclaim-htf"),
    ("thick_edge_nwog_reclaim_htf_", "thick_edge_ndog_reclaim_htf_"),
    ("厚邊族 nwog-reclaim-htf", "厚邊族 ndog-reclaim-htf"),
]
for a, b in pairs:
    if a not in out:
        raise SystemExit(f"missing pair A:\n{a[:160]}")
    out = out.replace(a, b)

old_flags = "OTE_EXHAUSTED = True\n"
new_flags = """OTE_EXHAUSTED = True
NWOG_EXHAUSTED = True
TURTLE_SOUP_EXHAUSTED = True
POWER_OF_THREE_EXHAUSTED = True
LIQUIDITY_VOID_EXHAUSTED = True
VOLUME_IMBALANCE_PASS_BELOW = True
UNFINISHED_AUCTION_PASS_BELOW = True
POOR_HIGH_LOW_EXHAUSTED = True
CONSEQUENT_ENCROACHMENT_EXHAUSTED = True
PREMIUM_DISCOUNT_EXHAUSTED = True
BISI_SIBI_EXHAUSTED = True
MMXM_EXHAUSTED = True
IPDA_EXHAUSTED = True
"""
if old_flags not in out:
    raise SystemExit("OTE_EXHAUSTED missing")
out = out.replace(old_flags, new_flags, 1)

old_h = (
    "f\"{symbol} {spec['tf']} nwog-reclaim \"\n"
    "                        f\"retest_max={spec['retest_max']} \"\n"
    "                        f\"min_gap={spec['min_gap_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"weekend-NWOG → zone touch WITH reclaim fill \"\n"
    "                        f\"(≠ overnight immediate same-sign / OTE fib / SB); \"\n"
    "                        f\"clock hold≈{hold_h:.0f}h; oil_mass=0; \"\n"
    "                        f\"≠ ote-reclaim / silver-bullet / judas-swing / smt-divergence / \"\n"
    "                        f\"cisd-reclaim / rejection-block / propulsion-block / BPR-zone / \"\n"
    "                        f\"IFVG / FVG-fill-fade / inducement-raid / eqh-eql-raid / \"\n"
    "                        f\"choch-reclaim / mss-bos / displacement-leg / breaker / OB / \"\n"
    "                        f\"LSR / failed-BO-fade / Donchian-BO-retest / MQ-ER / \"\n"
    "                        f\"meanrev-stat / bar-pattern / session-range-break / ORB / \"\n"
    "                        f\"calendar / overnight-gap-continuation / W33-FAILFADE / leadlag\""
)
new_h = (
    "f\"{symbol} {spec['tf']} ndog-reclaim \"\n"
    "                        f\"retest_max={spec['retest_max']} \"\n"
    "                        f\"min_gap={spec['min_gap_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"overnight-NDOG (6h≤Δt<48h) → zone touch WITH reclaim fill \"\n"
    "                        f\"(≠ weekend NWOG / overnight immediate same-sign / IPDA); \"\n"
    "                        f\"clock hold≈{hold_h:.0f}h; oil_mass=0; \"\n"
    "                        f\"≠ ipda-data / mmxm / bisi-sibi / premium-discount / CE / \"\n"
    "                        f\"poor-high-low / unfinished-auction / volume-imbalance / \"\n"
    "                        f\"liquidity-void / power-of-three / turtle-soup / nwog-reclaim / \"\n"
    "                        f\"ote-reclaim / silver-bullet / judas-swing / smt-divergence / \"\n"
    "                        f\"cisd-reclaim / rejection-block / propulsion-block / BPR-zone / \"\n"
    "                        f\"IFVG / FVG-fill-fade / inducement-raid / eqh-eql-raid / \"\n"
    "                        f\"choch-reclaim / mss-bos / displacement-leg / breaker / OB / \"\n"
    "                        f\"LSR / failed-BO-fade / Donchian-BO-retest / MQ-ER / \"\n"
    "                        f\"meanrev-stat / bar-pattern / session-range-break / ORB / \"\n"
    "                        f\"calendar / overnight-gap-continuation / W33-FAILFADE / leadlag\""
)
if old_h not in out:
    raise SystemExit("hypothesis missing")
out = out.replace(old_h, new_h, 1)

old_mech = (
    '"NWOG reclaim HTF: weekend hole ≥48h; "\n'
    '            f"|gap|≥{MIN_GAP_ATR}·ATR → arm zone [fri_close, mon_open] "\n'
    '            "→ within retest_max first touch WITH reclaim fill (toward Friday close); "\n'
    '            "mode∈{NwogBoth,NwogLong,NwogShort}; invalidate if gap fully filled; "\n'
    '            "≠ overnight immediate same-sign; ≠ OTE fib; ≠ Silver Bullet; "\n'
    '            "≠ Judas/SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
    '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"'
)
new_mech = (
    '"NDOG reclaim HTF: overnight day hole 6h≤Δt<48h; "\n'
    '            f"|gap|≥{MIN_GAP_ATR}·ATR → arm zone [prev_close, day_open] "\n'
    '            "→ within retest_max first touch WITH reclaim fill (toward prior close); "\n'
    '            "mode∈{NdogBoth,NdogLong,NdogShort}; invalidate if gap fully filled; "\n'
    '            "≠ weekend NWOG; ≠ overnight immediate same-sign; ≠ IPDA data H/L; "\n'
    '            "≠ MMXM/BISI/PD/CE/OTE/PHL/UA/VI/LV/AMD/TurtleSoup/SB/Judas/"\n'
    '            "SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
    '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"'
)
if old_mech not in out:
    raise SystemExit("mechanism missing")
out = out.replace(old_mech, new_mech, 1)

needle = 'ote-reclaim-htf (FAMILY_EXHAUSTED)"'
repl = (
    "ote-reclaim-htf (FAMILY_EXHAUSTED); nwog-reclaim-htf (FAMILY_EXHAUSTED); "
    "turtle-soup-htf (FAMILY_EXHAUSTED); power-of-three-htf (FAMILY_EXHAUSTED); "
    "liquidity-void-htf (FAMILY_EXHAUSTED); volume-imbalance-htf (PASS_BELOW_0P61); "
    "unfinished-auction-htf (PASS_BELOW_0P61); poor-high-low-htf (FAMILY_EXHAUSTED); "
    "consequent-encroachment-htf (FAMILY_EXHAUSTED); premium-discount-htf (FAMILY_EXHAUSTED); "
    "bisi-sibi-htf (FAMILY_EXHAUSTED); mmxm-htf (FAMILY_EXHAUSTED); "
    'ipda-data-htf (FAMILY_EXHAUSTED)"'
)
if needle not in out:
    raise SystemExit("exhausted_context needle missing")
out = out.replace(needle, repl, 1)

out = out.replace(
    "下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG＝`",
    "下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction／非 PoorHighLow／非 CE／非 PD／非 BISI／非 MMXM／非 IPDA／非 NDOG＝`",
)

out = out.replace(
    "（turtle-soup 假突破回收；≠ NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／\n"
    "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\n"
    "            \"LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆／超短；\n"
    "            \"oil_mass=0）；唔放寬閘；唔開暫停系變體。\"",
    "（nmog New Month Opening Gap reclaim；≠ NDOG day／≠ NWOG weekend／≠ IPDA／≠ MMXM／≠ overnight 即跟／≠ TurtleSoup／≠ OTE／≠ PHL／≠ UA／≠ VI／≠ LV／≠ SB／≠ Judas／SMT／CISD／RB／PB／BPR／IFVG／\n"
    "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\n"
    "            \"LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆／超短；\n"
    "            \"oil_mass=0）；唔放寬閘；唔開暫停系變體。\"",
)
out = out.replace(
    "（turtle-soup 假突破回收；≠ NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／\n"
    "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\n"
    "            \"LSR／failed-BO／BO-retest／Kaufman ER／meanrev-stat／bar-range／\n"
    "            \"session-range／日曆／超短；中低頻；oil_mass=0）。\n"
    "            \"日曆系維持 `THICK_EDGE_CALENDAR_PAUSE`；\n"
    "            \"session-range 維持 `SESSION_RANGE_PAUSE`；\n"
    "            \"bar-pattern 維持 `BAR_PATTERN_PAUSE`；\n"
    "            \"meanrev-stat 維持 `MEANREV_STAT_PAUSE`；\n"
    "            \"MQ／BO-retest／FBF／LSR／CISD／Judas／OTE 維持 `FAMILY_EXHAUSTED`；SMT PASS_BELOW 維持；\n"
    "            \"唔假槓桿；唔放寬閘；唔問用戶。\"",
    "（nmog New Month Opening Gap reclaim；≠ NDOG day／≠ NWOG weekend／≠ IPDA／≠ MMXM／≠ overnight 即跟／≠ TurtleSoup／≠ OTE／≠ PHL／≠ UA／≠ VI／≠ LV／≠ SB／≠ Judas／SMT／CISD／RB／PB／BPR／IFVG／\n"
    "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\n"
    "            \"LSR／failed-BO／BO-retest／Kaufman ER／meanrev-stat／bar-range／\n"
    "            \"session-range／日曆／超短；中低頻；oil_mass=0）。\n"
    "            \"日曆系維持 `THICK_EDGE_CALENDAR_PAUSE`；\n"
    "            \"session-range 維持 `SESSION_RANGE_PAUSE`；\n"
    "            \"bar-pattern 維持 `BAR_PATTERN_PAUSE`；\n"
    "            \"meanrev-stat 維持 `MEANREV_STAT_PAUSE`；\n"
    "            \"MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid／PoorHighLow／CE／PD／BISI／MMXM／IPDA 維持 `FAMILY_EXHAUSTED`；SMT／VI／UA PASS_BELOW 維持；\n"
    "            \"唔假槓桿；唔放寬閘；唔問用戶。\"",
)

old_ote_status = '"ote_status": "FAMILY_EXHAUSTED",\n'
new_ote_status = '''"ote_status": "FAMILY_EXHAUSTED",
        "nwog_status": "FAMILY_EXHAUSTED",
        "turtle_soup_status": "FAMILY_EXHAUSTED",
        "power_of_three_status": "FAMILY_EXHAUSTED",
        "liquidity_void_status": "FAMILY_EXHAUSTED",
        "volume_imbalance_status": "PASS_BELOW_0P61",
        "unfinished_auction_status": "PASS_BELOW_0P61",
        "poor_high_low_status": "FAMILY_EXHAUSTED",
        "consequent_encroachment_status": "FAMILY_EXHAUSTED",
        "premium_discount_status": "FAMILY_EXHAUSTED",
        "bisi_sibi_status": "FAMILY_EXHAUSTED",
        "mmxm_status": "FAMILY_EXHAUSTED",
        "ipda_status": "FAMILY_EXHAUSTED",
'''
if old_ote_status not in out:
    raise SystemExit("ote_status missing")
out = out.replace(old_ote_status, new_ote_status, 1)

old_no_ote = '"no_ote_restart": True,\n'
new_no_ote = '''"no_ote_restart": True,
            "no_nwog_restart": True,
            "no_turtle_soup_restart": True,
            "no_power_of_three_restart": True,
            "no_liquidity_void_restart": True,
            "no_volume_imbalance_restart": True,
            "no_unfinished_auction_restart": True,
            "no_poor_high_low_restart": True,
            "no_ce_restart": True,
            "no_pd_restart": True,
            "no_bisi_restart": True,
            "no_mmxm_restart": True,
            "no_ipda_restart": True,
'''
if out.count(old_no_ote) < 1:
    raise SystemExit("no_ote_restart missing")
out = out.replace(old_no_ote, new_no_ote)

old_sum_ote = '"ote_exhausted": OTE_EXHAUSTED,\n'
new_sum_ote = '''"ote_exhausted": OTE_EXHAUSTED,
        "nwog_exhausted": NWOG_EXHAUSTED,
        "turtle_soup_exhausted": TURTLE_SOUP_EXHAUSTED,
        "power_of_three_exhausted": POWER_OF_THREE_EXHAUSTED,
        "liquidity_void_exhausted": LIQUIDITY_VOID_EXHAUSTED,
        "volume_imbalance_pass_below": VOLUME_IMBALANCE_PASS_BELOW,
        "unfinished_auction_pass_below": UNFINISHED_AUCTION_PASS_BELOW,
        "poor_high_low_exhausted": POOR_HIGH_LOW_EXHAUSTED,
        "consequent_encroachment_exhausted": CONSEQUENT_ENCROACHMENT_EXHAUSTED,
        "premium_discount_exhausted": PREMIUM_DISCOUNT_EXHAUSTED,
        "bisi_sibi_exhausted": BISI_SIBI_EXHAUSTED,
        "mmxm_exhausted": MMXM_EXHAUSTED,
        "ipda_exhausted": IPDA_EXHAUSTED,
'''
if out.count(old_sum_ote) < 2:
    raise SystemExit(f"sum ote count {out.count(old_sum_ote)}")
out = out.replace(old_sum_ote, new_sum_ote)

old_ev = '"ote_exhausted_honored": OTE_EXHAUSTED,\n'
new_ev = '''"ote_exhausted_honored": OTE_EXHAUSTED,
            "nwog_exhausted_honored": NWOG_EXHAUSTED,
            "turtle_soup_exhausted_honored": TURTLE_SOUP_EXHAUSTED,
            "power_of_three_exhausted_honored": POWER_OF_THREE_EXHAUSTED,
            "liquidity_void_exhausted_honored": LIQUIDITY_VOID_EXHAUSTED,
            "volume_imbalance_pass_below_honored": VOLUME_IMBALANCE_PASS_BELOW,
            "unfinished_auction_pass_below_honored": UNFINISHED_AUCTION_PASS_BELOW,
            "poor_high_low_exhausted_honored": POOR_HIGH_LOW_EXHAUSTED,
            "ce_exhausted_honored": CONSEQUENT_ENCROACHMENT_EXHAUSTED,
            "pd_exhausted_honored": PREMIUM_DISCOUNT_EXHAUSTED,
            "bisi_exhausted_honored": BISI_SIBI_EXHAUSTED,
            "mmxm_exhausted_honored": MMXM_EXHAUSTED,
            "ipda_exhausted_honored": IPDA_EXHAUSTED,
            "not_ipda_data": True,
            "not_mmxm": True,
            "not_bisi_sibi": True,
            "not_premium_discount": True,
            "not_consequent_encroachment": True,
            "not_poor_high_low": True,
            "not_unfinished_auction": True,
            "not_volume_imbalance": True,
            "not_liquidity_void": True,
            "not_power_of_three": True,
            "not_turtle_soup": True,
'''
if old_ev not in out:
    raise SystemExit("ote_exhausted_honored missing")
out = out.replace(old_ev, new_ev, 1)

dst = ROOT / "ndog_reclaim_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print(f"wrote {dst} bytes={len(out)}")

runner = '''"""CLI: thick-edge NDOG reclaim IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.ndog_reclaim_htf_v1 import main  # noqa: E402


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
                "success_claim_3y_100x": summary.get("success_claim_3y_100x"),
                "ENABLE": summary.get("ENABLE"),
                "capability_gap": summary.get("capability_gap"),
                "distance_zh": summary.get("distance_zh"),
                "next_shortest_step": summary.get("next_shortest_step"),
                "next_family": summary.get("next_family"),
                "ipda_exhausted": summary.get("ipda_exhausted"),
                "mmxm_exhausted": summary.get("mmxm_exhausted"),
                "nwog_exhausted": summary.get("nwog_exhausted"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
'''
run_path = ROOT / "scripts" / "run_ndog_reclaim_htf_v1.py"
run_path.write_text(runner, encoding="utf-8")
print(f"wrote {run_path}")
