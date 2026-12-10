"""One-shot: generate one_time_framing_htf_v1.py + runner from BST templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "buying_selling_tail_htf_v1.py"
DST = REPO / "lib" / "a6research" / "one_time_framing_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_buying_selling_tail_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_one_time_framing_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("buying_selling_tail_htf", "one_time_framing_htf"),
        ("buying-selling-tail-htf", "one-time-framing-htf"),
        ("BUYING_SELLING_TAIL_HTF", "ONE_TIME_FRAMING_HTF"),
        ("BuyingSellingTail", "OneTimeFraming"),
        ("Buying/Selling Tail", "One-Time Framing"),
        ("buying/selling tail", "one-time framing"),
        ("Tail WITH", "OTF WITH"),
        ("early-tail WITH", "OTF BREAK fade"),
        ("BSTHTF", "OTFHTF"),
        ("TailBoth", "OtfBoth"),
        ("TailBuy", "OtfWith"),
        ("TailSell", "OtfBreak"),
        ("THICK_EDGE_BUYING_SELLING_TAIL", "THICK_EDGE_ONE_TIME_FRAMING"),
        ("thick_edge_buying_selling_tail", "thick_edge_one_time_framing"),
        ("uses_buying_selling_tail_early", "uses_one_time_framing_streak"),
        ("buying_selling_tail_early", "one_time_framing_streak"),
        ("assert_buying_selling_tail_htf_geometry", "assert_one_time_framing_htf_geometry"),
        ("register_buying_selling_tail_htf_runners", "register_one_time_framing_htf_runners"),
        ("H-BSTHTF-", "H-OTFHTF-"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT after OTF → balance-rotation (Dalton two-time / overlap balance)
    text = text.replace(
        'NEXT_FAMILY = "one-time-framing-htf"',
        'NEXT_FAMILY = "balance-rotation-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "one-time-framing-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "balance-rotation-htf"',
    )

    # Mark BST exhausted
    if "BUYING_SELLING_TAIL_EXHAUSTED" not in text:
        text = text.replace(
            "INITIATIVE_RESPONSIVE_EXHAUSTED = True\n",
            "INITIATIVE_RESPONSIVE_EXHAUSTED = True\n"
            "BUYING_SELLING_TAIL_EXHAUSTED = True\n",
        )
    if '"buying_selling_tail_exhausted"' not in text:
        text = text.replace(
            '"initiative_responsive_exhausted": INITIATIVE_RESPONSIVE_EXHAUSTED,',
            '"initiative_responsive_exhausted": INITIATIVE_RESPONSIVE_EXHAUSTED,\n'
            '        "buying_selling_tail_exhausted": BUYING_SELLING_TAIL_EXHAUSTED,',
        )
        text = text.replace(
            '"initiative_responsive_exhausted_honored": INITIATIVE_RESPONSIVE_EXHAUSTED,',
            '"initiative_responsive_exhausted_honored": INITIATIVE_RESPONSIVE_EXHAUSTED,\n'
            '            "buying_selling_tail_exhausted_honored": BUYING_SELLING_TAIL_EXHAUSTED,',
        )

    # Import block → OTF knobs
    text = text.replace(
        "from a6research.one_time_framing_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_LEAVE_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    BIN_WIDTH_ATR,\n"
        "    MIN_TAIL_BINS,\n"
        "    FORM_WINDOW_H1,\n"
        "    FORM_WINDOW_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_one_time_framing_htf_geometry,\n"
        "    register_one_time_framing_htf_runners,\n"
        ")",
        "from a6research.one_time_framing_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    MIN_RUN_H1,\n"
        "    MIN_RUN_H4,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_one_time_framing_htf_geometry,\n"
        "    register_one_time_framing_htf_runners,\n"
        ")",
    )

    # TF_SPECS
    text = text.replace(
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "form_window_bars": FORM_WINDOW_H1,\n'
        '        "min_leave_atr": MIN_LEAVE_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "min_tail_bins": MIN_TAIL_BINS,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n'
        '        "minutes": 240,\n'
        '        "min_children": 8,\n'
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "form_window_bars": FORM_WINDOW_H4,\n'
        '        "min_leave_atr": MIN_LEAVE_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "min_tail_bins": MIN_TAIL_BINS,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "ready_min_bars": READY_MIN_H1,\n'
        '        "min_run": MIN_RUN_H1,\n'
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
        '        "min_run": MIN_RUN_H4,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
    )

    # SPECS build loop
    text = text.replace(
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "form_window_bars": int(_tf["form_window_bars"]),\n'
        '                "min_leave_atr": float(_tf["min_leave_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
        '                "min_tail_bins": int(_tf["min_tail_bins"]),\n',
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "ready_min_bars": int(_tf["ready_min_bars"]),\n'
        '                "min_run": int(_tf["min_run"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n',
    )

    # cell_id
    text = text.replace(
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-FW{int(spec[\'form_window_bars\'])}"\n'
        '        f"-L{float(spec[\'min_leave_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-Bin{float(spec[\'bin_width_atr\']):.2f}"\n'
        '        f"-T{int(spec[\'min_tail_bins\'])}"\n',
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-Ready{int(spec[\'ready_min_bars\'])}"\n'
        '        f"-Run{int(spec[\'min_run\'])}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n',
    )

    # book params
    text = text.replace(
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "form_window_bars": int(spec["form_window_bars"]),\n'
        '                        "min_leave_atr": float(spec["min_leave_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '                        "bin_width_atr": float(spec["bin_width_atr"]),\n'
        '                        "min_tail_bins": int(spec["min_tail_bins"]),\n',
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "ready_min_bars": int(spec["ready_min_bars"]),\n'
        '                        "min_run": int(spec["min_run"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
    )
    text = text.replace(
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"form_window={spec[\'form_window_bars\']} "\n'
        '                        f"min_leave={spec[\'min_leave_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n'
        '                        f"bin={spec[\'bin_width_atr\']} "\n'
        '                        f"min_tail={spec[\'min_tail_bins\']} "\n',
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"ready_min={spec[\'ready_min_bars\']} "\n'
        '                        f"min_run={spec[\'min_run\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n',
    )

    # Docstring / mechanism blurbs
    text = text.replace(
        "early UTC-day FORM_WINDOW TPO buying/selling tail lock → leave ≥min_leave →\n"
        "      WITH retest (buy-tail→long / sell-tail→short; ≠ excess full-day ≥2).",
        "consecutive same-day OTF streak ≥min_run → arm ref_mid →\n"
        "      WITH mid±band retest / BREAK fade on framing failure.",
    )
    text = text.replace(
        "Setup: early FORM_WINDOW TPO extreme singles (MIN_TAIL=1) → leave ≥min_leave → WITH retest of locked tail mid\n"
        "         (≠ Spike late-body fade; ≠ IR prior-mid activity; ≠ Excess full-day ≥2 reclaim; ≠ DD/TD/NV day-type)",
        "Setup: consecutive OTF (HH+HL / LH+LL) streak ≥min_run → WITH mid retest / BREAK fade\n"
        "         (≠ BST early-tail; ≠ IR prior-mid; ≠ Spike late-body fade; ≠ DD/TD/NV day-type)",
    )
    text = text.replace(
        "非 buying-selling-tail",
        "非 one-time-framing",
    )
    text = text.replace(
        "非 buying-selling-tail＝",
        "非 one-time-framing＝",
    )
    # Exhausted list mentions BST
    if "buying-selling-tail-htf (FAMILY_EXHAUSTED)" not in text:
        text = text.replace(
            "initiative-responsive-htf (FAMILY_EXHAUSTED)",
            "initiative-responsive-htf (FAMILY_EXHAUSTED); buying-selling-tail-htf (FAMILY_EXHAUSTED)",
        )

    # Fix remaining BST-specific scope / print strings that used form_window knobs
    text = text.replace(
        '        "form_window_bars_h1": FORM_WINDOW_H1,\n'
        '        "form_window_bars_h4": FORM_WINDOW_H4,\n',
        '        "ready_min_bars_h1": READY_MIN_H1,\n'
        '        "ready_min_bars_h4": READY_MIN_H4,\n'
        '        "min_run_h1": MIN_RUN_H1,\n'
        '        "min_run_h4": MIN_RUN_H4,\n',
    )
    text = text.replace(
        '            "Buying/Selling Tail HTF: early FORM_WINDOW TPO extreme singles (MIN_TAIL=1) locked; "',
        '            "One-Time Framing HTF: consecutive OTF streak ≥min_run locked; "',
    )
    # After rename the string may already be OTF named incorrectly — handle both
    text = text.replace(
        '            "One-Time Framing HTF: early FORM_WINDOW TPO extreme singles (MIN_TAIL=1) locked; "\n'
        '            f"leave≥{MIN_LEAVE_ATR}·ATR on WITH side then "\n'
        '            f"within retest_max touch of mid±{TOUCH_BAND_ATR}·ATR → OtfWith long / OtfBreak short / OtfBoth nearest; "',
        '            "One-Time Framing HTF: consecutive OTF streak ≥min_run locked; "\n'
        '            f"within retest_max → OtfWith mid±{TOUCH_BAND_ATR}·ATR WITH / OtfBreak fade on fail / OtfBoth; "',
    )
    # Common leftover BST leave string after partial rename
    text = text.replace(
        '            "One-Time Framing HTF: early FORM_WINDOW TPO extreme singles (MIN_TAIL=1) locked; "\n'
        "            f\"leave≥{MIN_LEAVE_ATR}·ATR on WITH side then \"\n"
        '            f"within retest_max touch of mid±{TOUCH_BAND_ATR}·ATR → OtfWith long / OtfBreak short / OtfBoth nearest; "',
        '            "One-Time Framing HTF: consecutive OTF streak ≥min_run locked; "\n'
        '            f"within retest_max → OtfWith mid±{TOUCH_BAND_ATR}·ATR WITH / OtfBreak fade on fail / OtfBoth; "',
    )

    # need bars formula
    text = text.replace(
        "need = int(spec[\"atr_len\"]) + int(spec[\"retest_max\"]) + int(spec[\"form_window_bars\"]) + 16",
        "need = int(spec[\"atr_len\"]) + int(spec[\"retest_max\"]) + int(spec[\"ready_min_bars\"]) + int(spec[\"min_run\"]) + 16",
    )

    # scope/result field leftovers
    for old, new in [
        ('"form_window_bars": int(spec["form_window_bars"])', '"ready_min_bars": int(spec["ready_min_bars"])'),
        ('"min_leave_atr": float(spec["min_leave_atr"])', '"min_run": int(spec["min_run"])'),
        ('"bin_width_atr": float(spec["bin_width_atr"])', '"touch_band_atr": float(spec["touch_band_atr"])'),
        ('"min_tail_bins": int(spec["min_tail_bins"])', '"min_run": int(spec["min_run"])'),
        ('"form_window_bars": int(row.get("form_window_bars") or 0)', '"ready_min_bars": int(row.get("ready_min_bars") or 0)'),
        ('"min_leave_atr": row.get("min_leave_atr")', '"min_run": row.get("min_run")'),
        ('"bin_width_atr": row.get("bin_width_atr")', '"touch_band_atr": row.get("touch_band_atr")'),
        ('"min_tail_bins": row.get("min_tail_bins")', '"min_run": row.get("min_run")'),
        ('"form_window_bars": r.get("form_window_bars")', '"ready_min_bars": r.get("ready_min_bars")'),
        ('"min_leave_atr": r.get("min_leave_atr")', '"min_run": r.get("min_run")'),
        ('"bin_width_atr": r.get("bin_width_atr")', '"touch_band_atr": r.get("touch_band_atr")'),
        ('"min_tail_bins": r.get("min_tail_bins")', '"min_run": r.get("min_run")'),
    ]:
        text = text.replace(old, new)

    # banner leave/fw print
    text = text.replace(
        '        f"leave={MIN_LEAVE_ATR} band={TOUCH_BAND_ATR} fw_h1={FORM_WINDOW_H1} tail={MIN_TAIL_BINS}"',
        '        f"band={TOUCH_BAND_ATR} ready_h1={READY_MIN_H1} run_h1={MIN_RUN_H1}"',
    )

    # next-step Chinese strings still saying 非 buying-selling-tail after family rename of NEXT
    text = text.replace(
        "非 one-time-framing＝",
        "非 one-time-framing＝",
    )
    # Fix next_family prose: after rename NEXT points to balance-rotation; prose should exclude OTF
    text = text.replace(
        "非 spike-day／非 one-time-framing＝",
        "非 spike-day／非 buying-selling-tail／非 one-time-framing＝",
    )
    # Ensure Chinese next lines mention BST exhausted exclusion + OTF self
    text = text.replace(
        "非 initiative-responsive／非 buying-selling-tail＝`",
        "非 initiative-responsive／非 buying-selling-tail／非 one-time-framing＝`",
    )
    # After earlier replace the path may already have 非 one-time-framing＝ for NEXT which is wrong for self-exclusion in fail text
    # The fail text originally ended with 非 buying-selling-tail＝`{NEXT...}` which became 非 one-time-framing＝ — good for excluding self when pointing to balance-rotation.
    # Also add BST to the long exclusion chain if missing:
    if "非 buying-selling-tail／非 one-time-framing" not in text and "非 one-time-framing＝`" in text:
        text = text.replace(
            "非 spike-day／非 one-time-framing＝`",
            "非 spike-day／非 buying-selling-tail／非 one-time-framing＝`",
        )
        text = text.replace(
            "非 initiative-responsive／非 one-time-framing＝`",
            "非 initiative-responsive／非 buying-selling-tail／非 one-time-framing＝`",
        )

    # UTC-day description leftovers
    text = text.replace(
        "UTC-day early Buying/Selling Tail (FORM_WINDOW TPO MIN_TAIL=1) → leave WITH retest ",
        "UTC-day Dalton One-Time Framing (OTF streak ≥min_run) → WITH mid / BREAK fade ",
    )
    text = text.replace(
        "UTC-day early One-Time Framing (FORM_WINDOW TPO MIN_TAIL=1) → leave WITH retest ",
        "UTC-day Dalton One-Time Framing (OTF streak ≥min_run) → WITH mid / BREAK fade ",
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("buying_selling_tail_htf", "one_time_framing_htf")
    text = text.replace(
        "UTC-day Dalton early Buying/Selling Tail (early TPO WITH leave/retest)",
        "UTC-day Dalton One-Time Framing (OTF WITH / BREAK)",
    )
    if "buying_selling_tail_exhausted" not in text:
        text = text.replace(
            '"initiative_responsive_exhausted": summary.get("initiative_responsive_exhausted"),',
            '"initiative_responsive_exhausted": summary.get("initiative_responsive_exhausted"),\n'
            '                "buying_selling_tail_exhausted": summary.get("buying_selling_tail_exhausted"),',
        )
    return text


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    DST.write_text(transform(raw), encoding="utf-8")
    run_raw = RUN_SRC.read_text(encoding="utf-8")
    RUN_DST.write_text(transform_runner(run_raw), encoding="utf-8")
    print(f"wrote {DST}")
    print(f"wrote {RUN_DST}")


if __name__ == "__main__":
    main()
