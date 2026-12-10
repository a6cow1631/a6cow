"""One-shot generator: adapt poc_reclaim_htf → vah_val_reclaim_htf."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "poc_reclaim_htf_v1.py").read_text(encoding="utf-8")

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; … VWAP/POC 0/24 EXHAUSTED
  - Opening-gap family (overnight/NWOG/NDOG/NMOG/NYOG) sample wall → OPENING_GAP_PAUSE
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar-seasonality / session-range-break / bar-pattern / meanrev-stat / MQ /
    BO-retest / FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch /
    eqh-eql / inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet /
    OTE / NWOG / TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance /
    UnfinishedAuction / PoorHighLow / CE / PD / BISI / MMXM / IPDA / NDOG / NMOG / NYOG /
    opening-gap / VWAP / POC variants

Declared before results (no post-hoc expand / no gate relax):
  Family: vah-val-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_dev=0.50·ATR; touch_band=0.10·ATR; bin=0.05·ATR; VA=0.70; mode∈{VahValBoth,VahValLong,VahValShort})
       H4 (TS=18; retest_max=18; min_dev=0.50·ATR; touch_band=0.10·ATR; bin=0.05·ATR; VA=0.70; same modes)
  Setup: UTC-day Volume Profile VAH/VAL (70% VA around POC) → extend outside VAH/VAL by min_dev·ATR
         → retest_max first VAH/VAL-band touch WITH reclaim into VA
         ≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA / MMXM / PD / CE / OTE / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

old_doc_end = src.index('"""', 3) + 3
out = new_doc + src[old_doc_end:]

out = out.replace(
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
)

pairs = [
    ('FAMILY = "poc-reclaim-htf"', 'FAMILY = "vah-val-reclaim-htf"'),
    ('NEXT_FAMILY = "vah-val-reclaim-htf"', 'NEXT_FAMILY = "hvn-lvn-reclaim-htf"'),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "vah-val-reclaim-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "hvn-lvn-reclaim-htf"',
    ),
    (
        "thick_edge_poc_reclaim_htf_2026_12_10",
        "thick_edge_vah_val_reclaim_htf_2026_12_10",
    ),
    ("POCHTF", "VAHVALHTF"),
    ("poc_reclaim_htf", "vah_val_reclaim_htf"),
    ("poc-reclaim-htf", "vah-val-reclaim-htf"),
    ("poc-reclaim", "vah-val-reclaim"),
    ("POC_RECLAIM_HTF", "VAH_VAL_RECLAIM_HTF"),
    ("THICK_EDGE_POC", "THICK_EDGE_VAH_VAL"),
    ("uses_poc_reclaim", "uses_vah_val_reclaim"),
    ("poc_reclaim_continuation", "vah_val_reclaim_continuation"),
    ("厚邊族 poc-reclaim-htf", "厚邊族 vah-val-reclaim-htf"),
    ("thick-edge-poc-reclaim-htf", "thick-edge-vah-val-reclaim-htf"),
    ("thick_edge_poc_reclaim_htf_", "thick_edge_vah_val_reclaim_htf_"),
    ("PocBoth", "VahValBoth"),
    ("PocLong", "VahValLong"),
    ("PocShort", "VahValShort"),
    ("assert_poc_reclaim_htf_geometry", "assert_vah_val_reclaim_htf_geometry"),
    ("register_poc_reclaim_htf_runners", "register_vah_val_reclaim_htf_runners"),
    ("H-POCHTF-", "H-VAHVALHTF-"),
    (
        "utc_day_poc_extension_then_band_touch_with_reclaim",
        "utc_day_vah_val_extension_then_band_touch_with_reclaim",
    ),
]
for a, b in pairs:
    out = out.replace(a, b)

out = out.replace(
    "VWAP_EXHAUSTED = True\n",
    "VWAP_EXHAUSTED = True\nPOC_EXHAUSTED = True\n",
)

out = out.replace(
    """        "bin_width_atr": BIN_WIDTH_ATR,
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
        "bin_width_atr": BIN_WIDTH_ATR,
        "modes": list(MODE_NAMES),
    },
]""",
    """        "bin_width_atr": BIN_WIDTH_ATR,
        "value_area_frac": VALUE_AREA_FRAC,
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
        "bin_width_atr": BIN_WIDTH_ATR,
        "value_area_frac": VALUE_AREA_FRAC,
        "modes": list(MODE_NAMES),
    },
]""",
)

