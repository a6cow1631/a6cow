"""One-shot: generate ledge_reclaim_htf_v1.py + runner from balance-rotation templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "balance_rotation_htf_v1.py"
DST = REPO / "lib" / "a6research" / "ledge_reclaim_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_balance_rotation_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_ledge_reclaim_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("balance_rotation_htf", "ledge_reclaim_htf"),
        ("balance-rotation-htf", "ledge-reclaim-htf"),
        ("BALANCE_ROTATION_HTF", "LEDGE_RECLAIM_HTF"),
        ("BalanceRotation", "LedgeReclaim"),
        ("Balance / Two-Time Framing", "Ledge / Shelf Reclaim"),
        ("balance / two-time framing", "ledge / shelf reclaim"),
        ("BalFade", "LedgeRec"),
        ("BalBreak", "LedgeCont"),
        ("BalBoth", "LedgeBoth"),
        ("BALROTHTF", "LEDGERECLHTF"),
        ("THICK_EDGE_BALANCE_ROTATION", "THICK_EDGE_LEDGE_RECLAIM"),
        ("thick_edge_balance_rotation", "thick_edge_ledge_reclaim"),
        ("uses_balance_rotation_overlap", "uses_ledge_shelf_reclaim"),
        ("balance_rotation_overlap", "ledge_shelf_reclaim"),
        ("assert_balance_rotation_htf_geometry", "assert_ledge_reclaim_htf_geometry"),
        ("register_balance_rotation_htf_runners", "register_ledge_reclaim_htf_runners"),
        ("utc_day_balance_rotation_fade_or_break", "utc_day_ledge_reclaim_or_cont"),
        ("H-BALROTHTF-", "H-LEDGERECLHTF-"),
        ("THICK_EDGE_BALROTHTF", "THICK_EDGE_LEDGERECLHTF"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT after ledge-reclaim → value-area-migration
    text = text.replace(
        'NEXT_FAMILY = "ledge-reclaim-htf"',
        'NEXT_FAMILY = "value-area-migration-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "ledge-reclaim-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "value-area-migration-htf"',
    )

    # Mark balance-rotation as exhausted
    if "BALANCE_ROTATION_EXHAUSTED" not in text:
        text = text.replace(
            "ONE_TIME_FRAMING_PASS_BELOW = True\n",
            "ONE_TIME_FRAMING_PASS_BELOW = True\n"
            "BALANCE_ROTATION_EXHAUSTED = True\n",
        )
    if '"balance_rotation_exhausted"' not in text:
        text = text.replace(
            '"one_time_framing_pass_below": ONE_TIME_FRAMING_PASS_BELOW,',
            '"one_time_framing_pass_below": ONE_TIME_FRAMING_PASS_BELOW,\n'
            '        "balance_rotation_exhausted": BALANCE_ROTATION_EXHAUSTED,',
        )
        text = text.replace(
            '"one_time_framing_pass_below_honored": ONE_TIME_FRAMING_PASS_BELOW,',
            '"one_time_framing_pass_below_honored": ONE_TIME_FRAMING_PASS_BELOW,\n'
            '            "balance_rotation_exhausted_honored": BALANCE_ROTATION_EXHAUSTED,',
        )

    # Import constants from strats (add SHELF/MIN_DEV)
    text = text.replace(
        "from a6research.ledge_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    MIN_RUN_H1,\n"
        "    MIN_RUN_H4,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_ledge_reclaim_htf_geometry,\n"
        "    register_ledge_reclaim_htf_runners,\n"
        ")",
        "from a6research.ledge_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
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
        "    assert_ledge_reclaim_htf_geometry,\n"
        "    register_ledge_reclaim_htf_runners,\n"
        ")",
    )

    # TF_SPECS: add shelf_band / min_dev
    text = text.replace(
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "shelf_band_atr": SHELF_BAND_ATR,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
    )
    # Second TF block (H4) — after first replace, H4 still has only touch_band
    # Replace the remaining H4 touch_band without shelf
    text = text.replace(
        '        "min_run": MIN_RUN_H4,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]\n",
        '        "min_run": MIN_RUN_H4,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "shelf_band_atr": SHELF_BAND_ATR,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]\n",
    )

    # _SPECS_BUILD append fields
    text = text.replace(
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "shelf_band_atr": float(_tf["shelf_band_atr"]),\n'
        '                "min_dev_atr": float(_tf["min_dev_atr"]),\n'
        '                "mode_name": str(_mode),\n',
    )

    # cell_id
    text = text.replace(
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-Sh{float(spec[\'shelf_band_atr\']):.2f}"\n'
        '        f"-D{float(spec[\'min_dev_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
    )

    # params in books
    text = text.replace(
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '                        "atr_len": int(spec["atr_len"]),\n',
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '                        "shelf_band_atr": float(spec["shelf_band_atr"]),\n'
        '                        "min_dev_atr": float(spec["min_dev_atr"]),\n'
        '                        "atr_len": int(spec["atr_len"]),\n',
    )

    # Mechanism blurbs
    text = text.replace(
        "consecutive ledge / shelf reclaim overlap streak ≥min_run → "
        "FADE extremes toward mid / BREAK beyond locked box",
        "Dalton ledge / shelf (edge highs/lows cluster) → DEPART ≥min_dev·ATR → "
        "RECLAIM shelf±band / CONT through shelf",
    )
    text = text.replace(
        "consecutive balance / two-time-framing overlap streak ≥min_run → "
        "FADE extremes toward mid / BREAK beyond locked box",
        "Dalton ledge / shelf (edge highs/lows cluster) → DEPART ≥min_dev·ATR → "
        "RECLAIM shelf±band / CONT through shelf",
    )
    text = text.replace(
        "UTC-day Dalton Ledge / Shelf Reclaim (overlap streak ≥min_run) → "
        "FADE extremes / BREAK box",
        "UTC-day Dalton ledge / shelf → DEPART → RECLAIM / CONT",
    )
    text = text.replace(
        "Market Profile Ledge / Shelf Reclaim HTF",
        "Market Profile Ledge / Shelf Reclaim HTF",
    )
    text = text.replace(
        "Ledge Reclaim HTF: consecutive overlap streak ≥min_run locked; "
        "within retest_max → LedgeRec extreme±",
        "Ledge Reclaim HTF: edge shelf ≥min_run locked; "
        "depart ≥min_dev → within retest_max LedgeRec±",
    )
    text = text.replace(
        "LedgeRec extreme±0.1·ATR toward mid / LedgeCont beyond box / LedgeBoth;",
        "LedgeRec shelf±0.1·ATR reclaim / LedgeCont through shelf / LedgeBoth;",
    )
    text = text.replace(
        "≠ OTF directional streak; ≠ BST early-tail; ≠ spike-day; ≠ IR prior-mid; ≠ Excess; ≠ DD/TD/NV day-type;",
        "≠ BR overlap box; ≠ OTF directional streak; ≠ BST early-tail; ≠ spike-day; ≠ IR prior-mid; ≠ Excess; ≠ DD/TD/NV day-type;",
    )

    # Hypothesis template remnants
    text = text.replace(
        "UTC-day Dalton Ledge / Shelf Reclaim (OTF streak ≥min_run) → WITH mid / BREAK fade ",
        "UTC-day Dalton ledge/shelf (edge cluster ≥min_run) → DEPART → RECLAIM / CONT ",
    )
    text = text.replace(
        "(≠ initiative-responsive; ≠ excess full-day≥2; ≠ spike-day;",
        "(≠ balance-rotation; ≠ initiative-responsive; ≠ excess full-day≥2; ≠ spike-day;",
    )

    # next_step prose: ledge → value-area-migration
    text = text.replace(
        "（ledge-reclaim-htf；Dalton ledge／shelf reclaim；≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（value-area-migration-htf；Dalton VA migration／接受遷移；≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "非 buying-selling-tail／非 one-time-framing／非 balance-rotation＝",
        "非 buying-selling-tail／非 one-time-framing／非 balance-rotation／非 ledge-reclaim＝",
    )
    text = text.replace(
        "下一非 balance-rotation＝ledge-reclaim-htf",
        "下一非 ledge-reclaim＝value-area-migration-htf",
    )
    text = text.replace(
        "buying-selling-tail-htf (FAMILY_EXHAUSTED); one-time-framing-htf (PASS_BELOW_0P61); MP_DAYTYPE_PAUSE",
        "buying-selling-tail-htf (FAMILY_EXHAUSTED); one-time-framing-htf (PASS_BELOW_0P61); "
        "balance-rotation-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE",
    )
    text = text.replace(
        "非 one-time-framing／非 balance-rotation＝`",
        "非 one-time-framing／非 balance-rotation／非 ledge-reclaim＝`",
    )
    # Fix long exclusion chains that still say 非 balance-rotation＝`{NEXT...}`
    text = text.replace(
        "／非 buying-selling-tail／非 one-time-framing／非 balance-rotation＝`",
        "／非 buying-selling-tail／非 one-time-framing／非 balance-rotation／非 ledge-reclaim＝`",
    )

    # Evidence flags
    text = text.replace(
        '"uses_ledge_shelf_reclaim": True,\n'
        '            "not_one_time_framing": True,\n'
        '            "not_spike_day": True,',
        '"uses_ledge_shelf_reclaim": True,\n'
        '            "not_balance_rotation": True,\n'
        '            "not_one_time_framing": True,\n'
        '            "not_spike_day": True,',
    )

    # Print banner extras
    text = text.replace(
        '        f"band={TOUCH_BAND_ATR} ready_h1={READY_MIN_H1} run_h1={MIN_RUN_H1}",\n',
        '        f"band={TOUCH_BAND_ATR} shelf={SHELF_BAND_ATR} dev={MIN_DEV_ATR} '
        f'ready_h1={{READY_MIN_H1}} run_h1={{MIN_RUN_H1}}",\n',
    )
    # The above may have broken f-string — fix carefully below after write if needed

    # Header docstring: add balance-rotation to exhausted list
    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / "
        "range-extension / open-drive / open-test-drive / open-rejection-reverse / "
        "open-auction / neutral-day / normal-day / normal-variation / trend-day / "
        "double-distribution / spike-day / initiative-responsive / buying-selling-tail variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / "
        "range-extension / open-drive / open-test-drive / open-rejection-reverse / "
        "open-auction / neutral-day / normal-day / normal-variation / trend-day / "
        "double-distribution / spike-day / initiative-responsive / buying-selling-tail / "
        "one-time-framing / balance-rotation variants",
    )

    return text


def transform_run(text: str) -> str:
    repls = [
        ("balance_rotation_htf", "ledge_reclaim_htf"),
        ("Ledge / Shelf Reclaim", "Ledge / Shelf Reclaim"),
        ("Balance / Two-Time Framing", "Ledge / Shelf Reclaim"),
        ("LedgeRec / LedgeCont", "LedgeRec / LedgeCont"),
        ("BalFade / BalBreak", "LedgeRec / LedgeCont"),
    ]
    for a, b in repls:
        text = text.replace(a, b)
    if "balance_rotation_exhausted" not in text:
        text = text.replace(
            '                "one_time_framing_pass_below": summary.get("one_time_framing_pass_below"),\n',
            '                "one_time_framing_pass_below": summary.get("one_time_framing_pass_below"),\n'
            '                "balance_rotation_exhausted": summary.get("balance_rotation_exhausted"),\n',
        )
    return text


def patch_print_banner(text: str) -> str:
    """Fix possibly-broken f-string in print banner."""
    bad = (
        '        f"band={TOUCH_BAND_ATR} shelf={SHELF_BAND_ATR} dev={MIN_DEV_ATR} '
        "ready_h1={READY_MIN_H1} run_h1={MIN_RUN_H1}\",\n"
    )
    # If generator left a mixed quote mess, rewrite the whole print block line
    lines = text.splitlines(keepends=True)
    out = []
    for line in lines:
        if "shelf=" in line and "dev=" in line and "ready_h1" in line:
            out.append(
                '        f"band={TOUCH_BAND_ATR} shelf={SHELF_BAND_ATR} '
                'dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1} run_h1={MIN_RUN_H1}",\n'
            )
        else:
            out.append(line)
    return "".join(out)


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    dst = patch_print_banner(transform(src))
    DST.write_text(dst, encoding="utf-8")
    run_src = RUN_SRC.read_text(encoding="utf-8")
    RUN_DST.write_text(transform_run(run_src), encoding="utf-8")
    print(f"wrote {DST}")
    print(f"wrote {RUN_DST}")


if __name__ == "__main__":
    main()
