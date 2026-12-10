"""One-shot: generate open_test_drive_htf_v1.py + runner from open-drive templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "open_drive_htf_v1.py"
DST = REPO / "lib" / "a6research" / "open_test_drive_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_open_drive_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_open_test_drive_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("open_drive_htf", "open_test_drive_htf"),
        ("open-drive-htf", "open-test-drive-htf"),
        ("OPEN_DRIVE_HTF", "OPEN_TEST_DRIVE_HTF"),
        ("OpenDrive", "OpenTestDrive"),
        ("ODHTF", "OTDHTF"),
        ("OdBoth", "OtdBoth"),
        ("OdLong", "OtdLong"),
        ("OdShort", "OtdShort"),
        ("THICK_EDGE_ODHTF", "THICK_EDGE_OTDHTF"),
        ("THICK_EDGE_OPEN_DRIVE", "THICK_EDGE_OPEN_TEST_DRIVE"),
        ("thick_edge_open_drive", "thick_edge_open_test_drive"),
        ("uses_open_drive_continuation", "uses_open_test_drive_continuation"),
        ("open_drive_continuation", "open_test_drive_continuation"),
        ("MIN_DEV_ATR", "MIN_DEV_ATR"),
        ("TOUCH_BAND_ATR", "TOUCH_BAND_ATR"),
        ("RETEST_MAX_H1", "RETEST_MAX_H1"),
        ("RETEST_MAX_H4", "RETEST_MAX_H4"),
        ("MODE_NAMES", "MODE_NAMES"),
        ("assert_open_drive_htf_geometry", "assert_open_test_drive_htf_geometry"),
        ("register_open_drive_htf_runners", "register_open_test_drive_htf_runners"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT family after open-test-drive → open-rejection-reverse
    text = text.replace(
        'NEXT_FAMILY = "open-test-drive-htf"',
        'NEXT_FAMILY = "open-rejection-reverse-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "open-test-drive-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "open-rejection-reverse-htf"',
    )

    # Mark open-drive exhausted
    if "OPEN_DRIVE_EXHAUSTED" not in text:
        text = text.replace(
            "RANGE_EXTENSION_EXHAUSTED = True\n",
            "RANGE_EXTENSION_EXHAUSTED = True\n"
            "OPEN_DRIVE_EXHAUSTED = True\n",
        )
    if '"open_drive_exhausted"' not in text:
        text = text.replace(
            '"range_extension_exhausted": RANGE_EXTENSION_EXHAUSTED,',
            '"range_extension_exhausted": RANGE_EXTENSION_EXHAUSTED,\n'
            '        "open_drive_exhausted": OPEN_DRIVE_EXHAUSTED,',
        )
        text = text.replace(
            '"range_extension_exhausted_honored": RANGE_EXTENSION_EXHAUSTED,',
            '"range_extension_exhausted_honored": RANGE_EXTENSION_EXHAUSTED,\n'
            '            "open_drive_exhausted_honored": OPEN_DRIVE_EXHAUSTED,',
        )

    # Docstring / setup — Open Test Drive geometry
    text = text.replace(
        "Family: open-test-drive-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; min_dev=0.50·ATR; touch_band=0.10·ATR; mode∈{OtdBoth,OtdLong,OtdShort})\n"
        "       H4 (TS=18; retest_max=18; min_dev=0.50·ATR; touch_band=0.10·ATR; same modes)\n"
        "  Setup: UTC-day open (first-bar open) at developing extreme + |close−open|≥min_dev·ATR drive\n"
        "         → retest_max first open-band touch WITH initiative continuation\n"
        "         ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "Family: open-test-drive-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; min_test=0.25·ATR; min_dev=0.50·ATR; touch_band=0.10·ATR; mode∈{OtdBoth,OtdLong,OtdShort})\n"
        "       H4 (TS=18; retest_max=18; same knobs; same modes)\n"
        "  Setup: UTC-day open; opposite probe ≥min_test·ATR THEN |close−open|≥min_dev·ATR drive opposite to probe\n"
        "         → retest_max first open-band touch WITH drive continuation (≠ open-drive open-at-extreme)\n"
        "         ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )

    text = text.replace(
        "UTC-day Open Drive (open at extreme) → open retest WITH initiative continuation",
        "UTC-day Open Test Drive (opposite probe then drive) → open retest WITH drive continuation",
    )
    text = text.replace(
        "UTC-day Market Profile Open Drive initiative continuation",
        "UTC-day Market Profile Open Test Drive (probe→drive) continuation",
    )
    text = text.replace(
        "utc_day_open_drive_then_open_retest_with_initiative_continuation",
        "utc_day_open_test_drive_probe_then_drive_open_retest_with_continuation",
    )
    text = text.replace(
        "≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim",
        "≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim",
    )
    text = text.replace(
        "≠ range-extension / excess-reclaim / halfback-reclaim / single-prints-reclaim / ib-reclaim",
        "≠ open-drive / range-extension / excess-reclaim / halfback-reclaim / single-prints-reclaim / ib-reclaim",
    )

    # not_* flags
    if '"not_open_drive"' not in text:
        text = text.replace(
            '"uses_open_test_drive_continuation": True,\n'
            '            "not_range_extension": True,\n'
            '            "not_excess": True,\n'
            '            "not_halfback": True,\n'
            '            "not_single_prints": True,\n'
            '            "not_initial_balance_reclaim": True,\n'
            '            "not_poor_high_low": True',
            '"uses_open_test_drive_continuation": True,\n'
            '            "not_open_drive": True,\n'
            '            "not_range_extension": True,\n'
            '            "not_excess": True,\n'
            '            "not_halfback": True,\n'
            '            "not_single_prints": True,\n'
            '            "not_initial_balance_reclaim": True,\n'
            '            "not_poor_high_low": True',
        )

    # Next-family prose → open-rejection-reverse
    text = text.replace(
        "（open-test-drive-htf；Market Profile Open Test Drive／開盤測試驅動；≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（open-rejection-reverse-htf；Market Profile Open Rejection Reverse／開盤拒絕反轉；≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 open-drive＝open-test-drive-htf",
        "本族耗盡 → 下一非 open-test-drive＝open-rejection-reverse-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive＝`{NEXT_FAMILY}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive＝`{NEXT_FAMILY}",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive＝`{NEXT_FAMILY_IF_PASS_BELOW}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive＝`{NEXT_FAMILY_IF_PASS_BELOW}",
    )

    # Exhausted list note
    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive variants",
    )

    # distance_zh open-drive exclusions → also exclude open-test-drive in next prose paths
    text = text.replace(
        "非 excess／非 range-extension／非 open-drive＝`",
        "非 excess／非 range-extension／非 open-drive／非 open-test-drive＝`",
    )

    # TF_SPECS may still say min_dev only — inject min_test_atr if present in params usage
    text = text.replace(
        '"min_dev_atr": MIN_DEV_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,',
        '"min_test_atr": MIN_TEST_ATR,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,',
    )
    # Import MIN_TEST_ATR
    text = text.replace(
        "from a6research.open_test_drive_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_DEV_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_open_test_drive_htf_geometry,\n"
        "    register_open_test_drive_htf_runners,\n"
        ")",
        "from a6research.open_test_drive_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_TEST_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_open_test_drive_htf_geometry,\n"
        "    register_open_test_drive_htf_runners,\n"
        ")",
    )

    # Runner print keys
    if '"open_drive_exhausted"' not in text or text.count('"open_drive_exhausted"') < 2:
        text = text.replace(
            '"range_extension_exhausted": summary.get("range_extension_exhausted"),',
            '"range_extension_exhausted": summary.get("range_extension_exhausted"),\n'
            '                "open_drive_exhausted": summary.get("open_drive_exhausted"),',
        )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("open_drive_htf", "open_test_drive_htf")
    text = text.replace("open-drive-htf", "open-test-drive-htf")
    text = text.replace(
        "Market Profile Open Drive initiative continuation",
        "Market Profile Open Test Drive (probe→drive) continuation",
    )
    text = text.replace(
        "UTC-day MP Open Drive initiative continuation",
        "UTC-day MP Open Test Drive probe-then-drive continuation",
    )
    text = text.replace(
        '"range_extension_exhausted": summary.get("range_extension_exhausted"),',
        '"range_extension_exhausted": summary.get("range_extension_exhausted"),\n'
        '                "open_drive_exhausted": summary.get("open_drive_exhausted"),',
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
