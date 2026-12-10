"""One-shot generator: adapt initial_balance_reclaim_htf → single_prints_reclaim_htf."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "initial_balance_reclaim_htf_v1.py").read_text(encoding="utf-8")

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; … VWAP/POC/VAH-VAL/HVN-LVN/IB 0/24 EXHAUSTED
  - Opening-gap family (overnight/NWOG/NDOG/NMOG/NYOG) sample wall → OPENING_GAP_PAUSE
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar-seasonality / session-range-break / bar-pattern / meanrev-stat / MQ /
    BO-retest / FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch /
    eqh-eql / inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet /
    OTE / NWOG / TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance /
    UnfinishedAuction / PoorHighLow / CE / PD / BISI / MMXM / IPDA / NDOG / NMOG / NYOG /
    opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB variants

Declared before results (no post-hoc expand / no gate relax):
  Family: single-prints-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_dev=0.50·ATR; touch_band=0.10·ATR; bin=0.05·ATR; min_sp_bins=3; mode∈{SpBoth,SpLong,SpShort})
       H4 (TS=18; retest_max=18; min_dev=0.50·ATR; touch_band=0.10·ATR; bin=0.05·ATR; min_sp_bins=3; same modes)
  Setup: UTC-day TPO single-print (interior count==1 contiguous ≥3 bins) → |close−mid|≥min_dev·ATR
         → retest_max first mid-band touch WITH reclaim toward / into SP void
         ≠ IB; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

old_doc_end = src.index('"""', 3) + 3
out = new_doc + src[old_doc_end:]

out = out.replace(
    """from a6research.initial_balance_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_initial_balance_reclaim_htf_geometry,
    register_initial_balance_reclaim_htf_runners,
)""",
    """from a6research.single_prints_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    BIN_WIDTH_ATR,
    MIN_SP_BINS,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_single_prints_reclaim_htf_geometry,
    register_single_prints_reclaim_htf_runners,
)""",
)

pairs = [
    (
        'NEXT_FAMILY = "single-prints-reclaim-htf"',
        'NEXT_FAMILY = "halfback-reclaim-htf"',
    ),
    (
        'NEXT_FAMILY_IF_PASS_BELOW = "single-prints-reclaim-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "halfback-reclaim-htf"',
    ),
    ('FAMILY = "initial-balance-reclaim-htf"', 'FAMILY = "single-prints-reclaim-htf"'),
    (
        "thick_edge_initial_balance_reclaim_htf_2026_12_10",
        "thick_edge_single_prints_reclaim_htf_2026_12_10",
    ),
    ("IBHTF", "SPHTF"),
    ("initial_balance_reclaim_htf", "single_prints_reclaim_htf"),
    ("initial-balance-reclaim-htf", "single-prints-reclaim-htf"),
    ("initial-balance-reclaim", "single-prints-reclaim"),
    ("INITIAL_BALANCE_RECLAIM_HTF", "SINGLE_PRINTS_RECLAIM_HTF"),
    ("THICK_EDGE_INITIAL_BALANCE", "THICK_EDGE_SINGLE_PRINTS"),
    (
        "assert_initial_balance_reclaim_htf_geometry",
        "assert_single_prints_reclaim_htf_geometry",
    ),
    (
        "register_initial_balance_reclaim_htf_runners",
        "register_single_prints_reclaim_htf_runners",
    ),
]

for a, b in pairs:
    if a not in out:
        print("MISSING pair:", a[:90])
    out = out.replace(a, b)

# IB exhausted flag + honor fields
out = out.replace(
    "HVN_LVN_EXHAUSTED = True\n",
    "HVN_LVN_EXHAUSTED = True\nIB_EXHAUSTED = True\n",
)
out = out.replace(
    '"hvn_lvn_exhausted": HVN_LVN_EXHAUSTED,',
    '"hvn_lvn_exhausted": HVN_LVN_EXHAUSTED,\n        "ib_exhausted": IB_EXHAUSTED,',
)
out = out.replace(
    '"hvn_lvn_exhausted_honored": HVN_LVN_EXHAUSTED,',
    '"hvn_lvn_exhausted_honored": HVN_LVN_EXHAUSTED,\n'
    '            "ib_exhausted_honored": IB_EXHAUSTED,',
)
out = out.replace(
    '"uses_single_prints_reclaim": True,\n            "not_hvn_lvn": True,',
    '"uses_single_prints_reclaim": True,\n            "not_initial_balance": True,\n            "not_hvn_lvn": True,',
)
# After IB→SP rename, uses_initial_balance becomes uses_single_prints already via pair.
# Fix leftover uses flag if rename already flipped it:
if '"uses_single_prints_reclaim": True,' not in out:
    out = out.replace(
        '"uses_initial_balance_reclaim": True,',
        '"uses_single_prints_reclaim": True,\n            "not_initial_balance": True,',
    )
