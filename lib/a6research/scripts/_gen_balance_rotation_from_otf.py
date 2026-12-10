"""One-shot: generate balance_rotation_htf_v1.py + runner from OTF templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "one_time_framing_htf_v1.py"
DST = REPO / "lib" / "a6research" / "balance_rotation_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_one_time_framing_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_balance_rotation_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("one_time_framing_htf", "balance_rotation_htf"),
        ("one-time-framing-htf", "balance-rotation-htf"),
        ("ONE_TIME_FRAMING_HTF", "BALANCE_ROTATION_HTF"),
        ("OneTimeFraming", "BalanceRotation"),
        ("One-Time Framing", "Balance / Two-Time Framing"),
        ("one-time framing", "balance / two-time framing"),
        ("OTF WITH", "BalFade"),
        ("OTF BREAK fade", "BalBreak"),
        ("OTFHTF", "BALROTHTF"),
        ("OtfBoth", "BalBoth"),
        ("OtfWith", "BalFade"),
        ("OtfBreak", "BalBreak"),
        ("THICK_EDGE_ONE_TIME_FRAMING", "THICK_EDGE_BALANCE_ROTATION"),
        ("thick_edge_one_time_framing", "thick_edge_balance_rotation"),
        ("uses_one_time_framing_streak", "uses_balance_rotation_overlap"),
        ("one_time_framing_streak", "balance_rotation_overlap"),
        ("assert_one_time_framing_htf_geometry", "assert_balance_rotation_htf_geometry"),
        ("register_one_time_framing_htf_runners", "register_balance_rotation_htf_runners"),
        ("H-OTFHTF-", "H-BALROTHTF-"),
        ("utc_day_one_time_framing_with_or_break", "utc_day_balance_rotation_fade_or_break"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT after balance-rotation → ledge-reclaim
    text = text.replace(
        'NEXT_FAMILY = "balance-rotation-htf"',
        'NEXT_FAMILY = "ledge-reclaim-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "balance-rotation-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "ledge-reclaim-htf"',
    )

    # Mark OTF as PASS_BELOW (not exhausted — keep as pass_below flag)
    if "ONE_TIME_FRAMING_PASS_BELOW" not in text:
        text = text.replace(
            "BUYING_SELLING_TAIL_EXHAUSTED = True\n",
            "BUYING_SELLING_TAIL_EXHAUSTED = True\n"
            "ONE_TIME_FRAMING_PASS_BELOW = True\n",
        )
    if '"one_time_framing_pass_below"' not in text:
        text = text.replace(
            '"buying_selling_tail_exhausted": BUYING_SELLING_TAIL_EXHAUSTED,',
            '"buying_selling_tail_exhausted": BUYING_SELLING_TAIL_EXHAUSTED,\n'
            '        "one_time_framing_pass_below": ONE_TIME_FRAMING_PASS_BELOW,',
        )
        text = text.replace(
            '"buying_selling_tail_exhausted_honored": BUYING_SELLING_TAIL_EXHAUSTED,',
            '"buying_selling_tail_exhausted_honored": BUYING_SELLING_TAIL_EXHAUSTED,\n'
            '            "one_time_framing_pass_below_honored": ONE_TIME_FRAMING_PASS_BELOW,',
        )

    # Mechanism blurbs
    text = text.replace(
        "consecutive OTF (HH+HL / LH+LL) streak ≥min_run → WITH mid retest / BREAK fade",
        "consecutive balance / two-time-framing overlap streak ≥min_run → "
        "FADE extremes toward mid / BREAK beyond locked box",
    )
    text = text.replace(
        "UTC-day Dalton One-Time Framing (OTF streak ≥min_run) → WITH mid / BREAK fade",
        "UTC-day Dalton Balance / Two-Time Framing (overlap streak ≥min_run) → "
        "FADE extremes / BREAK box",
    )
    text = text.replace(
        "Market Profile One-Time Framing HTF",
        "Market Profile Balance / Two-Time Framing HTF",
    )
    text = text.replace(
        "One-Time Framing HTF: consecutive OTF streak ≥min_run locked; "
        f"within retest_max → OtfWith mid±",
        "Balance Rotation HTF: consecutive overlap streak ≥min_run locked; "
        "within retest_max → BalFade extreme±",
    )
    # Fix partial if above didn't match due to f-string already expanded in source
    text = text.replace(
        "One-Time Framing HTF: consecutive OTF streak ≥min_run locked;",
        "Balance Rotation HTF: consecutive overlap streak ≥min_run locked;",
    )
    text = text.replace(
        "OtfWith mid±0.1·ATR WITH / OtfBreak fade on fail / OtfBoth;",
        "BalFade extreme±0.1·ATR toward mid / BalBreak beyond box / BalBoth;",
    )
    text = text.replace(
        "mode∈{OtfWith,OtfBreak,OtfBoth}",
        "mode∈{BalFade,BalBreak,BalBoth}",
    )
    text = text.replace(
        "≠ BST early-tail; ≠ spike-day (late body-spike FADE); ≠ IR prior-mid; ≠ Excess full-day ≥2; ≠ DD/TD/NV day-type;",
        "≠ OTF directional streak; ≠ BST early-tail; ≠ spike-day; ≠ IR prior-mid; ≠ Excess; ≠ DD/TD/NV day-type;",
    )

    # next_step prose: balance-rotation → ledge-reclaim
    text = text.replace(
        "（balance-rotation-htf；Dalton 兩次框架／平衡旋轉；≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（ledge-reclaim-htf；Dalton ledge／shelf reclaim；≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "非 buying-selling-tail／非 one-time-framing＝",
        "非 buying-selling-tail／非 one-time-framing／非 balance-rotation＝",
    )
    text = text.replace(
        "下一非 one-time-framing＝one-time-framing-htf",
        "下一非 balance-rotation＝ledge-reclaim-htf",
    )
    text = text.replace(
        "buying-selling-tail-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE",
        "buying-selling-tail-htf (FAMILY_EXHAUSTED); one-time-framing-htf (PASS_BELOW_0P61); MP_DAYTYPE_PAUSE",
    )

    # Fix remnant "uses_balance" / not_one_time flags
    text = text.replace(
        '"uses_balance_rotation_overlap": True,\n'
        '            "not_spike_day": True,',
        '"uses_balance_rotation_overlap": True,\n'
        '            "not_one_time_framing": True,\n'
        '            "not_spike_day": True,',
    )
    # entry_rule already replaced via utc_day string
    return text


def transform_run(text: str) -> str:
    repls = [
        ("one_time_framing_htf", "balance_rotation_htf"),
        ("One-Time Framing", "Balance / Two-Time Framing"),
        ("OTF WITH / BREAK", "BalFade / BalBreak"),
        ("buying_selling_tail_exhausted", "buying_selling_tail_exhausted"),
    ]
    for a, b in repls:
        text = text.replace(a, b)
    # Add one_time_framing_pass_below to CLI dump
    if "one_time_framing_pass_below" not in text:
        text = text.replace(
            '                "buying_selling_tail_exhausted": summary.get("buying_selling_tail_exhausted"),\n',
            '                "buying_selling_tail_exhausted": summary.get("buying_selling_tail_exhausted"),\n'
            '                "one_time_framing_pass_below": summary.get("one_time_framing_pass_below"),\n',
        )
    return text


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    DST.write_text(transform(src), encoding="utf-8")
    run_src = RUN_SRC.read_text(encoding="utf-8")
    RUN_DST.write_text(transform_run(run_src), encoding="utf-8")
    print(f"wrote {DST}")
    print(f"wrote {RUN_DST}")


if __name__ == "__main__":
    main()
