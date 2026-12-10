"""One-shot: generate neutral_day_htf_v1.py + runner from open-auction templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "open_auction_htf_v1.py"
DST = REPO / "lib" / "a6research" / "neutral_day_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_open_auction_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_neutral_day_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("open_auction_htf", "neutral_day_htf"),
        ("open-auction-htf", "neutral-day-htf"),
        ("OPEN_AUCTION_HTF", "NEUTRAL_DAY_HTF"),
        ("OpenAuction", "NeutralDay"),
        ("OAHTF", "NDHTF"),
        ("OaBoth", "NdBoth"),
        ("OaLong", "NdLong"),
        ("OaShort", "NdShort"),
        ("THICK_EDGE_OAHTF", "THICK_EDGE_NDHTF"),
        ("THICK_EDGE_OPEN_AUCTION", "THICK_EDGE_NEUTRAL_DAY"),
        ("thick_edge_open_auction", "thick_edge_neutral_day"),
        ("uses_open_auction_fade", "uses_neutral_day_fade"),
        ("open_auction_fade", "neutral_day_fade"),
        ("assert_open_auction_htf_geometry", "assert_neutral_day_htf_geometry"),
        ("register_open_auction_htf_runners", "register_neutral_day_htf_runners"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT family after neutral-day → normal-day
    text = text.replace(
        'NEXT_FAMILY = "neutral-day-htf"',
        'NEXT_FAMILY = "normal-day-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "neutral-day-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "normal-day-htf"',
    )

    # Mark open-auction exhausted
    if "OPEN_AUCTION_EXHAUSTED" not in text:
        text = text.replace(
            "OPEN_REJECTION_REVERSE_EXHAUSTED = True\n",
            "OPEN_REJECTION_REVERSE_EXHAUSTED = True\n"
            "OPEN_AUCTION_EXHAUSTED = True\n",
        )
    if '"open_auction_exhausted"' not in text:
        text = text.replace(
            '"open_rejection_reverse_exhausted": OPEN_REJECTION_REVERSE_EXHAUSTED,',
            '"open_rejection_reverse_exhausted": OPEN_REJECTION_REVERSE_EXHAUSTED,\n'
            '        "open_auction_exhausted": OPEN_AUCTION_EXHAUSTED,',
        )
        text = text.replace(
            '"open_rejection_reverse_exhausted_honored": OPEN_REJECTION_REVERSE_EXHAUSTED,',
            '"open_rejection_reverse_exhausted_honored": OPEN_REJECTION_REVERSE_EXHAUSTED,\n'
            '            "open_auction_exhausted_honored": OPEN_AUCTION_EXHAUSTED,',
        )

    # Import LOCK_MAX / CENTER_FRAC
    text = text.replace(
        "from a6research.neutral_day_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_SIDE_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_neutral_day_htf_geometry,\n"
        "    register_neutral_day_htf_runners,\n"
        ")",
        "from a6research.neutral_day_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_SIDE_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    CENTER_FRAC,\n"
        "    LOCK_MAX_H1,\n"
        "    LOCK_MAX_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_neutral_day_htf_geometry,\n"
        "    register_neutral_day_htf_runners,\n"
        ")",
    )

    # TF_SPECS: add lock_max + center_frac per TF
    text = text.replace(
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "min_side_atr": MIN_SIDE_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n'
        '        "minutes": 240,\n'
        '        "min_children": 8,\n'
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "min_side_atr": MIN_SIDE_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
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
    )

    # SPECS_BUILD expand
    text = text.replace(
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "min_side_atr": float(_tf["min_side_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "mode_name": str(_mode),',
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "lock_max": int(_tf["lock_max"]),\n'
        '                "min_side_atr": float(_tf["min_side_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "center_frac": float(_tf["center_frac"]),\n'
        '                "mode_name": str(_mode),',
    )

    # cell_id
    text = text.replace(
        'f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-S{float(spec[\'min_side_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
        'f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-LM{int(spec[\'lock_max\'])}"\n'
        '        f"-S{float(spec[\'min_side_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-C{float(spec[\'center_frac\']):.2f}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"',
    )

    # book params
    text = text.replace(
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "min_side_atr": float(spec["min_side_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "lock_max": int(spec["lock_max"]),\n'
        '                        "min_side_atr": float(spec["min_side_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '                        "center_frac": float(spec["center_frac"]),\n',
    )

    # hypothesis / setup prose
    text = text.replace(
        "Family: neutral-day-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; min_side=0.35·ATR; touch_band=0.10·ATR; mode∈{NdBoth,NdLong,NdShort})\n"
        "       H4 (TS=18; retest_max=18; same knobs; same modes)\n"
        "  Setup: UTC-day open; BOTH sides ≥min_side·ATR → lock early balance → retest_max fade locked extreme TOWARD open\n"
        "         (≠ open-rejection-reverse one-sided away→reject-through; ≠ open-test-drive; ≠ open-drive)\n"
        "         ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
        "Family: neutral-day-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; retest_max=48; lock_max=8; min_side=0.35·ATR; touch_band=0.10·ATR; center=0.25; mode∈{NdBoth,NdLong,NdShort})\n"
        "       H4 (TS=18; retest_max=18; lock_max=3; same knobs; same modes)\n"
        "  Setup: UTC-day open; BOTH extremes EARLY (≤lock_max) ∧ open-near-center → fade locked extreme TOWARD mid\n"
        "         (≠ open-auction anytime-lock fade-to-open; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive)\n"
        "         ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …",
    )

    text = text.replace(
        "UTC-day Open Auction (both-sides balance) → fade locked extreme TOWARD open",
        "UTC-day Neutral Day (early both-extremes + open-near-center) → fade locked extreme TOWARD mid",
    )
    text = text.replace(
        "UTC-day Market Profile Open Auction both-sides balance fade",
        "UTC-day Market Profile Neutral Day early-extremes fade toward mid",
    )
    text = text.replace(
        "utc_day_open_auction_both_sides_balance_fade_extreme_toward_open",
        "utc_day_neutral_day_early_both_extremes_fade_extreme_toward_mid",
    )
    text = text.replace(
        "both-sides ≥{MIN_SIDE_ATR}·ATR lock early balance → fade locked extreme TOWARD open; ",
        "early both-extremes ≤lock_max ∧ open-near-center → fade locked extreme TOWARD mid; ",
    )
    text = text.replace(
        "fade TOWARD open",
        "fade TOWARD mid",
    )

    text = text.replace(
        "≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim",
        "≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim",
    )
    text = text.replace(
        "≠ open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
        "≠ open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim",
    )

    # not_* flags
    if '"not_open_auction"' not in text:
        text = text.replace(
            '"uses_neutral_day_fade": True,\n'
            '            "not_open_rejection_reverse": True,\n'
            '            "not_open_test_drive": True,\n'
            '            "not_open_drive": True,\n'
            '            "not_range_extension": True,\n'
            '            "not_excess": True,\n'
            '            "not_halfback": True,\n'
            '            "not_single_prints": True,\n'
            '            "not_initial_balance_reclaim": True,\n'
            '            "not_poor_high_low": True',
            '"uses_neutral_day_fade": True,\n'
            '            "not_open_auction": True,\n'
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

    # Next-family prose → normal-day
    text = text.replace(
        "（neutral-day-htf；Market Profile Neutral Day／中性日；≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（normal-day-htf；Market Profile Normal Day／正常日；≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 open-auction＝neutral-day-htf",
        "本族耗盡 → 下一非 neutral-day＝normal-day-htf",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction＝`{NEXT_FAMILY}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day＝`{NEXT_FAMILY}",
    )
    text = text.replace(
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction＝`{NEXT_FAMILY_IF_PASS_BELOW}",
        "非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day＝`{NEXT_FAMILY_IF_PASS_BELOW}",
    )
    text = text.replace(
        "非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction＝`",
        "非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day＝`",
    )
    text = text.replace(
        "非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction＝`{NEXT_FAMILY}`",
        "非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day＝`{NEXT_FAMILY}`",
    )

    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction variants",
    )

    # evidence / scope keys for lock_max + center
    text = text.replace(
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "min_side_atr": float(spec["min_side_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n',
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "lock_max": int(spec["lock_max"]),\n'
        '            "min_side_atr": float(spec["min_side_atr"]),\n'
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "center_frac": float(spec["center_frac"]),\n',
    )

    # hypothesis f-string knobs
    text = text.replace(
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"min_side={spec[\'min_side_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n',
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"lock_max={spec[\'lock_max\']} "\n'
        '                        f"min_side={spec[\'min_side_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n'
        '                        f"center={spec[\'center_frac\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n',
    )

    # scope seal min_side block — add lock_max/center if present as single keys
    text = text.replace(
        '"min_side_atr": MIN_SIDE_ATR,\n'
        '        "modes": list(MODE_NAMES),',
        '"min_side_atr": MIN_SIDE_ATR,\n'
        '        "center_frac": CENTER_FRAC,\n'
        '        "lock_max_h1": LOCK_MAX_H1,\n'
        '        "lock_max_h4": LOCK_MAX_H4,\n'
        '        "modes": list(MODE_NAMES),',
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("open_auction_htf", "neutral_day_htf")
    text = text.replace("open-auction-htf", "neutral-day-htf")
    text = text.replace(
        "Market Profile Open Auction (both-sides balance fade) continuation",
        "Market Profile Neutral Day (early both-extremes fade toward mid)",
    )
    text = text.replace(
        "UTC-day MP Market Profile Open Auction (both-sides balance fade)",
        "UTC-day MP Market Profile Neutral Day (early both-extremes fade toward mid)",
    )
    text = text.replace(
        '"open_rejection_reverse_exhausted": summary.get("open_rejection_reverse_exhausted"),',
        '"open_rejection_reverse_exhausted": summary.get("open_rejection_reverse_exhausted"),\n'
        '                "open_auction_exhausted": summary.get("open_auction_exhausted"),',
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
