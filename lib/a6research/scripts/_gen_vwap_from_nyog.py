"""One-shot generator: adapt nyog_reclaim_htf → vwap_reclaim_htf (non-gap day VWAP)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

v1 = (ROOT / "nyog_reclaim_htf_v1.py").read_text(encoding="utf-8")

old_doc_end = v1.index('"""', 3) + 3
new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; … NYOG 0/24 EXHAUSTED
  - Opening-gap family (overnight/NWOG/NDOG/NMOG/NYOG) sample wall → OPENING_GAP_PAUSE
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar-seasonality / session-range-break / bar-pattern / meanrev-stat / MQ /
    BO-retest / FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch /
    eqh-eql / inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet /
    OTE / NWOG / TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance /
    UnfinishedAuction / PoorHighLow / CE / PD / BISI / MMXM / IPDA / NDOG / NMOG / NYOG /
    opening-gap variants

Declared before results (no post-hoc expand / no gate relax):
  Family: vwap-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_dev=0.50·ATR; touch_band=0.10·ATR; mode∈{VwapBoth,VwapLong,VwapShort})
       H4 (TS=18; retest_max=18; min_dev=0.50·ATR; touch_band=0.10·ATR; same modes)
  Setup: UTC-day VWAP → |close−vwap|≥min_dev·ATR arm → retest_max first VWAP-band touch WITH reclaim
         ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA / MMXM / PD / CE / OTE / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''
v1 = new_doc + v1[old_doc_end:]

pairs = [
    (
        "from a6research.nyog_reclaim_htf_strats_v1 import",
        "from a6research.vwap_reclaim_htf_strats_v1 import",
    ),
    ("MIN_GAP_ATR", "MIN_DEV_ATR"),
    ("assert_nyog_reclaim_htf_geometry", "assert_vwap_reclaim_htf_geometry"),
    ("register_nyog_reclaim_htf_runners", "register_vwap_reclaim_htf_runners"),
    ('FAMILY = "nyog-reclaim-htf"', 'FAMILY = "vwap-reclaim-htf"'),
    ('NEXT_FAMILY = "vwap-reclaim-htf"', 'NEXT_FAMILY = "poc-reclaim-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "vwap-reclaim-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "poc-reclaim-htf"',
    ),
    (
        "thick_edge_nyog_reclaim_htf_2026_12_10",
        "thick_edge_vwap_reclaim_htf_2026_12_10",
    ),
    ('"min_gap_atr"', '"min_dev_atr"'),
    ("min_gap_atr", "min_dev_atr"),
    ("min_gap=", "min_dev="),
    ("NYOGHTF", "VWAPHTF"),
    ("nyog_reclaim_htf", "vwap_reclaim_htf"),
    ("nyog-reclaim-htf", "vwap-reclaim-htf"),
    ("nyog-reclaim", "vwap-reclaim"),
    ("NYOG_RECLAIM_HTF", "VWAP_RECLAIM_HTF"),
    ("THICK_EDGE_NYOG", "THICK_EDGE_VWAP"),
    ("THICK_EDGE_NMOG_RECLAIM_HTF", "THICK_EDGE_VWAP_RECLAIM_HTF"),
    ("uses_nyog_reclaim", "uses_vwap_reclaim"),
    ("nyog_reclaim_continuation", "vwap_reclaim_continuation"),
    ("厚邊族 nyog-reclaim-htf", "厚邊族 vwap-reclaim-htf"),
    ("thick-edge-nyog-reclaim-htf", "thick-edge-vwap-reclaim-htf"),
    ("thick_edge_nyog_reclaim_htf_", "thick_edge_vwap_reclaim_htf_"),
]
for a, b in pairs:
    v1 = v1.replace(a, b)

v1 = v1.replace(
    """from a6research.vwap_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_vwap_reclaim_htf_geometry,
    register_vwap_reclaim_htf_runners,
)""",
    """from a6research.vwap_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_vwap_reclaim_htf_geometry,
    register_vwap_reclaim_htf_runners,
)""",
)

if "NYOG_EXHAUSTED" not in v1:
    v1 = v1.replace(
        "NMOG_EXHAUSTED = True\n",
        "NMOG_EXHAUSTED = True\n"
        "NYOG_EXHAUSTED = True\n"
        "OPENING_GAP_PAUSED = True\n",
        1,
    )

v1 = v1.replace(
    """TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "min_dev_atr": MIN_DEV_ATR,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "min_dev_atr": MIN_DEV_ATR,
        "modes": list(MODE_NAMES),
    },
]""",
    """TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "min_dev_atr": MIN_DEV_ATR,
        "touch_band_atr": TOUCH_BAND_ATR,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "min_dev_atr": MIN_DEV_ATR,
        "touch_band_atr": TOUCH_BAND_ATR,
        "modes": list(MODE_NAMES),
    },
]""",
)

