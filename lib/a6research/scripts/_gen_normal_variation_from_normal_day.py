"""One-shot: generate normal_variation_htf_v1.py + runner from normal-day templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "normal_day_htf_v1.py"
DST = REPO / "lib" / "a6research" / "normal_variation_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_normal_day_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_normal_variation_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("normal_day_htf", "normal_variation_htf"),
        ("normal-day-htf", "normal-variation-htf"),
        ("NORMAL_DAY_HTF", "NORMAL_VARIATION_HTF"),
        ("NormalDay", "NormalVariation"),
        ("NORMHTF", "NVHTF"),
        ("NormBoth", "NvBoth"),
        ("NormLong", "NvLong"),
        ("NormShort", "NvShort"),
        ("THICK_EDGE_NVHTF", "THICK_EDGE_NVHTF"),  # after NORMHTF→NVHTF already
        ("THICK_EDGE_NORMAL_DAY", "THICK_EDGE_NORMAL_VARIATION"),
        ("thick_edge_normal_day", "thick_edge_normal_variation"),
        ("uses_normal_day_fade", "uses_normal_variation_fade"),
        ("normal_day_fade", "normal_variation_fade"),
        ("assert_normal_day_htf_geometry", "assert_normal_variation_htf_geometry"),
        ("register_normal_day_htf_runners", "register_normal_variation_htf_runners"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT after normal-variation → trend-day
    text = text.replace(
        'NEXT_FAMILY = "normal-variation-htf"',
        'NEXT_FAMILY = "trend-day-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "normal-variation-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "trend-day-htf"',
    )

    # Mark normal-day exhausted
    if "NORMAL_DAY_EXHAUSTED" not in text:
        text = text.replace(
            "NEUTRAL_DAY_EXHAUSTED = True\n",
            "NEUTRAL_DAY_EXHAUSTED = True\n"
            "NORMAL_DAY_EXHAUSTED = True\n",
        )
    if '"normal_day_exhausted"' not in text:
        text = text.replace(
            '"neutral_day_exhausted": NEUTRAL_DAY_EXHAUSTED,',
            '"neutral_day_exhausted": NEUTRAL_DAY_EXHAUSTED,\n'
            '        "normal_day_exhausted": NORMAL_DAY_EXHAUSTED,',
        )
        text = text.replace(
            '"neutral_day_exhausted_honored": NEUTRAL_DAY_EXHAUSTED,',
            '"neutral_day_exhausted_honored": NEUTRAL_DAY_EXHAUSTED,\n'
            '            "normal_day_exhausted_honored": NORMAL_DAY_EXHAUSTED,',
        )

    # Imports: add min_ext / max_opp
    text = text.replace(
        "from a6research.normal_variation_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_IB_ATR,\n"
        "    MAX_EXT_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_normal_variation_htf_geometry,\n"
        "    register_normal_variation_htf_runners,\n"
        ")",
        "from a6research.normal_variation_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_IB_ATR,\n"
        "    MIN_EXT_ATR,\n"
        "    MAX_EXT_ATR,\n"
        "    MAX_OPP_EXT_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_normal_variation_htf_geometry,\n"
        "    register_normal_variation_htf_runners,\n"
        ")",
    )

    # TF_SPECS knobs
    text = text.replace(
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "min_ib_atr": MIN_IB_ATR,\n'
        '        "max_ext_atr": MAX_EXT_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n'
        '        "minutes": 240,\n'
        '        "min_children": 8,\n'
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "min_ib_atr": MIN_IB_ATR,\n'
        '        "max_ext_atr": MAX_EXT_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "min_ib_atr": MIN_IB_ATR,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_ext_atr": MAX_EXT_ATR,\n'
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
        '        "min_ib_atr": MIN_IB_ATR,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_ext_atr": MAX_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
    )

    # SPECS_BUILD
    text = text.replace(
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "min_ib_atr": float(_tf["min_ib_atr"]),\n'
        '                "max_ext_atr": float(_tf["max_ext_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "mode_name": str(_mode),',
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "min_ib_atr": float(_tf["min_ib_atr"]),\n'
        '                "min_ext_atr": float(_tf["min_ext_atr"]),\n'
        '                "max_ext_atr": float(_tf["max_ext_atr"]),\n'
        '                "max_opp_ext_atr": float(_tf["max_opp_ext_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "mode_name": str(_mode),',
    )

    # cell_id
    text = text.replace(
        'f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-IB{float(spec[\'min_ib_atr\']):.2f}"\n'
        '        f"-X{float(spec[\'max_ext_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        'f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-IB{float(spec[\'min_ib_atr\']):.2f}"\n'
        '        f"-E{float(spec[\'min_ext_atr\']):.2f}"\n'
        '        f"-X{float(spec[\'max_ext_atr\']):.2f}"\n'
        '        f"-O{float(spec[\'max_opp_ext_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
    )

    # book params
    text = text.replace(
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '                        "max_ext_atr": float(spec["max_ext_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '                        "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '                        "max_ext_atr": float(spec["max_ext_atr"]),\n'
        '                        "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
    )

    # Declared setup prose in module docstring (post name-replace)
    text = text.replace(
        "Family: normal-variation-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; min_ib=0.80·ATR; max_ext=0.25·ATR; touch_band=0.10·ATR; mode∈{NvBoth,NvLong,NvShort})\n"
        "       H4 (TS=18; retest_max=18; same knobs; same modes)\n"
        "  Setup: UTC-day IB (first-bar HL); WIDE IB ∧ little/no RE beyond IB → fade IB extreme TOWARD IB mid\n"
        "         (≠ neutral-day early dual-extreme fade-to-mid; ≠ IB-reclaim requires-extension; ≠ RE trades-extension)\n"
        "         ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "Family: normal-variation-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; min_ib=0.40·ATR; min_ext=0.50·ATR; max_ext=1.50·ATR; max_opp=0.25·ATR; touch_band=0.10·ATR; mode∈{NvBoth,NvLong,NvShort})\n"
        "       H4 (TS=18; retest_max=18; same knobs; same modes)\n"
        "  Setup: UTC-day IB (first-bar HL); moderate IB ∧ one-sided RE ∈[min_ext,max_ext] ∧ opp≤max_opp → fade extended IB edge INTO IB mid\n"
        "         (≠ normal-day contained little-RE fade; ≠ IB-reclaim uncapped; ≠ RE continuation; ≠ neutral-day dual-extreme)\n"
        "         ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )

    text = text.replace(
        "UTC-day Normal Day (wide IB + little/no RE) → fade IB extreme TOWARD IB mid",
        "UTC-day Normal Variation (one-sided moderate RE) → fade extended IB edge INTO IB mid",
    )
    text = text.replace(
        "UTC-day Market Profile Normal Day wide-IB contained fade toward IB mid",
        "UTC-day Market Profile Normal Variation one-sided moderate-RE fade into IB mid",
    )
    text = text.replace(
        "utc_day_normal_day_wide_ib_contained_fade_ib_extreme_toward_mid",
        "utc_day_normal_variation_one_sided_moderate_re_fade_ib_edge_into_mid",
    )
    text = text.replace(
        "wide IB ≥min_ib ∧ RE≤max_ext → fade IB extreme TOWARD IB mid; ",
        "IB≥min_ib ∧ one-sided RE∈[min_ext,max_ext] ∧ opp≤max_opp → fade extended IB edge INTO mid; ",
    )

    # hypothesis knobs
    text = text.replace(
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"min_ib={spec[\'min_ib_atr\']} "\n'
        '                        f"max_ext={spec[\'max_ext_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n',
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"min_ib={spec[\'min_ib_atr\']} "\n'
        '                        f"min_ext={spec[\'min_ext_atr\']} "\n'
        '                        f"max_ext={spec[\'max_ext_atr\']} "\n'
        '                        f"max_opp={spec[\'max_opp_ext_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n',
    )

    # hypothesis prose
    text = text.replace(
        "UTC-day Normal Day (wide IB + little/no RE) → fade IB extreme TOWARD IB mid "
        "(≠ neutral-day; ≠ open-auction;",
        "UTC-day Normal Variation (one-sided moderate RE) → fade extended IB edge INTO IB mid "
        "(≠ normal-day; ≠ neutral-day; ≠ open-auction;",
    )
    text = text.replace(
        "≠ neutral-day / open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
        "≠ normal-day / neutral-day / open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
    )

    # not_* flags — add not_normal_day
    if '"not_normal_day"' not in text:
        text = text.replace(
            '"uses_normal_variation_fade": True,\n'
            '            "not_neutral_day": True,\n',
            '"uses_normal_variation_fade": True,\n'
            '            "not_normal_day": True,\n'
            '            "not_neutral_day": True,\n',
        )

    # Next-family prose → trend-day
    text = text.replace(
        "（normal-variation-htf；Market Profile Normal Variation／正常變體日；≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（trend-day-htf；Market Profile Trend Day／趨勢日；≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 normal-day＝normal-variation-htf",
        "本族耗盡 → 下一非 normal-variation＝trend-day-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day＝`{NEXT_FAMILY}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation＝`{NEXT_FAMILY}",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day＝`{NEXT_FAMILY_IF_PASS_BELOW}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation＝`{NEXT_FAMILY_IF_PASS_BELOW}",
    )
    text = text.replace(
        "／非 open-auction／非 neutral-day／非 normal-day＝`",
        "／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation＝`",
    )
    text = text.replace(
        "非 open-auction／非 neutral-day／非 normal-day＝`",
        "非 open-auction／非 neutral-day／非 normal-day／非 normal-variation＝`",
    )
    # Also catch PASS_BELOW / ZERO distance strings that still say 非 normal-day＝`{NEXT...
    text = text.replace(
        "／非 neutral-day／非 normal-day＝`{NEXT_FAMILY_IF_PASS_BELOW}`",
        "／非 neutral-day／非 normal-day／非 normal-variation＝`{NEXT_FAMILY_IF_PASS_BELOW}`",
    )
    text = text.replace(
        "／非 neutral-day／非 normal-day＝`{NEXT_FAMILY}`",
        "／非 neutral-day／非 normal-day／非 normal-variation＝`{NEXT_FAMILY}`",
    )

    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day variants",
    )

    # evidence / scope keys (row evidence params)
    text = text.replace(
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '            "max_ext_atr": float(spec["max_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n',
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '            "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '            "max_ext_atr": float(spec["max_ext_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n',
    )

    # scope seal
    text = text.replace(
        '"min_ib_atr": MIN_IB_ATR,\n'
        '        "max_ext_atr": MAX_EXT_ATR,\n'
        '        "modes": list(MODE_NAMES),',
        '"min_ib_atr": MIN_IB_ATR,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_ext_atr": MAX_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "modes": list(MODE_NAMES),',
    )

    # scope mechanism — match post name-replace source f-strings literally
    text = text.replace(
        '"Normal Day HTF: UTC-day IB = first-bar high/low (locked); developing day H/L expands; "\n'
        '            f"IB width ≥{MIN_IB_ATR}·ATR ∧ extension beyond IB ≤{MAX_EXT_ATR}·ATR → arm; "\n'
        '            f"within retest_max later touch of IB extreme±{TOUCH_BAND_ATR}·ATR → fade TOWARD IB mid; "\n'
        '            "mode∈{NvBoth,NvLong,NvShort}; invalidate on UTC-day roll or excess RE; "\n'
        '            "≠ neutral-day (early dual-extreme fade-to-mid); ≠ IB-reclaim (requires extension); "\n',
        '"Normal Variation HTF: UTC-day IB = first-bar high/low (locked); developing day H/L expands; "\n'
        '            f"IB≥{MIN_IB_ATR}·ATR ∧ one-sided RE∈[{MIN_EXT_ATR},{MAX_EXT_ATR}]·ATR ∧ opp≤{MAX_OPP_EXT_ATR}·ATR → arm; "\n'
        '            f"within retest_max later touch of extended IB edge±{TOUCH_BAND_ATR}·ATR → fade INTO IB mid; "\n'
        '            "mode∈{NvBoth,NvLong,NvShort}; invalidate on UTC-day roll / max_ext / opp break; "\n'
        '            "≠ normal-day (contained little-RE); ≠ neutral-day (dual-extreme); ≠ IB-reclaim (uncapped); ≠ RE continuation; "\n',
    )

    # scope title
    text = text.replace(
        "thick-edge candidate: UTC-day Market Profile Open Auction HTF",
        "thick-edge candidate: UTC-day Market Profile Normal Variation HTF",
    )

    # exhausted_context append normal-day
    text = text.replace(
        "open-auction-htf (FAMILY_EXHAUSTED)",
        "open-auction-htf (FAMILY_EXHAUSTED); neutral-day-htf (FAMILY_EXHAUSTED); "
        "normal-day-htf (FAMILY_EXHAUSTED)",
    )
    # Avoid double-append if neutral already there from prior — check:
    # After replace, may get "neutral-day...; normal-day...; neutral-day..." if source already had neutral.
    # Source exhausted_context ends with open-auction only (neutral is a flag, check):
    # From earlier read: ends with "... open-auction-htf (FAMILY_EXHAUSTED)" — no trailing neutral in exhausted_context string.
    # But we already replaced NEUTRAL into some places. The exhausted_context in normal_day ends at open-auction.
    # Wait - looking at line 851 again - it ends with open-auction-htf only. Good.
    # But after name replace of normal_day→normal_variation, the exhausted_context still says open-auction at end.
    # However normal_day source may have been updated - the handoff said NEUTRAL was added as flag but exhausted_context in the read ended at open-auction without neutral-day.
    # Looking at line 851 again carefully... it ends with "open-auction-htf (FAMILY_EXHAUSTED)" — yes.

    # Fix double if source already had neutral in exhausted_context (some gens add it):
    text = text.replace(
        "open-auction-htf (FAMILY_EXHAUSTED); neutral-day-htf (FAMILY_EXHAUSTED); "
        "normal-day-htf (FAMILY_EXHAUSTED); neutral-day-htf (FAMILY_EXHAUSTED); "
        "normal-day-htf (FAMILY_EXHAUSTED)",
        "open-auction-htf (FAMILY_EXHAUSTED); neutral-day-htf (FAMILY_EXHAUSTED); "
        "normal-day-htf (FAMILY_EXHAUSTED)",
    )

    # passers / closest field dumps — add min_ext / max_opp
    text = text.replace(
        '                "min_ib_atr": r.get("min_ib_atr"),\n'
        '                "max_ext_atr": r.get("max_ext_atr"),\n'
        '                "touch_band_atr": r.get("touch_band_atr"),\n',
        '                "min_ib_atr": r.get("min_ib_atr"),\n'
        '                "min_ext_atr": r.get("min_ext_atr"),\n'
        '                "max_ext_atr": r.get("max_ext_atr"),\n'
        '                "max_opp_ext_atr": r.get("max_opp_ext_atr"),\n'
        '                "touch_band_atr": r.get("touch_band_atr"),\n',
    )

    # red_lines — add no_normal_day_restart if missing
    if '"no_normal_day_restart"' not in text:
        text = text.replace(
            '"no_halfback_restart": True,\n'
            '            "no_ib_restart": True,\n'
            "        },",
            '"no_halfback_restart": True,\n'
            '            "no_ib_restart": True,\n'
            '            "no_normal_day_restart": True,\n'
            '            "no_neutral_day_restart": True,\n'
            "        },",
        )

    # distance_zh family name already replaced via normal-day-htf → normal-variation-htf

    return text


def transform_runner(text: str) -> str:
    text = text.replace("normal_day_htf", "normal_variation_htf")
    text = text.replace("normal-day-htf", "normal-variation-htf")
    text = text.replace(
        "Market Profile Normal Day (wide-IB contained fade toward IB mid)",
        "Market Profile Normal Variation (one-sided moderate-RE fade into IB mid)",
    )
    text = text.replace(
        "UTC-day MP Market Profile Normal Day (wide-IB contained fade toward IB mid)",
        "UTC-day MP Market Profile Normal Variation (one-sided moderate-RE fade into IB mid)",
    )
    if '"normal_day_exhausted"' not in text:
        text = text.replace(
            '"neutral_day_exhausted": summary.get("neutral_day_exhausted"),',
            '"neutral_day_exhausted": summary.get("neutral_day_exhausted"),\n'
            '                "normal_day_exhausted": summary.get("normal_day_exhausted"),',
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