out = out.replace(
    """                "bin_width_atr": float(_tf["bin_width_atr"]),
                "mode_name": str(_mode),""",
    """                "bin_width_atr": float(_tf["bin_width_atr"]),
                "value_area_frac": float(_tf["value_area_frac"]),
                "mode_name": str(_mode),""",
)

out = out.replace(
    """        f"-BIN{float(spec['bin_width_atr']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )""",
    """        f"-BIN{float(spec['bin_width_atr']):.2f}"
        f"-VA{float(spec['value_area_frac']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )""",
)

out = out.replace(
    """                        "bin_width_atr": float(spec["bin_width_atr"]),
                        "atr_len": int(spec["atr_len"]),""",
    """                        "bin_width_atr": float(spec["bin_width_atr"]),
                        "value_area_frac": float(spec["value_area_frac"]),
                        "atr_len": int(spec["atr_len"]),""",
)

out = out.replace(
    "UTC-day-POC |close−poc|≥min_dev·ATR → POC-band touch WITH reclaim fill "
    "(≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA H/L); ",
    "UTC-day-VAH/VAL (70% VA) extend outside → VAH/VAL-band touch WITH reclaim into VA "
    "(≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA H/L); ",
)

out = out.replace(
    '"not_vwap": True,\n',
    '"not_vwap": True,\n            "not_poc": True,\n',
)
out = out.replace(
    '"vwap_exhausted_honored": VWAP_EXHAUSTED,\n',
    '"vwap_exhausted_honored": VWAP_EXHAUSTED,\n            "poc_exhausted_honored": POC_EXHAUSTED,\n',
)
out = out.replace(
    '"vwap_exhausted": VWAP_EXHAUSTED,\n',
    '"vwap_exhausted": VWAP_EXHAUSTED,\n        "poc_exhausted": POC_EXHAUSTED,\n',
)
out = out.replace(
    '"no_vwap_restart": True,\n',
    '"no_vwap_restart": True,\n            "no_poc_restart": True,\n',
)

out = out.replace(
    """            "POC reclaim HTF: UTC-day Volume Profile POC (HL volume bins @ BIN_WIDTH_ATR·ATR); "
            f"|close−poc|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "
            f"first touch of POC±{TOUCH_BAND_ATR}·ATR WITH reclaim fill (toward POC); "
            "mode∈{VahValBoth,VahValLong,VahValShort}; invalidate on UTC-day roll; "
            "≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "
            "≠ MMXM/BISI/PD/CE/OTE/PHL/UA/VI/LV/AMD/TurtleSoup/SB/Judas/"
            "SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"
            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"
""",
    """            "VAH/VAL reclaim HTF: UTC-day Volume Profile 70% value area "
            f"(bins @ {BIN_WIDTH_ATR}·ATR; VA={VALUE_AREA_FRAC}); "
            f"extend outside VAH/VAL by ≥{MIN_DEV_ATR}·ATR → within retest_max "
            f"first touch of VAH or VAL ±{TOUCH_BAND_ATR}·ATR WITH reclaim into VA; "
            "mode∈{VahValBoth,VahValLong,VahValShort}; invalidate on UTC-day roll; "
            "≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "
            "≠ MMXM/BISI/PD/CE/OTE/PHL/UA/VI/LV/AMD/TurtleSoup/SB/Judas/"
            "SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"
            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"
""",
)

# After PocBoth rename the mechanism string may still say POC reclaim...
out = out.replace(
    """            "VAH_VAL reclaim HTF: UTC-day Volume Profile POC (HL volume bins @ BIN_WIDTH_ATR·ATR); "
            f"|close−poc|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "
            f"first touch of POC±{TOUCH_BAND_ATR}·ATR WITH reclaim fill (toward POC); "
            "mode∈{VahValBoth,VahValLong,VahValShort}; invalidate on UTC-day roll; "
            "≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "
            "≠ MMXM/BISI/PD/CE/OTE/PHL/UA/VI/LV/AMD/TurtleSoup/SB/Judas/"
            "SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"
            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"
""",
    """            "VAH/VAL reclaim HTF: UTC-day Volume Profile 70% value area "
            f"(bins @ {BIN_WIDTH_ATR}·ATR; VA={VALUE_AREA_FRAC}); "
            f"extend outside VAH/VAL by ≥{MIN_DEV_ATR}·ATR → within retest_max "
            f"first touch of VAH or VAL ±{TOUCH_BAND_ATR}·ATR WITH reclaim into VA; "
            "mode∈{VahValBoth,VahValLong,VahValShort}; invalidate on UTC-day roll; "
            "≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "
            "≠ MMXM/BISI/PD/CE/OTE/PHL/UA/VI/LV/AMD/TurtleSoup/SB/Judas/"
            "SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"
            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"
""",
)

