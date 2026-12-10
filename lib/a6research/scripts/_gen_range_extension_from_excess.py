"""One-shot: generate range_extension_htf_v1.py + runner from excess templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "excess_reclaim_htf_v1.py"
DST = REPO / "lib" / "a6research" / "range_extension_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_excess_reclaim_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_range_extension_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("excess_reclaim_htf", "range_extension_htf"),
        ("excess-reclaim-htf", "range-extension-htf"),
        ("EXCESS_RECLAIM_HTF", "RANGE_EXTENSION_HTF"),
        ("Excess", "RangeExt"),
        ("excess", "range_extension"),
        ("EXHTF", "REHTF"),
        ("ExBoth", "ReBoth"),
        ("ExLong", "ReLong"),
        ("ExShort", "ReShort"),
        ("THICK_EDGE_EXHTF", "THICK_EDGE_REHTF"),
        ("THICK_EDGE_EXCESS", "THICK_EDGE_RANGE_EXTENSION"),
        ("thick_edge_excess_reclaim", "thick_edge_range_extension"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT family after range-extension
    text = text.replace(
        'NEXT_FAMILY = "range-extension-htf"',
        'NEXT_FAMILY = "open-drive-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "range-extension-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "open-drive-htf"',
    )

    # Add EXCESS_EXHAUSTED / PASS_BELOW after HALFBACK
    if "EXCESS_PASS_BELOW" not in text and "EXCESS_EXHAUSTED" not in text:
        text = text.replace(
            "HALFBACK_EXHAUSTED = True\n",
            "HALFBACK_EXHAUSTED = True\n"
            "EXCESS_PASS_BELOW = True\n",
        )
    if '"excess_pass_below"' not in text:
        text = text.replace(
            '"halfback_exhausted": HALFBACK_EXHAUSTED,',
            '"halfback_exhausted": HALFBACK_EXHAUSTED,\n'
            '        "excess_pass_below": EXCESS_PASS_BELOW,',
        )
        text = text.replace(
            '"halfback_exhausted_honored": HALFBACK_EXHAUSTED,',
            '"halfback_exhausted_honored": HALFBACK_EXHAUSTED,\n'
            '            "excess_pass_below_honored": EXCESS_PASS_BELOW,',
        )

    # Drop BIN/MIN_EXCESS — range-extension uses IB geometry only
    old_imp = """from a6research.range_extension_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    BIN_WIDTH_ATR,
    MIN_EXCESS_BINS,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_range_extension_htf_geometry,
    register_range_extension_htf_runners,
)"""
    new_imp = """from a6research.range_extension_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_range_extension_htf_geometry,
    register_range_extension_htf_runners,
)"""
    if old_imp in text:
        text = text.replace(old_imp, new_imp)

    # Strip bin/min_excess from TF specs
    text = text.replace(
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "min_excess_bins": MIN_EXCESS_BINS,\n'
        '        "modes": list(MODE_NAMES),',
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),',
    )
    text = text.replace(
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
        '                "min_excess_bins": int(_tf["min_excess_bins"]),\n'
        '                "mode_name": str(_mode),',
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "mode_name": str(_mode),',
    )

    # cell_id: drop BIN/EX
    text = text.replace(
        '        f"-BIN{float(spec.get(\'bin_width_atr\', BIN_WIDTH_ATR)):.2f}"\n'
        '        f"-EX{int(spec.get(\'min_excess_bins\', MIN_EXCESS_BINS))}"\n'
        '        f"-D{float(spec[\'min_dev_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        '        f"-D{float(spec[\'min_dev_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
    )

    # Mechanism wording
    text = text.replace(
        "UTC prior-day range range_extension (fallback developing current-day mid)",
        "UTC-day IB outer range extension → IB-edge retest WITH initiative continuation",
    )
    text = text.replace(
        "UTC prior-day (fallback developing) MP buying/selling range_extension extreme tail",
        "UTC-day IB outer range extension → IB-edge retest WITH initiative continuation",
    )
    text = text.replace(
        "UTC prior/current day MP buying/selling range_extension extreme tail",
        "UTC-day IB outer range extension initiative continuation",
    )
    text = text.replace(
        "day-extreme range_extension mid",
        "IB-edge range-extension continuation",
    )
    text = text.replace(
        "utc_day_prior_or_developing_mp_range_extension_tail_extension_then_mid_band_touch_with_reclaim",
        "utc_day_ib_range_extension_then_ib_edge_retest_with_initiative_continuation",
    )
    text = text.replace(
        '"uses_range_extension_reclaim": True',
        '"uses_range_extension_continuation": True',
    )
    text = text.replace(
        '"uses_range_extension": True',
        '"uses_range_extension_continuation": True',
    )

    # Ensure not_* flags after uses flag
    if '"not_excess"' not in text:
        text = text.replace(
            '"uses_range_extension_continuation": True',
            '"uses_range_extension_continuation": True,\n'
            '            "not_excess": True,\n'
            '            "not_halfback": True,\n'
            '            "not_single_prints": True,\n'
            '            "not_initial_balance_reclaim": True,\n'
            '            "not_poor_high_low": True',
        )

    # Next-family prose → open-drive
    text = text.replace(
        "（range-extension-htf；Market Profile IB 外 range extension／initiative 延續；≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（open-drive-htf；Market Profile Open Drive／開盤驅動 initiative；≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 range_extension＝range-extension-htf",
        "本族耗盡 → 下一非 range-extension＝open-drive-htf",
    )
    text = text.replace(
        "本族耗盡 → 下一非 excess＝range-extension-htf",
        "本族耗盡 → 下一非 range-extension＝open-drive-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess＝`{NEXT_FAMILY}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension＝`{NEXT_FAMILY}",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess＝`{NEXT_FAMILY_IF_PASS_BELOW}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension＝`{NEXT_FAMILY_IF_PASS_BELOW}",
    )
    # Fix accidental rename of "excess" inside exclusion lists that became range_extension
    text = text.replace(
        "非 range_extension＝",
        "非 range-extension＝",
    )
    text = text.replace(
        "／非 range_extension／",
        "／非 range-extension／",
    )
    text = text.replace(
        "≠ range_extension／",
        "≠ range-extension／",
    )

    # OUT dir naming already handled by thick_edge_excess → thick_edge_range_extension
    # but excess_reclaim path may become range_extension_reclaim — fix
    text = text.replace(
        "thick_edge_range_extension_reclaim_htf_2026_12_10",
        "thick_edge_range_extension_htf_2026_12_10",
    )
    text = text.replace(
        "thick_edge_range_extension_reclaim",
        "thick_edge_range_extension",
    )

    # Docstring family name cleanup
    text = text.replace(
        "Family: range-extension-htf",
        "Family: range-extension-htf",
    )
    text = text.replace(
        "Setup: UTC-day IB outer range extension → IB-edge retest WITH initiative continuation → |close−mid|≥min_dev·ATR\n"
        "         → retest_max first mid-band touch WITH reclaim toward range_extension",
        "Setup: UTC-day IB (first-bar HL) → |close−IB edge|≥min_dev·ATR outside → retest_max\n"
        "         first IB-edge-band touch WITH initiative continuation (≠ reclaim into IB)",
    )

    # Fix leftover reclaim wording in setup if still present
    text = text.replace(
        "WITH reclaim toward range_extension",
        "WITH initiative continuation outside IB",
    )
    text = text.replace(
        "≠ halfback; ≠ SP; ≠ IB; ≠ PoorHighLow",
        "≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow",
    )

    # Runner print keys
    text = text.replace(
        '"halfback_exhausted": summary.get("halfback_exhausted"),',
        '"halfback_exhausted": summary.get("halfback_exhausted"),\n'
        '                "excess_pass_below": summary.get("excess_pass_below"),',
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("excess_reclaim_htf", "range_extension_htf")
    text = text.replace("excess-reclaim-htf", "range-extension-htf")
    text = text.replace("buying/selling excess reclaim", "IB range-extension initiative continuation")
    text = text.replace(
        '"halfback_exhausted": summary.get("halfback_exhausted"),',
        '"halfback_exhausted": summary.get("halfback_exhausted"),\n'
        '                "excess_pass_below": summary.get("excess_pass_below"),',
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
