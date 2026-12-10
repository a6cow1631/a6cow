"""One-shot generator: adapt mmxm_htf_v1.py → ipda_data_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "mmxm_htf_v1.py").read_text(encoding="utf-8")
out = src

old_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE/NWOG/Soup/POT/LV 0/24;
    VolumeImbalance 1/24 PASS_BELOW; UnfinishedAuction 2/24 PASS_BELOW; PoorHighLow 0/24 EXHAUSTED;
    ConsequentEncroachment 0/24 EXHAUSTED; PremiumDiscount 0/24 EXHAUSTED; BISI/SIBI 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG /
    TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance / UnfinishedAuction /
    PoorHighLow / ConsequentEncroachment / PremiumDiscount / BISI-SIBI variants
  - Name lock: NOT mitigation-block (OB-mitigation collision)

Declared before results (no post-hoc expand / no gate relax):
  Family: mmxm-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; lookback=24; min_sweep=0.15ATR; min_range=0.80ATR; mode∈{MxBoth,MxLong,MxShort})
       H4 (TS=18; retest_max=18; lookback=12; same sweep/modes)
  Setup: Lookback consolidation → wick-sweep beyond extreme with CLOSE back inside → body retest FADE
         ≠ BISI close-through WITH / Judas Asia-London / TurtleSoup prior-day / AMD / LSR / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; Judas/SB/OTE/NWOG/Soup/POT/LV 0/24;
    VolumeImbalance 1/24 PASS_BELOW; UnfinishedAuction 2/24 PASS_BELOW; PoorHighLow 0/24 EXHAUSTED;
    ConsequentEncroachment 0/24 EXHAUSTED; PremiumDiscount 0/24 EXHAUSTED; BISI/SIBI 0/24 EXHAUSTED;
    MMXM 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar-seasonality / session-range-break / bar-pattern / meanrev-stat / MQ / BO-retest /
    FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch / eqh-eql /
    inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet / OTE / NWOG /
    TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance / UnfinishedAuction /
    PoorHighLow / ConsequentEncroachment / PremiumDiscount / BISI-SIBI / MMXM variants
  - Name lock: NOT mitigation-block (OB-mitigation collision)

Declared before results (no post-hoc expand / no gate relax):
  Family: ipda-data-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; period=iso_week; touch=0.10ATR; break=0.15ATR; range≥0.80ATR; mode∈{IpdaBoth,IpdaLong,IpdaShort})
       H4 (TS=18; retest_max=18; period=calendar_month; same touch/break/modes)
  Setup: Prior calendar data H/L → first extreme-band touch → WITH delivery into data range
         ≠ MMXM lookback sweep FADE / TurtleSoup prior-day FADE / PD outer fade / NWOG / BISI / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

if old_doc not in out:
    raise SystemExit("header docstring missing")
out = out.replace(old_doc, new_doc, 1)

pairs = [
    (
        "from a6research.mmxm_htf_strats_v1 import",
        "from a6research.ipda_data_htf_strats_v1 import",
    ),
    (
        "MIN_SWEEP_ATR,\n    MIN_RANGE_ATR,\n"
        "    RANGE_LOOKBACK_H1,\n    RANGE_LOOKBACK_H4,\n"
        "    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n    assert_mmxm_htf_geometry,\n"
        "    register_mmxm_htf_runners,",
        "MIN_RANGE_ATR,\n    MIN_TOUCH_ATR,\n    MIN_BREAK_ATR,\n"
        "    PERIOD_KIND_H1,\n    PERIOD_KIND_H4,\n"
        "    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n    assert_ipda_data_htf_geometry,\n"
        "    register_ipda_data_htf_runners,",
    ),
    ('FAMILY = "mmxm-htf"', 'FAMILY = "ipda-data-htf"'),
    ('NEXT_FAMILY = "ipda-data-htf"', 'NEXT_FAMILY = "ndog-reclaim-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "ipda-data-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "ndog-reclaim-htf"',
    ),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_mmxm_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_ipda_data_htf_2026_12_10"',
    ),
    ('"runner": "mmxm_htf"', '"runner": "ipda_data_htf"'),
]

for a, b in pairs:
    if a not in out:
        raise SystemExit(f"missing pair A:\n{a[:240]}")
    out = out.replace(a, b)

old_flags = "BISI_SIBI_EXHAUSTED = True\n"
new_flags = (
    "BISI_SIBI_EXHAUSTED = True\n"
    "MMXM_EXHAUSTED = True\n"
)
if old_flags not in out:
    raise SystemExit("BISI flag missing")
out = out.replace(old_flags, new_flags, 1)

old_tf = '''TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "range_lookback": RANGE_LOOKBACK_H1,
        "min_sweep_atr": MIN_SWEEP_ATR,
        "min_range_atr": MIN_RANGE_ATR,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "range_lookback": RANGE_LOOKBACK_H4,
        "min_sweep_atr": MIN_SWEEP_ATR,
        "min_range_atr": MIN_RANGE_ATR,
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
        "period_kind": PERIOD_KIND_H1,
        "min_touch_atr": MIN_TOUCH_ATR,
        "min_break_atr": MIN_BREAK_ATR,
        "min_range_atr": MIN_RANGE_ATR,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "period_kind": PERIOD_KIND_H4,
        "min_touch_atr": MIN_TOUCH_ATR,
        "min_break_atr": MIN_BREAK_ATR,
        "min_range_atr": MIN_RANGE_ATR,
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
                "min_sweep_atr": float(_tf["min_sweep_atr"]),
                "min_range_atr": float(_tf["min_range_atr"]),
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
                "period_kind": str(_tf["period_kind"]),
                "min_touch_atr": float(_tf["min_touch_atr"]),
                "min_break_atr": float(_tf["min_break_atr"]),
                "min_range_atr": float(_tf["min_range_atr"]),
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
        f"{symbol}-MXHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}-LB{int(spec['range_lookback'])}"
        f"-S{float(spec['min_sweep_atr']):.2f}"
        f"-R{float(spec['min_range_atr']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )'''

new_cell = '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    pk = str(spec["period_kind"]).replace("_", "")[:6]
    return (
        f"{symbol}-IPDAHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}-P{pk}"
        f"-T{float(spec['min_touch_atr']):.2f}"
        f"-B{float(spec['min_break_atr']):.2f}"
        f"-R{float(spec['min_range_atr']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )'''
if old_cell not in out:
    raise SystemExit("cell_id missing")
out = out.replace(old_cell, new_cell, 1)

old_params = '''                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "retest_max": int(spec["retest_max"]),
                        "range_lookback": int(spec["range_lookback"]),
                        "min_sweep_atr": float(spec["min_sweep_atr"]),
                        "min_range_atr": float(spec["min_range_atr"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} mmxm "
                        f"retest_max={spec['retest_max']} "
                        f"lookback={spec['range_lookback']} "
                        f"min_sweep={spec['min_sweep_atr']} "
                        f"min_range={spec['min_range_atr']} "
                        f"mode={spec['mode_name']} "
                        f"lookback-range wick-sweep close-inside → body retest FADE delivery "
                        f"(≠ BISI close-through WITH / Judas Asia-London / TurtleSoup prior-day / "
                        f"AMD POT / LSR / PD / CE / OTE / VI / LV / PHL / UA / SB); "
                        f"clock hold≈{hold_h:.0f}h; oil_mass=0; "
                        f"≠ mmxm / premium-discount / consequent-encroachment / "
                        f"poor-high-low / unfinished-auction / volume-imbalance / liquidity-void / "
                        f"power-of-three / turtle-soup / nwog-reclaim / ote-reclaim / "
                        f"silver-bullet / judas-swing / smt-divergence / cisd-reclaim / "
                        f"rejection-block / propulsion-block / BPR-zone / IFVG / "
                        f"FVG-fill-fade / inducement-raid / eqh-eql-raid / choch-reclaim / "
                        f"mss-bos / displacement-leg / breaker / OB / LSR / failed-BO-fade / "
                        f"Donchian-BO-retest / MQ-ER / meanrev-stat / bar-pattern / "
                        f"session-range-break / ORB / calendar / overnight-gap / "
                        f"W33-FAILFADE-retune / xasset-leadlag / mitigation-block"
                    ),'''

new_params = '''                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "retest_max": int(spec["retest_max"]),
                        "period_kind": str(spec["period_kind"]),
                        "min_touch_atr": float(spec["min_touch_atr"]),
                        "min_break_atr": float(spec["min_break_atr"]),
                        "min_range_atr": float(spec["min_range_atr"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} ipda-data "
                        f"retest_max={spec['retest_max']} "
                        f"period={spec['period_kind']} "
                        f"min_touch={spec['min_touch_atr']} "
                        f"min_break={spec['min_break_atr']} "
                        f"min_range={spec['min_range_atr']} "
                        f"mode={spec['mode_name']} "
                        f"prior calendar data H/L → first extreme touch WITH into range "
                        f"(≠ MMXM lookback sweep FADE / TurtleSoup prior-day FADE / PD outer / "
                        f"NWOG / BISI WITH / Judas / AMD / CE / OTE / VI / LV / PHL / UA / SB); "
                        f"clock hold≈{hold_h:.0f}h; oil_mass=0; "
                        f"≠ mmxm / bisi-sibi / premium-discount / consequent-encroachment / "
                        f"poor-high-low / unfinished-auction / volume-imbalance / liquidity-void / "
                        f"power-of-three / turtle-soup / nwog-reclaim / ote-reclaim / "
                        f"silver-bullet / judas-swing / smt-divergence / cisd-reclaim / "
                        f"rejection-block / propulsion-block / BPR-zone / IFVG / "
                        f"FVG-fill-fade / inducement-raid / eqh-eql-raid / choch-reclaim / "
                        f"mss-bos / displacement-leg / breaker / OB / LSR / failed-BO-fade / "
                        f"Donchian-BO-retest / MQ-ER / meanrev-stat / bar-pattern / "
                        f"session-range-break / ORB / calendar-seasonality / overnight-gap / "
                        f"W33-FAILFADE-retune / xasset-leadlag / mitigation-block"
                    ),'''
if old_params not in out:
    raise SystemExit("build_books params block missing")
out = out.replace(old_params, new_params, 1)

# Bulk renames (order matters)
text_pairs = [
    ("mmxm_htf", "ipda_data_htf"),
    ("MMXM_HTF", "IPDA_DATA_HTF"),
    ("mmxm-htf", "ipda-data-htf"),
    ("thick_edge_mmxm_htf", "thick_edge_ipda_data_htf"),
    ("THICK_EDGE_MXHTF", "THICK_EDGE_IPDAHTF"),
    ("THICK_EDGE_MMXM_HTF", "THICK_EDGE_IPDA_DATA_HTF"),
    ("MXHTF", "IPDAHTF"),
    ("MxBoth", "IpdaBoth"),
    ("MxLong", "IpdaLong"),
    ("MxShort", "IpdaShort"),
    ("assert_mmxm_htf_geometry", "assert_ipda_data_htf_geometry"),
    ("register_mmxm_htf_runners", "register_ipda_data_htf_runners"),
    ("uses_mmxm", "uses_ipda_data"),
    ("mmxm_body_fade_delivery", "ipda_data_extreme_with"),
    ("mmxm_fade_delivery", "ipda_data_with"),
    ("mmxm_lookback_sweep_body_fade", "ipda_prior_data_extreme_with"),
    ("mmxm_fill", "ipda_data_fill"),
]
for a, b in text_pairs:
    out = out.replace(a, b)

# Fix family string if bulk over-replaced NEXT already set
# (NEXT_FAMILY already set to ndog before bulk; bulk may have changed mmxm-htf refs only)

# Remap knobs that still say sweep/lookback
out = out.replace(
    '"range_lookback": int(spec["range_lookback"]),\n            "min_sweep_atr": float(spec["min_sweep_atr"]),\n            "min_range_atr": float(spec["min_range_atr"]),',
    '"period_kind": str(spec["period_kind"]),\n            "min_touch_atr": float(spec["min_touch_atr"]),\n            "min_break_atr": float(spec["min_break_atr"]),\n            "min_range_atr": float(spec["min_range_atr"]),',
)
out = out.replace(
    '"min_sweep_atr": float(spec["min_sweep_atr"]),',
    '"min_touch_atr": float(spec["min_touch_atr"]),',
)
out = out.replace(
    '"range_lookback": int(spec["range_lookback"]),',
    '"period_kind": str(spec["period_kind"]),',
)
out = out.replace(
    '"min_sweep_atr": row.get("min_sweep_atr"),\n                "range_lookback": row.get("range_lookback"),\n                "min_range_atr": row.get("min_range_atr"),',
    '"period_kind": row.get("period_kind"),\n                "min_touch_atr": row.get("min_touch_atr"),\n                "min_break_atr": row.get("min_break_atr"),\n                "min_range_atr": row.get("min_range_atr"),',
)
out = out.replace(
    '"min_sweep_atr": row.get("min_sweep_atr"),',
    '"min_touch_atr": row.get("min_touch_atr"),',
)
out = out.replace(
    '"range_lookback": row.get("range_lookback"),',
    '"period_kind": row.get("period_kind"),\n                "min_break_atr": row.get("min_break_atr"),',
)

# Scope knobs
out = out.replace(
    '"range_lookback_h1": RANGE_LOOKBACK_H1,\n        "range_lookback_h4": RANGE_LOOKBACK_H4,\n        "min_sweep_atr": MIN_SWEEP_ATR,\n        "min_range_atr": MIN_RANGE_ATR,',
    '"period_kind_h1": PERIOD_KIND_H1,\n        "period_kind_h4": PERIOD_KIND_H4,\n        "min_touch_atr": MIN_TOUCH_ATR,\n        "min_break_atr": MIN_BREAK_ATR,\n        "min_range_atr": MIN_RANGE_ATR,',
)
out = out.replace(
    "f\"lookback_h1={RANGE_LOOKBACK_H1} lookback_h4={RANGE_LOOKBACK_H4} "
    'min_sweep={MIN_SWEEP_ATR} min_range={MIN_RANGE_ATR}"',
    'f"period_h1={PERIOD_KIND_H1} period_h4={PERIOD_KIND_H4} '
    'min_touch={MIN_TOUCH_ATR} min_break={MIN_BREAK_ATR} min_range={MIN_RANGE_ATR}"',
)

# Mechanism narrative
out = out.replace(
    "Lookback consolidation wick-sweep close-inside → body retest FADE delivery",
    "Prior calendar data H/L → first extreme touch WITH delivery into range",
)
out = out.replace(
    "MMXM lookback sweep≥0.15ATR range≥0.80ATR",
    "IPDA prior data period touch≥0.10ATR break≥0.15ATR range≥0.80ATR",
)
out = out.replace(
    "MMXM HTF: lookback consolidation range ",
    "IPDA-data HTF: prior calendar data range ",
)

# Exhausted context append MMXM
out = out.replace(
    "bisi-sibi-htf (FAMILY_EXHAUSTED)",
    "bisi-sibi-htf (FAMILY_EXHAUSTED); mmxm-htf (FAMILY_EXHAUSTED)",
)

out = out.replace(
    '"bisi_sibi_status": "FAMILY_EXHAUSTED",',
    '"bisi_sibi_status": "FAMILY_EXHAUSTED",\n        "mmxm_status": "FAMILY_EXHAUSTED",',
)
out = out.replace(
    '"no_bisi_sibi_restart": True,',
    '"no_bisi_sibi_restart": True,\n            "no_mmxm_restart": True,',
)
out = out.replace(
    '"bisi_sibi_exhausted": BISI_SIBI_EXHAUSTED,',
    '"bisi_sibi_exhausted": BISI_SIBI_EXHAUSTED,\n        "mmxm_exhausted": MMXM_EXHAUSTED,',
)
out = out.replace(
    '"bisi_sibi_exhausted_honored": BISI_SIBI_EXHAUSTED,\n            "not_bisi_sibi": True,',
    '"bisi_sibi_exhausted_honored": BISI_SIBI_EXHAUSTED,\n            "not_bisi_sibi": True,\n            "mmxm_exhausted_honored": MMXM_EXHAUSTED,\n            "not_mmxm": True,',
)

# Next-family narrative: ipda → ndog
out = out.replace(
    "（ipda-data HTF 資料區間極值交付；≠ MMXM lookback sweep fade／≠ BISI/SIBI／≠ OTE／≠ PHL／≠ UA／≠ VI／≠ LV／≠ AMD／≠ TurtleSoup／≠ NWOG／≠ SB／≠ Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    "（ndog New Day Opening Gap reclaim；≠ IPDA data H/L WITH／≠ NWOG weekend／≠ MMXM／≠ BISI／≠ OTE／≠ PHL／≠ UA／≠ VI／≠ LV／≠ AMD／≠ TurtleSoup／≠ SB／≠ Judas／SMT／CISD／RB／PB／BPR／IFVG／",
)
out = out.replace(
    "非 CE／非 PD／非 BISI／非 MMXM＝`",
    "非 CE／非 PD／非 BISI／非 MMXM／非 IPDA＝`",
)

# Fix leftovers
out = out.replace("MIN_SWEEP_ATR", "MIN_TOUCH_ATR")
out = out.replace("RANGE_LOOKBACK_H1", "PERIOD_KIND_H1")
out = out.replace("RANGE_LOOKBACK_H4", "PERIOD_KIND_H4")

# need bars: no lookback int — use retest only + atr
out = out.replace(
    "need = int(spec[\"atr_len\"]) + int(spec[\"retest_max\"]) + int(spec[\"range_lookback\"]) + 16",
    "need = int(spec[\"atr_len\"]) + int(spec[\"retest_max\"]) + 64",
)
out = out.replace(
    "need = int(spec[\"atr_len\"]) + int(spec[\"retest_max\"]) + int(spec[\"period_kind\"]) + 16",
    "need = int(spec[\"atr_len\"]) + int(spec[\"retest_max\"]) + 64",
)

# Fix title leftovers
out = out.replace(
    "thick-edge candidate: MMXM (Market Maker Buy/Sell Model) HTF",
    "thick-edge candidate: IPDA data-range HTF",
)
out = out.replace(
    "thick-edge candidate: IPDA_DATA (Market Maker Buy/Sell Model) HTF",
    "thick-edge candidate: IPDA data-range HTF",
)
# bulk may have mangled MMXM in title already via MMXM_HTF → IPDA_DATA_HTF
out = out.replace(
    "IPDA_DATA (Market Maker Buy/Sell Model)",
    "IPDA data-range",
)

# Ensure min_break appears in evidence if only touch remapped
if '"min_break_atr": float(spec["min_break_atr"])' not in out:
    out = out.replace(
        '"min_touch_atr": float(spec["min_touch_atr"]),\n            "min_range_atr": float(spec["min_range_atr"]),',
        '"min_touch_atr": float(spec["min_touch_atr"]),\n            "min_break_atr": float(spec["min_break_atr"]),\n            "min_range_atr": float(spec["min_range_atr"]),',
    )

dst = ROOT / "ipda_data_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print(f"wrote {dst} bytes={dst.stat().st_size}")

cli = '''"""CLI: thick-edge IPDA data-range HTF IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.ipda_data_htf_v1 import main  # noqa: E402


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
                "bisi_sibi_exhausted": summary.get("bisi_sibi_exhausted"),
                "mmxm_exhausted": summary.get("mmxm_exhausted"),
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
cli_path = ROOT / "scripts" / "run_ipda_data_htf_v1.py"
cli_path.write_text(cli, encoding="utf-8")
print(f"wrote {cli_path}")