# The POC_RECLAIM → VAH_VAL_RECLAIM rename leaves "VAH_VAL reclaim HTF: UTC-day Volume Profile POC"
out = out.replace(
    "VAH_VAL reclaim HTF: UTC-day Volume Profile POC (HL volume bins @ BIN_WIDTH_ATR·ATR); ",
    "VAH/VAL reclaim HTF: UTC-day Volume Profile 70% value area "
    f"(bins @ PLACEHOLDER_BIN·ATR; VA=PLACEHOLDER_VA); ",
)
# Fix the botched intermediate — do a more targeted fix after write by reading mechanism

out = out.replace(
    'vwap-reclaim-htf (FAMILY_EXHAUSTED)"',
    'vwap-reclaim-htf (FAMILY_EXHAUSTED); poc-reclaim-htf (FAMILY_EXHAUSTED)"',
)

# Next-family prose (both PASS_BELOW and ZERO branches)
old_next_a = (
    "下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction／非 PoorHighLow／非 CE／非 PD／非 BISI／非 MMXM／非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族／非 VWAP／非 POC＝`{NEXT_FAMILY_IF_PASS_BELOW}`"
    "（vah-val-reclaim-htf；非缺口：Volume Profile VAH／VAL 偏離後回觸收復；≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／"
    "inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／"
    "LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆季節／超短；"
    "oil_mass=0）；唔放寬閘；唔開暫停系變體。"
)
new_next_a = (
    "下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction／非 PoorHighLow／非 CE／非 PD／非 BISI／非 MMXM／非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族／非 VWAP／非 POC／非 VAH-VAL＝`{NEXT_FAMILY_IF_PASS_BELOW}`"
    "（hvn-lvn-reclaim-htf；非缺口：Volume Profile HVN／LVN 節點偏離後回觸收復；≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／"
    "inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／"
    "LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆季節／超短；"
    "oil_mass=0）；唔放寬閘；唔開暫停系變體。"
)
# After poc→vah-val rename, the Chinese block already says vah-val-reclaim-htf for NEXT
old_next_a2 = (
    "下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction／非 PoorHighLow／非 CE／非 PD／非 BISI／非 MMXM／非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族／非 VWAP／非 POC＝`{NEXT_FAMILY_IF_PASS_BELOW}`"
    "（hvn-lvn-reclaim-htf；非缺口：Volume Profile VAH／VAL 偏離後回觸收復；≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／"
    "inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／"
    "LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆季節／超短；"
    "oil_mass=0）；唔放寬閘；唔開暫停系變體。"
)
# The NEXT_FAMILY constant was replaced first, so Chinese still describes vah-val.
# After FAMILY rename the Chinese string still has original vah-val description from POC file.
if old_next_a in out:
    out = out.replace(old_next_a, new_next_a)
elif old_next_a2 in out:
    out = out.replace(old_next_a2, new_next_a)
else:
    # Fallback: replace remaining vah-val next-family description chunks
    out = out.replace(
        "非 VWAP／非 POC＝`{NEXT_FAMILY_IF_PASS_BELOW}`"
        "（vah-val-reclaim-htf；非缺口：Volume Profile VAH／VAL 偏離後回觸收復；≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "非 VWAP／非 POC／非 VAH-VAL＝`{NEXT_FAMILY_IF_PASS_BELOW}`"
        "（hvn-lvn-reclaim-htf；非缺口：Volume Profile HVN／LVN 節點偏離後回觸收復；≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    out = out.replace(
        "非 VWAP／非 POC＝`{NEXT_FAMILY}`"
        "（vah-val-reclaim-htf；非缺口：Volume Profile VAH／VAL 偏離後回觸收復；≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "非 VWAP／非 POC／非 VAH-VAL＝`{NEXT_FAMILY}`"
        "（hvn-lvn-reclaim-htf；非缺口：Volume Profile HVN／LVN 節點偏離後回觸收復；≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    out = out.replace(
        "本族耗盡 → 下一非 POC＝vah-val-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 VAH／VAL＝hvn-lvn-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    out = out.replace(
        "Kaufman ER／meanrev-stat／bar-range／",
        "Kaufman ER／meanrev-stat／bar-range／",
    )
    out = out.replace(
        "MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid／PoorHighLow／CE／PD／BISI／MMXM／IPDA／NDOG／NMOG／NYOG 維持 `FAMILY_EXHAUSTED`；開盤缺口族維持 `OPENING_GAP_PAUSE`；SMT／VI／UA PASS_BELOW 維持；",
        "MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid／PoorHighLow／CE／PD／BISI／MMXM／IPDA／NDOG／NMOG／NYOG／VWAP／POC 維持 `FAMILY_EXHAUSTED`；開盤缺口族維持 `OPENING_GAP_PAUSE`；SMT／VI／UA PASS_BELOW 維持；",
    )

