"""One-shot generator: adapt hvn_lvn_reclaim_htf → initial_balance_reclaim_htf."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "hvn_lvn_reclaim_htf_v1.py").read_text(encoding="utf-8")

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; … VWAP/POC/VAH-VAL/HVN-LVN 0/24 EXHAUSTED
  - Opening-gap family (overnight/NWOG/NDOG/NMOG/NYOG) sample wall → OPENING_GAP_PAUSE
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar-seasonality / session-range-break / bar-pattern / meanrev-stat / MQ /
    BO-retest / FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch /
    eqh-eql / inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet /
    OTE / NWOG / TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance /
    UnfinishedAuction / PoorHighLow / CE / PD / BISI / MMXM / IPDA / NDOG / NMOG / NYOG /
    opening-gap / VWAP / POC / VAH-VAL / HVN-LVN variants

Declared before results (no post-hoc expand / no gate relax):
  Family: initial-balance-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_dev=0.50·ATR; touch_band=0.10·ATR; mode∈{IbBoth,IbLong,IbShort})
       H4 (TS=18; retest_max=18; min_dev=0.50·ATR; touch_band=0.10·ATR; same modes)
  Setup: UTC-day Initial Balance (first bar HL) → |close−IB edge|≥min_dev·ATR → retest_max
         first IB-edge-band touch WITH reclaim into IB
         ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap; ≠ session-range asia/london/ny; ≠ IPDA / MMXM / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

old_doc_end = src.index('"""', 3) + 3
out = new_doc + src[old_doc_end:]

out = out.replace(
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
    """from a6research.initial_balance_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_initial_balance_reclaim_htf_geometry,
    register_initial_balance_reclaim_htf_runners,
)""",
)

pairs = [
    (
        'NEXT_FAMILY = "initial-balance-reclaim-htf"',
        'NEXT_FAMILY = "single-prints-reclaim-htf"',
    ),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "initial-balance-reclaim-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "single-prints-reclaim-htf"',
    ),
    ('FAMILY = "hvn-lvn-reclaim-htf"', 'FAMILY = "initial-balance-reclaim-htf"'),
    (
        "thick_edge_hvn_lvn_reclaim_htf_2026_12_10",
        "thick_edge_initial_balance_reclaim_htf_2026_12_10",
    ),
    ("HVNLVNHTF", "IBHTF"),
    ("hvn_lvn_reclaim_htf", "initial_balance_reclaim_htf"),
    ("hvn-lvn-reclaim-htf", "initial-balance-reclaim-htf"),
    ("hvn-lvn-reclaim", "initial-balance-reclaim"),
    ("HVN_LVN_RECLAIM_HTF", "INITIAL_BALANCE_RECLAIM_HTF"),
    ("THICK_EDGE_HVN_LVN", "THICK_EDGE_INITIAL_BALANCE"),
    ("assert_hvn_lvn_reclaim_htf_geometry", "assert_initial_balance_reclaim_htf_geometry"),
    (
        "register_hvn_lvn_reclaim_htf_runners",
        "register_initial_balance_reclaim_htf_runners",
    ),
]

for a, b in pairs:
    if a not in out:
        print("MISSING pair:", a[:90])
    out = out.replace(a, b)

# HVN exhausted flag + honor fields
out = out.replace(
    "VAH_VAL_EXHAUSTED = True\n",
    "VAH_VAL_EXHAUSTED = True\nHVN_LVN_EXHAUSTED = True\n",
)
out = out.replace(
    '"vah_val_exhausted": VAH_VAL_EXHAUSTED,',
    '"vah_val_exhausted": VAH_VAL_EXHAUSTED,\n        "hvn_lvn_exhausted": HVN_LVN_EXHAUSTED,',
)
out = out.replace(
    '"vah_val_exhausted_honored": VAH_VAL_EXHAUSTED,',
    '"vah_val_exhausted_honored": VAH_VAL_EXHAUSTED,\n'
    '            "hvn_lvn_exhausted_honored": HVN_LVN_EXHAUSTED,',
)
out = out.replace(
    '"uses_hvn_lvn_reclaim": True,',
    '"uses_initial_balance_reclaim": True,\n            "not_hvn_lvn": True,',
)
out = out.replace(
    '"hvn_lvn_reclaim_continuation": True,',
    '"initial_balance_reclaim_continuation": True,',
)
out = out.replace(
    '"not_vah_val": True,',
    '"not_vah_val": True,\n            "not_hvn_lvn_nodes": True,',
)
out = out.replace(
    '"no_vah_val_restart": True,',
    '"no_vah_val_restart": True,\n            "no_hvn_lvn_restart": True,',
)

