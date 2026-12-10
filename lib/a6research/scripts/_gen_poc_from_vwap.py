"""One-shot generator: adapt vwap_reclaim_htf → poc_reclaim_htf (Volume Profile POC)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Prefer freshly copied POC file if present; else copy from VWAP.
src = ROOT / "poc_reclaim_htf_v1.py"
if not src.exists():
    src = ROOT / "vwap_reclaim_htf_v1.py"
v1 = src.read_text(encoding="utf-8")

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; … VWAP 0/24 EXHAUSTED
  - Opening-gap family (overnight/NWOG/NDOG/NMOG/NYOG) sample wall → OPENING_GAP_PAUSE
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar-seasonality / session-range-break / bar-pattern / meanrev-stat / MQ /
    BO-retest / FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch /
    eqh-eql / inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet /
    OTE / NWOG / TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance /
    UnfinishedAuction / PoorHighLow / CE / PD / BISI / MMXM / IPDA / NDOG / NMOG / NYOG /
    opening-gap / VWAP variants

Declared before results (no post-hoc expand / no gate relax):
  Family: poc-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_dev=0.50·ATR; touch_band=0.10·ATR; bin=0.05·ATR; mode∈{PocBoth,PocLong,PocShort})
       H4 (TS=18; retest_max=18; min_dev=0.50·ATR; touch_band=0.10·ATR; bin=0.05·ATR; same modes)
  Setup: UTC-day Volume Profile POC → |close−poc|≥min_dev·ATR arm → retest_max first POC-band touch WITH reclaim
         ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA / MMXM / PD / CE / OTE / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

old_doc_end = v1.index('"""', 3) + 3
v1 = new_doc + v1[old_doc_end:]

pairs = [
    (
        "from a6research.vwap_reclaim_htf_strats_v1 import",
        "from a6research.poc_reclaim_htf_strats_v1 import",
    ),
    ("assert_vwap_reclaim_htf_geometry", "assert_poc_reclaim_htf_geometry"),
    ("register_vwap_reclaim_htf_runners", "register_poc_reclaim_htf_runners"),
    ('FAMILY = "vwap-reclaim-htf"', 'FAMILY = "poc-reclaim-htf"'),
    ('NEXT_FAMILY = "poc-reclaim-htf"', 'NEXT_FAMILY = "vah-val-reclaim-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "poc-reclaim-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "vah-val-reclaim-htf"',
    ),
    (
        "thick_edge_vwap_reclaim_htf_2026_12_10",
        "thick_edge_poc_reclaim_htf_2026_12_10",
    ),
    ("VWAPHTF", "POCHTF"),
    ("vwap_reclaim_htf", "poc_reclaim_htf"),
    ("vwap-reclaim-htf", "poc-reclaim-htf"),
    ("vwap-reclaim", "poc-reclaim"),
    ("VWAP_RECLAIM_HTF", "POC_RECLAIM_HTF"),
    ("THICK_EDGE_VWAP", "THICK_EDGE_POC"),
    ("uses_vwap_reclaim", "uses_poc_reclaim"),
    ("vwap_reclaim_continuation", "poc_reclaim_continuation"),
    ("厚邊族 vwap-reclaim-htf", "厚邊族 poc-reclaim-htf"),
    ("thick-edge-vwap-reclaim-htf", "thick-edge-poc-reclaim-htf"),
    ("thick_edge_vwap_reclaim_htf_", "thick_edge_poc_reclaim_htf_"),
    ("VwapBoth", "PocBoth"),
    ("VwapLong", "PocLong"),
    ("VwapShort", "PocShort"),
]
for a, b in pairs:
    v1 = v1.replace(a, b)

v1 = v1.replace(
    """from a6research.poc_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_poc_reclaim_htf_geometry,
    register_poc_reclaim_htf_runners,
)""",
    """from a6research.poc_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    BIN_WIDTH_ATR,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_poc_reclaim_htf_geometry,
    register_poc_reclaim_htf_runners,
)""",
)

if "VWAP_EXHAUSTED" not in v1:
    v1 = v1.replace(
        "OPENING_GAP_PAUSED = True\n",
        "OPENING_GAP_PAUSED = True\n" "VWAP_EXHAUSTED = True\n",
        1,
    )

if '"bin_width_atr"' not in v1:
    v1 = v1.replace(
        '"touch_band_atr": TOUCH_BAND_ATR,\n        "modes": list(MODE_NAMES),',
        '"touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "modes": list(MODE_NAMES),',
    )
    v1 = v1.replace(
        '"touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "mode_name": str(_mode),',
        '"touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
        '                "mode_name": str(_mode),',
    )

