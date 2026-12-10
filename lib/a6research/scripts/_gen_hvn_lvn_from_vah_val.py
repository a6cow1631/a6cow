"""One-shot generator: adapt vah_val_reclaim_htf → hvn_lvn_reclaim_htf."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "vah_val_reclaim_htf_v1.py").read_text(encoding="utf-8")

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; … VWAP/POC/VAH-VAL 0/24 EXHAUSTED
  - Opening-gap family (overnight/NWOG/NDOG/NMOG/NYOG) sample wall → OPENING_GAP_PAUSE
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar-seasonality / session-range-break / bar-pattern / meanrev-stat / MQ /
    BO-retest / FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch /
    eqh-eql / inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet /
    OTE / NWOG / TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance /
    UnfinishedAuction / PoorHighLow / CE / PD / BISI / MMXM / IPDA / NDOG / NMOG / NYOG /
    opening-gap / VWAP / POC / VAH-VAL variants

Declared before results (no post-hoc expand / no gate relax):
  Family: hvn-lvn-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_dev=0.50·ATR; touch_band=0.10·ATR; bin=0.05·ATR; mode∈{HvnLvnBoth,HvnLvnLong,HvnLvnShort})
       H4 (TS=18; retest_max=18; min_dev=0.50·ATR; touch_band=0.10·ATR; bin=0.05·ATR; same modes)
  Setup: UTC-day Volume Profile HVN/LVN (secondary local maxima excl. POC + local minima)
         → |close−node|≥min_dev·ATR → retest_max first node-band touch WITH reclaim toward node
         ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA / MMXM / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

old_doc_end = src.index('"""', 3) + 3
out = new_doc + src[old_doc_end:]

out = out.replace(
    """from a6research.vah_val_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    BIN_WIDTH_ATR,
    VALUE_AREA_FRAC,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_vah_val_reclaim_htf_geometry,
    register_vah_val_reclaim_htf_runners,
)""",
    """from a6research.hvn_lvn_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    BIN_WIDTH_ATR,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_hvn_lvn_reclaim_htf_geometry,
    register_hvn_lvn_reclaim_htf_runners,
)""",
)

pairs = [
    ('FAMILY = "vah-val-reclaim-htf"', 'FAMILY = "hvn-lvn-reclaim-htf"'),
    ('NEXT_FAMILY = "hvn-lvn-reclaim-htf"', 'NEXT_FAMILY = "initial-balance-reclaim-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "hvn-lvn-reclaim-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "initial-balance-reclaim-htf"',
    ),
    (
        "thick_edge_vah_val_reclaim_htf_2026_12_10",
        "thick_edge_hvn_lvn_reclaim_htf_2026_12_10",
    ),
    ("VAHVALHTF", "HVNLVNHTF"),
    ("vah_val_reclaim_htf", "hvn_lvn_reclaim_htf"),
    ("vah-val-reclaim-htf", "hvn-lvn-reclaim-htf"),
    ("vah-val-reclaim", "hvn-lvn-reclaim"),
    ("VAH_VAL_RECLAIM_HTF", "HVN_LVN_RECLAIM_HTF"),
    ("THICK_EDGE_VAH_VAL", "THICK_EDGE_HVN_LVN"),
    ("THICK_EDGE_VAHVALHTF", "THICK_EDGE_HVNLVNHTF"),
    ("uses_vah_val_reclaim", "uses_hvn_lvn_reclaim"),
    ("vah_val_reclaim_continuation", "hvn_lvn_reclaim_continuation"),
    ("厚邊族 vah-val-reclaim-htf", "厚邊族 hvn-lvn-reclaim-htf"),
    ("thick-edge-vah-val-reclaim-htf", "thick-edge-hvn-lvn-reclaim-htf"),
    ("thick_edge_vah_val_reclaim_htf_", "thick_edge_hvn_lvn_reclaim_htf_"),
    ("VahValBoth", "HvnLvnBoth"),
    ("VahValLong", "HvnLvnLong"),
    ("VahValShort", "HvnLvnShort"),
    ("assert_vah_val_reclaim_htf_geometry", "assert_hvn_lvn_reclaim_htf_geometry"),
    ("register_vah_val_reclaim_htf_runners", "register_hvn_lvn_reclaim_htf_runners"),
    ("H-VAHVALHTF-", "H-HVNLVNHTF-"),
    (
        "utc_day_vah_val_extension_then_band_touch_with_reclaim",
        "utc_day_hvn_lvn_extension_then_band_touch_with_reclaim",
    ),
]
for a, b in pairs:
    out = out.replace(a, b)

