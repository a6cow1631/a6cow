"""One-shot: generate double_distribution_htf_v1.py + runner from trend-day templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "trend_day_htf_v1.py"
DST = REPO / "lib" / "a6research" / "double_distribution_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_trend_day_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_double_distribution_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("trend_day_htf", "double_distribution_htf"),
        ("trend-day-htf", "double-distribution-htf"),
        ("TREND_DAY_HTF", "DOUBLE_DISTRIBUTION_HTF"),
        ("TrendDay", "DoubleDistribution"),
        ("Trend Day", "Double Distribution"),
        ("trend day", "double distribution"),
        ("TDHTF", "DDHTF"),
        ("TdBoth", "DdBoth"),
        ("TdLong", "DdLong"),
        ("TdShort", "DdShort"),
        ("THICK_EDGE_TREND_DAY", "THICK_EDGE_DOUBLE_DISTRIBUTION"),
        ("thick_edge_trend_day", "thick_edge_double_distribution"),
        ("uses_trend_day_continuation", "uses_double_distribution_continuation"),
        ("trend_day_continuation", "double_distribution_continuation"),
        ("assert_trend_day_htf_geometry", "assert_double_distribution_htf_geometry"),
        ("register_trend_day_htf_runners", "register_double_distribution_htf_runners"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT after double-distribution → spike-day
    text = text.replace(
        'NEXT_FAMILY = "double-distribution-htf"',
        'NEXT_FAMILY = "spike-day-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "double-distribution-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "spike-day-htf"',
    )

    # Mark trend-day exhausted
    if "TREND_DAY_EXHAUSTED" not in text:
        text = text.replace(
            "NORMAL_VARIATION_EXHAUSTED = True\n",
            "NORMAL_VARIATION_EXHAUSTED = True\n"
            "TREND_DAY_EXHAUSTED = True\n",
        )
    if '"trend_day_exhausted"' not in text:
        text = text.replace(
            '"normal_variation_exhausted": NORMAL_VARIATION_EXHAUSTED,',
            '"normal_variation_exhausted": NORMAL_VARIATION_EXHAUSTED,\n'
            '        "trend_day_exhausted": TREND_DAY_EXHAUSTED,',
        )
        text = text.replace(
            '"normal_variation_exhausted_honored": NORMAL_VARIATION_EXHAUSTED,',
            '"normal_variation_exhausted_honored": NORMAL_VARIATION_EXHAUSTED,\n'
            '            "trend_day_exhausted_honored": TREND_DAY_EXHAUSTED,',
        )

    # Import block → DD knobs
    text = text.replace(
        "from a6research.double_distribution_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MAX_IB_ATR,\n"
        "    MIN_EXT_ATR,\n"
        "    MAX_OPP_EXT_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_double_distribution_htf_geometry,\n"
        "    register_double_distribution_htf_runners,\n"
        ")",
        "from a6research.double_distribution_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_IB_ATR,\n"
        "    MAX_IB_ATR,\n"
        "    MAX_D1_RANGE_ATR,\n"
        "    MIN_MIG_ATR,\n"
        "    MAX_OPP_EXT_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    D1_MIN_BARS_H1,\n"
        "    D1_MIN_BARS_H4,\n"
        "    D2_MIN_BARS_H1,\n"
        "    D2_MIN_BARS_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_double_distribution_htf_geometry,\n"
        "    register_double_distribution_htf_runners,\n"
        ")",
    )

    # TF_SPECS H1
    text = text.replace(
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "max_ib_atr": MAX_IB_ATR,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n'
        '        "minutes": 240,\n'
        '        "min_children": 8,\n'
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "max_ib_atr": MAX_IB_ATR,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "d1_min_bars": D1_MIN_BARS_H1,\n'
        '        "d2_min_bars": D2_MIN_BARS_H1,\n'
        '        "min_ib_atr": MIN_IB_ATR,\n'
        '        "max_ib_atr": MAX_IB_ATR,\n'
        '        "max_d1_range_atr": MAX_D1_RANGE_ATR,\n'
        '        "min_mig_atr": MIN_MIG_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n'
        '        "minutes": 240,\n'
        '        "min_children": 8,\n'
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "d1_min_bars": D1_MIN_BARS_H4,\n'
        '        "d2_min_bars": D2_MIN_BARS_H4,\n'
        '        "min_ib_atr": MIN_IB_ATR,\n'
        '        "max_ib_atr": MAX_IB_ATR,\n'
        '        "max_d1_range_atr": MAX_D1_RANGE_ATR,\n'
        '        "min_mig_atr": MIN_MIG_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
    )

    # SPECS build loop fields
    text = text.replace(
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "max_ib_atr": float(_tf["max_ib_atr"]),\n'
        '                "min_ext_atr": float(_tf["min_ext_atr"]),\n'
        '                "max_opp_ext_atr": float(_tf["max_opp_ext_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n',
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "d1_min_bars": int(_tf["d1_min_bars"]),\n'
        '                "d2_min_bars": int(_tf["d2_min_bars"]),\n'
        '                "min_ib_atr": float(_tf["min_ib_atr"]),\n'
        '                "max_ib_atr": float(_tf["max_ib_atr"]),\n'
        '                "max_d1_range_atr": float(_tf["max_d1_range_atr"]),\n'
        '                "min_mig_atr": float(_tf["min_mig_atr"]),\n'
        '                "max_opp_ext_atr": float(_tf["max_opp_ext_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n',
    )

    # cell_id
    text = text.replace(
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-IB{float(spec[\'max_ib_atr\']):.2f}"\n'
        '        f"-E{float(spec[\'min_ext_atr\']):.2f}"\n'
        '        f"-O{float(spec[\'max_opp_ext_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n',
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-D1{int(spec[\'d1_min_bars\'])}"\n'
        '        f"-D2{int(spec[\'d2_min_bars\'])}"\n'
        '        f"-IBmin{float(spec[\'min_ib_atr\']):.2f}"\n'
        '        f"-IBmax{float(spec[\'max_ib_atr\']):.2f}"\n'
        '        f"-D1R{float(spec[\'max_d1_range_atr\']):.2f}"\n'
        '        f"-M{float(spec[\'min_mig_atr\']):.2f}"\n'
        '        f"-O{float(spec[\'max_opp_ext_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n',
    )

    # book params + hypothesis (min_ext → DD knobs)
    text = text.replace(
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '                        "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '                        "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "d1_min_bars": int(spec["d1_min_bars"]),\n'
        '                        "d2_min_bars": int(spec["d2_min_bars"]),\n'
        '                        "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '                        "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '                        "max_d1_range_atr": float(spec["max_d1_range_atr"]),\n'
        '                        "min_mig_atr": float(spec["min_mig_atr"]),\n'
        '                        "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
    )
    text = text.replace(
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"max_ib={spec[\'max_ib_atr\']} "\n'
        '                        f"min_ext={spec[\'min_ext_atr\']} "\n'
        '                        f"max_opp={spec[\'max_opp_ext_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n',
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"d1_min={spec[\'d1_min_bars\']} "\n'
        '                        f"d2_min={spec[\'d2_min_bars\']} "\n'
        '                        f"min_ib={spec[\'min_ib_atr\']} "\n'
        '                        f"max_ib={spec[\'max_ib_atr\']} "\n'
        '                        f"max_d1={spec[\'max_d1_range_atr\']} "\n'
        '                        f"min_mig={spec[\'min_mig_atr\']} "\n'
        '                        f"max_opp={spec[\'max_opp_ext_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n',
    )

    # Declared setup prose
    text = text.replace(
        "  TF: H1 (TS=48; retest_max=48; max_ib=0.55·ATR; min_ext=1.50·ATR; max_opp=0.30·ATR; touch_band=0.10·ATR; mode∈{DdBoth,DdLong,DdShort})\n"
        "       H4 (TS=18; retest_max=18; same knobs; same modes)\n"
        "  Setup: UTC-day IB (first-bar HL); NARROW IB ∧ large one-sided RE ≥min_ext ∧ opp≤max_opp → continue WITH after IB-edge pullback\n"
        "         (≠ normal-variation moderate-RE fade; ≠ normal-day contained; ≠ IB-reclaim fade; ≠ RE any-dev; ≠ neutral-day dual-extreme)\n"
        "         ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "  TF: H1 (TS=48; RT=48; D1=4; D2=3; IB∈[0.30,0.85]·ATR; D1R≤0.80·ATR; mig≥0.90·ATR; opp≤0.35·ATR; band=0.10·ATR; mode∈{DdBoth,DdLong,DdShort})\n"
        "       H4 (TS=18; RT=18; D1=2; D2=2; same ATR knobs; same modes)\n"
        "  Setup: UTC-day IB; medium IB ∧ D1 balance wait ∧ one-sided migration ≥min_mig ∧ D2 accept on mig side of neck → continue WITH after neck retest\n"
        "         (≠ trend-day narrow-IB large-RE IB-edge; ≠ NV fade; ≠ normal-day; ≠ IB-reclaim; ≠ RE any-dev; ≠ neutral-day dual-extreme)\n"
        "         ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )

    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day variants",
    )

    text = text.replace(
        "UTC-day Double Distribution (narrow IB + large one-sided RE) → continue WITH after IB-edge pullback",
        "UTC-day Double Distribution (D1→migrate→D2→neck) → continue WITH after neck retest into D2",
    )
    text = text.replace(
        "UTC-day Market Profile Double Distribution narrow-IB large-RE continuation WITH",
        "UTC-day Market Profile Double Distribution D1-migrate-D2 neck continuation WITH",
    )
    text = text.replace(
        "utc_day_double_distribution_narrow_ib_large_re_continue_with_after_ib_edge_pullback",
        "utc_day_double_distribution_d1_migrate_d2_neck_continue_with_into_d2",
    )

    text = text.replace(
        "UTC-day Double Distribution (narrow IB + large one-sided RE) → continue WITH after IB-edge pullback "
        "(≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction;",
        "UTC-day Double Distribution (D1→migrate→D2→neck) → continue WITH after neck retest into D2 "
        "(≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction;",
    )
    text = text.replace(
        "≠ normal-variation / normal-day / neutral-day / open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
        "≠ trend-day / normal-variation / normal-day / neutral-day / open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
    )

    if '"not_trend_day"' not in text:
        text = text.replace(
            '"uses_double_distribution_continuation": True,\n'
            '            "not_normal_variation": True,\n',
            '"uses_double_distribution_continuation": True,\n'
            '            "not_trend_day": True,\n'
            '            "not_normal_variation": True,\n',
        )

    # Next-family prose → spike-day
    text = text.replace(
        "（double-distribution-htf；Market Profile Double Distribution Day／雙分布日；≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（spike-day-htf；Market Profile Spike Day／尖刺日；≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 trend-day＝double-distribution-htf",
        "本族耗盡 → 下一非 double-distribution＝spike-day-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation／非 trend-day＝`",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation／非 trend-day／非 double-distribution＝`",
    )

    # evidence / row params
    text = text.replace(
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '            "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n',
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "d1_min_bars": int(spec["d1_min_bars"]),\n'
        '            "d2_min_bars": int(spec["d2_min_bars"]),\n'
        '            "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '            "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '            "max_d1_range_atr": float(spec["max_d1_range_atr"]),\n'
        '            "min_mig_atr": float(spec["min_mig_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n',
    )
    text = text.replace(
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '            "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "n_is": n_is,\n',
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "d1_min_bars": int(spec["d1_min_bars"]),\n'
        '            "d2_min_bars": int(spec["d2_min_bars"]),\n'
        '            "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '            "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '            "max_d1_range_atr": float(spec["max_d1_range_atr"]),\n'
        '            "min_mig_atr": float(spec["min_mig_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "n_is": n_is,\n',
    )

    # need bars uses retest_max — also bump with d1/d2
    text = text.replace(
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) + 16',
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) '
        '+ int(spec["d1_min_bars"]) + int(spec["d2_min_bars"]) + 16',
    )

    # disclosure / passers knobs
    text = text.replace(
        '                "retest_max": row.get("retest_max"),\n'
        '                "max_ib_atr": row.get("max_ib_atr"),\n'
        '                "min_ext_atr": row.get("min_ext_atr"),\n',
        '                "retest_max": row.get("retest_max"),\n'
        '                "d1_min_bars": row.get("d1_min_bars"),\n'
        '                "d2_min_bars": row.get("d2_min_bars"),\n'
        '                "min_ib_atr": row.get("min_ib_atr"),\n'
        '                "max_ib_atr": row.get("max_ib_atr"),\n'
        '                "max_d1_range_atr": row.get("max_d1_range_atr"),\n'
        '                "min_mig_atr": row.get("min_mig_atr"),\n',
    )
    text = text.replace(
        '                "max_ib_atr": r.get("max_ib_atr"),\n'
        '                "min_ext_atr": r.get("min_ext_atr"),\n'
        '                "max_opp_ext_atr": r.get("max_opp_ext_atr"),\n'
        '                "touch_band_atr": r.get("touch_band_atr"),\n',
        '                "d1_min_bars": r.get("d1_min_bars"),\n'
        '                "d2_min_bars": r.get("d2_min_bars"),\n'
        '                "min_ib_atr": r.get("min_ib_atr"),\n'
        '                "max_ib_atr": r.get("max_ib_atr"),\n'
        '                "max_d1_range_atr": r.get("max_d1_range_atr"),\n'
        '                "min_mig_atr": r.get("min_mig_atr"),\n'
        '                "max_opp_ext_atr": r.get("max_opp_ext_atr"),\n'
        '                "touch_band_atr": r.get("touch_band_atr"),\n',
    )

    # scope seal / mechanism
    text = text.replace(
        '"max_ib_atr": MAX_IB_ATR,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "modes": list(MODE_NAMES),',
        '"min_ib_atr": MIN_IB_ATR,\n'
        '        "max_ib_atr": MAX_IB_ATR,\n'
        '        "max_d1_range_atr": MAX_D1_RANGE_ATR,\n'
        '        "min_mig_atr": MIN_MIG_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "d1_min_bars_h1": D1_MIN_BARS_H1,\n'
        '        "d1_min_bars_h4": D1_MIN_BARS_H4,\n'
        '        "d2_min_bars_h1": D2_MIN_BARS_H1,\n'
        '        "d2_min_bars_h4": D2_MIN_BARS_H4,\n'
        '        "modes": list(MODE_NAMES),',
    )
    text = text.replace(
        '"Double Distribution HTF: UTC-day IB = first-bar high/low (locked); developing day H/L expands; "\n'
        '            f"IB≤{MAX_IB_ATR}·ATR ∧ one-sided RE≥{MIN_EXT_ATR}·ATR ∧ opp≤{MAX_OPP_EXT_ATR}·ATR → arm; "\n'
        '            f"within retest_max later touch of extended IB edge±{TOUCH_BAND_ATR}·ATR → continue WITH trend; "\n'
        '            "mode∈{DdBoth,DdLong,DdShort}; invalidate on UTC-day roll / opp break; "\n'
        '            "≠ normal-variation (moderate-RE fade); ≠ normal-day (contained); ≠ neutral-day (dual-extreme); ≠ IB-reclaim (fade); ≠ RE (any-dev no narrow-IB); "\n',
        '"Double Distribution HTF: UTC-day IB = first-bar high/low (locked); D1 balance wait then migration; "\n'
        '            f"IB∈[{MIN_IB_ATR},{MAX_IB_ATR}]·ATR ∧ D1≤{MAX_D1_RANGE_ATR}·ATR ∧ mig≥{MIN_MIG_ATR}·ATR ∧ opp≤{MAX_OPP_EXT_ATR}·ATR → arm; "\n'
        '            f"D2 accept on mig side of neck; within retest_max later touch of neck±{TOUCH_BAND_ATR}·ATR → continue WITH into D2; "\n'
        '            "mode∈{DdBoth,DdLong,DdShort}; invalidate on UTC-day roll / opp break; "\n'
        '            "≠ trend-day (narrow-IB large-RE IB-edge); ≠ normal-variation (moderate-RE fade); ≠ normal-day; ≠ neutral-day; ≠ IB-reclaim; ≠ RE; "\n',
    )

    text = text.replace(
        "normal-day-htf (FAMILY_EXHAUSTED); normal-variation-htf (FAMILY_EXHAUSTED)",
        "normal-day-htf (FAMILY_EXHAUSTED); normal-variation-htf (FAMILY_EXHAUSTED); "
        "trend-day-htf (FAMILY_EXHAUSTED)",
    )
    # de-dupe
    text = text.replace(
        "trend-day-htf (FAMILY_EXHAUSTED); trend-day-htf (FAMILY_EXHAUSTED)",
        "trend-day-htf (FAMILY_EXHAUSTED)",
    )

    # print knobs
    text = text.replace(
        'f"max_ib={MAX_IB_ATR} min_ext={MIN_EXT_ATR} max_opp={MAX_OPP_EXT_ATR} '
        'touch_band={TOUCH_BAND_ATR}"',
        'f"IB∈[{MIN_IB_ATR},{MAX_IB_ATR}] D1R={MAX_D1_RANGE_ATR} mig={MIN_MIG_ATR} '
        'opp={MAX_OPP_EXT_ATR} band={TOUCH_BAND_ATR}"',
    )

    if '"no_trend_day_restart"' not in text:
        text = text.replace(
            '"no_normal_variation_restart": True,\n'
            "        },",
            '"no_normal_variation_restart": True,\n'
            '            "no_trend_day_restart": True,\n'
            "        },",
        )
        if '"no_trend_day_restart"' not in text:
            text = text.replace(
                '"no_normal_variation_restart": True,\n',
                '"no_normal_variation_restart": True,\n'
                '            "no_trend_day_restart": True,\n',
            )

    # leftover MIN_EXT references (safety)
    if "MIN_EXT_ATR" in text or "min_ext_atr" in text:
        # Keep only if still present in comments — strip remaining code refs
        text = text.replace("MIN_EXT_ATR", "MIN_MIG_ATR")
        text = text.replace("min_ext_atr", "min_mig_atr")
        text = text.replace("min_ext=", "min_mig=")

    return text


def transform_runner(text: str) -> str:
    text = text.replace("trend_day_htf", "double_distribution_htf")
    text = text.replace("trend-day-htf", "double-distribution-htf")
    text = text.replace(
        "Market Profile Trend Day (narrow-IB large-RE continuation WITH)",
        "Market Profile Double Distribution (D1→migrate→D2→neck WITH into D2)",
    )
    text = text.replace(
        "UTC-day MP Market Profile Trend Day (narrow-IB large-RE continuation WITH)",
        "UTC-day MP Market Profile Double Distribution (D1→migrate→D2→neck WITH into D2)",
    )
    if '"trend_day_exhausted"' not in text:
        text = text.replace(
            '"normal_variation_exhausted": summary.get("normal_variation_exhausted"),',
            '"normal_variation_exhausted": summary.get("normal_variation_exhausted"),\n'
            '                "trend_day_exhausted": summary.get("trend_day_exhausted"),',
        )
    return text


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    DST.write_text(transform(src), encoding="utf-8")
    run_src = RUN_SRC.read_text(encoding="utf-8")
    RUN_DST.write_text(transform_runner(run_src), encoding="utf-8")
    print(f"wrote {DST}")
    print(f"wrote {RUN_DST}")


if __name__ == "__main__":
    main()