v1 = v1.replace(
    """f"-B{float(spec['touch_band_atr']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )""",
    """f"-B{float(spec['touch_band_atr']):.2f}"
        f"-BIN{float(spec['bin_width_atr']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )""",
)

v1 = v1.replace(
    "UTC-day-VWAP |close−vwap|≥min_dev·ATR → VWAP-band touch WITH reclaim fill ",
    "UTC-day-POC |close−poc|≥min_dev·ATR → POC-band touch WITH reclaim fill ",
)
v1 = v1.replace(
    "UTC-day-POC |close−vwap|≥min_dev·ATR → VWAP-band touch WITH reclaim fill ",
    "UTC-day-POC |close−poc|≥min_dev·ATR → POC-band touch WITH reclaim fill ",
)
v1 = v1.replace(
    "(≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA H/L); ",
    "(≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA H/L); ",
)
v1 = v1.replace(
    "utc_day_vwap_extension_then_band_touch_with_reclaim",
    "utc_day_poc_extension_then_band_touch_with_reclaim",
)
v1 = v1.replace(
    "thick-edge candidate: UTC-day VWAP deviation reclaim HTF",
    "thick-edge candidate: UTC-day Volume Profile POC deviation reclaim HTF",
)
v1 = v1.replace(
    "thick-edge candidate: UTC-day POC deviation reclaim HTF",
    "thick-edge candidate: UTC-day Volume Profile POC deviation reclaim HTF",
)

new_mech = (
    '"POC reclaim HTF: UTC-day Volume Profile POC (HL volume bins @ BIN_WIDTH_ATR·ATR); "\n'
    '            f"|close−poc|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "\n'
    '            f"first touch of POC±{TOUCH_BAND_ATR}·ATR WITH reclaim fill (toward POC); "\n'
    '            "mode∈{PocBoth,PocLong,PocShort}; invalidate on UTC-day roll; "\n'
    '            "≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "\n'
)

mech_patterns = [
    (
        '"POC reclaim HTF: UTC-day cumulative VWAP (typical×tick_volume); "\n'
        '            f"|close−vwap|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "\n'
        '            f"first touch of VWAP±{TOUCH_BAND_ATR}·ATR WITH reclaim fill (toward VWAP); "\n'
        '            "mode∈{PocBoth,PocLong,PocShort}; invalidate on UTC-day roll; "\n'
        '            "≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "\n'
    ),
    (
        '"VWAP reclaim HTF: UTC-day cumulative VWAP (typical×tick_volume); "\n'
        '            f"|close−vwap|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "\n'
        '            f"first touch of VWAP±{TOUCH_BAND_ATR}·ATR WITH reclaim fill (toward VWAP); "\n'
        '            "mode∈{PocBoth,PocLong,PocShort}; invalidate on UTC-day roll; "\n'
        '            "≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "\n'
    ),
    (
        '"POC reclaim HTF: UTC-day cumulative VWAP (typical×tick_volume); "\n'
        '            f"|close−vwap|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "\n'
        '            f"first touch of VWAP±{TOUCH_BAND_ATR}·ATR WITH reclaim fill (toward VWAP); "\n'
        '            "mode∈{VwapBoth,VwapLong,VwapShort}; invalidate on UTC-day roll; "\n'
        '            "≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "\n'
    ),
]
replaced = False
for old in mech_patterns:
    if old in v1:
        v1 = v1.replace(old, new_mech, 1)
        replaced = True
        break
if not replaced:
    m = re.search(
        r'"(?:POC|VWAP) reclaim HTF:.*?\n(?:[^\n]*\n){4}',
        v1,
    )
    print("WARN: mechanism exact miss; near=", repr(m.group(0)[:240]) if m else None)
else:
    print("mechanism replaced")

old_pb = (
    "（poc-reclaim-htf；非缺口：Volume Profile POC 偏離後回觸收復；≠ VWAP／≠ 開盤缺口族 "
    "NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／"
    "Judas／SMT／CISD／RB／PB／BPR／IFVG／"
)
new_pb = (
    "（vah-val-reclaim-htf；非缺口：Volume Profile VAH／VAL 偏離後回觸收復；≠ POC／≠ VWAP／≠ 開盤缺口族 "
    "NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／"
    "Judas／SMT／CISD／RB／PB／BPR／IFVG／"
)
print("pb count", v1.count(old_pb))
v1 = v1.replace(old_pb, new_pb)