v1 = v1.replace(
    """                "min_dev_atr": float(_tf["min_dev_atr"]),
                "mode_name": str(_mode),""",
    """                "min_dev_atr": float(_tf["min_dev_atr"]),
                "touch_band_atr": float(_tf["touch_band_atr"]),
                "mode_name": str(_mode),""",
)

v1 = v1.replace(
    """def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-VWAPHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}"
        f"-G{float(spec['min_dev_atr']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )""",
    """def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-VWAPHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}"
        f"-D{float(spec['min_dev_atr']):.2f}"
        f"-B{float(spec['touch_band_atr']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )""",
)

v1 = v1.replace(
    """                        "min_dev_atr": float(spec["min_dev_atr"]),
                        "atr_len": int(spec["atr_len"]),""",
    """                        "min_dev_atr": float(spec["min_dev_atr"]),
                        "touch_band_atr": float(spec["touch_band_atr"]),
                        "atr_len": int(spec["atr_len"]),""",
)

v1 = v1.replace(
    "UTC-year-NYOG (YYYY change) → zone touch WITH reclaim fill "
    "(≠ NMOG month / NDOG day / NWOG weekend / overnight immediate / IPDA H/L); ",
    "UTC-day-VWAP |close−vwap|≥min_dev·ATR → VWAP-band touch WITH reclaim fill "
    "(≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA H/L); ",
)
v1 = v1.replace(
    "≠ nmog-reclaim / ndog-reclaim / ipda-data / mmxm / bisi-sibi / premium-discount / CE / ",
    "≠ nyog-reclaim / nmog-reclaim / ndog-reclaim / nwog-reclaim / overnight-gap / "
    "ipda-data / mmxm / bisi-sibi / premium-discount / CE / ",
)

v1 = v1.replace(
    "calendar_year_nyog_zone_touch_with_reclaim_fill",
    "utc_day_vwap_extension_then_band_touch_with_reclaim",
)
v1 = v1.replace(
    "calendar_year_vwap_zone_touch_with_reclaim_fill",
    "utc_day_vwap_extension_then_band_touch_with_reclaim",
)

# Add touch_band next to first evidence min_dev_atr emission in run_book
needle_ev = '            "min_dev_atr": float(spec["min_dev_atr"]),\n'
if needle_ev in v1 and '"touch_band_atr": float(spec["touch_band_atr"])' not in v1[
    v1.index(needle_ev) : v1.index(needle_ev) + 120
]:
    v1 = v1.replace(
        needle_ev,
        needle_ev + '            "touch_band_atr": float(spec["touch_band_atr"]),\n',
        1,
    )

old_mech = (
    '"NYOG reclaim HTF: UTC calendar-year boundary (YYYY change); "\n'
    '            f"|gap|≥{MIN_DEV_ATR}·ATR → arm zone [prev_close, year_open] "\n'
    '            "→ within retest_max first touch WITH reclaim fill (toward prior-year close); "\n'
    '            "mode∈{NyogBoth,NyogLong,NyogShort}; invalidate if gap fully filled; "\n'
    '            "≠ NMOG month; ≠ NDOG day; ≠ weekend NWOG; ≠ overnight immediate; ≠ IPDA data H/L; "\n'
)
new_mech = (
    '"VWAP reclaim HTF: UTC-day cumulative VWAP (typical×tick_volume); "\n'
    '            f"|close−vwap|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "\n'
    '            f"first touch of VWAP±{TOUCH_BAND_ATR}·ATR WITH reclaim fill (toward VWAP); "\n'
    '            "mode∈{VwapBoth,VwapLong,VwapShort}; invalidate on UTC-day roll; "\n'
    '            "≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "\n'
)
if old_mech in v1:
    v1 = v1.replace(old_mech, new_mech, 1)
else:
    # Partial transform fallback
    alt = (
        '"VWAP reclaim HTF: UTC calendar-year boundary (YYYY change); "\n'
        '            f"|gap|≥{MIN_DEV_ATR}·ATR → arm zone [prev_close, year_open] "\n'
        '            "→ within retest_max first touch WITH reclaim fill (toward prior-year close); "\n'
        '            "mode∈{NyogBoth,NyogLong,NyogShort}; invalidate if gap fully filled; "\n'
        '            "≠ NMOG month; ≠ NDOG day; ≠ weekend NWOG; ≠ overnight immediate; ≠ IPDA data H/L; "\n'
    )
    if alt in v1:
        v1 = v1.replace(alt, new_mech, 1)
    else:
        print("WARN: mechanism block not found; leaving as-is")

v1 = v1.replace("mode∈{NyogBoth,NyogLong,NyogShort}", "mode∈{VwapBoth,VwapLong,VwapShort}")

v1 = v1.replace(
    "thick-edge candidate: ICT New Year Opening Gap reclaim HTF",
    "thick-edge candidate: UTC-day VWAP deviation reclaim HTF",
)

