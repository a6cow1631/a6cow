"""One-shot generator: adapt ndog_reclaim_htf_v1.py → nmog_reclaim_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "ndog_reclaim_htf_v1.py").read_text(encoding="utf-8")
out = src

old_doc = '''"""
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
  Setup: UTC day-boundary (ymd change; Δt<48h ≠ NWOG) → arm NDOG zone → retest_max first touch WITH reclaim
         ≠ weekend NWOG / overnight immediate same-sign / IPDA data H/L / MMXM / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; … NDOG 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar-seasonality / session-range-break / bar-pattern / meanrev-stat / MQ /
    BO-retest / FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch /
    eqh-eql / inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet /
    OTE / NWOG / TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance /
    UnfinishedAuction / PoorHighLow / CE / PD / BISI / MMXM / IPDA / NDOG variants

Declared before results (no post-hoc expand / no gate relax):
  Family: nmog-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_gap=0.50·ATR; mode∈{NmogBoth,NmogLong,NmogShort})
       H4 (TS=18; retest_max=18; min_gap=0.50·ATR; same modes)
  Setup: UTC calendar-month boundary (YYYY-MM change) → arm NMOG zone → retest_max first touch WITH reclaim
         ≠ NDOG day / NWOG weekend / overnight immediate / IPDA data H/L / MMXM / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''
if old_doc not in out:
    raise SystemExit("header docstring missing")
out = out.replace(old_doc, new_doc, 1)

pairs = [
    (
        "from a6research.ndog_reclaim_htf_strats_v1 import",
        "from a6research.nmog_reclaim_htf_strats_v1 import",
    ),
    ("assert_ndog_reclaim_htf_geometry", "assert_nmog_reclaim_htf_geometry"),
    ("register_ndog_reclaim_htf_runners", "register_nmog_reclaim_htf_runners"),
    ('FAMILY = "ndog-reclaim-htf"', 'FAMILY = "nmog-reclaim-htf"'),
    ('NEXT_FAMILY = "nmog-reclaim-htf"', 'NEXT_FAMILY = "nyog-reclaim-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "nmog-reclaim-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "nyog-reclaim-htf"',
    ),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_ndog_reclaim_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_nmog_reclaim_htf_2026_12_10"',
    ),
    ('f"{symbol}-NDOGHTF-{spec[\'tf\']}"', 'f"{symbol}-NMOGHTF-{spec[\'tf\']}"'),
    ('"runner": "ndog_reclaim_htf"', '"runner": "nmog_reclaim_htf"'),
    ('"kind": "NDOG_RECLAIM_HTF_COARSE_WF"', '"kind": "NMOG_RECLAIM_HTF_COARSE_WF"'),
    (
        '"entry_rule": "overnight_ndog_zone_touch_with_reclaim_fill"',
        '"entry_rule": "calendar_month_nmog_zone_touch_with_reclaim_fill"',
    ),
    ('"wave": "THICK_EDGE_NDOG_RECLAIM_HTF"', '"wave": "THICK_EDGE_NMOG_RECLAIM_HTF"'),
    (
        '"uses_ndog_reclaim": True,\n            "not_nwog_weekend": True',
        '"uses_nmog_reclaim": True,\n            "not_ndog_day": True,\n            "not_nwog_weekend": True',
    ),
    ('"ndog_reclaim_continuation": True', '"nmog_reclaim_continuation": True'),
    (
        '"source": "ndog_reclaim_htf_resample_wf"',
        '"source": "nmog_reclaim_htf_resample_wf"',
    ),
    ('"seal": "THICK_EDGE_NDOG_RECLAIM_HTF"', '"seal": "THICK_EDGE_NMOG_RECLAIM_HTF"'),
    (
        '"title": "thick-edge candidate: ICT New Day Opening Gap reclaim HTF"',
        '"title": "thick-edge candidate: ICT New Month Opening Gap reclaim HTF"',
    ),
    ("THICK_EDGE_NDOGHTF", "THICK_EDGE_NMOGHTF"),
    ("H-NDOGHTF-", "H-NMOGHTF-"),
    ("thick-edge-ndog-reclaim-htf", "thick-edge-nmog-reclaim-htf"),
    ("thick_edge_ndog_reclaim_htf_", "thick_edge_nmog_reclaim_htf_"),
    ("厚邊族 ndog-reclaim-htf", "厚邊族 nmog-reclaim-htf"),
]
for a, b in pairs:
    if a not in out:
        raise SystemExit(f"missing pair A:\n{a[:200]}")
    out = out.replace(a, b)

# Fix leftover NDOG role string if present
out = out.replace(
    '"role": "THICK_EDGE_NWOG_RECLAIM_HTF"',
    '"role": "THICK_EDGE_NMOG_RECLAIM_HTF"',
)

