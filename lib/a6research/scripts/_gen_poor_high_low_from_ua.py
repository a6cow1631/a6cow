"""One-shot generator: adapt unfinished_auction_htf_v1.py → poor_high_low_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "unfinished_auction_htf_v1.py").read_text(encoding="utf-8")
out = src

old_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE/NWOG/Soup/POT/LV 0/24;
    VolumeImbalance 1/24 PASS_BELOW
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG /
    TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance variants
  - Name lock: NOT mitigation-block (OB-mitigation collision)

Declared before results (no post-hoc expand / no gate relax):
  Family: unfinished-auction-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; fill_max=48; min_wick=0.15·ATR; mode∈{AucBoth,AucLong,AucShort})
       H4 (TS=18; fill_max=18; min_wick=0.15·ATR; same modes)
  Setup: single-bar unfinished auction (upper/lower wick ≥0.15·ATR + close in opposite third)
         → fill_max first zone touch → FILL FADE (−impulse)
         ≠ body-gap VI / wick LV / 3-candle FVG / rejection-block / SB / overnight / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE/NWOG/Soup/POT/LV 0/24;
    VolumeImbalance 1/24 PASS_BELOW; UnfinishedAuction 2/24 PASS_BELOW
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG /
    TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance / UnfinishedAuction variants
  - Name lock: NOT mitigation-block (OB-mitigation collision)

Declared before results (no post-hoc expand / no gate relax):
  Family: poor-high-low-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; fill_max=48; max_wick=0.15·ATR; mode∈{PhlBoth,PhlLong,PhlShort})
       H4 (TS=18; fill_max=18; max_wick=0.15·ATR; same modes)
  Setup: 3-bar swing Poor High/Low (close near extreme + extreme wick <0.15·ATR)
         → fill_max first zone touch → FILL FADE (−impulse)
         ≠ UA large-wick opposite-third / body-gap VI / wick LV / 3-candle FVG / RB / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

if old_doc not in out:
    raise SystemExit("header docstring missing")
out = out.replace(old_doc, new_doc, 1)

pairs = [
    (
        "from a6research.unfinished_auction_htf_strats_v1 import",
        "from a6research.poor_high_low_htf_strats_v1 import",
    ),
    (
        "MIN_WICK_ATR,\n    FILL_MAX_H1,\n    FILL_MAX_H4,\n    MODE_NAMES,\n"
        "    assert_unfinished_auction_htf_geometry,\n    register_unfinished_auction_htf_runners,",
        "MAX_WICK_ATR,\n    FILL_MAX_H1,\n    FILL_MAX_H4,\n    MODE_NAMES,\n"
        "    assert_poor_high_low_htf_geometry,\n    register_poor_high_low_htf_runners,",
    ),
    ('FAMILY = "unfinished-auction-htf"', 'FAMILY = "poor-high-low-htf"'),
    ('NEXT_FAMILY = "poor-high-low-htf"', 'NEXT_FAMILY = "consequent-encroachment-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "poor-high-low-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "consequent-encroachment-htf"',
    ),
    (
        "VOLUME_IMBALANCE_PASS_BELOW = True\n",
        "VOLUME_IMBALANCE_PASS_BELOW = True\nUNFINISHED_AUCTION_PASS_BELOW = True\n",
    ),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_unfinished_auction_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_poor_high_low_htf_2026_12_10"',
    ),
    ('"min_wick_atr": MIN_WICK_ATR,', '"max_wick_atr": MAX_WICK_ATR,'),
    (
        '"min_wick_atr": float(_tf["min_wick_atr"]),',
        '"max_wick_atr": float(_tf["max_wick_atr"]),',
    ),
    (
        'f"{symbol}-UAHTF-{spec[\'tf\']}"\n'
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-F{int(spec[\'fill_max\'])}"\n'
        '        f"-W{float(spec[\'min_wick_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        'f"{symbol}-PHLHTF-{spec[\'tf\']}"\n'
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-F{int(spec[\'fill_max\'])}"\n'
        '        f"-W{float(spec[\'max_wick_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
    ),
    ('"runner": "unfinished_auction_htf"', '"runner": "poor_high_low_htf"'),
    (
        '"min_wick_atr": float(spec["min_wick_atr"]),',
        '"max_wick_atr": float(spec["max_wick_atr"]),',
    ),
]

for a, b in pairs:
    if a not in out:
        raise SystemExit(f"missing pair A:\n{a[:240]}")
    out = out.replace(a, b)

old_h = (
    "f\"{symbol} {spec['tf']} unfinished-auction \"\n"
    "                        f\"fill_max={spec['fill_max']} \"\n"
    "                        f\"min_wick={spec['min_wick_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"single-bar unfinished wick ≥0.15ATR + close opposite third → first zone touch FILL FADE (−impulse) \"\n"
    "                        f\"(≠ body-gap VI / wick LV / 3-candle FVG / rejection-block / SB / overnight / NWOG / AMD); \"\n"
    "                        f\"clock hold≈{hold_h:.0f}h; oil_mass=0; \"\n"
    "                        f\"≠ volume-imbalance / liquidity-void / power-of-three / turtle-soup / nwog-reclaim / ote-reclaim / silver-bullet / judas-swing / \"\n"
    "                        f\"smt-divergence / cisd-reclaim / rejection-block / propulsion-block / \"\n"
    "                        f\"BPR-zone / IFVG / FVG-fill-fade / inducement-raid / eqh-eql-raid / \"\n"
    "                        f\"choch-reclaim / mss-bos / displacement-leg / breaker / OB / \"\n"
    "                        f\"LSR / failed-BO-fade / Donchian-BO-retest / MQ-ER / \"\n"
    "                        f\"meanrev-stat / bar-pattern / session-range-break / ORB / \"\n"
    "                        f\"calendar / overnight-gap-continuation / W33-FAILFADE / leadlag / mitigation-block\""
)
new_h = (
    "f\"{symbol} {spec['tf']} poor-high-low \"\n"
    "                        f\"fill_max={spec['fill_max']} \"\n"
    "                        f\"max_wick={spec['max_wick_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"3-bar swing Poor High/Low (close near extreme + wick <0.15ATR) → first zone touch FILL FADE (−impulse) \"\n"
    "                        f\"(≠ UA large-wick opposite-third / body-gap VI / wick LV / 3-candle FVG / RB / SB / overnight / NWOG / AMD); \"\n"
    "                        f\"clock hold≈{hold_h:.0f}h; oil_mass=0; \"\n"
    "                        f\"≠ unfinished-auction / volume-imbalance / liquidity-void / power-of-three / turtle-soup / nwog-reclaim / ote-reclaim / silver-bullet / judas-swing / \"\n"
    "                        f\"smt-divergence / cisd-reclaim / rejection-block / propulsion-block / \"\n"
    "                        f\"BPR-zone / IFVG / FVG-fill-fade / inducement-raid / eqh-eql-raid / \"\n"
    "                        f\"choch-reclaim / mss-bos / displacement-leg / breaker / OB / \"\n"
    "                        f\"LSR / failed-BO-fade / Donchian-BO-retest / MQ-ER / \"\n"
    "                        f\"meanrev-stat / bar-pattern / session-range-break / ORB / \"\n"
    "                        f\"calendar / overnight-gap-continuation / W33-FAILFADE / leadlag / mitigation-block\""
)
if old_h not in out:
    raise SystemExit("hypothesis block missing")
out = out.replace(old_h, new_h)

more = [
    ('"kind": "UNFINISHED_AUCTION_HTF_COARSE_WF"', '"kind": "POOR_HIGH_LOW_HTF_COARSE_WF"'),
    (
        '"entry_rule": "single_bar_unfinished_auction_wick_zone_touch_fill_fade"',
        '"entry_rule": "swing_poor_high_low_zone_touch_fill_fade"',
    ),
    ('"wave": "THICK_EDGE_UNFINISHED_AUCTION_HTF"', '"wave": "THICK_EDGE_POOR_HIGH_LOW_HTF"'),
    (
        '"uses_unfinished_auction": True,\n            "not_volume_imbalance": True,\n            "not_liquidity_void": True,\n            "not_power_of_three": True,',
        '"uses_poor_high_low": True,\n            "not_unfinished_auction": True,\n            "not_volume_imbalance": True,\n            "not_liquidity_void": True,\n            "not_power_of_three": True,',
    ),
    (
        '"volume_imbalance_pass_below_honored": VOLUME_IMBALANCE_PASS_BELOW,\n            "unfinished_auction_fill": True,',
        '"volume_imbalance_pass_below_honored": VOLUME_IMBALANCE_PASS_BELOW,\n            "unfinished_auction_pass_below_honored": UNFINISHED_AUCTION_PASS_BELOW,\n            "poor_high_low_fill": True,',
    ),
    ('"source": "unfinished_auction_htf_resample_wf"', '"source": "poor_high_low_htf_resample_wf"'),
    ('"min_wick_atr": row.get("min_wick_atr"),', '"max_wick_atr": row.get("max_wick_atr"),'),
    ("assert_unfinished_auction_htf_geometry()", "assert_poor_high_low_htf_geometry()"),
    ('"seal": "THICK_EDGE_UNFINISHED_AUCTION_HTF"', '"seal": "THICK_EDGE_POOR_HIGH_LOW_HTF"'),
    (
        '"title": "thick-edge candidate: Unfinished Auction (single-bar wick fill) HTF"',
        '"title": "thick-edge candidate: Poor High/Low (swing extreme weak-wick fill) HTF"',
    ),
    (
        '"mechanism": (\n'
        '            "Unfinished Auction HTF: single-bar unfinished wick "\n'
        '            f"(upper/lower wick ≥{MIN_WICK_ATR}·ATR + close opposite third) "\n'
        '            "→ within fill_max first zone touch → FILL FADE (−impulse); "\n'
        '            "mode∈{AucBoth,AucLong,AucShort}; "\n'
        '            "≠ body-gap VI; ≠ wick LV; ≠ 3-candle FVG-fill; ≠ rejection-block; ≠ SB; ≠ overnight; ≠ NWOG; ≠ AMD; "\n'
        '            "≠ OTE/SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
        '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar/mitigation-block"\n'
        "        ),",
        '"mechanism": (\n'
        '            "Poor High/Low HTF: confirmed 3-bar swing extreme "\n'
        '            f"(close near extreme + extreme wick <{MAX_WICK_ATR}·ATR) "\n'
        '            "→ within fill_max first zone touch → FILL FADE (−impulse); "\n'
        '            "mode∈{PhlBoth,PhlLong,PhlShort}; "\n'
        '            "≠ UA large-wick opposite-third; ≠ body-gap VI; ≠ wick LV; ≠ 3-candle FVG; ≠ RB; ≠ SB; ≠ overnight; ≠ NWOG; ≠ AMD; "\n'
        '            "≠ OTE/SMT/CISD/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
        '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar/mitigation-block"\n'
        "        ),",
    ),
    (
        'liquidity-void-htf (FAMILY_EXHAUSTED); volume-imbalance-htf (PASS_BELOW_0P61)"',
        'liquidity-void-htf (FAMILY_EXHAUSTED); volume-imbalance-htf (PASS_BELOW_0P61); unfinished-auction-htf (PASS_BELOW_0P61)"',
    ),
    (
        '"volume_imbalance_status": "PASS_BELOW_0P61",',
        '"volume_imbalance_status": "PASS_BELOW_0P61",\n        "unfinished_auction_status": "PASS_BELOW_0P61",',
    ),
    (
        '"no_volume_imbalance_restart": True,\n        "ultrashort_hft": "paused",',
        '"no_volume_imbalance_restart": True,\n            "no_unfinished_auction_restart": True,\n        "ultrashort_hft": "paused",',
    ),
    (
        "register_unfinished_auction_htf_runners(w19, mods[\"wave2_coarse_bt_v1\"])",
        "register_poor_high_low_htf_runners(w19, mods[\"wave2_coarse_bt_v1\"])",
    ),
    ('f"THICK_EDGE_UAHTF books n=', 'f"THICK_EDGE_PHLHTF books n='),
    ("min_wick={MIN_WICK_ATR}", "max_wick={MAX_WICK_ATR}"),
    (
        'hid = f"H-UAHTF-{book[\'cell_id\']}-20261210-DRAFT"',
        'hid = f"H-PHLHTF-{book[\'cell_id\']}-20261210-DRAFT"',
    ),
    ('"role": "THICK_EDGE_UNFINISHED_AUCTION_HTF"', '"role": "THICK_EDGE_POOR_HIGH_LOW_HTF"'),
    (
        'origin": f"thick-edge-unfinished-auction-htf: {book[\'hypothesis\']}"',
        'origin": f"thick-edge-poor-high-low-htf: {book[\'hypothesis\']}"',
    ),
    ('status = "THICK_EDGE_UAHTF_NEAR_0P61_PROXY"',
     'status = "THICK_EDGE_PHLHTF_NEAR_0P61_PROXY"'),
    (
        "f\"厚邊族 unfinished-auction-htf：IS-stable 過閘 {len(passers)}／\"\n"
        "            f\"{len(scanned)}；最佳日率代理≈{cap['best_day_rate_proxy_1pct_risk']*100:.4f}%/日 \"\n"
        "            f\"（目標 0.6110%/日）。仍要密封／抗壓先准 claim。\"",
        "f\"厚邊族 poor-high-low-htf：IS-stable 過閘 {len(passers)}／\"\n"
        "            f\"{len(scanned)}；最佳日率代理≈{cap['best_day_rate_proxy_1pct_risk']*100:.4f}%/日 \"\n"
        "            f\"（目標 0.6110%/日）。仍要密封／抗壓先准 claim。\"",
    ),
    ('status = "THICK_EDGE_UAHTF_PASS_BELOW_0P61"',
     'status = "THICK_EDGE_PHLHTF_PASS_BELOW_0P61"'),
    (
        "f\"下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction＝`{NEXT_FAMILY_IF_PASS_BELOW}`\"\n"
        "            \"（poor-high-low；≠ UA／VI／LV／AMD／TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／\"\n"
        "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\"\n"
        "            \"LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆／超短；\"\n"
        "            \"oil_mass=0）；唔放寬閘；唔開暫停系變體。\"",
        "f\"下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction／非 PoorHighLow＝`{NEXT_FAMILY_IF_PASS_BELOW}`\"\n"
        "            \"（consequent-encroachment；≠ PHL／UA／VI／LV／AMD／TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／\"\n"
        "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\"\n"
        "            \"LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆／超短；\"\n"
        "            \"oil_mass=0）；唔放寬閘；唔開暫停系變體。\"",
    ),
    (
        "厚邊族 unfinished-auction-htf：過閘",
        "厚邊族 poor-high-low-htf：過閘",
    ),
    ('status = "THICK_EDGE_UAHTF_ZERO_FAMILY_EXHAUSTED"',
     'status = "THICK_EDGE_PHLHTF_ZERO_FAMILY_EXHAUSTED"'),
    (
        "f\"下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction＝`{NEXT_FAMILY}`\"\n"
        "            \"（poor-high-low；≠ UA／VI／LV／AMD／TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／\"\n"
        "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\"\n"
        "            \"LSR／failed-BO／BO-retest／Kaufman ER／meanrev-stat／bar-range／\"\n"
        "            \"session-range／日曆／超短；中低頻；oil_mass=0）。\"\n"
        "            \"日曆系維持 `THICK_EDGE_CALENDAR_PAUSE`；\"\n"
        "            \"session-range 維持 `SESSION_RANGE_PAUSE`；\"\n"
        "            \"bar-pattern 維持 `BAR_PATTERN_PAUSE`；\"\n"
        "            \"meanrev-stat 維持 `MEANREV_STAT_PAUSE`；\"\n"
        "            \"MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid 維持 `FAMILY_EXHAUSTED`；SMT／VI PASS_BELOW 維持；\"\n"
        "            \"唔假槓桿；唔放寬閘；唔問用戶。\"",
        "f\"下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction／非 PoorHighLow＝`{NEXT_FAMILY}`\"\n"
        "            \"（consequent-encroachment；≠ PHL／UA／VI／LV／AMD／TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／\"\n"
        "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\"\n"
        "            \"LSR／failed-BO／BO-retest／Kaufman ER／meanrev-stat／bar-range／\"\n"
        "            \"session-range／日曆／超短；中低頻；oil_mass=0）。\"\n"
        "            \"日曆系維持 `THICK_EDGE_CALENDAR_PAUSE`；\"\n"
        "            \"session-range 維持 `SESSION_RANGE_PAUSE`；\"\n"
        "            \"bar-pattern 維持 `BAR_PATTERN_PAUSE`；\"\n"
        "            \"meanrev-stat 維持 `MEANREV_STAT_PAUSE`；\"\n"
        "            \"MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid 維持 `FAMILY_EXHAUSTED`；SMT／VI／UA PASS_BELOW 維持；\"\n"
        "            \"唔假槓桿；唔放寬閘；唔問用戶。\"",
    ),
    (
        "f\"厚邊族 unfinished-auction-htf：IS-stable 過閘 0／已掃 {len(scanned)}\"",
        "f\"厚邊族 poor-high-low-htf：IS-stable 過閘 0／已掃 {len(scanned)}\"",
    ),
    (
        '"volume_imbalance_pass_below": VOLUME_IMBALANCE_PASS_BELOW,\n        "success_claim": False,',
        '"volume_imbalance_pass_below": VOLUME_IMBALANCE_PASS_BELOW,\n        "unfinished_auction_pass_below": UNFINISHED_AUCTION_PASS_BELOW,\n        "success_claim": False,',
    ),
    (
        '"no_volume_imbalance_restart": True,\n        },',
        '"no_volume_imbalance_restart": True,\n            "no_unfinished_auction_restart": True,\n        },',
    ),
    (
        'summary_path = OUT_DIR / "thick_edge_unfinished_auction_htf_summary.json"',
        'summary_path = OUT_DIR / "thick_edge_poor_high_low_htf_summary.json"',
    ),
    (
        'index_path = OUT_DIR / "thick_edge_unfinished_auction_htf_index.json"',
        'index_path = OUT_DIR / "thick_edge_poor_high_low_htf_index.json"',
    ),
    (
        'handoff_path = OUT_DIR / "thick_edge_unfinished_auction_htf_handoff.json"',
        'handoff_path = OUT_DIR / "thick_edge_poor_high_low_htf_handoff.json"',
    ),
    (
        'scope_path = OUT_DIR / "thick_edge_unfinished_auction_htf_scope.json"',
        'scope_path = OUT_DIR / "thick_edge_poor_high_low_htf_scope.json"',
    ),
]

for a, b in more:
    if a not in out:
        raise SystemExit(f"missing more A:\n{a[:300]}")
    out = out.replace(a, b)

# Fill max_wick into TF_SPECS keys that still say min_wick from nested structure
out = out.replace('"min_wick_atr": MIN_WICK_ATR', '"max_wick_atr": MAX_WICK_ATR')
out = out.replace("min_wick_atr", "max_wick_atr")
# Undo any accidental rename inside comments about UA if present — keep MAX_WICK clean
if "MIN_WICK_ATR" in out:
    raise SystemExit("MIN_WICK_ATR leftover")

bad = []
if "from a6research.unfinished_auction_htf_strats_v1" in out:
    bad.append("still imports UA strats")
if 'FAMILY = "unfinished-auction-htf"' in out:
    bad.append("FAMILY still UA")
if "register_unfinished_auction_htf_runners" in out:
    bad.append("still registers UA")
if "assert_unfinished_auction_htf_geometry" in out:
    bad.append("still asserts UA")
if "thick_edge_unfinished_auction_htf_2026_12_10" in out:
    bad.append("OUT_DIR still UA")
if "AucBoth" in out or "AucLong" in out or "AucShort" in out:
    # MODE_NAMES come from import — ok if not hardcoded; check hardcoded only in mechanism
    pass
if bad:
    raise SystemExit("leftover active UA refs: " + "; ".join(bad))

dst = ROOT / "poor_high_low_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print(f"wrote {dst} ({len(out)} chars)")

cli = '''"""CLI: thick-edge Poor High/Low (swing extreme weak-wick fill) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.poor_high_low_htf_v1 import main  # noqa: E402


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
cli_path = ROOT / "scripts" / "run_poor_high_low_htf_v1.py"
cli_path.write_text(cli, encoding="utf-8")
print(f"wrote {cli_path}")
