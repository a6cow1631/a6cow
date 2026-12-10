"""One-shot generator: adapt bisi_sibi_htf_v1.py → mmxm_htf_v1.py."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "bisi_sibi_htf_v1.py").read_text(encoding="utf-8")
out = src

old_doc = '''"""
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

new_doc = '''"""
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

if old_doc not in out:
    raise SystemExit("header docstring missing")
out = out.replace(old_doc, new_doc, 1)

pairs = [
    (
        "from a6research.bisi_sibi_htf_strats_v1 import",
        "from a6research.mmxm_htf_strats_v1 import",
    ),
    (
        "MIN_BODY_ATR,\n    BODY_RANGE_FRAC,\n"
        "    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n    assert_bisi_sibi_htf_geometry,\n"
        "    register_bisi_sibi_htf_runners,",
        "MIN_SWEEP_ATR,\n    MIN_RANGE_ATR,\n"
        "    RANGE_LOOKBACK_H1,\n    RANGE_LOOKBACK_H4,\n"
        "    RETEST_MAX_H1,\n    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n    assert_mmxm_htf_geometry,\n"
        "    register_mmxm_htf_runners,",
    ),
    ('FAMILY = "bisi-sibi-htf"', 'FAMILY = "mmxm-htf"'),
    ('NEXT_FAMILY = "mmxm-htf"', 'NEXT_FAMILY = "ipda-data-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "mmxm-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "ipda-data-htf"',
    ),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_bisi_sibi_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_mmxm_htf_2026_12_10"',
    ),
    ('"runner": "bisi_sibi_htf"', '"runner": "mmxm_htf"'),
]

for a, b in pairs:
    if a not in out:
        raise SystemExit(f"missing pair A:\n{a[:240]}")
    out = out.replace(a, b)

old_flags = "PREMIUM_DISCOUNT_EXHAUSTED = True\n"
new_flags = (
    "PREMIUM_DISCOUNT_EXHAUSTED = True\n"
    "BISI_SIBI_EXHAUSTED = True\n"
)
if old_flags not in out:
    raise SystemExit("PD flag missing")
out = out.replace(old_flags, new_flags, 1)

old_tf = '''TF_SPECS: List[Dict[str, Any]] = [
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

new_tf = '''TF_SPECS: List[Dict[str, Any]] = [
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
                "min_body_atr": float(_tf["min_body_atr"]),
                "body_range_frac": float(_tf["body_range_frac"]),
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
                "min_sweep_atr": float(_tf["min_sweep_atr"]),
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
        f"{symbol}-BSHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}"
        f"-B{float(spec['min_body_atr']):.2f}"
        f"-F{float(spec['body_range_frac']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )'''

new_cell = '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-MXHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}-LB{int(spec['range_lookback'])}"
        f"-S{float(spec['min_sweep_atr']):.2f}"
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
                        f"≠ bisi-sibi / consequent-encroachment / poor-high-low / "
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

new_params = '''                    "params": {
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
                        f"≠ bisi-sibi / premium-discount / consequent-encroachment / "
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
if old_params not in out:
    raise SystemExit("build_books params block missing")
out = out.replace(old_params, new_params, 1)

# Bulk renames (order matters)
text_pairs = [
    ("bisi_sibi_htf", "mmxm_htf"),
    ("BISI_SIBI_HTF", "MMXM_HTF"),
    ("bisi-sibi", "mmxm"),
    ("thick_edge_bisi_sibi_htf", "thick_edge_mmxm_htf"),
    ("THICK_EDGE_BSHTF", "THICK_EDGE_MXHTF"),
    ("THICK_EDGE_BISI_SIBI_HTF", "THICK_EDGE_MMXM_HTF"),
    ("BSHTF", "MXHTF"),
    ("BsBoth", "MxBoth"),
    ("BsLong", "MxLong"),
    ("BsShort", "MxShort"),
    ("assert_bisi_sibi_htf_geometry", "assert_mmxm_htf_geometry"),
    ("register_bisi_sibi_htf_runners", "register_mmxm_htf_runners"),
    ("uses_bisi_sibi", "uses_mmxm"),
    ("bisi_sibi_body_with_continuation", "mmxm_body_fade_delivery"),
    ("bisi_sibi_with", "mmxm_fade_delivery"),
    ("bisi_sibi_body_imbalance_retest_with", "mmxm_lookback_sweep_body_fade"),
    ("bisi_sibi_fill", "mmxm_fill"),
]
for a, b in text_pairs:
    out = out.replace(a, b)

# Evidence / scope field remaps that still mention body knobs
out = out.replace('"min_body_atr": float(spec["min_body_atr"]),', '"min_sweep_atr": float(spec["min_sweep_atr"]),')
out = out.replace('"body_range_frac": float(spec["body_range_frac"]),', '"min_range_atr": float(spec["min_range_atr"]),')
# Also for row dicts that copy from spec keys already renamed in SPECS
out = out.replace('"min_body_atr": float(spec.get("min_body_atr")', '"min_sweep_atr": float(spec.get("min_sweep_atr")')
out = out.replace(
    '"min_body_atr": row.get("min_body_atr"),\n                "body_range_frac": row.get("body_range_frac"),',
    '"min_sweep_atr": row.get("min_sweep_atr"),\n                "range_lookback": row.get("range_lookback"),\n                "min_range_atr": row.get("min_range_atr"),',
)
out = out.replace(
    '"min_body_atr": float(spec["min_body_atr"]),\n            "body_range_frac": float(spec["body_range_frac"]),',
    '"range_lookback": int(spec["range_lookback"]),\n            "min_sweep_atr": float(spec["min_sweep_atr"]),\n            "min_range_atr": float(spec["min_range_atr"]),',
)
out = out.replace(
    '"retest_max": int(spec["retest_max"]),\n            "min_body_atr": float(spec["min_body_atr"]),\n            "body_range_frac": float(spec["body_range_frac"]),',
    '"retest_max": int(spec["retest_max"]),\n            "range_lookback": int(spec["range_lookback"]),\n            "min_sweep_atr": float(spec["min_sweep_atr"]),\n            "min_range_atr": float(spec["min_range_atr"]),',
)

# Scope knobs print / fields
out = out.replace(
    '"min_body_atr": MIN_BODY_ATR,\n        "body_range_frac": BODY_RANGE_FRAC,',
    '"range_lookback_h1": RANGE_LOOKBACK_H1,\n        "range_lookback_h4": RANGE_LOOKBACK_H4,\n        "min_sweep_atr": MIN_SWEEP_ATR,\n        "min_range_atr": MIN_RANGE_ATR,',
)
out = out.replace(
    'f"min_body={MIN_BODY_ATR} body_frac={BODY_RANGE_FRAC}"',
    'f"lookback_h1={RANGE_LOOKBACK_H1} lookback_h4={RANGE_LOOKBACK_H4} '
    'min_sweep={MIN_SWEEP_ATR} min_range={MIN_RANGE_ATR}"',
)

# Mechanism narrative
out = out.replace(
    "Close-through displacement body → BISI/SIBI first retest WITH impulse",
    "Lookback consolidation wick-sweep close-inside → body retest FADE delivery",
)
out = out.replace(
    "BISI/SIBI body≥0.80ATR frac≥0.60",
    "MMXM lookback sweep≥0.15ATR range≥0.80ATR",
)

# Exhausted context append BISI
out = out.replace(
    "premium-discount-htf (FAMILY_EXHAUSTED)",
    "premium-discount-htf (FAMILY_EXHAUSTED); bisi-sibi-htf (FAMILY_EXHAUSTED)",
)

# Add premium_discount_status sibling for bisi in scope if present
out = out.replace(
    '"premium_discount_status": "FAMILY_EXHAUSTED",',
    '"premium_discount_status": "FAMILY_EXHAUSTED",\n        "bisi_sibi_status": "FAMILY_EXHAUSTED",',
)
out = out.replace(
    '"no_premium_discount_restart": True,',
    '"no_premium_discount_restart": True,\n            "no_bisi_sibi_restart": True,',
)
out = out.replace(
    '"premium_discount_exhausted": PREMIUM_DISCOUNT_EXHAUSTED,',
    '"premium_discount_exhausted": PREMIUM_DISCOUNT_EXHAUSTED,\n        "bisi_sibi_exhausted": BISI_SIBI_EXHAUSTED,',
)
out = out.replace(
    '"premium_discount_exhausted_honored": PREMIUM_DISCOUNT_EXHAUSTED,',
    '"premium_discount_exhausted_honored": PREMIUM_DISCOUNT_EXHAUSTED,\n            "bisi_sibi_exhausted_honored": BISI_SIBI_EXHAUSTED,\n            "not_bisi_sibi": True,',
)

# Next-family narrative: mmxm → ipda-data
out = out.replace(
    "（mmxm market-maker buy/sell model 陣；≠ BISI/SIBI body arrays 單腿／≠ OTE／≠ PHL／≠ UA／≠ VI／≠ LV／≠ AMD／≠ TurtleSoup／≠ NWOG／≠ SB／≠ Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    "（ipda-data HTF 資料區間極值交付；≠ MMXM lookback sweep fade／≠ BISI/SIBI／≠ OTE／≠ PHL／≠ UA／≠ VI／≠ LV／≠ AMD／≠ TurtleSoup／≠ NWOG／≠ SB／≠ Judas／SMT／CISD／RB／PB／BPR／IFVG／",
)
out = out.replace(
    "非 CE／非 PD／非 BISI＝`",
    "非 CE／非 PD／非 BISI／非 MMXM＝`",
)

# Row fields that still say min_body from disclosure_closest after bulk rename may be wrong
# Fix remaining BODY / MIN_BODY leftovers that broke
out = out.replace("MIN_BODY_ATR", "MIN_SWEEP_ATR")
out = out.replace("BODY_RANGE_FRAC", "MIN_RANGE_ATR")

# Fix botched f-string from lookback print if any
# Ensure run_book need uses lookback
out = out.replace(
    "need = int(spec[\"atr_len\"]) + int(spec[\"retest_max\"]) + 16",
    "need = int(spec[\"atr_len\"]) + int(spec[\"retest_max\"]) + int(spec[\"range_lookback\"]) + 16",
)

# Fix evidence entry fields that may still reference body after partial remaps
# Add range_lookback into evidence block near retest_max if missing
if '"range_lookback": int(spec["range_lookback"])' not in out:
    out = out.replace(
        '"retest_max": int(spec["retest_max"]),\n            "min_sweep_atr": float(spec["min_sweep_atr"]),',
        '"retest_max": int(spec["retest_max"]),\n            "range_lookback": int(spec["range_lookback"]),\n            "min_sweep_atr": float(spec["min_sweep_atr"]),',
    )

# Handoff / next-step still may say 非 BISI only — already patched with 非 MMXM

dst = ROOT / "mmxm_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print(f"wrote {dst} bytes={dst.stat().st_size}")

# CLI runner
cli = '''"""CLI: thick-edge MMXM (Market Maker Buy/Sell Model) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.mmxm_htf_v1 import main  # noqa: E402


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
cli_path = ROOT / "scripts" / "run_mmxm_htf_v1.py"
cli_path.write_text(cli, encoding="utf-8")
print(f"wrote {cli_path}")
