"""One-shot: generate value_area_migration_htf_v1.py + runner from ledge-reclaim templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "ledge_reclaim_htf_v1.py"
DST = REPO / "lib" / "a6research" / "value_area_migration_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_ledge_reclaim_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_value_area_migration_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("ledge_reclaim_htf", "value_area_migration_htf"),
        ("ledge-reclaim-htf", "value-area-migration-htf"),
        ("LEDGE_RECLAIM_HTF", "VALUE_AREA_MIGRATION_HTF"),
        ("LedgeReclaim", "ValueAreaMigration"),
        ("Ledge / Shelf Reclaim", "Value Area Migration"),
        ("ledge / shelf reclaim", "value area migration"),
        ("LedgeRec", "VaMigFollow"),
        ("LedgeCont", "VaMigReject"),
        ("LedgeBoth", "VaMigBoth"),
        ("LEDGERECLHTF", "VAMIGHTF"),
        ("THICK_EDGE_LEDGE_RECLAIM", "THICK_EDGE_VALUE_AREA_MIGRATION"),
        ("thick_edge_ledge_reclaim", "thick_edge_value_area_migration"),
        ("uses_ledge_shelf_reclaim", "uses_value_area_migration"),
        ("ledge_shelf_reclaim", "value_area_migration"),
        ("assert_ledge_reclaim_htf_geometry", "assert_value_area_migration_htf_geometry"),
        ("register_ledge_reclaim_htf_runners", "register_value_area_migration_htf_runners"),
        ("utc_day_ledge_reclaim_or_cont", "utc_day_va_migration_follow_or_reject"),
        ("H-LEDGERECLHTF-", "H-VAMIGHTF-"),
        ("THICK_EDGE_LEDGERECLHTF", "THICK_EDGE_VAMIGHTF"),
        ("Market Profile Ledge / Shelf Reclaim HTF", "Market Profile Value Area Migration HTF"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT after value-area-migration → composite-profile
    text = text.replace(
        'NEXT_FAMILY = "value-area-migration-htf"',
        'NEXT_FAMILY = "composite-profile-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "value-area-migration-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "composite-profile-htf"',
    )

    # Mark ledge-reclaim as exhausted
    if "LEDGE_RECLAIM_EXHAUSTED" not in text:
        text = text.replace(
            "BALANCE_ROTATION_EXHAUSTED = True\n",
            "BALANCE_ROTATION_EXHAUSTED = True\n"
            "LEDGE_RECLAIM_EXHAUSTED = True\n",
        )
    if '"ledge_reclaim_exhausted"' not in text:
        text = text.replace(
            '"balance_rotation_exhausted": BALANCE_ROTATION_EXHAUSTED,',
            '"balance_rotation_exhausted": BALANCE_ROTATION_EXHAUSTED,\n'
            '        "ledge_reclaim_exhausted": LEDGE_RECLAIM_EXHAUSTED,',
        )
        text = text.replace(
            '"balance_rotation_exhausted_honored": BALANCE_ROTATION_EXHAUSTED,',
            '"balance_rotation_exhausted_honored": BALANCE_ROTATION_EXHAUSTED,\n'
            '            "ledge_reclaim_exhausted_honored": LEDGE_RECLAIM_EXHAUSTED,',
        )

    # Import constants from strats — replace shelf/min_run with mig/bin/va
    text = text.replace(
        "from a6research.value_area_migration_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    SHELF_BAND_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    MIN_RUN_H1,\n"
        "    MIN_RUN_H4,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_value_area_migration_htf_geometry,\n"
        "    register_value_area_migration_htf_runners,\n"
        ")",
        "from a6research.value_area_migration_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    MIN_MIG_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    BIN_WIDTH_ATR,\n"
        "    VALUE_AREA_FRAC,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_value_area_migration_htf_geometry,\n"
        "    register_value_area_migration_htf_runners,\n"
        ")",
    )

    # TF_SPECS H1 block
    text = text.replace(
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "ready_min_bars": READY_MIN_H1,\n'
        '        "min_run": MIN_RUN_H1,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "shelf_band_atr": SHELF_BAND_ATR,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "ready_min_bars": READY_MIN_H1,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "min_mig_atr": MIN_MIG_ATR,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "value_area_frac": VALUE_AREA_FRAC,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
    )
    text = text.replace(
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "ready_min_bars": READY_MIN_H4,\n'
        '        "min_run": MIN_RUN_H4,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "shelf_band_atr": SHELF_BAND_ATR,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]\n",
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "ready_min_bars": READY_MIN_H4,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "min_mig_atr": MIN_MIG_ATR,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "value_area_frac": VALUE_AREA_FRAC,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]\n",
    )

    # _SPECS_BUILD
    text = text.replace(
        '                "ready_min_bars": int(_tf["ready_min_bars"]),\n'
        '                "min_run": int(_tf["min_run"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "shelf_band_atr": float(_tf["shelf_band_atr"]),\n'
        '                "min_dev_atr": float(_tf["min_dev_atr"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "ready_min_bars": int(_tf["ready_min_bars"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "min_mig_atr": float(_tf["min_mig_atr"]),\n'
        '                "min_dev_atr": float(_tf["min_dev_atr"]),\n'
        '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
        '                "value_area_frac": float(_tf["value_area_frac"]),\n'
        '                "mode_name": str(_mode),\n',
    )

    # cell_id
    text = text.replace(
        '        f"-Ready{int(spec[\'ready_min_bars\'])}"\n'
        '        f"-Run{int(spec[\'min_run\'])}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-Sh{float(spec[\'shelf_band_atr\']):.2f}"\n'
        '        f"-D{float(spec[\'min_dev_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
        '        f"-Ready{int(spec[\'ready_min_bars\'])}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-Mig{float(spec[\'min_mig_atr\']):.2f}"\n'
        '        f"-D{float(spec[\'min_dev_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
    )

    # params in books
    text = text.replace(
        '                        "ready_min_bars": int(spec["ready_min_bars"]),\n'
        '                        "min_run": int(spec["min_run"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '                        "shelf_band_atr": float(spec["shelf_band_atr"]),\n'
        '                        "min_dev_atr": float(spec["min_dev_atr"]),\n'
        '                        "atr_len": int(spec["atr_len"]),\n',
        '                        "ready_min_bars": int(spec["ready_min_bars"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '                        "min_mig_atr": float(spec["min_mig_atr"]),\n'
        '                        "min_dev_atr": float(spec["min_dev_atr"]),\n'
        '                        "atr_len": int(spec["atr_len"]),\n',
    )

    # Hypothesis / mechanism blurbs
    text = text.replace(
        "Dalton ledge / shelf (edge highs/lows cluster) → DEPART ≥min_dev·ATR → "
        "RECLAIM shelf±band / CONT through shelf",
        "Dalton VA migration (prior-day VA mid → today mid ≥min_mig·ATR) → "
        "FOLLOW accept beyond prior edge / REJECT fade today-edge overshoot",
    )
    text = text.replace(
        "UTC-day Dalton ledge / shelf → DEPART → RECLAIM / CONT",
        "UTC-day Dalton VA migration → FOLLOW / REJECT",
    )
    text = text.replace(
        "Value Area Migration HTF: edge shelf ≥min_run locked; "
        "depart ≥min_dev → within retest_max VaMigFollow±",
        "Value Area Migration HTF: prior VA mid locked; "
        "today mid migrates ≥min_mig → VaMigFollow beyond prior edge / VaMigReject fade",
    )
    text = text.replace(
        "VaMigFollow shelf±0.1·ATR reclaim / VaMigReject through shelf / VaMigBoth;",
        "VaMigFollow accept prior-edge / VaMigReject fade today-edge / VaMigBoth;",
    )
    text = text.replace(
        "≠ BR overlap box; ≠ OTF directional streak; ≠ BST early-tail; ≠ spike-day; ≠ IR prior-mid; ≠ Excess; ≠ DD/TD/NV day-type;",
        "≠ static VAH-VAL reclaim; ≠ ledge shelf; ≠ BR overlap box; ≠ OTF; ≠ BST; ≠ IR; ≠ Excess; ≠ DD/TD/NV day-type;",
    )
    text = text.replace(
        "UTC-day Dalton ledge/shelf (edge cluster ≥min_run) → DEPART → RECLAIM / CONT ",
        "UTC-day Dalton VA migration (prior mid → today mid ≥min_mig) → FOLLOW / REJECT ",
    )
    text = text.replace(
        "(≠ balance-rotation; ≠ initiative-responsive; ≠ excess full-day≥2; ≠ spike-day;",
        "(≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation; ≠ initiative-responsive; ≠ excess; ≠ spike-day;",
    )

    # next_step prose: value-area-migration → composite-profile
    text = text.replace(
        "（value-area-migration-htf；Dalton VA migration／接受遷移；≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（composite-profile-htf；多日複合 VP／複合價值區；≠ value-area-migration／≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL 靜態／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "非 buying-selling-tail／非 one-time-framing／非 balance-rotation／非 ledge-reclaim＝",
        "非 buying-selling-tail／非 one-time-framing／非 balance-rotation／非 ledge-reclaim／非 value-area-migration＝",
    )
    text = text.replace(
        "下一非 ledge-reclaim＝value-area-migration-htf",
        "下一非 value-area-migration＝composite-profile-htf",
    )
    text = text.replace(
        "buying-selling-tail-htf (FAMILY_EXHAUSTED); one-time-framing-htf (PASS_BELOW_0P61); "
        "balance-rotation-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE",
        "buying-selling-tail-htf (FAMILY_EXHAUSTED); one-time-framing-htf (PASS_BELOW_0P61); "
        "balance-rotation-htf (FAMILY_EXHAUSTED); ledge-reclaim-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE",
    )
    text = text.replace(
        "非 one-time-framing／非 balance-rotation／非 ledge-reclaim＝`",
        "非 one-time-framing／非 balance-rotation／非 ledge-reclaim／非 value-area-migration＝`",
    )
    text = text.replace(
        "／非 buying-selling-tail／非 one-time-framing／非 balance-rotation／非 ledge-reclaim＝`",
        "／非 buying-selling-tail／非 one-time-framing／非 balance-rotation／非 ledge-reclaim／非 value-area-migration＝`",
    )
    # Long exclusion chains that still say 非 ledge-reclaim＝`{NEXT...}`
    text = text.replace(
        "／非 balance-rotation／非 ledge-reclaim＝`",
        "／非 balance-rotation／非 ledge-reclaim／非 value-area-migration＝`",
    )

    # Evidence flags
    text = text.replace(
        '"uses_value_area_migration": True,\n'
        '            "not_balance_rotation": True,\n'
        '            "not_one_time_framing": True,\n'
        '            "not_spike_day": True,',
        '"uses_value_area_migration": True,\n'
        '            "not_vah_val_static_reclaim": True,\n'
        '            "not_ledge_reclaim": True,\n'
        '            "not_balance_rotation": True,\n'
        '            "not_one_time_framing": True,\n'
        '            "not_spike_day": True,',
    )

    # Header docstring: add ledge-reclaim to exhausted list
    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / "
        "range-extension / open-drive / open-test-drive / open-rejection-reverse / "
        "open-auction / neutral-day / normal-day / normal-variation / trend-day / "
        "double-distribution / spike-day / initiative-responsive / buying-selling-tail / "
        "one-time-framing / balance-rotation variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / "
        "range-extension / open-drive / open-test-drive / open-rejection-reverse / "
        "open-auction / neutral-day / normal-day / normal-variation / trend-day / "
        "double-distribution / spike-day / initiative-responsive / buying-selling-tail / "
        "one-time-framing / balance-rotation / ledge-reclaim variants",
    )

    # Declared setup line in docstring
    text = text.replace(
        "TF: H1 (TS=48; RT=48; Ready=4; Run=3; band=0.10·ATR; shelf=0.15·ATR; min_dev=0.50·ATR; mode∈{VaMigFollow,VaMigReject,VaMigBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; Run=2; same band/shelf/dev; same modes)",
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; min_mig=0.50·ATR; min_dev=0.50·ATR; bin=0.05·ATR; VA=0.70; mode∈{VaMigFollow,VaMigReject,VaMigBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/mig/dev/bin/VA; same modes)",
    )
    text = text.replace(
        "Setup: Dalton VA migration (prior-day VA mid → today mid ≥min_mig·ATR) → "
        "FOLLOW accept beyond prior edge / REJECT fade today-edge overshoot\n"
        "         (≠ BR overlap box; ≠ OTF streak; ≠ BST early-tail; ≠ IR prior-mid; ≠ Spike late-body fade; ≠ DD/TD/NV day-type)\n"
        "         ≠ balance-rotation; ≠ one-time-framing; ≠ spike-day; ≠ initiative-responsive; ≠ double-distribution; ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "Setup: Dalton VA migration (prior-day VA mid → today mid ≥min_mig·ATR) → "
        "FOLLOW accept beyond prior edge / REJECT fade today-edge overshoot\n"
        "         (≠ static VAH-VAL reclaim; ≠ ledge shelf; ≠ BR box; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type)\n"
        "         ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation; ≠ one-time-framing; ≠ spike-day; ≠ initiative-responsive; ≠ double-distribution; ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )

    # hypothesis min_run remnants
    text = text.replace(
        '                        f"ready_min={spec[\'ready_min_bars\']} "\n'
        '                        f"min_run={spec[\'min_run\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n',
        '                        f"ready_min={spec[\'ready_min_bars\']} "\n'
        '                        f"min_mig={spec[\'min_mig_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n',
    )

    # Print banner
    text = text.replace(
        '        f"band={TOUCH_BAND_ATR} shelf={SHELF_BAND_ATR} '
        'dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1} run_h1={MIN_RUN_H1}",\n',
        '        f"band={TOUCH_BAND_ATR} mig={MIN_MIG_ATR} '
        'dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1} va={VALUE_AREA_FRAC}",\n',
    )

    return text


def transform_run(text: str) -> str:
    repls = [
        ("ledge_reclaim_htf", "value_area_migration_htf"),
        ("Ledge / Shelf Reclaim", "Value Area Migration"),
        ("VaMigFollow / VaMigReject", "VaMigFollow / VaMigReject"),
        ("LedgeRec / LedgeCont", "VaMigFollow / VaMigReject"),
    ]
    for a, b in repls:
        text = text.replace(a, b)
    if "ledge_reclaim_exhausted" not in text:
        text = text.replace(
            '                "balance_rotation_exhausted": summary.get("balance_rotation_exhausted"),\n',
            '                "balance_rotation_exhausted": summary.get("balance_rotation_exhausted"),\n'
            '                "ledge_reclaim_exhausted": summary.get("ledge_reclaim_exhausted"),\n',
        )
    return text


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    dst = transform(src)
    DST.write_text(dst, encoding="utf-8")
    run_src = RUN_SRC.read_text(encoding="utf-8")
    RUN_DST.write_text(transform_run(run_src), encoding="utf-8")
    print(f"wrote {DST}")
    print(f"wrote {RUN_DST}")


if __name__ == "__main__":
    main()