# Drop bin_width from specs / cell / params / rows
out = out.replace('        "bin_width_atr": BIN_WIDTH_ATR,\n', "")
out = out.replace('                "bin_width_atr": float(_tf["bin_width_atr"]),\n', "")
out = out.replace(
    """        f\"-B{float(spec['touch_band_atr']):.2f}\"
        f\"-BIN{float(spec['bin_width_atr']):.2f}\"
        f\"-TS{int(spec['time_stop_bars'])}\"""",
    """        f\"-B{float(spec['touch_band_atr']):.2f}\"
        f\"-TS{int(spec['time_stop_bars'])}\"""",
)
out = re.sub(
    r'\n\s*"bin_width_atr": float\(spec\["bin_width_atr"\]\),',
    "",
    out,
)
out = re.sub(
    r'\n\s*"bin_width_atr": r\.get\("bin_width_atr"\),',
    "",
    out,
)
out = out.replace(
    '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
    '            "bin_width_atr": float(spec["bin_width_atr"]),\n'
    '                        "atr_len":',
    '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
    '                        "atr_len":',
)

# Hypothesis / mechanism / title / entry
out = out.replace(
    "UTC-day-VAH/VAL (70% VA) extend outside → VAH/VAL-band touch WITH reclaim into VA ",
    "UTC-day-IB (first-bar HL) extend outside → IB-edge-band touch WITH reclaim into IB ",
)
out = out.replace(
    "(≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA H/L); ",
    "(≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap; ≠ session-range asia/london/ny; ≠ IPDA H/L); ",
)
out = out.replace(
    "≠ vah-val-reclaim / poc-reclaim / vwap-reclaim /",
    "≠ hvn-lvn-reclaim / vah-val-reclaim / poc-reclaim / vwap-reclaim /",
)
out = out.replace(
    'entry_rule": "utc_day_hvn_lvn_extension_then_band_touch_with_reclaim"',
    'entry_rule": "utc_day_ib_extension_then_band_touch_with_reclaim"',
)
out = out.replace(
    "thick-edge candidate: UTC-day Volume Profile VAH/VAL deviation reclaim HTF",
    "thick-edge candidate: UTC-day Initial Balance deviation reclaim HTF",
)
out = out.replace(
    "thick-edge candidate: UTC-day Volume Profile HVN/LVN deviation reclaim HTF",
    "thick-edge candidate: UTC-day Initial Balance deviation reclaim HTF",
)
out = out.replace(
    """            "HVN/LVN reclaim HTF: UTC-day Volume Profile secondary HVN "
            "(local max excl. POC) + LVN (local min); "
            f"bins @ {BIN_WIDTH_ATR}·ATR; "
            f"|close−node|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "
            f"first touch of node±{TOUCH_BAND_ATR}·ATR WITH reclaim toward node; "
            "mode∈{HvnLvnBoth,HvnLvnLong,HvnLvnShort}; invalidate on UTC-day roll; "
            "≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap NDOG/NWOG/NMOG/NYOG/overnight; ≠ IPDA data H/L; "
""",
    """            "Initial Balance reclaim HTF: UTC-day first-bar IB high/low; "
            f"|close−IB edge|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "
            f"first touch of IB edge±{TOUCH_BAND_ATR}·ATR WITH reclaim into IB; "
            "mode∈{IbBoth,IbLong,IbShort}; invalidate on UTC-day roll; "
            "≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap; ≠ session-range asia/london/ny; ≠ IPDA data H/L; "
""",
)
out = out.replace(
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR} bin={BIN_WIDTH_ATR}"',
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR}"',
)

# Next-step prose → single-prints
ib_desc_old_a = (
    "（initial-balance-reclaim-htf；非缺口：UTC 日 Initial Balance（首小時）高低外側偏離後回觸收復；"
    "≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；"
    "≠ session-range asia／london／ny break；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／"
)
ib_desc_new = (
    "（single-prints-reclaim-htf；非缺口：UTC 日 TPO／Volume Profile single-print 空隙回填收復；"
    "≠ IB／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；"
    "≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／"
)
out = out.replace(ib_desc_old_a, ib_desc_new)
out = out.replace(
    "非 VAH-VAL／非 HVN-LVN＝`",
    "非 VAH-VAL／非 HVN-LVN／非 IB＝`",
)
out = out.replace(
    "本族耗盡 → 下一非 HVN／LVN＝initial-balance-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    "本族耗盡 → 下一非 IB＝single-prints-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
)
out = out.replace(
    "poc-reclaim-htf (FAMILY_EXHAUSTED)",
    "poc-reclaim-htf (FAMILY_EXHAUSTED); vah-val-reclaim-htf (FAMILY_EXHAUSTED); "
    "hvn-lvn-reclaim-htf (FAMILY_EXHAUSTED)",
)

dst = ROOT / "initial_balance_reclaim_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print("wrote", dst, "chars", len(out))
for needle in (
    "BIN_WIDTH_ATR",
    "HvnLvn",
    "hvn_lvn_reclaim_htf_strats",
    "bin_width_atr",
    "initial-balance-reclaim-htf",
    "single-prints-reclaim-htf",
    "HVN_LVN_EXHAUSTED",
):
    print(f"  {needle}: {out.count(needle)}")