old_flags = "IPDA_EXHAUSTED = True\n"
new_flags = """IPDA_EXHAUSTED = True
NDOG_EXHAUSTED = True
"""
if old_flags not in out:
    raise SystemExit("IPDA_EXHAUSTED missing")
out = out.replace(old_flags, new_flags, 1)

old_h = (
    "f\"{symbol} {spec['tf']} ndog-reclaim \"\n"
    "                        f\"retest_max={spec['retest_max']} \"\n"
    "                        f\"min_gap={spec['min_gap_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"UTC-day-NDOG (ymd change; Δt<48h) → zone touch WITH reclaim fill \"\n"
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
new_h = (
    "f\"{symbol} {spec['tf']} nmog-reclaim \"\n"
    "                        f\"retest_max={spec['retest_max']} \"\n"
    "                        f\"min_gap={spec['min_gap_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"UTC-month-NMOG (YYYY-MM change) → zone touch WITH reclaim fill \"\n"
    "                        f\"(≠ NDOG day / NWOG weekend / overnight immediate / IPDA H/L); \"\n"
    "                        f\"clock hold≈{hold_h:.0f}h; oil_mass=0; \"\n"
    "                        f\"≠ ndog-reclaim / ipda-data / mmxm / bisi-sibi / premium-discount / CE / \"\n"
    "                        f\"poor-high-low / unfinished-auction / volume-imbalance / \"\n"
    "                        f\"liquidity-void / power-of-three / turtle-soup / nwog-reclaim / \"\n"
    "                        f\"ote-reclaim / silver-bullet / judas-swing / smt-divergence / \"\n"
    "                        f\"cisd-reclaim / rejection-block / propulsion-block / BPR-zone / \"\n"
    "                        f\"IFVG / FVG-fill-fade / inducement-raid / eqh-eql-raid / \"\n"
    "                        f\"choch-reclaim / mss-bos / displacement-leg / breaker / OB / \"\n"
    "                        f\"LSR / failed-BO-fade / Donchian-BO-retest / MQ-ER / \"\n"
    "                        f\"meanrev-stat / bar-pattern / session-range-break / ORB / \"\n"
    "                        f\"calendar-seasonality / overnight-gap-continuation / W33-FAILFADE / leadlag\""
)
if old_h not in out:
    raise SystemExit("hypothesis missing")
out = out.replace(old_h, new_h, 1)

old_mech = (
    '"NDOG reclaim HTF: UTC day-boundary ymd change with Δt<48h; "\n'
    '            f"|gap|≥{MIN_GAP_ATR}·ATR → arm zone [prev_close, day_open] "\n'
    '            "→ within retest_max first touch WITH reclaim fill (toward prior close); "\n'
    '            "mode∈{NdogBoth,NdogLong,NdogShort}; invalidate if gap fully filled; "\n'
    '            "≠ weekend NWOG; ≠ overnight immediate same-sign; ≠ IPDA data H/L; "\n'
    '            "≠ MMXM/BISI/PD/CE/OTE/PHL/UA/VI/LV/AMD/TurtleSoup/SB/Judas/"\n'
    '            "SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
    '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"'
)
new_mech = (
    '"NMOG reclaim HTF: UTC calendar-month boundary (YYYY-MM change); "\n'
    '            f"|gap|≥{MIN_GAP_ATR}·ATR → arm zone [prev_close, month_open] "\n'
    '            "→ within retest_max first touch WITH reclaim fill (toward prior close); "\n'
    '            "mode∈{NmogBoth,NmogLong,NmogShort}; invalidate if gap fully filled; "\n'
    '            "≠ NDOG day; ≠ weekend NWOG; ≠ overnight immediate; ≠ IPDA data H/L; "\n'
    '            "≠ MMXM/BISI/PD/CE/OTE/PHL/UA/VI/LV/AMD/TurtleSoup/SB/Judas/"\n'
    '            "SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
    '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"'
)
if old_mech not in out:
    raise SystemExit("mechanism missing")
out = out.replace(old_mech, new_mech, 1)
needle = 'ipda-data-htf (FAMILY_EXHAUSTED)"'
repl = (
    "ipda-data-htf (FAMILY_EXHAUSTED); "
    'ndog-reclaim-htf (FAMILY_EXHAUSTED)"'
)
if needle not in out:
    raise SystemExit("exhausted_context needle missing")
out = out.replace(needle, repl, 1)

out = out.replace(
    "下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction／非 PoorHighLow／非 CE／非 PD／非 BISI／非 MMXM／非 IPDA／非 NDOG＝`",
    "下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction／非 PoorHighLow／非 CE／非 PD／非 BISI／非 MMXM／非 IPDA／非 NDOG／非 NMOG＝`",
)

out = out.replace(
    "（nmog New Month Opening Gap reclaim；≠ NDOG day／≠ NWOG weekend／≠ IPDA／≠ MMXM／≠ overnight 即跟／≠ TurtleSoup／≠ OTE／≠ PHL／≠ UA／≠ VI／≠ LV／≠ SB／≠ Judas／SMT／CISD／RB／PB／BPR／IFVG／\n"
    "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\n"
    "            \"LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆／超短；\n"
    "            \"oil_mass=0）；唔放寬閘；唔開暫停系變體。\"",
    "（nyog New Year Opening Gap reclaim；≠ NMOG month／≠ NDOG day／≠ NWOG weekend／≠ IPDA／≠ MMXM／≠ overnight 即跟／≠ TurtleSoup／≠ OTE／≠ PHL／≠ UA／≠ VI／≠ LV／≠ SB／≠ Judas／SMT／CISD／RB／PB／BPR／IFVG／\n"
    "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\n"
    "            \"LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆季節／超短；\n"
    "            \"oil_mass=0）；唔放寬閘；唔開暫停系變體。\"",
)
out = out.replace(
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
    "（nyog New Year Opening Gap reclaim；≠ NMOG month／≠ NDOG day／≠ NWOG weekend／≠ IPDA／≠ MMXM／≠ overnight 即跟／≠ TurtleSoup／≠ OTE／≠ PHL／≠ UA／≠ VI／≠ LV／≠ SB／≠ Judas／SMT／CISD／RB／PB／BPR／IFVG／\n"
    "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\n"
    "            \"LSR／failed-BO／BO-retest／Kaufman ER／meanrev-stat／bar-range／\n"
    "            \"session-range／日曆季節／超短；中低頻；oil_mass=0）。\n"
    "            \"日曆系維持 `THICK_EDGE_CALENDAR_PAUSE`；\n"
    "            \"session-range 維持 `SESSION_RANGE_PAUSE`；\n"
    "            \"bar-pattern 維持 `BAR_PATTERN_PAUSE`；\n"
    "            \"meanrev-stat 維持 `MEANREV_STAT_PAUSE`；\n"
    "            \"MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid／PoorHighLow／CE／PD／BISI／MMXM／IPDA／NDOG 維持 `FAMILY_EXHAUSTED`；SMT／VI／UA PASS_BELOW 維持；\n"
    "            \"唔假槓桿；唔放寬閘；唔問用戶。\"",
)

old_ipda_status = '"ipda_status": "FAMILY_EXHAUSTED",\n'
new_ipda_status = '''"ipda_status": "FAMILY_EXHAUSTED",
        "ndog_status": "FAMILY_EXHAUSTED",
'''
if old_ipda_status not in out:
    raise SystemExit("ipda_status missing")
out = out.replace(old_ipda_status, new_ipda_status, 1)

old_no_ipda = '"no_ipda_restart": True,\n'
new_no_ipda = '''"no_ipda_restart": True,
            "no_ndog_restart": True,
'''
if out.count(old_no_ipda) < 1:
    raise SystemExit("no_ipda_restart missing")
out = out.replace(old_no_ipda, new_no_ipda)

old_sum_ipda = '"ipda_exhausted": IPDA_EXHAUSTED,\n'
new_sum_ipda = '''"ipda_exhausted": IPDA_EXHAUSTED,
        "ndog_exhausted": NDOG_EXHAUSTED,
'''
if out.count(old_sum_ipda) < 2:
    raise SystemExit(f"sum ipda count {out.count(old_sum_ipda)}")
out = out.replace(old_sum_ipda, new_sum_ipda)

old_ev = '"ipda_exhausted_honored": IPDA_EXHAUSTED,\n'
new_ev = '''"ipda_exhausted_honored": IPDA_EXHAUSTED,
            "ndog_exhausted_honored": NDOG_EXHAUSTED,
            "not_ndog_day": True,
'''
if old_ev not in out:
    raise SystemExit("ipda_exhausted_honored missing")
out = out.replace(old_ev, new_ev, 1)

# Also patch Ndog mode names left in comments if any — MODE_NAMES comes from strats import
# Ensure WEEKEND_MIN_SEC import is dropped if present (nmog strats has no WEEKEND_MIN_SEC)
out = out.replace(
    "MIN_GAP_ATR,\n    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n    MODE_NAMES,\n",
    "MIN_GAP_ATR,\n    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n    MODE_NAMES,\n",
)

dst = ROOT / "nmog_reclaim_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print(f"wrote {dst} bytes={len(out)}")

runner = '''"""CLI: thick-edge NMOG reclaim IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.nmog_reclaim_htf_v1 import main  # noqa: E402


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
                "ndog_exhausted": summary.get("ndog_exhausted"),
                "ipda_exhausted": summary.get("ipda_exhausted"),
                "nwog_exhausted": summary.get("nwog_exhausted"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
'''
run_path = ROOT / "scripts" / "run_nmog_reclaim_htf_v1.py"
run_path.write_text(runner, encoding="utf-8")
print(f"wrote {run_path}")
