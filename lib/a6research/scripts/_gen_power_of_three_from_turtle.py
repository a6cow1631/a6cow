"""One-shot generator: adapt turtle_soup_htf_v1.py → power_of_three_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "turtle_soup_htf_v1.py").read_text(encoding="utf-8")
out = src

old_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE/NWOG 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG variants

Declared before results (no post-hoc expand / no gate relax):
  Family: turtle-soup-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; reclaim_max=48; min_pierce=0.10·ATR; mode∈{SoupBoth,SoupLong,SoupShort})
       H4 (TS=18; reclaim_max=18; min_pierce=0.10·ATR; same modes)
  Setup: Prior UTC-day H/L pierce ≥0.10·ATR → reclaim_max first close back inside → FADE
         ≠ Judas Asia / Donchian FBF / LSR / NWOG / OTE / SB / SMT / CISD / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

new_doc = '''"""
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

if old_doc not in out:
    raise SystemExit("header docstring missing")
out = out.replace(old_doc, new_doc, 1)

pairs = [
    (
        "from a6research.turtle_soup_htf_strats_v1 import",
        "from a6research.power_of_three_htf_strats_v1 import",
    ),
    (
        "MIN_PIERCE_ATR,\n    RECLAIM_MAX_H1,\n    RECLAIM_MAX_H4,\n    MODE_NAMES,\n"
        "    assert_turtle_soup_htf_geometry,\n    register_turtle_soup_htf_runners,",
        "MIN_RAID_ATR,\n    DIST_MAX_H1,\n    DIST_MAX_H4,\n    MODE_NAMES,\n"
        "    assert_power_of_three_htf_geometry,\n    register_power_of_three_htf_runners,",
    ),
    ('FAMILY = "turtle-soup-htf"', 'FAMILY = "power-of-three-htf"'),
    ('NEXT_FAMILY = "power-of-three-htf"', 'NEXT_FAMILY = "liquidity-void-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "power-of-three-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "liquidity-void-htf"',
    ),
    ("NWOG_EXHAUSTED = True\n", "NWOG_EXHAUSTED = True\nTURTLE_SOUP_EXHAUSTED = True\n"),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_turtle_soup_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_power_of_three_htf_2026_12_10"',
    ),
    (
        '"reclaim_max": RECLAIM_MAX_H1,\n        "min_pierce_atr": MIN_PIERCE_ATR,',
        '"dist_max": DIST_MAX_H1,\n        "min_raid_atr": MIN_RAID_ATR,',
    ),
    (
        '"reclaim_max": RECLAIM_MAX_H4,\n        "min_pierce_atr": MIN_PIERCE_ATR,',
        '"dist_max": DIST_MAX_H4,\n        "min_raid_atr": MIN_RAID_ATR,',
    ),
    (
        '"reclaim_max": int(_tf["reclaim_max"]),\n                "min_pierce_atr": float(_tf["min_pierce_atr"]),',
        '"dist_max": int(_tf["dist_max"]),\n                "min_raid_atr": float(_tf["min_raid_atr"]),',
    ),
    (
        'f"{symbol}-SOUPHTF-{spec[\'tf\']}"\n'
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-RC{int(spec[\'reclaim_max\'])}"\n'
        '        f"-P{float(spec[\'min_pierce_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        'f"{symbol}-AMDHTF-{spec[\'tf\']}"\n'
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-D{int(spec[\'dist_max\'])}"\n'
        '        f"-R{float(spec[\'min_raid_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
    ),
    ('"runner": "turtle_soup_htf"', '"runner": "power_of_three_htf"'),
    (
        '"reclaim_max": int(spec["reclaim_max"]),\n'
        '                        "min_pierce_atr": float(spec["min_pierce_atr"]),',
        '"dist_max": int(spec["dist_max"]),\n'
        '                        "min_raid_atr": float(spec["min_raid_atr"]),',
    ),
]

for a, b in pairs:
    if a not in out:
        raise SystemExit(f"missing pair A:\n{a[:160]}")
    out = out.replace(a, b)

old_h = (
    "f\"{symbol} {spec['tf']} turtle-soup \"\n"
    "                        f\"reclaim_max={spec['reclaim_max']} \"\n"
    "                        f\"min_pierce={spec['min_pierce_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"prior-UTC-day H/L pierce → close reclaim FADE \"\n"
    "                        f\"(≠ Judas Asia / Donchian FBF / LSR / NWOG); \"\n"
    "                        f\"clock hold≈{hold_h:.0f}h; oil_mass=0; \"\n"
    "                        f\"≠ nwog-reclaim / ote-reclaim / silver-bullet / judas-swing / \"\n"
    "                        f\"smt-divergence / cisd-reclaim / rejection-block / propulsion-block / \"\n"
    "                        f\"BPR-zone / IFVG / FVG-fill-fade / inducement-raid / eqh-eql-raid / \"\n"
    "                        f\"choch-reclaim / mss-bos / displacement-leg / breaker / OB / \"\n"
    "                        f\"LSR / failed-BO-fade / Donchian-BO-retest / MQ-ER / \"\n"
    "                        f\"meanrev-stat / bar-pattern / session-range-break / ORB / \"\n"
    "                        f\"calendar / overnight-gap-continuation / W33-FAILFADE / leadlag\""
)
new_h = (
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
if old_h not in out:
    raise SystemExit("hypothesis block missing")
out = out.replace(old_h, new_h)

more = [
    (
        'need = int(spec["atr_len"]) + int(spec["reclaim_max"]) + 16',
        'need = int(spec["atr_len"]) + int(spec["dist_max"]) + 16',
    ),
    ('"kind": "TURTLE_SOUP_HTF_COARSE_WF"', '"kind": "POWER_OF_THREE_HTF_COARSE_WF"'),
    (
        '"entry_rule": "prior_utc_day_hl_pierce_close_reclaim_fade"',
        '"entry_rule": "asia_accum_manip_raid_dist_past_mid_fade"',
    ),
    (
        '"reclaim_max": int(spec["reclaim_max"]),\n            "min_pierce_atr": float(spec["min_pierce_atr"]),',
        '"dist_max": int(spec["dist_max"]),\n            "min_raid_atr": float(spec["min_raid_atr"]),',
    ),
    ('"wave": "THICK_EDGE_TURTLE_SOUP_HTF"', '"wave": "THICK_EDGE_POWER_OF_THREE_HTF"'),
    (
        '"uses_turtle_soup": True,\n            "not_nwog_reclaim": True',
        '"uses_power_of_three": True,\n            "not_turtle_soup": True,\n            "not_judas_swing": True,\n            "not_nwog_reclaim": True',
    ),
    (
        '"nwog_exhausted_honored": NWOG_EXHAUSTED,\n            "turtle_soup_fade": True',
        '"nwog_exhausted_honored": NWOG_EXHAUSTED,\n            "turtle_soup_exhausted_honored": TURTLE_SOUP_EXHAUSTED,\n            "power_of_three_amd": True',
    ),
    ('"source": "turtle_soup_htf_resample_wf"', '"source": "power_of_three_htf_resample_wf"'),
    (
        '"reclaim_max": row.get("reclaim_max"),\n                "min_pierce_atr": row.get("min_pierce_atr"),',
        '"dist_max": row.get("dist_max"),\n                "min_raid_atr": row.get("min_raid_atr"),',
    ),
    ("assert_turtle_soup_htf_geometry()", "assert_power_of_three_htf_geometry()"),
    ('"seal": "THICK_EDGE_TURTLE_SOUP_HTF"', '"seal": "THICK_EDGE_POWER_OF_THREE_HTF"'),
    (
        '"title": "thick-edge candidate: Turtle Soup prior-day H/L fade HTF"',
        '"title": "thick-edge candidate: Power of Three (AMD) HTF"',
    ),
    (
        '"reclaim_max_h1": RECLAIM_MAX_H1,\n        "reclaim_max_h4": RECLAIM_MAX_H4,\n        "min_pierce_atr": MIN_PIERCE_ATR,',
        '"dist_max_h1": DIST_MAX_H1,\n        "dist_max_h4": DIST_MAX_H4,\n        "min_raid_atr": MIN_RAID_ATR,',
    ),
    (
        "register_turtle_soup_htf_runners(w19, mods[\"wave2_coarse_bt_v1\"])",
        "register_power_of_three_htf_runners(w19, mods[\"wave2_coarse_bt_v1\"])",
    ),
    (
        'f"reclaim_h1={RECLAIM_MAX_H1} reclaim_h4={RECLAIM_MAX_H4} "\n'
        '        f"min_pierce={MIN_PIERCE_ATR}"',
        'f"dist_h1={DIST_MAX_H1} dist_h4={DIST_MAX_H4} "\n'
        '        f"min_raid={MIN_RAID_ATR}"',
    ),
    (
        '"reclaim_max": r.get("reclaim_max"),\n                "min_pierce_atr": r.get("min_pierce_atr"),',
        '"dist_max": r.get("dist_max"),\n                "min_raid_atr": r.get("min_raid_atr"),',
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
    '"Turtle Soup HTF: prior UTC-day H/L; "\n'
    '            f"|pierce|≥{MIN_PIERCE_ATR}·ATR beyond prior extreme "\n'
    '            "→ within reclaim_max first close back inside → FADE pierce; "\n'
    '            "mode∈{SoupBoth,SoupLong,SoupShort}; "\n'
    '            "≠ Judas Asia window; ≠ Donchian FBF; ≠ LSR/EQH; ≠ NWOG; "\n'
    '            "≠ OTE/SB/SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
    '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"'
)
new_mech = (
    '"Power of Three HTF (AMD): Asia Accumul [0,7); "\n'
    '            f"Manip raid ≥{MIN_RAID_ATR}·ATR in [7,16) UTC "\n'
    '            "→ within dist_max reclaim + close past Asia mid → FADE raid; "\n'
    '            "mode∈{AmdBoth,AmdLong,AmdShort}; "\n'
    '            "≠ Judas London-only reclaim; ≠ TurtleSoup prior-day; ≠ NWOG; "\n'
    '            "≠ OTE/SB/SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
    '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"'
)
if old_mech not in out:
    raise SystemExit("mechanism block missing")
out = out.replace(old_mech, new_mech)

out = out.replace(
    "silver-bullet-htf (FAMILY_EXHAUSTED); ote-reclaim-htf (FAMILY_EXHAUSTED); "
    "nwog-reclaim-htf (FAMILY_EXHAUSTED)",
    "silver-bullet-htf (FAMILY_EXHAUSTED); ote-reclaim-htf (FAMILY_EXHAUSTED); "
    "nwog-reclaim-htf (FAMILY_EXHAUSTED); turtle-soup-htf (FAMILY_EXHAUSTED)",
)
out = out.replace(
    '"nwog_status": "FAMILY_EXHAUSTED",',
    '"nwog_status": "FAMILY_EXHAUSTED",\n        "turtle_soup_status": "FAMILY_EXHAUSTED",',
)
out = out.replace(
    '"no_nwog_restart": True,',
    '"no_nwog_restart": True,\n            "no_turtle_soup_restart": True,',
)
out = out.replace("THICK_EDGE_SOUPHTF", "THICK_EDGE_AMDHTF")
out = out.replace("H-SOUPHTF-", "H-AMDHTF-")
out = out.replace("THICK_EDGE_TURTLE_SOUP_HTF", "THICK_EDGE_POWER_OF_THREE_HTF")
out = out.replace("thick-edge-turtle-soup-htf", "thick-edge-power-of-three-htf")
out = out.replace(
    "厚邊族 turtle-soup-htf",
    "厚邊族 power-of-three-htf",
)
out = out.replace(
    "（power-of-three AMD；≠ TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    "（liquidity-void；≠ AMD／TurtleSoup／NWOG／OTE／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
)
out = out.replace(
    "下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／"
    "非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／"
    "非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup＝",
    "下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／"
    "非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／"
    "非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／"
    "非 PowerOfThree＝",
)
out = out.replace(
    '"nwog_exhausted": NWOG_EXHAUSTED,',
    '"nwog_exhausted": NWOG_EXHAUSTED,\n        "turtle_soup_exhausted": TURTLE_SOUP_EXHAUSTED,',
)
out = out.replace(
    "MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG 維持 `FAMILY_EXHAUSTED`",
    "MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup 維持 `FAMILY_EXHAUSTED`",
)
out = out.replace(
    '"mode_name": str(spec["mode_name"]),\n            "reclaim_max":',
    '"mode_name": str(spec["mode_name"]),\n            "dist_max":',
)
out = out.replace(
    '"min_pierce_atr": float(spec["min_pierce_atr"]),',
    '"min_raid_atr": float(spec["min_raid_atr"]),',
)
out = out.replace(
    '"reclaim_max": int(spec["reclaim_max"]),',
    '"dist_max": int(spec["dist_max"]),',
)

dst = ROOT / "power_of_three_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print("wrote", dst, "lines", len(out.splitlines()))

text = dst.read_text(encoding="utf-8")
for k in [
    "MIN_RAID_ATR",
    "DIST_MAX_H1",
    "register_power_of_three_htf_runners",
    "liquidity-void-htf",
    "TURTLE_SOUP_EXHAUSTED",
    "power-of-three-htf",
    "thick_edge_power_of_three_htf_2026_12_10",
]:
    print("NEED", k, k in text)
for k in [
    "MIN_PIERCE_ATR",
    "RECLAIM_MAX_H1",
    "register_turtle_soup_htf_runners",
    "SoupBoth",
    "assert_turtle_soup",
    "thick_edge_turtle_soup",
]:
    print("BAD", k, text.count(k))