out = out.replace(
    '"single_prints_reclaim_continuation": True,',
    '"single_prints_reclaim_continuation": True,',
)
if '"initial_balance_reclaim_continuation"' in out:
    out = out.replace(
        '"initial_balance_reclaim_continuation": True,',
        '"single_prints_reclaim_continuation": True,',
    )
out = out.replace(
    '"not_hvn_lvn_nodes": True,',
    '"not_hvn_lvn_nodes": True,\n            "not_ib_first_bar": True,',
)
out = out.replace(
    '"no_hvn_lvn_restart": True,',
    '"no_hvn_lvn_restart": True,\n            "no_ib_restart": True,',
)

# Add bin_width / min_sp_bins to TF specs
out = out.replace(
    '        "touch_band_atr": TOUCH_BAND_ATR,\n        "modes": list(MODE_NAMES),\n',
    '        "touch_band_atr": TOUCH_BAND_ATR,\n'
    '        "bin_width_atr": BIN_WIDTH_ATR,\n'
    '        "min_sp_bins": MIN_SP_BINS,\n'
    '        "modes": list(MODE_NAMES),\n',
)
out = out.replace(
    '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
    '                "mode_name": str(_mode),\n',
    '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
    '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
    '                "min_sp_bins": int(_tf["min_sp_bins"]),\n'
    '                "mode_name": str(_mode),\n',
)
out = out.replace(
    """        f\"-B{float(spec['touch_band_atr']):.2f}\"
        f\"-TS{int(spec['time_stop_bars'])}\"""",
    """        f\"-B{float(spec['touch_band_atr']):.2f}\"
        f\"-BIN{float(spec['bin_width_atr']):.2f}\"
        f\"-SP{int(spec['min_sp_bins'])}\"
        f\"-TS{int(spec['time_stop_bars'])}\"""",
)
out = out.replace(
    '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
    '                        "atr_len":',
    '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
    '                        "bin_width_atr": float(spec["bin_width_atr"]),\n'
    '                        "min_sp_bins": int(spec["min_sp_bins"]),\n'
    '                        "atr_len":',
)
# Also params block in books
out = out.replace(
    '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
    '                        "atr_len": int(spec["atr_len"]),\n',
    '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
    '                        "bin_width_atr": float(spec["bin_width_atr"]),\n'
    '                        "min_sp_bins": int(spec["min_sp_bins"]),\n'
    '                        "atr_len": int(spec["atr_len"]),\n',
)
# row fields
out = out.replace(
    '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
    '            "n_is": n_is,\n',
    '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
    '            "bin_width_atr": float(spec["bin_width_atr"]),\n'
    '            "min_sp_bins": int(spec["min_sp_bins"]),\n'
    '            "n_is": n_is,\n',
)

