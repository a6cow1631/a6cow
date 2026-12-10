"""One-shot generator: adapt power_of_three_htf_v1.py → liquidity_void_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "power_of_three_htf_v1.py").read_text(encoding="utf-8")
out = src

old_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE/NWOG/Soup 0/24
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG /
    TurtleSoup variants

Declared before results (no post-hoc expand / no gate relax):
  Family: power-of-three-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; dist_max=48; min_raid=0.15·ATR; mode∈{AmdBoth,AmdLong,AmdShort})
       H4 (TS=18; dist_max=18; min_raid=0.15·ATR; same modes)
  Setup: Asia Accumul [0,7) → Manip raid ≥0.15·ATR in [7,16) → Dist close past mid FADE
         ≠ Judas London-only reclaim / TurtleSoup prior-day / NWOG / OTE / SB / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

new_doc = '''"""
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

if old_doc not in out:
    raise SystemExit("header docstring missing")
out = out.replace(old_doc, new_doc, 1)

pairs = [
    (
        "from a6research.power_of_three_htf_strats_v1 import",
        "from a6research.liquidity_void_htf_strats_v1 import",
    ),
    (
        "MIN_RAID_ATR,\n    DIST_MAX_H1,\n    DIST_MAX_H4,\n    MODE_NAMES,\n"
        "    assert_power_of_three_htf_geometry,\n    register_power_of_three_htf_runners,",
        "MIN_VOID_ATR,\n    FILL_MAX_H1,\n    FILL_MAX_H4,\n    MODE_NAMES,\n"
        "    assert_liquidity_void_htf_geometry,\n    register_liquidity_void_htf_runners,",
    ),
    ('FAMILY = "power-of-three-htf"', 'FAMILY = "liquidity-void-htf"'),
    ('NEXT_FAMILY = "liquidity-void-htf"', 'NEXT_FAMILY = "volume-imbalance-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "liquidity-void-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "volume-imbalance-htf"',
    ),
    (
        "TURTLE_SOUP_EXHAUSTED = True\n",
        "TURTLE_SOUP_EXHAUSTED = True\nPOWER_OF_THREE_EXHAUSTED = True\n",
    ),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_power_of_three_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_liquidity_void_htf_2026_12_10"',
    ),
    (
        '"dist_max": DIST_MAX_H1,\n        "min_raid_atr": MIN_RAID_ATR,',
        '"fill_max": FILL_MAX_H1,\n        "min_void_atr": MIN_VOID_ATR,',
    ),
    (
        '"dist_max": DIST_MAX_H4,\n        "min_raid_atr": MIN_RAID_ATR,',
        '"fill_max": FILL_MAX_H4,\n        "min_void_atr": MIN_VOID_ATR,',
    ),
    (
        '"dist_max": int(_tf["dist_max"]),\n                "min_raid_atr": float(_tf["min_raid_atr"]),',
        '"fill_max": int(_tf["fill_max"]),\n                "min_void_atr": float(_tf["min_void_atr"]),',
    ),
    (
        'f"{symbol}-AMDHTF-{spec[\'tf\']}"\n'
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-D{int(spec[\'dist_max\'])}"\n'
        '        f"-R{float(spec[\'min_raid_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        'f"{symbol}-LVHTF-{spec[\'tf\']}"\n'
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-F{int(spec[\'fill_max\'])}"\n'
        '        f"-V{float(spec[\'min_void_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
    ),
    ('"runner": "power_of_three_htf"', '"runner": "liquidity_void_htf"'),
    (
        '"dist_max": int(spec["dist_max"]),\n'
        '                        "min_raid_atr": float(spec["min_raid_atr"]),',
        '"fill_max": int(spec["fill_max"]),\n'
        '                        "min_void_atr": float(spec["min_void_atr"]),',
    ),
]

for a, b in pairs:
    if a not in out:
        raise SystemExit(f"missing pair A:\n{a[:200]}")
    out = out.replace(a, b)

old_h = (
    "f\"{symbol} {spec['tf']} power-of-three-AMD \"\n"
    "                        f\"dist_max={spec['dist_max']} \"\n"
    "                        f\"min_raid={spec['min_raid_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"Asia Accumul → Manip raid ≥0.15ATR [7,16) → Dist past mid FADE \"\n"
    "                        f\"(≠ Judas London-only / TurtleSoup prior-day / NWOG); \"\n"
    "                        f\"clock hold≈{hold_h:.0f}h; oil_mass=0; \"\n"
    "                        f\"≠ turtle-soup / nwog-reclaim / ote-reclaim / silver-bullet / judas-swing / \"\n"
    "                        f\"smt-divergence / cisd-reclaim / rejection-block / propulsion-block / \"\n"
    "                        f\"BPR-zone / IFVG / FVG-fill-fade / inducement-raid / eqh-eql-raid / \"\n"
    "                        f\"choch-reclaim / mss-bos / displacement-leg / breaker / OB / \"\n"
    "                        f\"LSR / failed-BO-fade / Donchian-BO-retest / MQ-ER / \"\n"
    "                        f\"meanrev-stat / bar-pattern / session-range-break / ORB / \"\n"
    "                        f\"calendar / overnight-gap-continuation / W33-FAILFADE / leadlag\""
)
new_h = (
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
if old_h not in out:
    raise SystemExit("hypothesis block missing")
out = out.replace(old_h, new_h)

more = [
    (
        'need = int(spec["atr_len"]) + int(spec["dist_max"]) + 16',
        'need = int(spec["atr_len"]) + int(spec["fill_max"]) + 16',
    ),
    ('"kind": "POWER_OF_THREE_HTF_COARSE_WF"', '"kind": "LIQUIDITY_VOID_HTF_COARSE_WF"'),
    (
        '"entry_rule": "asia_accum_manip_raid_dist_past_mid_fade"',
        '"entry_rule": "true_2bar_liquidity_void_zone_touch_fill_fade"',
    ),
    (
        '"dist_max": int(spec["dist_max"]),\n            "min_raid_atr": float(spec["min_raid_atr"]),',
        '"fill_max": int(spec["fill_max"]),\n            "min_void_atr": float(spec["min_void_atr"]),',
    ),
    ('"wave": "THICK_EDGE_POWER_OF_THREE_HTF"', '"wave": "THICK_EDGE_LIQUIDITY_VOID_HTF"'),
    (
        '"uses_power_of_three": True,\n            "not_turtle_soup": True,\n            "not_judas_swing": True,\n            "not_nwog_reclaim": True',
        '"uses_liquidity_void": True,\n            "not_power_of_three": True,\n            "not_turtle_soup": True,\n            "not_judas_swing": True,\n            "not_nwog_reclaim": True',
    ),
    (
        '"turtle_soup_exhausted_honored": TURTLE_SOUP_EXHAUSTED,\n            "power_of_three_amd": True',
        '"turtle_soup_exhausted_honored": TURTLE_SOUP_EXHAUSTED,\n            "power_of_three_exhausted_honored": POWER_OF_THREE_EXHAUSTED,\n            "liquidity_void_fill": True',
    ),
    ('"source": "power_of_three_htf_resample_wf"', '"source": "liquidity_void_htf_resample_wf"'),
    (
        '"dist_max": row.get("dist_max"),\n                "min_raid_atr": row.get("min_raid_atr"),',
        '"fill_max": row.get("fill_max"),\n                "min_void_atr": row.get("min_void_atr"),',
    ),
    ("assert_power_of_three_htf_geometry()", "assert_liquidity_void_htf_geometry()"),
    ('"seal": "THICK_EDGE_POWER_OF_THREE_HTF"', '"seal": "THICK_EDGE_LIQUIDITY_VOID_HTF"'),
    (
        '"title": "thick-edge candidate: Power of Three (AMD) HTF"',
        '"title": "thick-edge candidate: Liquidity Void (true 2-bar gap fill) HTF"',
    ),
    (
        '"dist_max_h1": DIST_MAX_H1,\n        "dist_max_h4": DIST_MAX_H4,\n        "min_raid_atr": MIN_RAID_ATR,',
        '"fill_max_h1": FILL_MAX_H1,\n        "fill_max_h4": FILL_MAX_H4,\n        "min_void_atr": MIN_VOID_ATR,',
    ),
    (
        "register_power_of_three_htf_runners(w19, mods[\"wave2_coarse_bt_v1\"])",
        "register_liquidity_void_htf_runners(w19, mods[\"wave2_coarse_bt_v1\"])",
    ),
    (
        'f"dist_h1={DIST_MAX_H1} dist_h4={DIST_MAX_H4} "\n'
        '        f"min_raid={MIN_RAID_ATR}"',
        'f"fill_h1={FILL_MAX_H1} fill_h4={FILL_MAX_H4} "\n'
        '        f"min_void={MIN_VOID_ATR}"',
    ),
    (
        '"dist_max": r.get("dist_max"),\n                "min_raid_atr": r.get("min_raid_atr"),',
        '"fill_max": r.get("fill_max"),\n                "min_void_atr": r.get("min_void_atr"),',
    ),
]

for a, b in more:
    c = out.count(a)
    if c == 0:
        print("WARN missing:", repr(a[:100]))
    else:
        out = out.replace(a, b)
        print("ok", repr(a[:60]), "x", c)

old_mech = (
    '"Power of Three HTF (AMD): Asia Accumul [0,7); "\n'
    '            f"Manip raid ≥{MIN_RAID_ATR}·ATR in [7,16) UTC "\n'
    '            "→ within dist_max reclaim + close past Asia mid → FADE raid; "\n'
    '            "mode∈{AmdBoth,AmdLong,AmdShort}; "\n'
    '            "≠ Judas London-only reclaim; ≠ TurtleSoup prior-day; ≠ NWOG; "\n'
    '            "≠ OTE/SB/SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
    '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"'
)
new_mech = (
    '"Liquidity Void HTF: true 2-bar gap LV "\n'
    '            f"(low[i]>high[i-1] / high[i]<low[i-1]) ≥{MIN_VOID_ATR}·ATR "\n'
    '            "→ within fill_max first zone touch → FILL FADE (−impulse); "\n'
    '            "mode∈{VoidBoth,VoidLong,VoidShort}; "\n'
    '            "≠ 3-candle FVG-fill; ≠ SB killzone FVG; ≠ overnight hole; ≠ NWOG; ≠ AMD; "\n'
    '            "≠ OTE/SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
    '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar/mitigation-block"'
)
if old_mech not in out:
    raise SystemExit("mechanism block missing")
out = out.replace(old_mech, new_mech)

out = out.replace(
    "nwog-reclaim-htf (FAMILY_EXHAUSTED); turtle-soup-htf (FAMILY_EXHAUSTED)",
    "nwog-reclaim-htf (FAMILY_EXHAUSTED); turtle-soup-htf (FAMILY_EXHAUSTED); "
    "power-of-three-htf (FAMILY_EXHAUSTED)",
)
out = out.replace(
    '"turtle_soup_status": "FAMILY_EXHAUSTED",',
    '"turtle_soup_status": "FAMILY_EXHAUSTED",\n        "power_of_three_status": "FAMILY_EXHAUSTED",',
)
out = out.replace(
    '"no_turtle_soup_restart": True,',
    '"no_turtle_soup_restart": True,\n            "no_power_of_three_restart": True,',
)
out = out.replace("THICK_EDGE_AMDHTF", "THICK_EDGE_LVHTF")
out = out.replace("H-AMDHTF-", "H-LVHTF-")
out = out.replace("THICK_EDGE_POWER_OF_THREE_HTF", "THICK_EDGE_LIQUIDITY_VOID_HTF")
out = out.replace("thick-edge-power-of-three-htf", "thick-edge-liquidity-void-htf")
out = out.replace(
    "厚邊族 power-of-three-htf",
    "厚邊族 liquidity-void-htf",
)
out = out.replace(
    "（liquidity-void；≠ AMD／TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    "（volume-imbalance；≠ LV／AMD／TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
)
out = out.replace(
    "下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／"
    "非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／"
    "非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／"
    "非 PowerOfThree＝",
    "下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／"
    "非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／"
    "非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／"
    "非 PowerOfThree／非 LiquidityVoid＝",
)
out = out.replace(
    '"turtle_soup_exhausted": TURTLE_SOUP_EXHAUSTED,',
    '"turtle_soup_exhausted": TURTLE_SOUP_EXHAUSTED,\n        "power_of_three_exhausted": POWER_OF_THREE_EXHAUSTED,',
)
out = out.replace(
    "MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup 維持 `FAMILY_EXHAUSTED`",
    "MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree 維持 `FAMILY_EXHAUSTED`",
)
out = out.replace(
    '"mode_name": str(spec["mode_name"]),\n            "dist_max":',
    '"mode_name": str(spec["mode_name"]),\n            "fill_max":',
)
out = out.replace(
    '"min_raid_atr": float(spec["min_raid_atr"]),',
    '"min_void_atr": float(spec["min_void_atr"]),',
)
out = out.replace(
    '"dist_max": int(spec["dist_max"]),',
    '"fill_max": int(spec["fill_max"]),',
)

# Row field rename leftovers in disclosure/summary
out = out.replace('"dist_max": row.get("dist_max")', '"fill_max": row.get("fill_max")')
out = out.replace('"min_raid_atr": row.get("min_raid_atr")', '"min_void_atr": row.get("min_void_atr")')
out = out.replace('"dist_max": r.get("dist_max")', '"fill_max": r.get("fill_max")')
out = out.replace('"min_raid_atr": r.get("min_raid_atr")', '"min_void_atr": r.get("min_void_atr")')

dst = ROOT / "liquidity_void_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print("wrote", dst, "lines", len(out.splitlines()))

text = dst.read_text(encoding="utf-8")
for k in [
    "MIN_VOID_ATR",
    "FILL_MAX_H1",
    "register_liquidity_void_htf_runners",
    "volume-imbalance-htf",
    "POWER_OF_THREE_EXHAUSTED",
    "liquidity-void-htf",
    "thick_edge_liquidity_void_htf_2026_12_10",
]:
    print("NEED", k, k in text)
for k in [
    "MIN_RAID_ATR",
    "DIST_MAX_H1",
    "register_power_of_three_htf_runners",
    "AmdBoth",
    "assert_power_of_three",
    "thick_edge_power_of_three",
    "liquidity-void-htf\"",  # NEXT_FAMILY should NOT still point to self
]:
    print("BAD", k, text.count(k))
