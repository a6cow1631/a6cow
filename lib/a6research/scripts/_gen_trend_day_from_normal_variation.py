"""One-shot: generate trend_day_htf_v1.py + runner from normal-variation templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "normal_variation_htf_v1.py"
DST = REPO / "lib" / "a6research" / "trend_day_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_normal_variation_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_trend_day_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("normal_variation_htf", "trend_day_htf"),
        ("normal-variation-htf", "trend-day-htf"),
        ("NORMAL_VARIATION_HTF", "TREND_DAY_HTF"),
        ("NormalVariation", "TrendDay"),
        ("Normal Variation", "Trend Day"),
        ("normal variation", "trend day"),
        ("NVHTF", "TDHTF"),
        ("NvBoth", "TdBoth"),
        ("NvLong", "TdLong"),
        ("NvShort", "TdShort"),
        ("THICK_EDGE_NORMAL_VARIATION", "THICK_EDGE_TREND_DAY"),
        ("thick_edge_normal_variation", "thick_edge_trend_day"),
        ("uses_normal_variation_fade", "uses_trend_day_continuation"),
        ("normal_variation_fade", "trend_day_continuation"),
        ("assert_normal_variation_htf_geometry", "assert_trend_day_htf_geometry"),
        ("register_normal_variation_htf_runners", "register_trend_day_htf_runners"),
        ("MIN_IB_ATR", "MAX_IB_ATR"),
        ("min_ib_atr", "max_ib_atr"),
        ("min_ib", "max_ib"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT after trend-day → double-distribution
    text = text.replace(
        'NEXT_FAMILY = "trend-day-htf"',
        'NEXT_FAMILY = "double-distribution-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "trend-day-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "double-distribution-htf"',
    )

    # Mark normal-variation exhausted
    if "NORMAL_VARIATION_EXHAUSTED" not in text:
        text = text.replace(
            "NORMAL_DAY_EXHAUSTED = True\n",
            "NORMAL_DAY_EXHAUSTED = True\n"
            "NORMAL_VARIATION_EXHAUSTED = True\n",
        )
    if '"normal_variation_exhausted"' not in text:
        text = text.replace(
            '"normal_day_exhausted": NORMAL_DAY_EXHAUSTED,',
            '"normal_day_exhausted": NORMAL_DAY_EXHAUSTED,\n'
            '        "normal_variation_exhausted": NORMAL_VARIATION_EXHAUSTED,',
        )
        text = text.replace(
            '"normal_day_exhausted_honored": NORMAL_DAY_EXHAUSTED,',
            '"normal_day_exhausted_honored": NORMAL_DAY_EXHAUSTED,\n'
            '            "normal_variation_exhausted_honored": NORMAL_VARIATION_EXHAUSTED,',
        )

    # Drop MAX_EXT_ATR import / knobs (Trend Day has no max_ext cap)
    text = text.replace(
        "from a6research.trend_day_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MAX_IB_ATR,\n"
        "    MIN_EXT_ATR,\n"
        "    MAX_EXT_ATR,\n"
        "    MAX_OPP_EXT_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_trend_day_htf_geometry,\n"
        "    register_trend_day_htf_runners,\n"
        ")",
        "from a6research.trend_day_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MAX_IB_ATR,\n"
        "    MIN_EXT_ATR,\n"
        "    MAX_OPP_EXT_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_trend_day_htf_geometry,\n"
        "    register_trend_day_htf_runners,\n"
        ")",
    )

    # TF_SPECS — remove max_ext
    text = text.replace(
        '        "max_ib_atr": MAX_IB_ATR,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_ext_atr": MAX_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n',
        '        "max_ib_atr": MAX_IB_ATR,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n',
    )
    text = text.replace(
        '                "max_ib_atr": float(_tf["max_ib_atr"]),\n'
        '                "min_ext_atr": float(_tf["min_ext_atr"]),\n'
        '                "max_ext_atr": float(_tf["max_ext_atr"]),\n'
        '                "max_opp_ext_atr": float(_tf["max_opp_ext_atr"]),\n',
        '                "max_ib_atr": float(_tf["max_ib_atr"]),\n'
        '                "min_ext_atr": float(_tf["min_ext_atr"]),\n'
        '                "max_opp_ext_atr": float(_tf["max_opp_ext_atr"]),\n',
    )

    # cell_id — drop X(max_ext); IB now means max_ib
    text = text.replace(
        'f"-IB{float(spec[\'max_ib_atr\']):.2f}"\n'
        '        f"-E{float(spec[\'min_ext_atr\']):.2f}"\n'
        '        f"-X{float(spec[\'max_ext_atr\']):.2f}"\n'
        '        f"-O{float(spec[\'max_opp_ext_atr\']):.2f}"\n',
        'f"-IB{float(spec[\'max_ib_atr\']):.2f}"\n'
        '        f"-E{float(spec[\'min_ext_atr\']):.2f}"\n'
        '        f"-O{float(spec[\'max_opp_ext_atr\']):.2f}"\n',
    )

    # book / evidence params — drop max_ext
    text = text.replace(
        '                        "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '                        "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '                        "max_ext_atr": float(spec["max_ext_atr"]),\n'
        '                        "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n',
        '                        "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '                        "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '                        "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n',
    )
    text = text.replace(
        '            "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '            "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '            "max_ext_atr": float(spec["max_ext_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n',
        '            "max_ib_atr": float(spec["max_ib_atr"]),\n'
        '            "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '            "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n',
    )

    # Declared setup prose
    text = text.replace(
        "Family: trend-day-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; max_ib=0.40·ATR; min_ext=0.50·ATR; max_ext=1.50·ATR; max_opp=0.25·ATR; touch_band=0.10·ATR; mode∈{TdBoth,TdLong,TdShort})\n"
        "       H4 (TS=18; retest_max=18; same knobs; same modes)\n"
        "  Setup: UTC-day IB (first-bar HL); moderate IB ∧ one-sided RE ∈[min_ext,max_ext] ∧ opp≤max_opp → fade extended IB edge INTO IB mid\n"
        "         (≠ normal-day contained little-RE fade; ≠ IB-reclaim uncapped; ≠ RE continuation; ≠ neutral-day dual-extreme)\n"
        "         ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "Family: trend-day-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; max_ib=0.55·ATR; min_ext=1.50·ATR; max_opp=0.30·ATR; touch_band=0.10·ATR; mode∈{TdBoth,TdLong,TdShort})\n"
        "       H4 (TS=18; retest_max=18; same knobs; same modes)\n"
        "  Setup: UTC-day IB (first-bar HL); NARROW IB ∧ large one-sided RE ≥min_ext ∧ opp≤max_opp → continue WITH after IB-edge pullback\n"
        "         (≠ normal-variation moderate-RE fade; ≠ normal-day contained; ≠ IB-reclaim fade; ≠ RE any-dev; ≠ neutral-day dual-extreme)\n"
        "         ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )

    text = text.replace(
        "UTC-day Trend Day (one-sided moderate RE) → fade extended IB edge INTO IB mid",
        "UTC-day Trend Day (narrow IB + large one-sided RE) → continue WITH after IB-edge pullback",
    )
    text = text.replace(
        "UTC-day Market Profile Trend Day one-sided moderate-RE fade into IB mid",
        "UTC-day Market Profile Trend Day narrow-IB large-RE continuation WITH",
    )
    text = text.replace(
        "utc_day_trend_day_one_sided_moderate_re_fade_ib_edge_into_mid",
        "utc_day_trend_day_narrow_ib_large_re_continue_with_after_ib_edge_pullback",
    )

    # hypothesis knobs
    text = text.replace(
        '                        f"max_ib={spec[\'max_ib_atr\']} "\n'
        '                        f"min_ext={spec[\'min_ext_atr\']} "\n'
        '                        f"max_ext={spec[\'max_ext_atr\']} "\n'
        '                        f"max_opp={spec[\'max_opp_ext_atr\']} "\n',
        '                        f"max_ib={spec[\'max_ib_atr\']} "\n'
        '                        f"min_ext={spec[\'min_ext_atr\']} "\n'
        '                        f"max_opp={spec[\'max_opp_ext_atr\']} "\n',
    )
    text = text.replace(
        "UTC-day Trend Day (one-sided moderate RE) → fade extended IB edge INTO IB mid "
        "(≠ normal-day; ≠ neutral-day; ≠ open-auction;",
        "UTC-day Trend Day (narrow IB + large one-sided RE) → continue WITH after IB-edge pullback "
        "(≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction;",
    )
    text = text.replace(
        "≠ normal-day / neutral-day / open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
        "≠ normal-variation / normal-day / neutral-day / open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
    )

    # not_* flags
    if '"not_normal_variation"' not in text:
        text = text.replace(
            '"uses_trend_day_continuation": True,\n'
            '            "not_normal_day": True,\n',
            '"uses_trend_day_continuation": True,\n'
            '            "not_normal_variation": True,\n'
            '            "not_normal_day": True,\n',
        )

    # Next-family prose → double-distribution
    text = text.replace(
        "（trend-day-htf；Market Profile Trend Day／趨勢日；≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（double-distribution-htf；Market Profile Double Distribution Day／雙分布日；≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 normal-variation＝trend-day-htf",
        "本族耗盡 → 下一非 trend-day＝double-distribution-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation＝`{NEXT_FAMILY}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation／非 trend-day＝`{NEXT_FAMILY}",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation＝`{NEXT_FAMILY_IF_PASS_BELOW}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation／非 trend-day＝`{NEXT_FAMILY_IF_PASS_BELOW}",
    )
    text = text.replace(
        "／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation＝`",
        "／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation／非 trend-day＝`",
    )

    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation variants",
    )

    # scope seal knobs
    text = text.replace(
        '"max_ib_atr": MAX_IB_ATR,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_ext_atr": MAX_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "modes": list(MODE_NAMES),',
        '"max_ib_atr": MAX_IB_ATR,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "modes": list(MODE_NAMES),',
    )

    # scope mechanism
    text = text.replace(
        '"Trend Day HTF: UTC-day IB = first-bar high/low (locked); developing day H/L expands; "\n'
        '            f"IB≥{MAX_IB_ATR}·ATR ∧ one-sided RE∈[{MIN_EXT_ATR},{MAX_EXT_ATR}]·ATR ∧ opp≤{MAX_OPP_EXT_ATR}·ATR → arm; "\n'
        '            f"within retest_max later touch of extended IB edge±{TOUCH_BAND_ATR}·ATR → fade INTO IB mid; "\n'
        '            "mode∈{TdBoth,TdLong,TdShort}; invalidate on UTC-day roll / max_ext / opp break; "\n'
        '            "≠ normal-day (contained little-RE); ≠ neutral-day (dual-extreme); ≠ IB-reclaim (uncapped); ≠ RE continuation; "\n',
        '"Trend Day HTF: UTC-day IB = first-bar high/low (locked); developing day H/L expands; "\n'
        '            f"IB≤{MAX_IB_ATR}·ATR ∧ one-sided RE≥{MIN_EXT_ATR}·ATR ∧ opp≤{MAX_OPP_EXT_ATR}·ATR → arm; "\n'
        '            f"within retest_max later touch of extended IB edge±{TOUCH_BAND_ATR}·ATR → continue WITH trend; "\n'
        '            "mode∈{TdBoth,TdLong,TdShort}; invalidate on UTC-day roll / opp break; "\n'
        '            "≠ normal-variation (moderate-RE fade); ≠ normal-day (contained); ≠ neutral-day (dual-extreme); ≠ IB-reclaim (fade); ≠ RE (any-dev no narrow-IB); "\n',
    )

    # scope title already replaced via Normal Variation → Trend Day

    # exhausted_context append normal-variation
    text = text.replace(
        "normal-day-htf (FAMILY_EXHAUSTED)",
        "normal-day-htf (FAMILY_EXHAUSTED); normal-variation-htf (FAMILY_EXHAUSTED)",
    )
    # Avoid double-append
    text = text.replace(
        "normal-day-htf (FAMILY_EXHAUSTED); normal-variation-htf (FAMILY_EXHAUSTED); "
        "normal-variation-htf (FAMILY_EXHAUSTED)",
        "normal-day-htf (FAMILY_EXHAUSTED); normal-variation-htf (FAMILY_EXHAUSTED)",
    )

    # passers / closest — drop max_ext
    text = text.replace(
        '                "max_ib_atr": r.get("max_ib_atr"),\n'
        '                "min_ext_atr": r.get("min_ext_atr"),\n'
        '                "max_ext_atr": r.get("max_ext_atr"),\n'
        '                "max_opp_ext_atr": r.get("max_opp_ext_atr"),\n'
        '                "touch_band_atr": r.get("touch_band_atr"),\n',
        '                "max_ib_atr": r.get("max_ib_atr"),\n'
        '                "min_ext_atr": r.get("min_ext_atr"),\n'
        '                "max_opp_ext_atr": r.get("max_opp_ext_atr"),\n'
        '                "touch_band_atr": r.get("touch_band_atr"),\n',
    )
    # disclosure_closest still has max_ext_atr key from NV — soften
    text = text.replace(
        '                "max_ib_atr": row.get("max_ib_atr"),\n'
        '                "max_ext_atr": row.get("max_ext_atr"),\n',
        '                "max_ib_atr": row.get("max_ib_atr"),\n'
        '                "min_ext_atr": row.get("min_ext_atr"),\n',
    )

    # print line knobs
    text = text.replace(
        'f"max_ib={MAX_IB_ATR} max_ext={MAX_EXT_ATR} touch_band={TOUCH_BAND_ATR}"',
        'f"max_ib={MAX_IB_ATR} min_ext={MIN_EXT_ATR} max_opp={MAX_OPP_EXT_ATR} '
        'touch_band={TOUCH_BAND_ATR}"',
    )
    text = text.replace(
        "f\"max_ib={MAX_IB_ATR} max_ext={MAX_EXT_ATR} touch_band={TOUCH_BAND_ATR}\"",
        'f"max_ib={MAX_IB_ATR} min_ext={MIN_EXT_ATR} max_opp={MAX_OPP_EXT_ATR} '
        'touch_band={TOUCH_BAND_ATR}"',
    )

    # red_lines
    if '"no_normal_variation_restart"' not in text:
        text = text.replace(
            '"no_normal_day_restart": True,\n'
            '            "no_neutral_day_restart": True,\n'
            "        },",
            '"no_normal_day_restart": True,\n'
            '            "no_neutral_day_restart": True,\n'
            '            "no_normal_variation_restart": True,\n'
            "        },",
        )

    # no_open_auction_restart block — ensure no_normal_variation in restart flags near auction
    if '"no_normal_variation_restart"' not in text:
        text = text.replace(
            '"no_open_auction_restart": True,\n',
            '"no_open_auction_restart": True,\n'
            '            "no_normal_variation_restart": True,\n',
        )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("normal_variation_htf", "trend_day_htf")
    text = text.replace("normal-variation-htf", "trend-day-htf")
    text = text.replace(
        "Market Profile Normal Variation (one-sided moderate-RE fade into IB mid)",
        "Market Profile Trend Day (narrow-IB large-RE continuation WITH)",
    )
    text = text.replace(
        "UTC-day MP Market Profile Normal Variation (one-sided moderate-RE fade into IB mid)",
        "UTC-day MP Market Profile Trend Day (narrow-IB large-RE continuation WITH)",
    )
    if '"normal_variation_exhausted"' not in text:
        text = text.replace(
            '"normal_day_exhausted": summary.get("normal_day_exhausted"),',
            '"normal_day_exhausted": summary.get("normal_day_exhausted"),\n'
            '                "normal_variation_exhausted": summary.get("normal_variation_exhausted"),',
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