# Hypothesis / mechanism / title / entry
out = out.replace(
    "UTC-day-IB (first-bar HL) extend outside → IB-edge-band touch WITH reclaim into IB ",
    "UTC-day-SP (interior TPO count==1 contiguous ≥3 bins) extend away → mid-band touch WITH reclaim into SP void ",
)
out = out.replace(
    "(≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap; ≠ session-range asia/london/ny; ≠ IPDA H/L); ",
    "(≠ IB; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA H/L); ",
)
out = out.replace(
    "≠ hvn-lvn-reclaim / vah-val-reclaim / poc-reclaim / vwap-reclaim /",
    "≠ ib-reclaim / hvn-lvn-reclaim / vah-val-reclaim / poc-reclaim / vwap-reclaim /",
)
out = out.replace(
    'entry_rule": "utc_day_ib_extension_then_band_touch_with_reclaim"',
    'entry_rule": "utc_day_single_print_extension_then_band_touch_with_reclaim"',
)
out = out.replace(
    "thick-edge candidate: UTC-day Initial Balance deviation reclaim HTF",
    "thick-edge candidate: UTC-day TPO single-print void reclaim HTF",
)
out = out.replace(
    """            "Initial Balance reclaim HTF: UTC-day first-bar IB high/low; "
            f"|close−IB edge|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "
            f"first touch of IB edge±{TOUCH_BAND_ATR}·ATR WITH reclaim into IB; "
            "mode∈{IbBoth,IbLong,IbShort}; invalidate on UTC-day roll; "
            "≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap; ≠ session-range asia/london/ny; ≠ IPDA data H/L; "
""",
    """            "Single Prints reclaim HTF: UTC-day interior TPO count==1 contiguous "
            f"≥{MIN_SP_BINS} bins @ {BIN_WIDTH_ATR}·ATR; "
            f"|close−SP mid|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "
            f"first touch of mid±{TOUCH_BAND_ATR}·ATR WITH reclaim into SP void; "
            "mode∈{SpBoth,SpLong,SpShort}; invalidate on UTC-day roll; "
            "≠ IB; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA data H/L; "
""",
)
# After rename the mechanism string may already be partially transformed — also handle Sp modes leftover:
out = out.replace(
    """            "Single Prints reclaim HTF: UTC-day first-bar IB high/low; "
            f"|close−IB edge|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "
            f"first touch of IB edge±{TOUCH_BAND_ATR}·ATR WITH reclaim into IB; "
            "mode∈{IbBoth,IbLong,IbShort}; invalidate on UTC-day roll; "
            "≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ opening-gap; ≠ session-range asia/london/ny; ≠ IPDA data H/L; "
""",
    """            "Single Prints reclaim HTF: UTC-day interior TPO count==1 contiguous "
            f"≥{MIN_SP_BINS} bins @ {BIN_WIDTH_ATR}·ATR; "
            f"|close−SP mid|≥{MIN_DEV_ATR}·ATR arm extension → within retest_max "
            f"first touch of mid±{TOUCH_BAND_ATR}·ATR WITH reclaim into SP void; "
            "mode∈{SpBoth,SpLong,SpShort}; invalidate on UTC-day roll; "
            "≠ IB; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA data H/L; "
""",
)
out = out.replace(
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR}"',
    'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR} bin={BIN_WIDTH_ATR} min_sp={MIN_SP_BINS}"',
)

# Next-step prose → halfback
sp_desc_old = (
    "（single-prints-reclaim-htf；非缺口：UTC 日 TPO／Volume Profile single-print 空隙回填收復；"
    "≠ IB／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；"
    "≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／"
)
sp_desc_new = (
    "（halfback-reclaim-htf；非缺口：UTC 日前日／當日半途（range halfback）偏離收復；"
    "≠ SP／≠ IB／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；"
    "≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／"
)
out = out.replace(sp_desc_old, sp_desc_new)
out = out.replace(
    "非 VAH-VAL／非 HVN-LVN／非 IB＝`",
    "非 VAH-VAL／非 HVN-LVN／非 IB／非 SP＝`",
)
out = out.replace(
    "／非 HVN-LVN／非 IB＝`",
    "／非 HVN-LVN／非 IB／非 SP＝`",
)
out = out.replace(
    "本族耗盡 → 下一非 IB＝single-prints-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    "本族耗盡 → 下一非 SP＝halfback-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
)
out = out.replace(
    "本族耗盡 → 下一非 IB＝halfback-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    "本族耗盡 → 下一非 SP＝halfback-reclaim-htf；唔假槓桿；唔放寬閘；唔問用戶。",
)
out = out.replace(
    "hvn-lvn-reclaim-htf (FAMILY_EXHAUSTED)",
    "hvn-lvn-reclaim-htf (FAMILY_EXHAUSTED); initial-balance-reclaim-htf (FAMILY_EXHAUSTED)",
)

dst = ROOT / "single_prints_reclaim_htf_v1.py"
dst.write_text(out, encoding="utf-8")
print("wrote", dst, "chars", len(out))
for needle in (
    "BIN_WIDTH_ATR",
    "MIN_SP_BINS",
    "IbBoth",
    "SpBoth",
    "initial_balance_reclaim_htf_strats",
    "single_prints_reclaim_htf_strats",
    "single-prints-reclaim-htf",
    "halfback-reclaim-htf",
    "IB_EXHAUSTED",
    "IBHTF",
    "SPHTF",
):
    print(f"  {needle}: {out.count(needle)}")