v1 = v1.replace(
    "非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族／非 VWAP＝`",
    "非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族／非 VWAP／非 POC＝`",
)
v1 = v1.replace(
    "非 NYOG／非開盤缺口族／非 VWAP＝`",
    "非 NYOG／非開盤缺口族／非 VWAP／非 POC＝`",
)
v1 = v1.replace(
    "本族耗盡 → 下一非 VWAP＝poc-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    "本族耗盡 → 下一非 POC＝vah-val-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
)
v1 = v1.replace(
    "本族耗盡 → 下一非 VWAP＝vah-val-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    "本族耗盡 → 下一非 POC＝vah-val-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
)

if '"vwap_exhausted": VWAP_EXHAUSTED' not in v1:
    v1 = v1.replace(
        '"opening_gap_pause": OPENING_GAP_PAUSED,\n',
        '"opening_gap_pause": OPENING_GAP_PAUSED,\n'
        '        "vwap_exhausted": VWAP_EXHAUSTED,\n',
    )
if '"no_vwap_restart": True' not in v1:
    v1 = v1.replace(
        '"no_opening_gap_restart": True,\n',
        '"no_opening_gap_restart": True,\n'
        '            "no_vwap_restart": True,\n',
    )
if '"vwap_exhausted_honored": VWAP_EXHAUSTED' not in v1:
    v1 = v1.replace(
        '"opening_gap_pause_honored": OPENING_GAP_PAUSED,\n',
        '"opening_gap_pause_honored": OPENING_GAP_PAUSED,\n'
        '            "vwap_exhausted_honored": VWAP_EXHAUSTED,\n'
        '            "not_vwap": True,\n',
    )

v1 = v1.replace(
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR}"',
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR} bin={BIN_WIDTH_ATR}"',
)

if "vwap-reclaim-htf (FAMILY_EXHAUSTED)" not in v1:
    v1 = v1.replace(
        'opening-gap family (OPENING_GAP_PAUSE)"',
        "opening-gap family (OPENING_GAP_PAUSE); "
        'vwap-reclaim-htf (FAMILY_EXHAUSTED)"',
    )

needle = '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
if needle in v1 and '"bin_width_atr": float(spec["bin_width_atr"])' not in v1:
    v1 = v1.replace(
        needle,
        needle + '            "bin_width_atr": float(spec["bin_width_atr"]),\n',
    )

if '"bin_width_atr": r.get("bin_width_atr")' not in v1:
    v1 = v1.replace(
        '"touch_band_atr": r.get("touch_band_atr"),\n',
        '"touch_band_atr": r.get("touch_band_atr"),\n'
        '                "bin_width_atr": r.get("bin_width_atr"),\n',
    )

v1 = v1.replace(
    '"touch_band_atr": float(spec["touch_band_atr"]),\n'
    '                        "atr_len": int(spec["atr_len"]),',
    '"touch_band_atr": float(spec["touch_band_atr"]),\n'
    '                        "bin_width_atr": float(spec["bin_width_atr"]),\n'
    '                        "atr_len": int(spec["atr_len"]),',
)

# Status tokens that still say VWAPHTF after THICK_EDGE_VWAP→POC leave POCHTF already via VWAPHTF→POCHTF
# Fix leftover close−vwap / VWAP± if any remain in mechanism-like prose
v1 = v1.replace("|close−vwap|", "|close−poc|")
v1 = v1.replace("VWAP±", "POC±")
v1 = v1.replace("toward VWAP", "toward POC")
v1 = v1.replace("cumulative VWAP (typical×tick_volume)", "Volume Profile POC (HL volume bins)")

(ROOT / "poc_reclaim_htf_v1.py").write_text(v1, encoding="utf-8")
print(f"wrote v1 bytes={len(v1)}")

runner = '''"""CLI: thick-edge Volume Profile POC reclaim IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.poc_reclaim_htf_v1 import main  # noqa: E402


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
                "vwap_exhausted": summary.get("vwap_exhausted"),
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
run_path = ROOT / "scripts" / "run_poc_reclaim_htf_v1.py"
run_path.write_text(runner, encoding="utf-8")
print(f"wrote {run_path}")
print("NEXT_FAMILY ok", 'NEXT_FAMILY = "vah-val-reclaim-htf"' in v1)
print("VWAP_EXHAUSTED", "VWAP_EXHAUSTED = True" in v1)
print("BIN import", "BIN_WIDTH_ATR," in v1)
print("close-vwap leftover", v1.count("close−vwap"), "VWAP±", v1.count("VWAP±"))
print("OK")
