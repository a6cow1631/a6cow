"""One-shot: generate excess_reclaim_htf_v1.py + runner from halfback templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "halfback_reclaim_htf_v1.py"
DST = REPO / "lib" / "a6research" / "excess_reclaim_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_halfback_reclaim_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_excess_reclaim_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("halfback_reclaim_htf", "excess_reclaim_htf"),
        ("halfback-reclaim-htf", "excess-reclaim-htf"),
        ("HALFBACK_RECLAIM_HTF", "EXCESS_RECLAIM_HTF"),
        ("Halfback", "Excess"),
        ("halfback", "excess"),
        ("HBHTF", "EXHTF"),
        ("HbBoth", "ExBoth"),
        ("HbLong", "ExLong"),
        ("HbShort", "ExShort"),
        ("H-HBHTF-", "H-EXHTF-"),
        ("THICK_EDGE_HBHTF", "THICK_EDGE_EXHTF"),
        ("THICK_EDGE_HALFBACK", "THICK_EDGE_EXCESS"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT family after excess
    text = text.replace(
        'NEXT_FAMILY = "excess-reclaim-htf"',
        'NEXT_FAMILY = "range-extension-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "excess-reclaim-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "range-extension-htf"',
    )

    # Add SP + halfback exhausted flags
    if "HALFBACK_EXHAUSTED" not in text:
        text = text.replace(
            "SP_EXHAUSTED = True\n",
            "SP_EXHAUSTED = True\nHALFBACK_EXHAUSTED = True\n",
        )
    if '"halfback_exhausted"' not in text:
        text = text.replace(
            '"sp_exhausted": SP_EXHAUSTED,',
            '"sp_exhausted": SP_EXHAUSTED,\n        "halfback_exhausted": HALFBACK_EXHAUSTED,',
        )
        text = text.replace(
            '"sp_exhausted_honored": SP_EXHAUSTED,',
            '"sp_exhausted_honored": SP_EXHAUSTED,\n            "halfback_exhausted_honored": HALFBACK_EXHAUSTED,',
        )

    # Import BIN / MIN_EXCESS from strats
    old_imp = """from a6research.excess_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_excess_reclaim_htf_geometry,
    register_excess_reclaim_htf_runners,
)"""
    new_imp = """from a6research.excess_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    BIN_WIDTH_ATR,
    MIN_EXCESS_BINS,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_excess_reclaim_htf_geometry,
    register_excess_reclaim_htf_runners,
)"""
    if old_imp in text:
        text = text.replace(old_imp, new_imp)

    # Add bin/min_excess into TF specs if missing
    if '"bin_width_atr"' not in text:
        text = text.replace(
            '        "touch_band_atr": TOUCH_BAND_ATR,\n        "modes": list(MODE_NAMES),',
            '        "touch_band_atr": TOUCH_BAND_ATR,\n'
            '        "bin_width_atr": BIN_WIDTH_ATR,\n'
            '        "min_excess_bins": MIN_EXCESS_BINS,\n'
            '        "modes": list(MODE_NAMES),',
        )
        text = text.replace(
            '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
            '                "mode_name": str(_mode),',
            '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
            '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
            '                "min_excess_bins": int(_tf["min_excess_bins"]),\n'
            '                "mode_name": str(_mode),',
        )

    # cell_id: include BIN/EX like SP did
    text = text.replace(
        '        f"-D{float(spec[\'min_dev_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        '        f"-BIN{float(spec.get(\'bin_width_atr\', BIN_WIDTH_ATR)):.2f}"\n'
        '        f"-EX{int(spec.get(\'min_excess_bins\', MIN_EXCESS_BINS))}"\n'
        '        f"-D{float(spec[\'min_dev_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
    )

    # Mechanism / hypothesis wording
    text = text.replace(
        "UTC prior-day (fallback developing current-day) range excess",
        "UTC prior-day (fallback developing) MP buying/selling excess extreme tail",
    )
    text = text.replace(
        "UTC prior/current day range excess",
        "UTC prior/current day MP buying/selling excess extreme tail",
    )
    text = text.replace(
        "day-range excess mid",
        "day-extreme excess mid",
    )
    text = text.replace(
        "utc_day_prior_or_developing_excess_extension_then_mid_band_touch_with_reclaim",
        "utc_day_prior_or_developing_mp_excess_tail_extension_then_mid_band_touch_with_reclaim",
    )
    text = text.replace(
        '"uses_excess_reclaim": True',
        '"uses_excess_reclaim": True,\n'
        '            "not_halfback": True,\n'
        '            "not_single_prints": True,\n'
        '            "not_initial_balance": True,\n'
        '            "not_poor_high_low": True',
    )

    # Next-family prose → range-extension
    text = text.replace(
        "（range-extension-htf；Market Profile buying/selling excess／extreme tail 收復；≠ excess／≠ SP／≠ IB／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（range-extension-htf；Market Profile IB 外 range extension／initiative 延續；≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    # After rename, excess prose may still describe excess-as-next; rewrite remaining
    text = text.replace(
        "（range-extension-htf；Market Profile buying/selling excess／extreme tail 收復；≠ halfback／≠ SP／≠ IB／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（range-extension-htf；Market Profile IB 外 range extension／initiative 延續；≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 excess＝range-extension-htf",
        "本族耗盡 → 下一非 excess＝range-extension-htf",
    )
    text = text.replace(
        "本族耗盡 → 下一非 halfback＝range-extension-htf",
        "本族耗盡 → 下一非 excess＝range-extension-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback＝`{NEXT_FAMILY}",
        "非 IB／非 SP／非 halfback／非 excess＝`{NEXT_FAMILY}",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback＝`{NEXT_FAMILY_IF_PASS_BELOW}",
        "非 IB／非 SP／非 halfback／非 excess＝`{NEXT_FAMILY_IF_PASS_BELOW}",
    )
    text = text.replace("下一非 halfback＝range-extension-htf", "下一非 excess＝range-extension-htf")
    text = text.replace(
        "非 VWAP／非 POC／非 VAH-VAL／非 HVN-LVN／非 IB／非 SP／非 halfback＝`",
        "非 VWAP／非 POC／非 VAH-VAL／非 HVN-LVN／非 IB／非 SP／非 halfback／非 excess＝`",
    )

    # Docstring setup
    text = text.replace(
        "Setup: UTC prior-day (fallback developing current-day) range excess",
        "Setup: UTC prior-day (fallback developing) MP buying/selling excess extreme tail",
    )
    text = text.replace(
        "day H/L midpoint",
        "day-extreme TPO single-letter excess mid",
    )
    text = text.replace(
        "UTC-prior-or-developing-day-range-excess",
        "UTC-prior-or-developing-mp-excess-tail",
    )
    text = text.replace(
        "≠ SP; ≠ IB; ≠ HVN/LVN",
        "≠ halfback; ≠ SP; ≠ IB; ≠ PoorHighLow; ≠ HVN/LVN",
    )
    text = text.replace(
        "≠ single-prints-reclaim / initial-balance-reclaim / vah-val",
        "≠ halfback-reclaim / single-prints-reclaim / initial-balance-reclaim / poor-high-low / vah-val",
    )

    # Exhausted context: restore halfback exhaustion naming
    text = text.replace(
        "hvn-lvn-reclaim-htf (FAMILY_EXHAUSTED); initial-balance-reclaim-htf (FAMILY_EXHAUSTED); single-prints-reclaim-htf (FAMILY_EXHAUSTED)",
        "hvn-lvn-reclaim-htf (FAMILY_EXHAUSTED); initial-balance-reclaim-htf (FAMILY_EXHAUSTED); "
        "single-prints-reclaim-htf (FAMILY_EXHAUSTED); halfback-reclaim-htf (FAMILY_EXHAUSTED)",
    )
    # After rename, "excess-reclaim-htf (FAMILY_EXHAUSTED)" may wrongly appear for halfback slot
    text = text.replace(
        "single-prints-reclaim-htf (FAMILY_EXHAUSTED); excess-reclaim-htf (FAMILY_EXHAUSTED)",
        "single-prints-reclaim-htf (FAMILY_EXHAUSTED); halfback-reclaim-htf (FAMILY_EXHAUSTED)",
    )

    if '"no_halfback_restart"' not in text:
        text = text.replace(
            '"no_sp_restart": True,',
            '"no_sp_restart": True,\n            "no_halfback_restart": True,',
        )

    # Print line: show bin/min_excess
    text = text.replace(
        'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR}"',
        'f"min_dev={MIN_DEV_ATR} touch_band={TOUCH_BAND_ATR} '
        f'bin={{BIN_WIDTH_ATR}} min_ex={{MIN_EXCESS_BINS}}"',
    )

    # Upstream note
    text = text.replace(
        "single-prints / ib / hvn-lvn / vah-val / poc / vwap / nyog",
        "halfback / single-prints / ib / hvn-lvn / vah-val / poc / vwap / nyog",
    )
    text = text.replace(
        "VWAP/POC/VAH-VAL/HVN-LVN/IB/SP 0/24 EXHAUSTED",
        "VWAP/POC/VAH-VAL/HVN-LVN/IB/SP/halfback 0/24 EXHAUSTED",
    )
    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback variants",
    )

    # Maintain exhausted list mentions of halfback in summary pause prose
    text = text.replace(
        "VWAP／POC／VAH-VAL／HVN-LVN／IB／SP 維持 `FAMILY_EXHAUSTED`",
        "VWAP／POC／VAH-VAL／HVN-LVN／IB／SP／halfback 維持 `FAMILY_EXHAUSTED`",
    )

    # Params passthrough for bin/min_excess in books if present elsewhere
    if '"bin_width_atr": float(spec' not in text:
        text = text.replace(
            '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
            '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
            '                        "bin_width_atr": float(spec.get("bin_width_atr", BIN_WIDTH_ATR)),\n'
            '                        "min_excess_bins": int(spec.get("min_excess_bins", MIN_EXCESS_BINS)),\n',
        )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("halfback_reclaim_htf", "excess_reclaim_htf")
    text = text.replace("halfback", "excess")
    text = text.replace("excess / SP / IB", "excess / halfback / SP / IB")
    if "halfback_exhausted" not in text:
        text = text.replace(
            '"sp_exhausted": summary.get("sp_exhausted"),',
            '"sp_exhausted": summary.get("sp_exhausted"),\n'
            '                "halfback_exhausted": summary.get("halfback_exhausted"),',
        )
    text = text.replace(
        "UTC-day prior/current range excess",
        "UTC-day prior/current MP buying/selling excess extreme tail",
    )
    text = text.replace(
        "Thick-edge UTC-day prior/current range excess",
        "Thick-edge UTC-day prior/current MP buying/selling excess extreme tail",
    )
    if "CLI:" in text:
        lines = text.split("\n")
        lines[0] = (
            '"""CLI: thick-edge UTC-day MP buying/selling excess reclaim IS-stable scan."""'
        )
        text = "\n".join(lines)
    return text


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    out = transform(raw)
    DST.write_text(out, encoding="utf-8")
    print(f"wrote {DST} ({len(out)} chars)")

    run_raw = RUN_SRC.read_text(encoding="utf-8")
    run_out = transform_runner(run_raw)
    RUN_DST.write_text(run_out, encoding="utf-8")
    print(f"wrote {RUN_DST} ({len(run_out)} chars)")


if __name__ == "__main__":
    main()
