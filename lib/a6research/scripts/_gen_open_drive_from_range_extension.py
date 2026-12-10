"""One-shot: generate open_drive_htf_v1.py + runner from range-extension templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "range_extension_htf_v1.py"
DST = REPO / "lib" / "a6research" / "open_drive_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_range_extension_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_open_drive_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("range_extension_htf", "open_drive_htf"),
        ("range-extension-htf", "open-drive-htf"),
        ("RANGE_EXTENSION_HTF", "OPEN_DRIVE_HTF"),
        ("RangeExt", "OpenDrive"),
        ("REHTF", "ODHTF"),
        ("ReBoth", "OdBoth"),
        ("ReLong", "OdLong"),
        ("ReShort", "OdShort"),
        ("THICK_EDGE_REHTF", "THICK_EDGE_ODHTF"),
        ("THICK_EDGE_RANGE_EXTENSION", "THICK_EDGE_OPEN_DRIVE"),
        ("thick_edge_range_extension", "thick_edge_open_drive"),
        ("uses_range_extension_continuation", "uses_open_drive_continuation"),
        ("range_extension_reclaim_continuation", "open_drive_continuation"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT family after open-drive → open-test-drive (next MP opening type)
    text = text.replace(
        'NEXT_FAMILY = "open-drive-htf"',
        'NEXT_FAMILY = "open-test-drive-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "open-drive-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "open-test-drive-htf"',
    )

    # Mark range-extension exhausted after excess_pass_below
    if "RANGE_EXTENSION_EXHAUSTED" not in text:
        text = text.replace(
            "EXCESS_PASS_BELOW = True\n",
            "EXCESS_PASS_BELOW = True\n"
            "RANGE_EXTENSION_EXHAUSTED = True\n",
        )
    if '"range_extension_exhausted"' not in text:
        text = text.replace(
            '"excess_pass_below": EXCESS_PASS_BELOW,',
            '"excess_pass_below": EXCESS_PASS_BELOW,\n'
            '        "range_extension_exhausted": RANGE_EXTENSION_EXHAUSTED,',
        )
        text = text.replace(
            '"excess_pass_below_honored": EXCESS_PASS_BELOW,',
            '"excess_pass_below_honored": EXCESS_PASS_BELOW,\n'
            '            "range_extension_exhausted_honored": RANGE_EXTENSION_EXHAUSTED,',
        )

    # Docstring / setup
    text = text.replace(
        "Family: open-drive-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; min_dev=0.50·ATR; touch_band=0.10·ATR; mode∈{OdBoth,OdLong,OdShort})\n"
        "       H4 (TS=18; retest_max=18; min_dev=0.50·ATR; touch_band=0.10·ATR; same modes)\n"
        "  Setup: UTC-day IB (first-bar HL) → |close−IB edge|≥min_dev·ATR outside → retest_max\n"
        "         first IB-edge-band touch WITH initiative continuation (≠ reclaim into IB)\n"
        "         ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "Family: open-drive-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; min_dev=0.50·ATR; touch_band=0.10·ATR; mode∈{OdBoth,OdLong,OdShort})\n"
        "       H4 (TS=18; retest_max=18; min_dev=0.50·ATR; touch_band=0.10·ATR; same modes)\n"
        "  Setup: UTC-day open (first-bar open) at developing extreme + |close−open|≥min_dev·ATR drive\n"
        "         → retest_max first open-band touch WITH initiative continuation\n"
        "         ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )

    # Hypothesis / mechanism strings leftover from IB wording
    text = text.replace(
        "UTC-day IB outer range extension → IB-edge retest WITH initiative continuation",
        "UTC-day Open Drive (open at extreme) → open retest WITH initiative continuation",
    )
    text = text.replace(
        "UTC-day IB outer range extension initiative continuation",
        "UTC-day Market Profile Open Drive initiative continuation",
    )
    text = text.replace(
        "utc_day_ib_range_extension_then_ib_edge_retest_with_initiative_continuation",
        "utc_day_open_drive_then_open_retest_with_initiative_continuation",
    )
    text = text.replace(
        "utc_day_prior_or_developing_open_drive_extension_then_band_touch_with_reclaim",
        "utc_day_open_drive_then_open_retest_with_initiative_continuation",
    )
    text = text.replace(
        "≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim",
        "≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim",
    )
    text = text.replace(
        "≠ excess-reclaim / halfback-reclaim / single-prints-reclaim / ib-reclaim",
        "≠ range-extension / excess-reclaim / halfback-reclaim / single-prints-reclaim / ib-reclaim",
    )

    # not_* flags after uses flag
    if '"not_range_extension"' not in text:
        text = text.replace(
            '"uses_open_drive_continuation": True,\n'
            '            "not_excess": True,\n'
            '            "not_halfback": True,\n'
            '            "not_single_prints": True,\n'
            '            "not_initial_balance_reclaim": True,\n'
            '            "not_poor_high_low": True',
            '"uses_open_drive_continuation": True,\n'
            '            "not_range_extension": True,\n'
            '            "not_excess": True,\n'
            '            "not_halfback": True,\n'
            '            "not_single_prints": True,\n'
            '            "not_initial_balance_reclaim": True,\n'
            '            "not_poor_high_low": True',
        )

    # Next-family prose
    text = text.replace(
        "（open-drive-htf；Market Profile Open Drive／開盤驅動 initiative；≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（open-test-drive-htf；Market Profile Open Test Drive／開盤測試驅動；≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 range-extension＝open-drive-htf",
        "本族耗盡 → 下一非 open-drive＝open-test-drive-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension＝`{NEXT_FAMILY}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive＝`{NEXT_FAMILY}",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension＝`{NEXT_FAMILY_IF_PASS_BELOW}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive＝`{NEXT_FAMILY_IF_PASS_BELOW}",
    )

    # Exhausted list note in header
    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension variants",
    )

    # Runner print keys
    if '"range_extension_exhausted"' not in text or text.count('"range_extension_exhausted"') < 2:
        text = text.replace(
            '"excess_pass_below": summary.get("excess_pass_below"),',
            '"excess_pass_below": summary.get("excess_pass_below"),\n'
            '                "range_extension_exhausted": summary.get("range_extension_exhausted"),',
        )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("range_extension_htf", "open_drive_htf")
    text = text.replace("range-extension-htf", "open-drive-htf")
    text = text.replace(
        "IB range-extension initiative continuation",
        "Market Profile Open Drive initiative continuation",
    )
    text = text.replace(
        "UTC-day MP IB range-extension initiative continuation",
        "UTC-day MP Open Drive initiative continuation",
    )
    text = text.replace(
        '"excess_pass_below": summary.get("excess_pass_below"),',
        '"excess_pass_below": summary.get("excess_pass_below"),\n'
        '                "range_extension_exhausted": summary.get("range_extension_exhausted"),',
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
