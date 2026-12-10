"""One-shot: generate spike_day_htf_v1.py + runner from double-distribution templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "double_distribution_htf_v1.py"
DST = REPO / "lib" / "a6research" / "spike_day_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_double_distribution_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_spike_day_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("double_distribution_htf", "spike_day_htf"),
        ("double-distribution-htf", "spike-day-htf"),
        ("DOUBLE_DISTRIBUTION_HTF", "SPIKE_DAY_HTF"),
        ("DoubleDistribution", "SpikeDay"),
        ("Double Distribution", "Spike Day"),
        ("double distribution", "spike day"),
        ("DDHTF", "SPHTF"),
        ("DdBoth", "SpBoth"),
        ("DdLong", "SpLong"),
        ("DdShort", "SpShort"),
        ("THICK_EDGE_DOUBLE_DISTRIBUTION", "THICK_EDGE_SPIKE_DAY"),
        ("thick_edge_double_distribution", "thick_edge_spike_day"),
        ("uses_double_distribution_continuation", "uses_spike_day_fade"),
        ("double_distribution_continuation", "spike_day_fade"),
        ("assert_double_distribution_htf_geometry", "assert_spike_day_htf_geometry"),
        ("register_double_distribution_htf_runners", "register_spike_day_htf_runners"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT after spike-day → non-MP day-type (MP day-types continuous sample/edge wall)
    text = text.replace(
        'NEXT_FAMILY = "spike-day-htf"',
        'NEXT_FAMILY = "initiative-responsive-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "spike-day-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "initiative-responsive-htf"',
    )

    # Mark DD exhausted
    if "DOUBLE_DISTRIBUTION_EXHAUSTED" not in text:
        text = text.replace(
            "TREND_DAY_EXHAUSTED = True\n",
            "TREND_DAY_EXHAUSTED = True\n"
            "DOUBLE_DISTRIBUTION_EXHAUSTED = True\n",
        )
    if '"double_distribution_exhausted"' not in text:
        text = text.replace(
            '"trend_day_exhausted": TREND_DAY_EXHAUSTED,',
            '"trend_day_exhausted": TREND_DAY_EXHAUSTED,\n'
            '        "double_distribution_exhausted": DOUBLE_DISTRIBUTION_EXHAUSTED,',
        )
        text = text.replace(
            '"trend_day_exhausted_honored": TREND_DAY_EXHAUSTED,',
            '"trend_day_exhausted_honored": TREND_DAY_EXHAUSTED,\n'
            '            "double_distribution_exhausted_honored": DOUBLE_DISTRIBUTION_EXHAUSTED,',
        )

    # Import block → Spike knobs
    text = text.replace(
        "from a6research.spike_day_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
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
        "    assert_spike_day_htf_geometry,\n"
        "    register_spike_day_htf_runners,\n"
        ")",
        "from a6research.spike_day_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_IB_ATR,\n"
        "    MAX_IB_ATR,\n"
        "    MIN_SPIKE_ATR,\n"
        "    MAX_OPP_EXT_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    BODY_MIN_BARS_H1,\n"
        "    BODY_MIN_BARS_H4,\n"
        "    SPIKE_EARLIEST_H1,\n"
        "    SPIKE_EARLIEST_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_spike_day_htf_geometry,\n"
        "    register_spike_day_htf_runners,\n"
        ")",
    )

    # TF_SPECS
    text = text.replace(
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
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "body_min_bars": BODY_MIN_BARS_H1,\n'
        '        "spike_earliest": SPIKE_EARLIEST_H1,\n'
        '        "min_ib_atr": MIN_IB_ATR,\n'
        '        "max_ib_atr": MAX_IB_ATR,\n'
        '        "min_spike_atr": MIN_SPIKE_ATR,\n'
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
        '        "body_min_bars": BODY_MIN_BARS_H4,\n'
        '        "spike_earliest": SPIKE_EARLIEST_H4,\n'
        '        "min_ib_atr": MIN_IB_ATR,\n'
        '        "max_ib_atr": MAX_IB_ATR,\n'
        '        "min_spike_atr": MIN_SPIKE_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
    )

    # SPECS build loop
    text = text.replace(
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "d1_min_bars": int(_tf["d1_min_bars"]),\n'
        '                "d2_min_bars": int(_tf["d2_min_bars"]),\n'
        '                "min_ib_atr": float(_tf["min_ib_atr"]),\n'
        '                "max_ib_atr": float(_tf["max_ib_atr"]),\n'
        '                "max_d1_range_atr": float(_tf["max_d1_range_atr"]),\n'
        '                "min_mig_atr": float(_tf["min_mig_atr"]),\n'
        '                "max_opp_ext_atr": float(_tf["max_opp_ext_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n',
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "body_min_bars": int(_tf["body_min_bars"]),\n'
        '                "spike_earliest": int(_tf["spike_earliest"]),\n'
        '                "min_ib_atr": float(_tf["min_ib_atr"]),\n'
        '                "max_ib_atr": float(_tf["max_ib_atr"]),\n'
        '                "min_spike_atr": float(_tf["min_spike_atr"]),\n'
        '                "max_opp_ext_atr": float(_tf["max_opp_ext_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n',
    )

    # cell_id
    text = text.replace(
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-D1{int(spec[\'d1_min_bars\'])}"\n'
        '        f"-D2{int(spec[\'d2_min_bars\'])}"\n'
        '        f"-IBmin{float(spec[\'min_ib_atr\']):.2f}"\n'
        '        f"-IBmax{float(spec[\'max_ib_atr\']):.2f}"\n'
        '        f"-D1R{float(spec[\'max_d1_range_atr\']):.2f}"\n'
        '        f"-M{float(spec[\'min_mig_atr\']):.2f}"\n'
        '        f"-O{float(spec[\'max_opp_ext_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n',
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-Body{int(spec[\'body_min_bars\'])}"\n'
        '        f"-SE{int(spec[\'spike_earliest\'])}"\n'
        '        f"-IBmin{float(spec[\'min_ib_atr\']):.2f}"\n'
        '        f"-IBmax{float(spec[\'max_ib_atr\']):.2f}"\n'
        '        f"-S{float(spec[\'min_spike_atr\']):.2f}"\n'
        '        f"-O{float(spec[\'max_opp_ext_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n',
    )

    # book params + hypothesis
    text = text.replace(
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "d1_min_bars": int(spec["d1_min_bars"]),\n'
        '                        "d2_min_bars": int(spec["d2_min_bars"]),\n'
        '                        "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '                        "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '                        "max_d1_range_atr": float(spec["max_d1_range_atr"]),\n'
        '                        "min_mig_atr": float(spec["min_mig_atr"]),\n'
        '                        "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "body_min_bars": int(spec["body_min_bars"]),\n'
        '                        "spike_earliest": int(spec["spike_earliest"]),\n'
        '                        "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '                        "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '                        "min_spike_atr": float(spec["min_spike_atr"]),\n'
        '                        "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
    )
    text = text.replace(
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"d1_min={spec[\'d1_min_bars\']} "\n'
        '                        f"d2_min={spec[\'d2_min_bars\']} "\n'
        '                        f"min_ib={spec[\'min_ib_atr\']} "\n'
        '                        f"max_ib={spec[\'max_ib_atr\']} "\n'
        '                        f"max_d1={spec[\'max_d1_range_atr\']} "\n'
        '                        f"min_mig={spec[\'min_mig_atr\']} "\n'
        '                        f"max_opp={spec[\'max_opp_ext_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n',
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"body_min={spec[\'body_min_bars\']} "\n'
        '                        f"spike_earliest={spec[\'spike_earliest\']} "\n'
        '                        f"min_ib={spec[\'min_ib_atr\']} "\n'
        '                        f"max_ib={spec[\'max_ib_atr\']} "\n'
        '                        f"min_spike={spec[\'min_spike_atr\']} "\n'
        '                        f"max_opp={spec[\'max_opp_ext_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n',
    )

    # Declared setup prose
    text = text.replace(
        "  TF: H1 (TS=48; RT=48; D1=4; D2=3; IB∈[0.30,0.85]·ATR; D1R≤0.80·ATR; mig≥0.90·ATR; opp≤0.35·ATR; band=0.10·ATR; mode∈{SpBoth,SpLong,SpShort})\n"
        "       H4 (TS=18; RT=18; D1=2; D2=2; same ATR knobs; same modes)\n"
        "  Setup: UTC-day IB; medium IB ∧ D1 balance wait ∧ one-sided migration ≥min_mig ∧ D2 accept on mig side of neck → continue WITH after neck retest\n"
        "         (≠ trend-day narrow-IB large-RE IB-edge; ≠ NV fade; ≠ normal-day; ≠ IB-reclaim; ≠ RE any-dev; ≠ neutral-day dual-extreme)\n"
        "         ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "  TF: H1 (TS=48; RT=48; Body=8; SE=12; IB∈[0.20,1.20]·ATR; spike≥0.80·ATR; opp≤0.40·ATR; band=0.10·ATR; mode∈{SpBoth,SpLong,SpShort})\n"
        "       H4 (TS=18; RT=18; Body=3; SE=4; same ATR knobs; same modes)\n"
        "  Setup: UTC-day IB; body lock mid-day ∧ late one-sided spike beyond body ≥min_spike → FADE AGAINST after rejection through spike_base\n"
        "         (≠ DD D1→mig→D2→neck WITH; ≠ TD narrow-IB large-RE WITH; ≠ NV fade-to-IB-mid; ≠ Excess residual; ≠ RE any-dev)\n"
        "         ≠ double-distribution; ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )
    # Also replace the actual locked knobs prose that survived rename
    text = text.replace(
        "  TF: H1 (TS=48; RT=48; D1=3; D2=2; IB∈[0.25,1.00]·ATR; D1R≤2.20·ATR; mig≥0.70·ATR beyond D1; opp≤0.45·ATR; band=0.10·ATR; mode∈{SpBoth,SpLong,SpShort})\n"
        "       H4 (TS=18; RT=18; D1=2; D2=2; same ATR knobs; same modes)\n"
        "  Setup: UTC-day IB; medium IB ∧ D1 balance wait ∧ one-sided migration beyond D1 ≥min_mig ∧ D2 accept on mig side of neck(=D1 extreme) → continue WITH after neck retest\n"
        "         (≠ trend-day narrow-IB large-RE IB-edge; ≠ NV fade; ≠ normal-day; ≠ IB-reclaim; ≠ RE any-dev; ≠ neutral-day dual-extreme)\n"
        "         ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "  TF: H1 (TS=48; RT=48; Body=8; SE=12; IB∈[0.20,1.20]·ATR; spike≥0.80·ATR beyond body; opp≤0.40·ATR; band=0.10·ATR; mode∈{SpBoth,SpLong,SpShort})\n"
        "       H4 (TS=18; RT=18; Body=3; SE=4; same ATR knobs; same modes)\n"
        "  Setup: UTC-day IB; body lock mid-day ∧ late one-sided spike beyond body ≥min_spike → FADE AGAINST after rejection through spike_base\n"
        "         (≠ DD D1→mig→D2→neck WITH; ≠ TD narrow-IB large-RE WITH; ≠ NV fade-to-IB-mid; ≠ Excess residual; ≠ RE any-dev)\n"
        "         ≠ double-distribution; ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )

    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution variants",
    )

    text = text.replace(
        "UTC-day Spike Day (D1→migrate→D2→neck) → continue WITH after neck retest into D2",
        "UTC-day Spike Day (late body-spike → reject) → FADE AGAINST into prior body",
    )
    text = text.replace(
        "UTC-day Market Profile Spike Day D1-migrate-D2 neck continuation WITH",
        "UTC-day Market Profile Spike Day late-spike rejection fade AGAINST",
    )
    text = text.replace(
        "utc_day_spike_day_d1_migrate_d2_neck_continue_with_into_d2",
        "utc_day_spike_day_late_body_spike_reject_fade_against_into_body",
    )

    text = text.replace(
        "UTC-day Spike Day (D1→migrate→D2→neck) → continue WITH after neck retest into D2 "
        "(≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction;",
        "UTC-day Spike Day (late body-spike → reject) → FADE AGAINST into prior body "
        "(≠ double-distribution; ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction;",
    )
    text = text.replace(
        "≠ trend-day / normal-variation / normal-day / neutral-day / open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
        "≠ double-distribution / trend-day / normal-variation / normal-day / neutral-day / open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
    )

    if '"not_double_distribution"' not in text:
        text = text.replace(
            '"uses_spike_day_fade": True,\n'
            '            "not_trend_day": True,\n',
            '"uses_spike_day_fade": True,\n'
            '            "not_double_distribution": True,\n'
            '            "not_trend_day": True,\n',
        )

    # Next-family prose → initiative-responsive (non-MP day-type)
    text = text.replace(
        "（spike-day-htf；Market Profile Spike Day／尖刺日；≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（initiative-responsive-htf；Dalton Initiative／Responsive 拍賣行為（非 MP 日型）；≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 double-distribution＝spike-day-htf",
        "本族耗盡 → 下一非 spike-day（非 MP 日型）＝initiative-responsive-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation／非 trend-day／非 double-distribution＝`",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation／非 trend-day／非 double-distribution／非 spike-day＝`",
    )

    # evidence / row params
    text = text.replace(
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "d1_min_bars": int(spec["d1_min_bars"]),\n'
        '            "d2_min_bars": int(spec["d2_min_bars"]),\n'
        '            "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '            "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '            "max_d1_range_atr": float(spec["max_d1_range_atr"]),\n'
        '            "min_mig_atr": float(spec["min_mig_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n',
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "body_min_bars": int(spec["body_min_bars"]),\n'
        '            "spike_earliest": int(spec["spike_earliest"]),\n'
        '            "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '            "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '            "min_spike_atr": float(spec["min_spike_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n',
    )
    text = text.replace(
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
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "body_min_bars": int(spec["body_min_bars"]),\n'
        '            "spike_earliest": int(spec["spike_earliest"]),\n'
        '            "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '            "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '            "min_spike_atr": float(spec["min_spike_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "n_is": n_is,\n',
    )

    text = text.replace(
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) '
        '+ int(spec["d1_min_bars"]) + int(spec["d2_min_bars"]) + 16',
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) '
        '+ int(spec["body_min_bars"]) + int(spec["spike_earliest"]) + 16',
    )

    text = text.replace(
        '                "retest_max": row.get("retest_max"),\n'
        '                "d1_min_bars": row.get("d1_min_bars"),\n'
        '                "d2_min_bars": row.get("d2_min_bars"),\n'
        '                "min_ib_atr": row.get("min_ib_atr"),\n'
        '                "max_ib_atr": row.get("max_ib_atr"),\n'
        '                "max_d1_range_atr": row.get("max_d1_range_atr"),\n'
        '                "min_mig_atr": row.get("min_mig_atr"),\n',
        '                "retest_max": row.get("retest_max"),\n'
        '                "body_min_bars": row.get("body_min_bars"),\n'
        '                "spike_earliest": row.get("spike_earliest"),\n'
        '                "min_ib_atr": row.get("min_ib_atr"),\n'
        '                "max_ib_atr": row.get("max_ib_atr"),\n'
        '                "min_spike_atr": row.get("min_spike_atr"),\n',
    )
    text = text.replace(
        '                "d1_min_bars": r.get("d1_min_bars"),\n'
        '                "d2_min_bars": r.get("d2_min_bars"),\n'
        '                "min_ib_atr": r.get("min_ib_atr"),\n'
        '                "max_ib_atr": r.get("max_ib_atr"),\n'
        '                "max_d1_range_atr": r.get("max_d1_range_atr"),\n'
        '                "min_mig_atr": r.get("min_mig_atr"),\n'
        '                "max_opp_ext_atr": r.get("max_opp_ext_atr"),\n'
        '                "touch_band_atr": r.get("touch_band_atr"),\n',
        '                "body_min_bars": r.get("body_min_bars"),\n'
        '                "spike_earliest": r.get("spike_earliest"),\n'
        '                "min_ib_atr": r.get("min_ib_atr"),\n'
        '                "max_ib_atr": r.get("max_ib_atr"),\n'
        '                "min_spike_atr": r.get("min_spike_atr"),\n'
        '                "max_opp_ext_atr": r.get("max_opp_ext_atr"),\n'
        '                "touch_band_atr": r.get("touch_band_atr"),\n',
    )

    # scope seal / mechanism
    text = text.replace(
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
        '"min_ib_atr": MIN_IB_ATR,\n'
        '        "max_ib_atr": MAX_IB_ATR,\n'
        '        "min_spike_atr": MIN_SPIKE_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "body_min_bars_h1": BODY_MIN_BARS_H1,\n'
        '        "body_min_bars_h4": BODY_MIN_BARS_H4,\n'
        '        "spike_earliest_h1": SPIKE_EARLIEST_H1,\n'
        '        "spike_earliest_h4": SPIKE_EARLIEST_H4,\n'
        '        "modes": list(MODE_NAMES),',
    )
    text = text.replace(
        '"Spike Day HTF: UTC-day IB = first-bar high/low (locked); D1 balance wait then migration; "\n'
        '            f"IB∈[{MIN_IB_ATR},{MAX_IB_ATR}]·ATR ∧ D1≤{MAX_D1_RANGE_ATR}·ATR ∧ mig≥{MIN_MIG_ATR}·ATR ∧ opp≤{MAX_OPP_EXT_ATR}·ATR → arm; "\n'
        '            f"D2 accept on mig side of neck; within retest_max later touch of neck±{TOUCH_BAND_ATR}·ATR → continue WITH into D2; "\n'
        '            "mode∈{SpBoth,SpLong,SpShort}; invalidate on UTC-day roll / opp break; "\n'
        '            "≠ trend-day (narrow-IB large-RE IB-edge); ≠ normal-variation (moderate-RE fade); ≠ normal-day; ≠ neutral-day; ≠ IB-reclaim; ≠ RE; "\n',
        '"Spike Day HTF: UTC-day IB = first-bar high/low (locked); body lock mid-day then late spike; "\n'
        '            f"IB∈[{MIN_IB_ATR},{MAX_IB_ATR}]·ATR ∧ late spike≥{MIN_SPIKE_ATR}·ATR beyond body ∧ opp≤{MAX_OPP_EXT_ATR}·ATR → arm; "\n'
        '            f"rejection close on body side of spike_base; within retest_max touch of spike_base±{TOUCH_BAND_ATR}·ATR → FADE AGAINST into body; "\n'
        '            "mode∈{SpBoth,SpLong,SpShort}; invalidate on UTC-day roll / opp break; "\n'
        '            "≠ double-distribution (D1→mig→D2→neck WITH); ≠ trend-day (narrow-IB large-RE WITH); ≠ normal-variation; ≠ excess residual; ≠ RE; "\n',
    )

    text = text.replace(
        "normal-day-htf (FAMILY_EXHAUSTED); normal-variation-htf (FAMILY_EXHAUSTED); "
        "trend-day-htf (FAMILY_EXHAUSTED)",
        "normal-day-htf (FAMILY_EXHAUSTED); normal-variation-htf (FAMILY_EXHAUSTED); "
        "trend-day-htf (FAMILY_EXHAUSTED); double-distribution-htf (FAMILY_EXHAUSTED)",
    )
    text = text.replace(
        "double-distribution-htf (FAMILY_EXHAUSTED); double-distribution-htf (FAMILY_EXHAUSTED)",
        "double-distribution-htf (FAMILY_EXHAUSTED)",
    )

    text = text.replace(
        'f"IB∈[{MIN_IB_ATR},{MAX_IB_ATR}] D1R={MAX_D1_RANGE_ATR} mig={MIN_MIG_ATR} '
        'opp={MAX_OPP_EXT_ATR} band={TOUCH_BAND_ATR}"',
        'f"IB∈[{MIN_IB_ATR},{MAX_IB_ATR}] spike={MIN_SPIKE_ATR} '
        'opp={MAX_OPP_EXT_ATR} band={TOUCH_BAND_ATR} '
        'body_h1={BODY_MIN_BARS_H1} se_h1={SPIKE_EARLIEST_H1}"',
    )

    if '"no_double_distribution_restart"' not in text:
        text = text.replace(
            '"no_trend_day_restart": True,\n'
            "        },",
            '"no_trend_day_restart": True,\n'
            '            "no_double_distribution_restart": True,\n'
            "        },",
        )
        if '"no_double_distribution_restart"' not in text:
            text = text.replace(
                '"no_trend_day_restart": True,\n',
                '"no_trend_day_restart": True,\n'
                '            "no_double_distribution_restart": True,\n',
            )

    # leftover DD knob refs
    text = text.replace("MAX_D1_RANGE_ATR", "MIN_SPIKE_ATR")
    text = text.replace("MIN_MIG_ATR", "MIN_SPIKE_ATR")
    text = text.replace("max_d1_range_atr", "min_spike_atr")
    text = text.replace("min_mig_atr", "min_spike_atr")
    text = text.replace("D1_MIN_BARS_H1", "BODY_MIN_BARS_H1")
    text = text.replace("D1_MIN_BARS_H4", "BODY_MIN_BARS_H4")
    text = text.replace("D2_MIN_BARS_H1", "SPIKE_EARLIEST_H1")
    text = text.replace("D2_MIN_BARS_H4", "SPIKE_EARLIEST_H4")
    text = text.replace("d1_min_bars", "body_min_bars")
    text = text.replace("d2_min_bars", "spike_earliest")
    text = text.replace("min_mig=", "min_spike=")
    text = text.replace("max_d1=", "min_spike=")

    return text


def transform_runner(text: str) -> str:
    text = text.replace("double_distribution_htf", "spike_day_htf")
    text = text.replace("double-distribution-htf", "spike-day-htf")
    text = text.replace(
        "Market Profile Spike Day (D1→migrate→D2→neck WITH into D2)",
        "Market Profile Spike Day (late body-spike reject FADE AGAINST into body)",
    )
    text = text.replace(
        "UTC-day MP Market Profile Spike Day (D1→migrate→D2→neck WITH into D2)",
        "UTC-day MP Market Profile Spike Day (late body-spike reject FADE AGAINST into body)",
    )
    if '"double_distribution_exhausted"' not in text:
        text = text.replace(
            '"trend_day_exhausted": summary.get("trend_day_exhausted"),',
            '"trend_day_exhausted": summary.get("trend_day_exhausted"),\n'
            '                "double_distribution_exhausted": summary.get("double_distribution_exhausted"),',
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
