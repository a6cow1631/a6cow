"""One-shot: generate normal_day_htf_v1.py + runner from neutral-day templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "neutral_day_htf_v1.py"
DST = REPO / "lib" / "a6research" / "normal_day_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_neutral_day_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_normal_day_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("neutral_day_htf", "normal_day_htf"),
        ("neutral-day-htf", "normal-day-htf"),
        ("NEUTRAL_DAY_HTF", "NORMAL_DAY_HTF"),
        ("NeutralDay", "NormalDay"),
        ("NDHTF", "NORMHTF"),
        ("NdBoth", "NormBoth"),
        ("NdLong", "NormLong"),
        ("NdShort", "NormShort"),
        ("THICK_EDGE_NDHTF", "THICK_EDGE_NORMHTF"),
        ("THICK_EDGE_NEUTRAL_DAY", "THICK_EDGE_NORMAL_DAY"),
        ("thick_edge_neutral_day", "thick_edge_normal_day"),
        ("uses_neutral_day_fade", "uses_normal_day_fade"),
        ("neutral_day_fade", "normal_day_fade"),
        ("assert_neutral_day_htf_geometry", "assert_normal_day_htf_geometry"),
        ("register_neutral_day_htf_runners", "register_normal_day_htf_runners"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT after normal-day → normal-variation (MP sibling)
    text = text.replace(
        'NEXT_FAMILY = "normal-day-htf"',
        'NEXT_FAMILY = "normal-variation-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "normal-day-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "normal-variation-htf"',
    )

    # Mark neutral-day exhausted
    if "NEUTRAL_DAY_EXHAUSTED" not in text:
        text = text.replace(
            "OPEN_AUCTION_EXHAUSTED = True\n",
            "OPEN_AUCTION_EXHAUSTED = True\n"
            "NEUTRAL_DAY_EXHAUSTED = True\n",
        )
    if '"neutral_day_exhausted"' not in text:
        text = text.replace(
            '"open_auction_exhausted": OPEN_AUCTION_EXHAUSTED,',
            '"open_auction_exhausted": OPEN_AUCTION_EXHAUSTED,\n'
            '        "neutral_day_exhausted": NEUTRAL_DAY_EXHAUSTED,',
        )
        text = text.replace(
            '"open_auction_exhausted_honored": OPEN_AUCTION_EXHAUSTED,',
            '"open_auction_exhausted_honored": OPEN_AUCTION_EXHAUSTED,\n'
            '            "neutral_day_exhausted_honored": NEUTRAL_DAY_EXHAUSTED,',
        )

    # Imports: lock_max/center/min_side → min_ib/max_ext
    text = text.replace(
        "from a6research.normal_day_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_SIDE_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    CENTER_FRAC,\n"
        "    LOCK_MAX_H1,\n"
        "    LOCK_MAX_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_normal_day_htf_geometry,\n"
        "    register_normal_day_htf_runners,\n"
        ")",
        "from a6research.normal_day_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_IB_ATR,\n"
        "    MAX_EXT_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_normal_day_htf_geometry,\n"
        "    register_normal_day_htf_runners,\n"
        ")",
    )

    # TF_SPECS knobs
    text = text.replace(
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "lock_max": LOCK_MAX_H1,\n'
        '        "min_side_atr": MIN_SIDE_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "center_frac": CENTER_FRAC,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n'
        '        "minutes": 240,\n'
        '        "min_children": 8,\n'
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "lock_max": LOCK_MAX_H4,\n'
        '        "min_side_atr": MIN_SIDE_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "center_frac": CENTER_FRAC,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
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
    )

    # SPECS_BUILD
    text = text.replace(
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "lock_max": int(_tf["lock_max"]),\n'
        '                "min_side_atr": float(_tf["min_side_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "center_frac": float(_tf["center_frac"]),\n'
        '                "mode_name": str(_mode),',
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "min_ib_atr": float(_tf["min_ib_atr"]),\n'
        '                "max_ext_atr": float(_tf["max_ext_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "mode_name": str(_mode),',
    )

    # cell_id
    text = text.replace(
        'f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-LM{int(spec[\'lock_max\'])}"\n'
        '        f"-S{float(spec[\'min_side_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-C{float(spec[\'center_frac\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        'f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-IB{float(spec[\'min_ib_atr\']):.2f}"\n'
        '        f"-X{float(spec[\'max_ext_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
    )

    # book params
    text = text.replace(
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "lock_max": int(spec["lock_max"]),\n'
        '                        "min_side_atr": float(spec["min_side_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '                        "center_frac": float(spec["center_frac"]),\n',
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '                        "max_ext_atr": float(spec["max_ext_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
    )

    # Declared setup prose in module docstring
    text = text.replace(
        "Family: normal-day-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; lock_max=8; min_side=0.35·ATR; touch_band=0.10·ATR; center=0.25; mode∈{NormBoth,NormLong,NormShort})\n"
        "       H4 (TS=18; retest_max=18; lock_max=3; same knobs; same modes)\n"
        "  Setup: UTC-day open; BOTH extremes EARLY (≤lock_max) ∧ open-near-center → fade locked extreme TOWARD mid\n"
        "         (≠ open-auction anytime-lock fade-to-open; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive)\n"
        "         ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "Family: normal-day-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; min_ib=0.80·ATR; max_ext=0.25·ATR; touch_band=0.10·ATR; mode∈{NormBoth,NormLong,NormShort})\n"
        "       H4 (TS=18; retest_max=18; same knobs; same modes)\n"
        "  Setup: UTC-day IB (first-bar HL); WIDE IB ∧ little/no RE beyond IB → fade IB extreme TOWARD IB mid\n"
        "         (≠ neutral-day early dual-extreme fade-to-mid; ≠ IB-reclaim requires-extension; ≠ RE trades-extension)\n"
        "         ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )

    text = text.replace(
        "UTC-day Neutral Day (early both-extremes + open-near-center) → fade locked extreme TOWARD mid",
        "UTC-day Normal Day (wide IB + little/no RE) → fade IB extreme TOWARD IB mid",
    )
    text = text.replace(
        "UTC-day Market Profile Neutral Day early-extremes fade toward mid",
        "UTC-day Market Profile Normal Day wide-IB contained fade toward IB mid",
    )
    text = text.replace(
        "utc_day_neutral_day_early_both_extremes_fade_extreme_toward_mid",
        "utc_day_normal_day_wide_ib_contained_fade_ib_extreme_toward_mid",
    )
    text = text.replace(
        "early both-extremes ≤lock_max ∧ open-near-center → fade locked extreme TOWARD mid; ",
        "wide IB ≥min_ib ∧ RE≤max_ext → fade IB extreme TOWARD IB mid; ",
    )

    # hypothesis knobs
    text = text.replace(
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"lock_max={spec[\'lock_max\']} "\n'
        '                        f"min_side={spec[\'min_side_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n'
        '                        f"center={spec[\'center_frac\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n',
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"min_ib={spec[\'min_ib_atr\']} "\n'
        '                        f"max_ext={spec[\'max_ext_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n',
    )

    # not_* flags — add not_neutral_day
    if '"not_neutral_day"' not in text:
        text = text.replace(
            '"uses_normal_day_fade": True,\n'
            '            "not_open_auction": True,\n',
            '"uses_normal_day_fade": True,\n'
            '            "not_neutral_day": True,\n'
            '            "not_open_auction": True,\n',
        )

    # Next-family prose → normal-variation
    text = text.replace(
        "（normal-day-htf；Market Profile Normal Day／正常日；≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（normal-variation-htf；Market Profile Normal Variation／正常變體日；≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 neutral-day＝normal-day-htf",
        "本族耗盡 → 下一非 normal-day＝normal-variation-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day＝`{NEXT_FAMILY}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day＝`{NEXT_FAMILY}",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day＝`{NEXT_FAMILY_IF_PASS_BELOW}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day＝`{NEXT_FAMILY_IF_PASS_BELOW}",
    )
    text = text.replace(
        "非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day＝`",
        "非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day＝`",
    )
    text = text.replace(
        "非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day＝`{NEXT_FAMILY}`",
        "非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day＝`{NEXT_FAMILY}`",
    )
    # Also catch Chinese prose variants that mention 非 neutral-day without the template brace form
    text = text.replace(
        "／非 open-auction／非 neutral-day＝`",
        "／非 open-auction／非 neutral-day／非 normal-day＝`",
    )
    text = text.replace(
        "非 open-auction／非 neutral-day＝`",
        "非 open-auction／非 neutral-day／非 normal-day＝`",
    )

    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day variants",
    )

    # evidence / scope keys
    text = text.replace(
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "lock_max": int(spec["lock_max"]),\n'
        '            "min_side_atr": float(spec["min_side_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "center_frac": float(spec["center_frac"]),\n',
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "min_ib_atr": float(spec["min_ib_atr"]),\n'
        '            "max_ext_atr": float(spec["max_ext_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n',
    )

    # scope seal — replace min_side block
    text = text.replace(
        '"min_side_atr": MIN_SIDE_ATR,\n'
        '        "center_frac": CENTER_FRAC,\n'
        '        "lock_max_h1": LOCK_MAX_H1,\n'
        '        "lock_max_h4": LOCK_MAX_H4,\n'
        '        "modes": list(MODE_NAMES),',
        '"min_ib_atr": MIN_IB_ATR,\n'
        '        "max_ext_atr": MAX_EXT_ATR,\n'
        '        "modes": list(MODE_NAMES),',
    )

    # Fix any leftover MIN_SIDE / CENTER / LOCK references that would NameError
    # (scope may still mention them in prose strings — ok; code refs must go)
    # Leave Chinese distance strings that say 「非 neutral-day」 as already patched above.

    return text


def transform_runner(text: str) -> str:
    text = text.replace("neutral_day_htf", "normal_day_htf")
    text = text.replace("neutral-day-htf", "normal-day-htf")
    text = text.replace(
        "Market Profile Neutral Day (early both-extremes fade toward mid)",
        "Market Profile Normal Day (wide-IB contained fade toward IB mid)",
    )
    text = text.replace(
        "UTC-day MP Market Profile Neutral Day (early both-extremes fade toward mid)",
        "UTC-day MP Market Profile Normal Day (wide-IB contained fade toward IB mid)",
    )
    text = text.replace(
        '"open_auction_exhausted": summary.get("open_auction_exhausted"),',
        '"open_auction_exhausted": summary.get("open_auction_exhausted"),\n'
        '                "neutral_day_exhausted": summary.get("neutral_day_exhausted"),',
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
