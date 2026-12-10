"""One-shot: generate open_auction_htf_v1.py + runner from open-rejection-reverse templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "open_rejection_reverse_htf_v1.py"
DST = REPO / "lib" / "a6research" / "open_auction_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_open_rejection_reverse_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_open_auction_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("open_rejection_reverse_htf", "open_auction_htf"),
        ("open-rejection-reverse-htf", "open-auction-htf"),
        ("OPEN_REJECTION_REVERSE_HTF", "OPEN_AUCTION_HTF"),
        ("OpenRejectionReverse", "OpenAuction"),
        ("ORRHTF", "OAHTF"),
        ("OrrBoth", "OaBoth"),
        ("OrrLong", "OaLong"),
        ("OrrShort", "OaShort"),
        ("THICK_EDGE_ORRHTF", "THICK_EDGE_OAHTF"),
        ("THICK_EDGE_OPEN_REJECTION_REVERSE", "THICK_EDGE_OPEN_AUCTION"),
        ("thick_edge_open_rejection_reverse", "thick_edge_open_auction"),
        ("uses_open_rejection_reverse_continuation", "uses_open_auction_fade"),
        ("open_rejection_reverse_continuation", "open_auction_fade"),
        ("MIN_AWAY_ATR", "MIN_SIDE_ATR"),
        ("MIN_THRU_ATR", "MIN_SIDE_ATR"),  # removed later carefully
        ("min_away_atr", "min_side_atr"),
        ("min_thru_atr", "min_side_atr"),
        ("min_away", "min_side"),
        ("min_thru", "min_side"),
        ("assert_open_rejection_reverse_htf_geometry", "assert_open_auction_htf_geometry"),
        ("register_open_rejection_reverse_htf_runners", "register_open_auction_htf_runners"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT family after open-auction → neutral-day
    text = text.replace(
        'NEXT_FAMILY = "open-auction-htf"',
        'NEXT_FAMILY = "neutral-day-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "open-auction-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "neutral-day-htf"',
    )

    # Mark open-rejection-reverse exhausted
    if "OPEN_REJECTION_REVERSE_EXHAUSTED" not in text:
        text = text.replace(
            "OPEN_TEST_DRIVE_EXHAUSTED = True\n",
            "OPEN_TEST_DRIVE_EXHAUSTED = True\n"
            "OPEN_REJECTION_REVERSE_EXHAUSTED = True\n",
        )
    if '"open_rejection_reverse_exhausted"' not in text:
        text = text.replace(
            '"open_test_drive_exhausted": OPEN_TEST_DRIVE_EXHAUSTED,',
            '"open_test_drive_exhausted": OPEN_TEST_DRIVE_EXHAUSTED,\n'
            '        "open_rejection_reverse_exhausted": OPEN_REJECTION_REVERSE_EXHAUSTED,',
        )
        text = text.replace(
            '"open_test_drive_exhausted_honored": OPEN_TEST_DRIVE_EXHAUSTED,',
            '"open_test_drive_exhausted_honored": OPEN_TEST_DRIVE_EXHAUSTED,\n'
            '            "open_rejection_reverse_exhausted_honored": OPEN_REJECTION_REVERSE_EXHAUSTED,',
        )

    # Fix duplicate MIN_SIDE import / TF specs after double replace of away+thru
    text = text.replace(
        "from a6research.open_auction_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_SIDE_ATR,\n"
        "    MIN_SIDE_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_open_auction_htf_geometry,\n"
        "    register_open_auction_htf_runners,\n"
        ")",
        "from a6research.open_auction_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_SIDE_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_open_auction_htf_geometry,\n"
        "    register_open_auction_htf_runners,\n"
        ")",
    )

    # TF_SPECS: collapse duplicate min_side_atr keys
    text = text.replace(
        '"min_side_atr": MIN_SIDE_ATR,\n'
        '        "min_side_atr": MIN_SIDE_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,',
        '"min_side_atr": MIN_SIDE_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,',
    )
    text = text.replace(
        '"min_side_atr": float(_tf["min_side_atr"]),\n'
        '                "min_side_atr": float(_tf["min_side_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),',
        '"min_side_atr": float(_tf["min_side_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),',
    )
    text = text.replace(
        '"min_side_atr": float(spec["min_side_atr"]),\n'
        '                        "min_side_atr": float(spec["min_side_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),',
        '"min_side_atr": float(spec["min_side_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),',
    )

    # cell_id: drop second -A/-R duplicate → single -S
    text = text.replace(
        'f"-A{float(spec[\'min_side_atr\']):.2f}"\n'
        '        f"-R{float(spec[\'min_side_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"',
        'f"-S{float(spec[\'min_side_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"',
    )

    # Docstring / setup — Open Auction geometry
    text = text.replace(
        "Family: open-auction-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; min_side=0.25·ATR; min_side=0.50·ATR; touch_band=0.10·ATR; mode∈{OaBoth,OaLong,OaShort})\n"
        "       H4 (TS=18; retest_max=18; same knobs; same modes)\n"
        "  Setup: UTC-day open; two-phase: auction away ≥min_side·ATR THEN later reject-through ≥min_side·ATR AGAINST away\n"
        "         → retest_max first open-band touch WITH reverse continuation (≠ open-test-drive; ≠ open-drive)\n"
        "         ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "Family: open-auction-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; min_side=0.35·ATR; touch_band=0.10·ATR; mode∈{OaBoth,OaLong,OaShort})\n"
        "       H4 (TS=18; retest_max=18; same knobs; same modes)\n"
        "  Setup: UTC-day open; BOTH sides ≥min_side·ATR → lock early balance → retest_max fade locked extreme TOWARD open\n"
        "         (≠ open-rejection-reverse one-sided away→reject-through; ≠ open-test-drive; ≠ open-drive)\n"
        "         ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )

    text = text.replace(
        "UTC-day Open Rejection Reverse (away auction then reject-through) → open retest WITH reverse continuation",
        "UTC-day Open Auction (both-sides balance) → fade locked extreme TOWARD open",
    )
    text = text.replace(
        "UTC-day Market Profile Open Rejection Reverse initiative continuation",
        "UTC-day Market Profile Open Auction both-sides balance fade",
    )
    text = text.replace(
        "utc_day_open_rejection_reverse_away_then_reject_through_open_retest_with_reverse",
        "utc_day_open_auction_both_sides_balance_fade_extreme_toward_open",
    )
    # After name replace the entry_rule may already be transformed
    text = text.replace(
        "utc_day_open_auction_away_then_reject_through_open_retest_with_reverse",
        "utc_day_open_auction_both_sides_balance_fade_extreme_toward_open",
    )

    text = text.replace(
        "≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim",
        "≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim",
    )
    text = text.replace(
        "≠ open-test-drive / open-drive / range-extension / excess-reclaim",
        "≠ open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
    )

    # not_* flags
    if '"not_open_rejection_reverse"' not in text:
        text = text.replace(
            '"uses_open_auction_fade": True,\n'
            '            "not_range_extension": True,\n'
            '            "not_excess": True,\n'
            '            "not_halfback": True,\n'
            '            "not_single_prints": True,\n'
            '            "not_initial_balance_reclaim": True,\n'
            '            "not_poor_high_low": True',
            '"uses_open_auction_fade": True,\n'
            '            "not_open_rejection_reverse": True,\n'
            '            "not_open_test_drive": True,\n'
            '            "not_open_drive": True,\n'
            '            "not_range_extension": True,\n'
            '            "not_excess": True,\n'
            '            "not_halfback": True,\n'
            '            "not_single_prints": True,\n'
            '            "not_initial_balance_reclaim": True,\n'
            '            "not_poor_high_low": True',
        )

    # Next-family prose → neutral-day
    text = text.replace(
        "（open-auction-htf；Market Profile Open Rejection Reverse／開盤拒絕反轉；≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（neutral-day-htf；Market Profile Neutral Day／中性日；≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 open-rejection-reverse＝open-auction-htf",
        "本族耗盡 → 下一非 open-auction＝neutral-day-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse＝`{NEXT_FAMILY}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction＝`{NEXT_FAMILY}",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse＝`{NEXT_FAMILY_IF_PASS_BELOW}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction＝`{NEXT_FAMILY_IF_PASS_BELOW}",
    )
    text = text.replace(
        "非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse＝`",
        "非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction＝`",
    )

    # Exhausted list note
    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse variants",
    )

    # two-phase ORR geometry strings that survived rename
    text = text.replace(
        f"two-phase: lock away≥{'{'}MIN_SIDE_ATR{'}'}·ATR THEN later reject-through ≥{{MIN_SIDE_ATR}}·ATR AGAINST away → ",
        "both-sides ≥{MIN_SIDE_ATR}·ATR lock early balance → fade locked extreme TOWARD open; ",
    )
    # literal after replace may look like:
    text = text.replace(
        "two-phase: lock away≥{MIN_SIDE_ATR}·ATR THEN later reject-through ≥{MIN_SIDE_ATR}·ATR AGAINST away → ",
        "both-sides ≥{MIN_SIDE_ATR}·ATR lock early balance → fade locked extreme TOWARD open; ",
    )
    text = text.replace(
        "open retest WITH reverse",
        "fade TOWARD open",
    )

    # Hypothesis leftover double min_side lines
    text = text.replace(
        "f\"min_side={spec['min_side_atr']} \"\n"
        "                        f\"min_side={spec['min_side_atr']} \"\n"
        "                        f\"touch_band={spec['touch_band_atr']} \"",
        "f\"min_side={spec['min_side_atr']} \"\n"
        "                        f\"touch_band={spec['touch_band_atr']} \"",
    )

    # Runner print keys for ORR exhausted
    if '"open_rejection_reverse_exhausted"' not in text.split("json.dumps")[-1] if "json.dumps" in text else True:
        pass  # harness itself; runner handled below

    # scope seal keys that mention min_away/min_thru after rename may duplicate
    text = text.replace(
        '"min_side_atr": MIN_SIDE_ATR,\n'
        '        "min_side_atr": MIN_SIDE_ATR,\n'
        '        "modes": list(MODE_NAMES),',
        '"min_side_atr": MIN_SIDE_ATR,\n'
        '        "modes": list(MODE_NAMES),',
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("open_rejection_reverse_htf", "open_auction_htf")
    text = text.replace("open-rejection-reverse-htf", "open-auction-htf")
    text = text.replace(
        "Market Profile Open Rejection Reverse (away→reject-through) continuation",
        "Market Profile Open Auction (both-sides balance fade) continuation",
    )
    text = text.replace(
        "UTC-day MP Market Profile Open Rejection Reverse (away→reject-through) continuation",
        "UTC-day MP Market Profile Open Auction (both-sides balance fade)",
    )
    text = text.replace(
        '"open_test_drive_exhausted": summary.get("open_test_drive_exhausted"),',
        '"open_test_drive_exhausted": summary.get("open_test_drive_exhausted"),\n'
        '                "open_rejection_reverse_exhausted": summary.get("open_rejection_reverse_exhausted"),',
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
