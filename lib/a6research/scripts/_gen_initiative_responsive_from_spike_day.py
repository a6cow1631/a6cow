"""One-shot: generate initiative_responsive_htf_v1.py + runner from spike-day templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "spike_day_htf_v1.py"
DST = REPO / "lib" / "a6research" / "initiative_responsive_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_spike_day_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_initiative_responsive_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("spike_day_htf", "initiative_responsive_htf"),
        ("spike-day-htf", "initiative-responsive-htf"),
        ("SPIKE_DAY_HTF", "INITIATIVE_RESPONSIVE_HTF"),
        ("SpikeDay", "InitiativeResponsive"),
        ("Spike Day", "Initiative/Responsive"),
        ("spike day", "initiative/responsive"),
        ("SPHTF", "IRHTF"),
        ("SpBoth", "IrBoth"),
        ("SpLong", "IrInit"),
        ("SpShort", "IrResp"),
        ("THICK_EDGE_SPIKE_DAY", "THICK_EDGE_INITIATIVE_RESPONSIVE"),
        ("thick_edge_spike_day", "thick_edge_initiative_responsive"),
        ("uses_spike_day_fade", "uses_initiative_responsive_activity"),
        ("spike_day_fade", "initiative_responsive_activity"),
        ("assert_spike_day_htf_geometry", "assert_initiative_responsive_htf_geometry"),
        ("register_spike_day_htf_runners", "register_initiative_responsive_htf_runners"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT after IR → buying-selling-tail (non-MP day-type; ≠ IR activity)
    text = text.replace(
        'NEXT_FAMILY = "initiative-responsive-htf"',
        'NEXT_FAMILY = "buying-selling-tail-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "initiative-responsive-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "buying-selling-tail-htf"',
    )

    # Mark spike-day exhausted + MP day-type pause
    if "SPIKE_DAY_EXHAUSTED" not in text:
        text = text.replace(
            "DOUBLE_DISTRIBUTION_EXHAUSTED = True\n",
            "DOUBLE_DISTRIBUTION_EXHAUSTED = True\n"
            "SPIKE_DAY_EXHAUSTED = True\n"
            "MP_DAYTYPE_PAUSED = True\n",
        )
    if '"spike_day_exhausted"' not in text:
        text = text.replace(
            '"double_distribution_exhausted": DOUBLE_DISTRIBUTION_EXHAUSTED,',
            '"double_distribution_exhausted": DOUBLE_DISTRIBUTION_EXHAUSTED,\n'
            '        "spike_day_exhausted": SPIKE_DAY_EXHAUSTED,\n'
            '        "mp_daytype_paused": MP_DAYTYPE_PAUSED,',
        )
        text = text.replace(
            '"double_distribution_exhausted_honored": DOUBLE_DISTRIBUTION_EXHAUSTED,',
            '"double_distribution_exhausted_honored": DOUBLE_DISTRIBUTION_EXHAUSTED,\n'
            '            "spike_day_exhausted_honored": SPIKE_DAY_EXHAUSTED,\n'
            '            "mp_daytype_pause_honored": MP_DAYTYPE_PAUSED,',
        )

    # Import block → IR knobs
    text = text.replace(
        "from a6research.initiative_responsive_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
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
        "    assert_initiative_responsive_htf_geometry,\n"
        "    register_initiative_responsive_htf_runners,\n"
        ")",
        "from a6research.initiative_responsive_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_EXT_ATR,\n"
        "    MAX_OPP_EXT_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_initiative_responsive_htf_geometry,\n"
        "    register_initiative_responsive_htf_runners,\n"
        ")",
    )

    # TF_SPECS
    text = text.replace(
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
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "ready_min_bars": READY_MIN_H1,\n'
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
        '        "ready_min_bars": READY_MIN_H4,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
    )

    # SPECS build loop
    text = text.replace(
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "body_min_bars": int(_tf["body_min_bars"]),\n'
        '                "spike_earliest": int(_tf["spike_earliest"]),\n'
        '                "min_ib_atr": float(_tf["min_ib_atr"]),\n'
        '                "max_ib_atr": float(_tf["max_ib_atr"]),\n'
        '                "min_spike_atr": float(_tf["min_spike_atr"]),\n'
        '                "max_opp_ext_atr": float(_tf["max_opp_ext_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n',
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "ready_min_bars": int(_tf["ready_min_bars"]),\n'
        '                "min_ext_atr": float(_tf["min_ext_atr"]),\n'
        '                "max_opp_ext_atr": float(_tf["max_opp_ext_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n',
    )

    # cell_id
    text = text.replace(
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-Body{int(spec[\'body_min_bars\'])}"\n'
        '        f"-SE{int(spec[\'spike_earliest\'])}"\n'
        '        f"-IBmin{float(spec[\'min_ib_atr\']):.2f}"\n'
        '        f"-IBmax{float(spec[\'max_ib_atr\']):.2f}"\n'
        '        f"-S{float(spec[\'min_spike_atr\']):.2f}"\n'
        '        f"-O{float(spec[\'max_opp_ext_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n',
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-Ready{int(spec[\'ready_min_bars\'])}"\n'
        '        f"-E{float(spec[\'min_ext_atr\']):.2f}"\n'
        '        f"-O{float(spec[\'max_opp_ext_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n',
    )

    # book params + hypothesis
    text = text.replace(
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "body_min_bars": int(spec["body_min_bars"]),\n'
        '                        "spike_earliest": int(spec["spike_earliest"]),\n'
        '                        "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '                        "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '                        "min_spike_atr": float(spec["min_spike_atr"]),\n'
        '                        "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "ready_min_bars": int(spec["ready_min_bars"]),\n'
        '                        "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '                        "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
    )
    text = text.replace(
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"body_min={spec[\'body_min_bars\']} "\n'
        '                        f"spike_earliest={spec[\'spike_earliest\']} "\n'
        '                        f"min_ib={spec[\'min_ib_atr\']} "\n'
        '                        f"max_ib={spec[\'max_ib_atr\']} "\n'
        '                        f"min_spike={spec[\'min_spike_atr\']} "\n'
        '                        f"max_opp={spec[\'max_opp_ext_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n',
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"ready_min={spec[\'ready_min_bars\']} "\n'
        '                        f"min_ext={spec[\'min_ext_atr\']} "\n'
        '                        f"max_opp={spec[\'max_opp_ext_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n',
    )

    # Declared setup prose
    text = text.replace(
        "  TF: H1 (TS=48; RT=48; Body=8; SE=12; IB∈[0.20,1.20]·ATR; spike≥0.80·ATR beyond body; opp≤0.40·ATR; band=0.10·ATR; mode∈{IrBoth,IrInit,IrResp})\n"
        "       H4 (TS=18; RT=18; Body=3; SE=4; same ATR knobs; same modes)\n"
        "  Setup: UTC-day IB; body lock mid-day ∧ late one-sided spike beyond body ≥min_spike → FADE AGAINST after rejection through spike_base\n"
        "         (≠ DD D1→mig→D2→neck WITH; ≠ TD narrow-IB large-RE WITH; ≠ NV fade-to-IB-mid; ≠ Excess residual; ≠ RE any-dev)\n"
        "         ≠ double-distribution; ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "  TF: H1 (TS=48; RT=48; Ready=4; ext≥0.70·ATR beyond prior-day mid; opp≤0.35·ATR; band=0.10·ATR; mode∈{IrInit,IrResp,IrBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same ATR knobs; same modes)\n"
        "  Setup: prior UTC-day mid = value; one-sided extension ≥min_ext → Initiative WITH or Responsive FADE on value_mid±band retest\n"
        "         (≠ Spike late-body fade; ≠ DD/TD/NV/Normal/Neutral day-type; ≠ RE beyond-IB; ≠ Excess residual)\n"
        "         ≠ spike-day; ≠ double-distribution; ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )

    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day variants",
    )

    text = text.replace(
        "UTC-day Initiative/Responsive (late body-spike → reject) → FADE AGAINST into prior body",
        "UTC-day Initiative/Responsive (prior-day mid value) → Init WITH or Resp FADE on mid retest",
    )
    text = text.replace(
        "UTC-day Market Profile Initiative/Responsive late-spike rejection fade AGAINST",
        "UTC-day Dalton Initiative/Responsive prior-day-mid activity WITH or FADE",
    )
    text = text.replace(
        "utc_day_initiative_responsive_late_body_spike_reject_fade_against_into_body",
        "utc_day_initiative_responsive_prior_mid_ext_init_with_or_resp_fade",
    )

    text = text.replace(
        "UTC-day Initiative/Responsive (late body-spike → reject) → FADE AGAINST into prior body "
        "(≠ double-distribution; ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction;",
        "UTC-day Initiative/Responsive (prior-day mid) → Init WITH or Resp FADE "
        "(≠ spike-day; ≠ double-distribution; ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction;",
    )
    text = text.replace(
        "≠ double-distribution / trend-day / normal-variation / normal-day / neutral-day / open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
        "≠ spike-day / double-distribution / trend-day / normal-variation / normal-day / neutral-day / open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
    )

    if '"not_spike_day"' not in text:
        text = text.replace(
            '"uses_initiative_responsive_activity": True,\n'
            '            "not_double_distribution": True,\n',
            '"uses_initiative_responsive_activity": True,\n'
            '            "not_spike_day": True,\n'
            '            "not_double_distribution": True,\n',
        )

    # Next-family prose → buying-selling-tail
    text = text.replace(
        "（initiative-responsive-htf；Dalton Initiative／Responsive 拍賣行為（非 MP 日型）；≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（buying-selling-tail-htf；Dalton Buying／Selling Tail（短時極端尾）；≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 spike-day（非 MP 日型）＝initiative-responsive-htf",
        "本族耗盡 → 下一非 initiative-responsive＝buying-selling-tail-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation／非 trend-day／非 double-distribution／非 spike-day＝`",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation／非 trend-day／非 double-distribution／非 spike-day／非 initiative-responsive＝`",
    )

    # evidence / row params
    text = text.replace(
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "body_min_bars": int(spec["body_min_bars"]),\n'
        '            "spike_earliest": int(spec["spike_earliest"]),\n'
        '            "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '            "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '            "min_spike_atr": float(spec["min_spike_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n',
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "ready_min_bars": int(spec["ready_min_bars"]),\n'
        '            "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n',
    )
    text = text.replace(
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "body_min_bars": int(spec["body_min_bars"]),\n'
        '            "spike_earliest": int(spec["spike_earliest"]),\n'
        '            "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '            "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '            "min_spike_atr": float(spec["min_spike_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "n_is": n_is,\n',
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "ready_min_bars": int(spec["ready_min_bars"]),\n'
        '            "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "n_is": n_is,\n',
    )

    text = text.replace(
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) '
        '+ int(spec["body_min_bars"]) + int(spec["spike_earliest"]) + 16',
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) '
        '+ int(spec["ready_min_bars"]) + 16',
    )

    text = text.replace(
        '                "retest_max": row.get("retest_max"),\n'
        '                "body_min_bars": row.get("body_min_bars"),\n'
        '                "spike_earliest": row.get("spike_earliest"),\n'
        '                "min_ib_atr": row.get("min_ib_atr"),\n'
        '                "max_ib_atr": row.get("max_ib_atr"),\n'
        '                "min_spike_atr": row.get("min_spike_atr"),\n',
        '                "retest_max": row.get("retest_max"),\n'
        '                "ready_min_bars": row.get("ready_min_bars"),\n'
        '                "min_ext_atr": row.get("min_ext_atr"),\n',
    )
    text = text.replace(
        '                "body_min_bars": r.get("body_min_bars"),\n'
        '                "spike_earliest": r.get("spike_earliest"),\n'
        '                "min_ib_atr": r.get("min_ib_atr"),\n'
        '                "max_ib_atr": r.get("max_ib_atr"),\n'
        '                "min_spike_atr": r.get("min_spike_atr"),\n'
        '                "max_opp_ext_atr": r.get("max_opp_ext_atr"),\n'
        '                "touch_band_atr": r.get("touch_band_atr"),\n',
        '                "ready_min_bars": r.get("ready_min_bars"),\n'
        '                "min_ext_atr": r.get("min_ext_atr"),\n'
        '                "max_opp_ext_atr": r.get("max_opp_ext_atr"),\n'
        '                "touch_band_atr": r.get("touch_band_atr"),\n',
    )

    # scope seal / mechanism
    text = text.replace(
        '"min_ib_atr": MIN_IB_ATR,\n'
        '        "max_ib_atr": MAX_IB_ATR,\n'
        '        "min_spike_atr": MIN_SPIKE_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "body_min_bars_h1": BODY_MIN_BARS_H1,\n'
        '        "body_min_bars_h4": BODY_MIN_BARS_H4,\n'
        '        "spike_earliest_h1": SPIKE_EARLIEST_H1,\n'
        '        "spike_earliest_h4": SPIKE_EARLIEST_H4,\n'
        '        "modes": list(MODE_NAMES),',
        '"min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "ready_min_bars_h1": READY_MIN_H1,\n'
        '        "ready_min_bars_h4": READY_MIN_H4,\n'
        '        "modes": list(MODE_NAMES),',
    )
    text = text.replace(
        '"Initiative/Responsive HTF: UTC-day IB = first-bar high/low (locked); body lock mid-day then late spike; "\n'
        '            f"IB∈[{MIN_IB_ATR},{MAX_IB_ATR}]·ATR ∧ late spike≥{MIN_SPIKE_ATR}·ATR beyond body ∧ opp≤{MAX_OPP_EXT_ATR}·ATR → arm; "\n'
        '            f"rejection close on body side of spike_base; within retest_max touch of spike_base±{TOUCH_BAND_ATR}·ATR → FADE AGAINST into body; "\n'
        '            "mode∈{IrBoth,IrInit,IrResp}; invalidate on UTC-day roll / opp break; "\n'
        '            "≠ double-distribution (D1→mig→D2→neck WITH); ≠ trend-day (narrow-IB large-RE WITH); ≠ normal-variation; ≠ excess residual; ≠ RE; "\n',
        '"Initiative/Responsive HTF: prior UTC-day mid = value proxy (locked); "\n'
        '            f"ext≥{MIN_EXT_ATR}·ATR beyond mid ∧ opp≤{MAX_OPP_EXT_ATR}·ATR → arm; "\n'
        '            f"within retest_max touch of mid±{TOUCH_BAND_ATR}·ATR → IrInit WITH / IrResp FADE / IrBoth close-side; "\n'
        '            "mode∈{IrInit,IrResp,IrBoth}; invalidate on UTC-day roll / opp break; "\n'
        '            "≠ spike-day (late body-spike FADE); ≠ DD/TD/NV/Normal/Neutral day-type; ≠ RE beyond-IB; ≠ Excess; "\n',
    )

    text = text.replace(
        "normal-day-htf (FAMILY_EXHAUSTED); normal-variation-htf (FAMILY_EXHAUSTED); "
        "trend-day-htf (FAMILY_EXHAUSTED); double-distribution-htf (FAMILY_EXHAUSTED)",
        "normal-day-htf (FAMILY_EXHAUSTED); normal-variation-htf (FAMILY_EXHAUSTED); "
        "trend-day-htf (FAMILY_EXHAUSTED); double-distribution-htf (FAMILY_EXHAUSTED); "
        "spike-day-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE",
    )

    text = text.replace(
        'f"IB∈[{MIN_IB_ATR},{MAX_IB_ATR}] spike={MIN_SPIKE_ATR} '
        'opp={MAX_OPP_EXT_ATR} band={TOUCH_BAND_ATR} '
        'body_h1={BODY_MIN_BARS_H1} se_h1={SPIKE_EARLIEST_H1}"',
        'f"ext={MIN_EXT_ATR} opp={MAX_OPP_EXT_ATR} band={TOUCH_BAND_ATR} '
        'ready_h1={READY_MIN_H1}"',
    )

    if '"no_spike_day_restart"' not in text:
        text = text.replace(
            '"no_double_distribution_restart": True,\n'
            "        },",
            '"no_double_distribution_restart": True,\n'
            '            "no_spike_day_restart": True,\n'
            '            "no_mp_daytype_restart": True,\n'
            "        },",
        )
        if '"no_spike_day_restart"' not in text:
            text = text.replace(
                '"no_double_distribution_restart": True,\n',
                '"no_double_distribution_restart": True,\n'
                '            "no_spike_day_restart": True,\n'
                '            "no_mp_daytype_restart": True,\n',
            )

    # leftover spike knob refs → IR knobs
    text = text.replace("MIN_IB_ATR", "MIN_EXT_ATR")
    text = text.replace("MAX_IB_ATR", "MIN_EXT_ATR")
    text = text.replace("MIN_SPIKE_ATR", "MIN_EXT_ATR")
    text = text.replace("min_ib_atr", "min_ext_atr")
    text = text.replace("max_ib_atr", "min_ext_atr")
    text = text.replace("min_spike_atr", "min_ext_atr")
    text = text.replace("BODY_MIN_BARS_H1", "READY_MIN_H1")
    text = text.replace("BODY_MIN_BARS_H4", "READY_MIN_H4")
    text = text.replace("SPIKE_EARLIEST_H1", "READY_MIN_H1")
    text = text.replace("SPIKE_EARLIEST_H4", "READY_MIN_H4")
    text = text.replace("body_min_bars", "ready_min_bars")
    text = text.replace("spike_earliest", "ready_min_bars")
    text = text.replace("min_ib=", "min_ext=")
    text = text.replace("max_ib=", "min_ext=")
    text = text.replace("min_spike=", "min_ext=")

    return text


def transform_runner(text: str) -> str:
    text = text.replace("spike_day_htf", "initiative_responsive_htf")
    text = text.replace("spike-day-htf", "initiative-responsive-htf")
    text = text.replace(
        "Market Profile Initiative/Responsive (late body-spike reject FADE AGAINST into body)",
        "Dalton Initiative/Responsive (prior-day mid Init WITH / Resp FADE)",
    )
    text = text.replace(
        "UTC-day MP Market Profile Initiative/Responsive (late body-spike reject FADE AGAINST into body)",
        "UTC-day Dalton Initiative/Responsive (prior-day mid Init WITH / Resp FADE)",
    )
    if '"spike_day_exhausted"' not in text:
        text = text.replace(
            '"double_distribution_exhausted": summary.get("double_distribution_exhausted"),',
            '"double_distribution_exhausted": summary.get("double_distribution_exhausted"),\n'
            '                "spike_day_exhausted": summary.get("spike_day_exhausted"),\n'
            '                "mp_daytype_paused": summary.get("mp_daytype_paused"),',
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