out = out.replace(
    "POC_EXHAUSTED = True\n",
    "POC_EXHAUSTED = True\nVAH_VAL_EXHAUSTED = True\n",
)

# Drop value_area_frac from TF specs / cell_id / payloads
out = out.replace(
    '        "bin_width_atr": BIN_WIDTH_ATR,\n'
    '        "value_area_frac": VALUE_AREA_FRAC,\n'
    '        "modes": list(MODE_NAMES),\n',
    '        "bin_width_atr": BIN_WIDTH_ATR,\n'
    '        "modes": list(MODE_NAMES),\n',
)
out = out.replace(
    '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
    '                "value_area_frac": float(_tf["value_area_frac"]),\n'
    '                "mode_name": str(_mode),\n',
    '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
    '                "mode_name": str(_mode),\n',
)
out = out.replace(
    '        f"-BIN{float(spec[\'bin_width_atr\']):.2f}"\n'
    '        f"-VA{float(spec[\'value_area_frac\']):.2f}"\n'
    '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
    '        f"-BIN{float(spec[\'bin_width_atr\']):.2f}"\n'
    '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
)
# cell_id may use double quotes in f-strings already transformed — handle both
out = out.replace(
    '        f"-BIN{float(spec["bin_width_atr"]):.2f}"\n'
    '        f"-VA{float(spec["value_area_frac"]):.2f}"\n'
    '        f"-TS{int(spec["time_stop_bars"])}"\n',
    '        f"-BIN{float(spec["bin_width_atr"]):.2f}"\n'
    '        f"-TS{int(spec["time_stop_bars"])}"\n',
)

# Remove remaining value_area_frac payload lines
import re

out = re.sub(
    r'\n\s*"value_area_frac": float\(spec\["value_area_frac"\]\),',
    "",
    out,
)
out = re.sub(
    r'\n\s*"value_area_frac": VALUE_AREA_FRAC,',
    "",
    out,
)
out = re.sub(
    r'\n\s*"value_area_frac": r\.get\("value_area_frac"\),',
    "",
    out,
)
out = out.replace(
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR} bin={BIN_WIDTH_ATR} va={VALUE_AREA_FRAC}"',
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR} bin={BIN_WIDTH_ATR}"',
)

out = out.replace(
    '"not_poc": True,\n',
    '"not_poc": True,\n            "not_vah_val": True,\n',
)
out = out.replace(
    '"poc_exhausted_honored": POC_EXHAUSTED,\n',
    '"poc_exhausted_honored": POC_EXHAUSTED,\n'
    '            "vah_val_exhausted_honored": VAH_VAL_EXHAUSTED,\n',
)
out = out.replace(
    '"poc_exhausted": POC_EXHAUSTED,\n',
    '"poc_exhausted": POC_EXHAUSTED,\n        "vah_val_exhausted": VAH_VAL_EXHAUSTED,\n',
)
out = out.replace(
    '"no_poc_restart": True,\n',
    '"no_poc_restart": True,\n            "no_vah_val_restart": True,\n',
)

# Mechanism string rewrite
start = out.find('"mechanism": (')
end = out.find('"success_rule":', start)
if start > 0 and end > start:
    new_mech = (
        '"mechanism": (\n'
        '            "HVN/LVN reclaim HTF: UTC-day Volume Profile secondary HVN "\n'
        '            "(local max excl. POC) + LVN (local min); "\n'
        '            f"bins @ {BIN_WIDTH_ATR}·ATR; "\n'
        '            f"|close−node|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "\n'
        '            f"first touch of node±{TOUCH_BAND_ATR}·ATR WITH reclaim toward node; "\n'
        '            "mode∈{HvnLvnBoth,HvnLvnLong,HvnLvnShort}; invalidate on UTC-day roll; "\n'
        '            "≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "\n'
        '            "≠ MMXM/BISI/PD/CE/OTE/PHL/UA/VI/LV/AMD/TurtleSoup/SB/Judas/"\n'
        '            "SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
        '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"\n'
        "        ),\n        "
    )
    out = out[:start] + new_mech + out[end:]

