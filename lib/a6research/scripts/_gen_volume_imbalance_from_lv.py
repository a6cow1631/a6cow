"""One-shot generator: adapt liquidity_void_htf_v1.py → volume_imbalance_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "liquidity_void_htf_v1.py").read_text(encoding="utf-8")
out = src

old_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE/NWOG/Soup/POT 0/24
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG /
    TurtleSoup / PowerOfThree variants
  - Name lock: NOT mitigation-block (OB-mitigation collision)

Declared before results (no post-hoc expand / no gate relax):
  Family: liquidity-void-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; fill_max=48; min_void=0.15·ATR; mode∈{VoidBoth,VoidLong,VoidShort})
       H4 (TS=18; fill_max=18; min_void=0.15·ATR; same modes)
  Setup: true 2-bar LV (low[i]>high[i-1] / high[i]<low[i-1]) ≥0.15·ATR
         → fill_max first zone touch → FILL FADE (−impulse)
         ≠ 3-candle FVG-fill / SB killzone FVG / overnight hole / NWOG / AMD / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE/NWOG/Soup/POT/LV 0/24
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG /
    TurtleSoup / PowerOfThree / LiquidityVoid variants
  - Name lock: NOT mitigation-block (OB-mitigation collision)

Declared before results (no post-hoc expand / no gate relax):
  Family: volume-imbalance-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; fill_max=48; min_imb=0.15·ATR; mode∈{ImbBoth,ImbLong,ImbShort})
       H4 (TS=18; fill_max=18; min_imb=0.15·ATR; same modes)
  Setup: body-gap VI (open[i]>close[i-1] / open[i]<close[i-1]) ≥0.15·ATR
         → fill_max first zone touch → FILL FADE (−impulse)
         ≠ wick LV / 3-candle FVG-fill / SB killzone / overnight / NWOG / AMD / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

if old_doc not in out:
    raise SystemExit("header docstring missing")
out = out.replace(old_doc, new_doc, 1)

# Ordered replacements — longer / more specific first where needed.
pairs = [
    (
        "from a6research.liquidity_void_htf_strats_v1 import",
        "from a6research.volume_imbalance_htf_strats_v1 import",
    ),
    (
        "MIN_VOID_ATR,\n    FILL_MAX_H1,\n    FILL_MAX_H4,\n    MODE_NAMES,\n"
        "    assert_liquidity_void_htf_geometry,\n    register_liquidity_void_htf_runners,",
        "MIN_IMB_ATR,\n    FILL_MAX_H1,\n    FILL_MAX_H4,\n    MODE_NAMES,\n"
        "    assert_volume_imbalance_htf_geometry,\n    register_volume_imbalance_htf_runners,",
    ),
    ('FAMILY = "liquidity-void-htf"', 'FAMILY = "volume-imbalance-htf"'),
    ('NEXT_FAMILY = "volume-imbalance-htf"', 'NEXT_FAMILY = "unfinished-auction-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "volume-imbalance-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "unfinished-auction-htf"',
    ),
    (
        "POWER_OF_THREE_EXHAUSTED = True\n",
        "POWER_OF_THREE_EXHAUSTED = True\nLIQUIDITY_VOID_EXHAUSTED = True\n",
    ),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_liquidity_void_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_volume_imbalance_htf_2026_12_10"',
    ),
    ('"min_void_atr": MIN_VOID_ATR,', '"min_imb_atr": MIN_IMB_ATR,'),
    (
        '"min_void_atr": float(_tf["min_void_atr"]),',
        '"min_imb_atr": float(_tf["min_imb_atr"]),',
    ),
    (
        'f"{symbol}-LVHTF-{spec[\'tf\']}"\n'
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-F{int(spec[\'fill_max\'])}"\n'
        '        f"-V{float(spec[\'min_void_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        'f"{symbol}-VIHTF-{spec[\'tf\']}"\n'
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-F{int(spec[\'fill_max\'])}"\n'
        '        f"-I{float(spec[\'min_imb_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
    ),
    ('"runner": "liquidity_void_htf"', '"runner": "volume_imbalance_htf"'),
    (
        '"min_void_atr": float(spec["min_void_atr"]),',
        '"min_imb_atr": float(spec["min_imb_atr"]),',
    ),
]

for a, b in pairs:
    if a not in out:
        raise SystemExit(f"missing pair A:\n{a[:240]}")
    out = out.replace(a, b)

old_h = (
    "f\"{symbol} {spec['tf']} liquidity-void \"\n"
    "                        f\"fill_max={spec['fill_max']} \"\n"
    "                        f\"min_void={spec['min_void_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"true 2-bar LV ≥0.15ATR → first zone touch FILL FADE (−impulse) \"\n"
    "                        f\"(≠ 3-candle FVG-fill / SB killzone / overnight / NWOG / AMD); \"\n"
    "                        f\"clock hold≈{hold_h:.0f}h; oil_mass=0; \"\n"
    "                        f\"≠ power-of-three / turtle-soup / nwog-reclaim / ote-reclaim / silver-bullet / judas-swing / \"\n"
    "                        f\"smt-divergence / cisd-reclaim / rejection-block / propulsion-block / \"\n"
    "                        f\"BPR-zone / IFVG / FVG-fill-fade / inducement-raid / eqh-eql-raid / \"\n"
    "                        f\"choch-reclaim / mss-bos / displacement-leg / breaker / OB / \"\n"
    "                        f\"LSR / failed-BO-fade / Donchian-BO-retest / MQ-ER / \"\n"
    "                        f\"meanrev-stat / bar-pattern / session-range-break / ORB / \"\n"
    "                        f\"calendar / overnight-gap-continuation / W33-FAILFADE / leadlag / mitigation-block\""
)
new_h = (
    "f\"{symbol} {spec['tf']} volume-imbalance \"\n"
    "                        f\"fill_max={spec['fill_max']} \"\n"
    "                        f\"min_imb={spec['min_imb_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"body-gap VI ≥0.15ATR → first zone touch FILL FADE (−impulse) \"\n"
    "                        f\"(≠ wick LV / 3-candle FVG / SB killzone / overnight / NWOG / AMD); \"\n"
    "                        f\"clock hold≈{hold_h:.0f}h; oil_mass=0; \"\n"
    "                        f\"≠ liquidity-void / power-of-three / turtle-soup / nwog-reclaim / ote-reclaim / silver-bullet / judas-swing / \"\n"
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
    ('"kind": "LIQUIDITY_VOID_HTF_COARSE_WF"', '"kind": "VOLUME_IMBALANCE_HTF_COARSE_WF"'),
    (
        '"entry_rule": "true_2bar_liquidity_void_zone_touch_fill_fade"',
        '"entry_rule": "body_gap_volume_imbalance_zone_touch_fill_fade"',
    ),
    ('"wave": "THICK_EDGE_LIQUIDITY_VOID_HTF"', '"wave": "THICK_EDGE_VOLUME_IMBALANCE_HTF"'),
    (
        '"uses_liquidity_void": True,\n            "not_power_of_three": True,',
        '"uses_volume_imbalance": True,\n            "not_liquidity_void": True,\n            "not_power_of_three": True,',
    ),
    (
        '"power_of_three_exhausted_honored": POWER_OF_THREE_EXHAUSTED,\n            "liquidity_void_fill": True,',
        '"power_of_three_exhausted_honored": POWER_OF_THREE_EXHAUSTED,\n            "liquidity_void_exhausted_honored": LIQUIDITY_VOID_EXHAUSTED,\n            "volume_imbalance_fill": True,',
    ),
    ('"source": "liquidity_void_htf_resample_wf"', '"source": "volume_imbalance_htf_resample_wf"'),
    ('"min_void_atr": row.get("min_void_atr"),', '"min_imb_atr": row.get("min_imb_atr"),'),
    ("assert_liquidity_void_htf_geometry()", "assert_volume_imbalance_htf_geometry()"),
    ('"seal": "THICK_EDGE_LIQUIDITY_VOID_HTF"', '"seal": "THICK_EDGE_VOLUME_IMBALANCE_HTF"'),
    (
        '"title": "thick-edge candidate: Liquidity Void (true 2-bar gap fill) HTF"',
        '"title": "thick-edge candidate: Volume Imbalance (body-gap fill) HTF"',
    ),
    (
        '"mechanism": (\n'
        '            "Liquidity Void HTF: true 2-bar gap LV "\n'
        '            f"(low[i]>high[i-1] / high[i]<low[i-1]) ≥{MIN_VOID_ATR}·ATR "\n'
        '            "→ within fill_max first zone touch → FILL FADE (−impulse); "\n'
        '            "mode∈{VoidBoth,VoidLong,VoidShort}; "\n'
        '            "≠ 3-candle FVG-fill; ≠ SB killzone FVG; ≠ overnight hole; ≠ NWOG; ≠ AMD; "\n'
        '            "≠ OTE/SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
        '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar/mitigation-block"\n'
        "        ),",
        '"mechanism": (\n'
        '            "Volume Imbalance HTF: body-gap VI "\n'
        '            f"(open[i]>close[i-1] / open[i]<close[i-1]) ≥{MIN_IMB_ATR}·ATR "\n'
        '            "→ within fill_max first zone touch → FILL FADE (−impulse); "\n'
        '            "mode∈{ImbBoth,ImbLong,ImbShort}; "\n'
        '            "≠ wick LV; ≠ 3-candle FVG-fill; ≠ SB killzone FVG; ≠ overnight; ≠ NWOG; ≠ AMD; "\n'
        '            "≠ OTE/SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
        '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar/mitigation-block"\n'
        "        ),",
    ),
    (
        'turtle-soup-htf (FAMILY_EXHAUSTED); power-of-three-htf (FAMILY_EXHAUSTED)"',
        'turtle-soup-htf (FAMILY_EXHAUSTED); power-of-three-htf (FAMILY_EXHAUSTED); liquidity-void-htf (FAMILY_EXHAUSTED)"',
    ),
    (
        '"power_of_three_status": "FAMILY_EXHAUSTED",',
        '"power_of_three_status": "FAMILY_EXHAUSTED",\n        "liquidity_void_status": "FAMILY_EXHAUSTED",',
    ),
    (
        '"no_power_of_three_restart": True,\n        "ultrashort_hft": "paused",',
        '"no_power_of_three_restart": True,\n            "no_liquidity_void_restart": True,\n        "ultrashort_hft": "paused",',
    ),
    ("register_liquidity_void_htf_runners(w19, mods[\"wave2_coarse_bt_v1\"])",
     "register_volume_imbalance_htf_runners(w19, mods[\"wave2_coarse_bt_v1\"])"),
    ('f"THICK_EDGE_LVHTF books n=', 'f"THICK_EDGE_VIHTF books n='),
    ("min_void={MIN_VOID_ATR}", "min_imb={MIN_IMB_ATR}"),
    ('hid = f"H-LVHTF-{book[\'cell_id\']}-20261210-DRAFT"',
     'hid = f"H-VIHTF-{book[\'cell_id\']}-20261210-DRAFT"'),
    ('"role": "THICK_EDGE_LIQUIDITY_VOID_HTF"', '"role": "THICK_EDGE_VOLUME_IMBALANCE_HTF"'),
    (
        'origin": f"thick-edge-liquidity-void-htf: {book[\'hypothesis\']}"',
        'origin": f"thick-edge-volume-imbalance-htf: {book[\'hypothesis\']}"',
    ),
    ('status = "THICK_EDGE_LVHTF_NEAR_0P61_PROXY"',
     'status = "THICK_EDGE_VIHTF_NEAR_0P61_PROXY"'),
    (
        "f\"厚邊族 liquidity-void-htf：IS-stable 過閘 {len(passers)}／\"\n"
        "            f\"{len(scanned)}；最佳日率代理≈{cap['best_day_rate_proxy_1pct_risk']*100:.4f}%/日 \"\n"
        "            f\"（目標 0.6110%/日）。仍要密封／抗壓先准 claim。\"",
        "f\"厚邊族 volume-imbalance-htf：IS-stable 過閘 {len(passers)}／\"\n"
        "            f\"{len(scanned)}；最佳日率代理≈{cap['best_day_rate_proxy_1pct_risk']*100:.4f}%/日 \"\n"
        "            f\"（目標 0.6110%/日）。仍要密封／抗壓先准 claim。\"",
    ),
    ('status = "THICK_EDGE_LVHTF_PASS_BELOW_0P61"',
     'status = "THICK_EDGE_VIHTF_PASS_BELOW_0P61"'),
    (
        "f\"下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid＝`{NEXT_FAMILY_IF_PASS_BELOW}`\"\n"
        "            \"（volume-imbalance；≠ LV／AMD／TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／\"\n"
        "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\"\n"
        "            \"LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆／超短；\"\n"
        "            \"oil_mass=0）；唔放寬閘；唔開暫停系變體。\"",
        "f\"下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance＝`{NEXT_FAMILY_IF_PASS_BELOW}`\"\n"
        "            \"（unfinished-auction；≠ VI／LV／AMD／TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／\"\n"
        "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\"\n"
        "            \"LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆／超短；\"\n"
        "            \"oil_mass=0）；唔放寬閘；唔開暫停系變體。\"",
    ),
    (
        "厚邊族 liquidity-void-htf：過閘",
        "厚邊族 volume-imbalance-htf：過閘",
    ),
    ('status = "THICK_EDGE_LVHTF_ZERO_FAMILY_EXHAUSTED"',
     'status = "THICK_EDGE_VIHTF_ZERO_FAMILY_EXHAUSTED"'),
    (
        "f\"下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid＝`{NEXT_FAMILY}`\"\n"
        "            \"（volume-imbalance；≠ LV／AMD／TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／\"\n"
        "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\"\n"
        "            \"LSR／failed-BO／BO-retest／Kaufman ER／meanrev-stat／bar-range／\"\n"
        "            \"session-range／日曆／超短；中低頻；oil_mass=0）。\"\n"
        "            \"日曆系維持 `THICK_EDGE_CALENDAR_PAUSE`；\"\n"
        "            \"session-range 維持 `SESSION_RANGE_PAUSE`；\"\n"
        "            \"bar-pattern 維持 `BAR_PATTERN_PAUSE`；\"\n"
        "            \"meanrev-stat 維持 `MEANREV_STAT_PAUSE`；\"\n"
        "            \"MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree 維持 `FAMILY_EXHAUSTED`；SMT PASS_BELOW 維持；\"\n"
        "            \"唔假槓桿；唔放寬閘；唔問用戶。\"",
        "f\"下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance＝`{NEXT_FAMILY}`\"\n"
        "            \"（unfinished-auction；≠ VI／LV／AMD／TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／\"\n"
        "            \"inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／\"\n"
        "            \"LSR／failed-BO／BO-retest／Kaufman ER／meanrev-stat／bar-range／\"\n"
        "            \"session-range／日曆／超短；中低頻；oil_mass=0）。\"\n"
        "            \"日曆系維持 `THICK_EDGE_CALENDAR_PAUSE`；\"\n"
        "            \"session-range 維持 `SESSION_RANGE_PAUSE`；\"\n"
        "            \"bar-pattern 維持 `BAR_PATTERN_PAUSE`；\"\n"
        "            \"meanrev-stat 維持 `MEANREV_STAT_PAUSE`；\"\n"
        "            \"MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid 維持 `FAMILY_EXHAUSTED`；SMT PASS_BELOW 維持；\"\n"
        "            \"唔假槓桿；唔放寬閘；唔問用戶。\"",
    ),
    (
        "f\"厚邊族 liquidity-void-htf：IS-stable 過閘 0／已掃 {len(scanned)}\"",
        "f\"厚邊族 volume-imbalance-htf：IS-stable 過閘 0／已掃 {len(scanned)}\"",
    ),
    (
        '"power_of_three_exhausted": POWER_OF_THREE_EXHAUSTED,\n        "success_claim": False,',
        '"power_of_three_exhausted": POWER_OF_THREE_EXHAUSTED,\n        "liquidity_void_exhausted": LIQUIDITY_VOID_EXHAUSTED,\n        "success_claim": False,',
    ),
    (
        '"no_power_of_three_restart": True,\n        },',
        '"no_power_of_three_restart": True,\n            "no_liquidity_void_restart": True,\n        },',
    ),
    (
        'summary_path = OUT_DIR / "thick_edge_liquidity_void_htf_summary.json"',
        'summary_path = OUT_DIR / "thick_edge_volume_imbalance_htf_summary.json"',
    ),
    (
        'index_path = OUT_DIR / "thick_edge_liquidity_void_htf_index.json"',
        'index_path = OUT_DIR / "thick_edge_volume_imbalance_htf_index.json"',
    ),
    (
        'handoff_path = OUT_DIR / "thick_edge_liquidity_void_htf_handoff.json"',
        'handoff_path = OUT_DIR / "thick_edge_volume_imbalance_htf_handoff.json"',
    ),
    (
        'scope_path = OUT_DIR / "thick_edge_liquidity_void_htf_scope.json"',
        'scope_path = OUT_DIR / "thick_edge_volume_imbalance_htf_scope.json"',
    ),
]

for a, b in more:
    if a not in out:
        raise SystemExit(f"missing more A:\n{a[:300]}")
    out = out.replace(a, b)

# Remaining leftovers that must not stay
leftovers = [
    "MIN_VOID_ATR",
    "min_void",
    "liquidity_void_htf",
    "LIQUIDITY_VOID_HTF",
    "liquidity-void-htf",
    "LVHTF",
    "VoidBoth",
]
# After transform, some leftovers are intentional (exhausted flags / exclusions).
# Fail only on code that still imports / uses LV as the active family.
bad = []
if "from a6research.liquidity_void_htf_strats_v1" in out:
    bad.append("still imports LV strats")
if 'FAMILY = "liquidity-void-htf"' in out:
    bad.append("FAMILY still LV")
if "register_liquidity_void_htf_runners" in out:
    bad.append("still registers LV")
if "assert_liquidity_void_htf_geometry" in out:
    bad.append("still asserts LV")
if 'OUT_DIR' in out and "thick_edge_liquidity_void_htf_2026_12_10" in out.split("OUT_DIR")[1][:200]:
    bad.append("OUT_DIR still LV")
if bad:
    raise SystemExit("leftover active LV refs: " + "; ".join(bad))

dst = ROOT / "volume_imbalance_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print(f"wrote {dst} ({len(out)} chars)")

# CLI runner
cli = '''"""CLI: thick-edge Volume Imbalance (body-gap fill) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.volume_imbalance_htf_v1 import main  # noqa: E402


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
cli_path = ROOT / "scripts" / "run_volume_imbalance_htf_v1.py"
cli_path.write_text(cli, encoding="utf-8")
print(f"wrote {cli_path}")