old_pb = (
    "（vwap-reclaim-htf；非缺口：session／日／週 VWAP 偏離後回觸收復；≠ 開盤缺口族 "
    "NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／"
    "Judas／SMT／CISD／RB／PB／BPR／IFVG／"
)
# After NYOG→VWAP family rename, the next-family prose still describes vwap;
# retarget it to poc-reclaim-htf.
new_pb = (
    "（poc-reclaim-htf；非缺口：Volume Profile POC 偏離後回觸收復；≠ VWAP／≠ 開盤缺口族 "
    "NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／"
    "Judas／SMT／CISD／RB／PB／BPR／IFVG／"
)
print("poc marker count", v1.count(old_pb))
v1 = v1.replace(old_pb, new_pb)

v1 = v1.replace(
    "非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族＝`{NEXT_FAMILY_IF_PASS_BELOW}`",
    "非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族／非 VWAP＝`{NEXT_FAMILY_IF_PASS_BELOW}`",
)
v1 = v1.replace(
    "非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族＝`{NEXT_FAMILY}`",
    "非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族／非 VWAP＝`{NEXT_FAMILY}`",
)
v1 = v1.replace(
    "非 NYOG／非開盤缺口族＝`{NEXT_FAMILY",
    "非 NYOG／非開盤缺口族／非 VWAP＝`{NEXT_FAMILY",
)

v1 = v1.replace(
    '"nmog_exhausted": NMOG_EXHAUSTED,\n',
    '"nmog_exhausted": NMOG_EXHAUSTED,\n'
    '        "nyog_exhausted": NYOG_EXHAUSTED,\n'
    '        "opening_gap_pause": OPENING_GAP_PAUSED,\n',
)
v1 = v1.replace(
    '"no_nmog_restart": True,\n',
    '"no_nmog_restart": True,\n'
    '            "no_nyog_restart": True,\n'
    '            "no_opening_gap_restart": True,\n',
)
v1 = v1.replace(
    '"nmog_exhausted_honored": NMOG_EXHAUSTED,\n'
    '            "not_ndog_day": True,\n'
    '            "not_nmog_month": True,\n',
    '"nmog_exhausted_honored": NMOG_EXHAUSTED,\n'
    '            "nyog_exhausted_honored": NYOG_EXHAUSTED,\n'
    '            "opening_gap_pause_honored": OPENING_GAP_PAUSED,\n'
    '            "not_ndog_day": True,\n'
    '            "not_nmog_month": True,\n'
    '            "not_nyog_year": True,\n'
    '            "not_opening_gap": True,\n',
)

v1 = v1.replace(
    'f"min_gap={MIN_DEV_ATR}"',
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR}"',
)
v1 = v1.replace(
    'f"min_dev={MIN_DEV_ATR}"',
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR}"',
)

v1 = v1.replace(
    "IPDA／NDOG／NMOG 維持 `FAMILY_EXHAUSTED`；SMT／VI／UA PASS_BELOW 維持；\"\n"
    '            "開盤缺口族樣本牆耗盡 → 改非缺口機制；唔假槓桿；唔放寬閘；唔問用戶。"',
    "IPDA／NDOG／NMOG／NYOG 維持 `FAMILY_EXHAUSTED`；開盤缺口族維持 `OPENING_GAP_PAUSE`；"
    'SMT／VI／UA PASS_BELOW 維持；\"\n'
    '            "本族耗盡 → 下一非 VWAP＝poc-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。"',
)

v1 = v1.replace(
    'nmog-reclaim-htf (FAMILY_EXHAUSTED)"',
    "nmog-reclaim-htf (FAMILY_EXHAUSTED); "
    "nyog-reclaim-htf (FAMILY_EXHAUSTED); "
    'opening-gap family (OPENING_GAP_PAUSE)"',
)

# passer fields: expose touch_band
v1 = v1.replace(
    '"min_dev_atr": r.get("min_dev_atr"),\n',
    '"min_dev_atr": r.get("min_dev_atr"),\n'
    '                "touch_band_atr": r.get("touch_band_atr"),\n',
)

(ROOT / "vwap_reclaim_htf_v1.py").write_text(v1, encoding="utf-8")
print(f"wrote v1 bytes={len(v1)}")

runner = '''"""CLI: thick-edge VWAP reclaim IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.vwap_reclaim_htf_v1 import main  # noqa: E402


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
                "nyog_exhausted": summary.get("nyog_exhausted"),
                "nmog_exhausted": summary.get("nmog_exhausted"),
                "ndog_exhausted": summary.get("ndog_exhausted"),
                "opening_gap_pause": summary.get("opening_gap_pause"),
                "nwog_exhausted": summary.get("nwog_exhausted"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
'''
run_path = ROOT / "scripts" / "run_vwap_reclaim_htf_v1.py"
run_path.write_text(runner, encoding="utf-8")
print(f"wrote {run_path}")
print("OK")