out = out.replace(
    "UTC-day-VAH/VAL (70% VA) extend outside → VAH/VAL-band touch WITH reclaim into VA "
    "(≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA H/L); ",
    "UTC-day-HVN/LVN (secondary HVN excl. POC + LVN) |close−node|≥min_dev·ATR → node-band touch WITH reclaim "
    "(≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA H/L); ",
)

# Next-family prose
out = out.replace(
    "非 VWAP／非 POC／非 VAH-VAL＝`{NEXT_FAMILY_IF_PASS_BELOW}`"
    "（hvn-lvn-reclaim-htf；非缺口：Volume Profile HVN／LVN 節點偏離後回觸收復；≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    "非 VWAP／非 POC／非 VAH-VAL／非 HVN-LVN＝`{NEXT_FAMILY_IF_PASS_BELOW}`"
    "（initial-balance-reclaim-htf；非缺口：UTC 日 Initial Balance（首小時）高低外側偏離後回觸收復；≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ session-range asia／london／ny break；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
)
out = out.replace(
    "非 VWAP／非 POC／非 VAH-VAL＝`{NEXT_FAMILY}`"
    "（hvn-lvn-reclaim-htf；非缺口：Volume Profile HVN／LVN 節點偏離後回觸收復；≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    "非 VWAP／非 POC／非 VAH-VAL／非 HVN-LVN＝`{NEXT_FAMILY}`"
    "（initial-balance-reclaim-htf；非缺口：UTC 日 Initial Balance（首小時）高低外側偏離後回觸收復；≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ session-range asia／london／ny break；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
)
out = out.replace(
    "本族耗盡 → 下一非 VAH／VAL＝hvn-lvn-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    "本族耗盡 → 下一非 HVN／LVN＝initial-balance-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
)
out = out.replace(
    "MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid／PoorHighLow／CE／PD／BISI／MMXM／IPDA／NDOG／NMOG／NYOG／VWAP／POC 維持 `FAMILY_EXHAUSTED`；開盤缺口族維持 `OPENING_GAP_PAUSE`；SMT／VI／UA PASS_BELOW 維持；",
    "MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid／PoorHighLow／CE／PD／BISI／MMXM／IPDA／NDOG／NMOG／NYOG／VWAP／POC／VAH-VAL 維持 `FAMILY_EXHAUSTED`；開盤缺口族維持 `OPENING_GAP_PAUSE`；SMT／VI／UA PASS_BELOW 維持；",
)

out = out.replace(
    'f"≠ poc-reclaim / vwap-reclaim / nyog-reclaim / nmog-reclaim / ndog-reclaim / nwog-reclaim / overnight-gap / ipda-data / mmxm / bisi-sibi / premium-discount / CE / "',
    'f"≠ vah-val-reclaim / poc-reclaim / vwap-reclaim / nyog-reclaim / nmog-reclaim / ndog-reclaim / nwog-reclaim / overnight-gap / ipda-data / mmxm / bisi-sibi / premium-discount / CE / "',
)

# Fix leftover VALUE_AREA_FRAC references
if "VALUE_AREA_FRAC" in out:
    out = out.replace("VALUE_AREA_FRAC", "0.70  # removed; HVN/LVN has no VA")

dst = ROOT / "hvn_lvn_reclaim_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print("wrote", dst, "chars", len(out))

bad = []
for i, line in enumerate(out.splitlines(), 1):
    low = line.lower()
    if "vahvalhtf" in low or "vahvalboth" in low or "vah_val_reclaim_htf" in low:
        bad.append((i, line.strip()[:160]))
    if "value_area_frac" in low and "removed" not in low:
        bad.append((i, "VA:" + line.strip()[:160]))
print("leftover_suspects", len(bad))
for x in bad[:40]:
    print(x)