out = out.replace(
    "thick-edge candidate: UTC-day Volume Profile POC deviation reclaim HTF",
    "thick-edge candidate: UTC-day Volume Profile VAH/VAL deviation reclaim HTF",
)
out = out.replace(
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR} bin={BIN_WIDTH_ATR}"',
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR} bin={BIN_WIDTH_ATR} va={VALUE_AREA_FRAC}"',
)

out = out.replace(
    """            "bin_width_atr": float(spec["bin_width_atr"]),
            "verdict": {""",
    """            "bin_width_atr": float(spec["bin_width_atr"]),
            "value_area_frac": float(spec["value_area_frac"]),
            "verdict": {""",
)
out = out.replace(
    """            "bin_width_atr": float(spec["bin_width_atr"]),
            "n_is": n_is,""",
    """            "bin_width_atr": float(spec["bin_width_atr"]),
            "value_area_frac": float(spec["value_area_frac"]),
            "n_is": n_is,""",
)
out = out.replace(
    """                "bin_width_atr": r.get("bin_width_atr"),
                "n_is": r["n_is"],""",
    """                "bin_width_atr": r.get("bin_width_atr"),
                "value_area_frac": r.get("value_area_frac"),
                "n_is": r["n_is"],""",
)
out = out.replace(
    """        "min_dev_atr": MIN_DEV_ATR,
        "modes": list(MODE_NAMES),""",
    """        "min_dev_atr": MIN_DEV_ATR,
        "value_area_frac": VALUE_AREA_FRAC,
        "modes": list(MODE_NAMES),""",
)

out = out.replace(
    'f"≠ nyog-reclaim / nmog-reclaim / ndog-reclaim / nwog-reclaim / overnight-gap / ipda-data / mmxm / bisi-sibi / premium-discount / CE / "',
    'f"≠ poc-reclaim / vwap-reclaim / nyog-reclaim / nmog-reclaim / ndog-reclaim / nwog-reclaim / overnight-gap / ipda-data / mmxm / bisi-sibi / premium-discount / CE / "',
)

# Clean any PLACEHOLDER botch from intermediate replace
out = out.replace("PLACEHOLDER_BIN", "{BIN_WIDTH_ATR}")
out = out.replace("PLACEHOLDER_VA", "{VALUE_AREA_FRAC}")
# If the f-string got broken into a plain string with {BIN_WIDTH_ATR}, fix mechanism block
# by a final targeted rewrite if still mentioning close−poc
if "|close−poc|" in out or "toward POC" in out:
    # Replace the whole mechanism tuple string content carefully
    start = out.find('"mechanism": (')
    end = out.find('"success_rule":', start)
    if start > 0 and end > start:
        new_mech = (
            '"mechanism": (\n'
            '            "VAH/VAL reclaim HTF: UTC-day Volume Profile 70% value area "\n'
            '            f"(bins @ {BIN_WIDTH_ATR}·ATR; VA={VALUE_AREA_FRAC}); "\n'
            '            f"extend outside VAH/VAL by ≥{MIN_DEV_ATR}·ATR → within retest_max "\n'
            '            f"first touch of VAH or VAL ±{TOUCH_BAND_ATR}·ATR WITH reclaim into VA; "\n'
            '            "mode∈{VahValBoth,VahValLong,VahValShort}; invalidate on UTC-day roll; "\n'
            '            "≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "\n'
            '            "≠ MMXM/BISI/PD/CE/OTE/PHL/UA/VI/LV/AMD/TurtleSoup/SB/Judas/"\n'
            '            "SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"\n'
            '            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar"\n'
            "        ),\n        "
        )
        out = out[:start] + new_mech + out[end:]

dst = ROOT / "vah_val_reclaim_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print("wrote", dst, "chars", len(out))
bad = []
for i, line in enumerate(out.splitlines(), 1):
    low = line.lower()
    if "pochtf" in low or "pocboth" in low or "poc_reclaim_htf" in low:
        bad.append((i, line.strip()[:140]))
    if "close−poc" in line or "toward POC" in line:
        bad.append((i, "MECH:" + line.strip()[:140]))
print("leftover_suspects", len(bad))
for x in bad[:30]:
    print(x)
