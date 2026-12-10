"""One-shot: generate bracketed_auction_htf_v1.py + runner from composite-profile templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "composite_profile_htf_v1.py"
DST = REPO / "lib" / "a6research" / "bracketed_auction_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_composite_profile_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_bracketed_auction_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("composite_profile_htf", "bracketed_auction_htf"),
        ("composite-profile-htf", "bracketed-auction-htf"),
        ("COMPOSITE_PROFILE_HTF", "BRACKETED_AUCTION_HTF"),
        ("Composite Profile", "Bracketed Auction"),
        ("composite profile", "bracketed auction"),
        ("CompAccept", "BrkBreak"),
        ("CompReject", "BrkFade"),
        ("CompBoth", "BrkBoth"),
        ("COMPROFHTF", "BRKAUCHTF"),
        ("THICK_EDGE_COMPOSITE_PROFILE", "THICK_EDGE_BRACKETED_AUCTION"),
        ("thick_edge_composite_profile", "thick_edge_bracketed_auction"),
        ("uses_composite_profile", "uses_bracketed_auction"),
        ("composite_profile", "bracketed_auction"),
        ("assert_composite_profile_htf_geometry", "assert_bracketed_auction_htf_geometry"),
        ("register_composite_profile_htf_runners", "register_bracketed_auction_htf_runners"),
        ("utc_day_composite_profile_accept_or_reject", "utc_day_bracketed_auction_break_or_fade"),
        ("Market Profile Multi-Day Composite HTF", "Market Profile Multi-Day Bracketed Auction HTF"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace(
        'NEXT_FAMILY = "bracketed-auction-htf"',
        'NEXT_FAMILY = "profile-shape-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "bracketed-auction-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "profile-shape-htf"',
    )

    if "COMPOSITE_PROFILE_EXHAUSTED" not in text:
        text = text.replace(
            "VALUE_AREA_MIGRATION_EXHAUSTED = True\n",
            "VALUE_AREA_MIGRATION_EXHAUSTED = True\n"
            "COMPOSITE_PROFILE_EXHAUSTED = True\n",
        )

    text = text.replace(
        '"value_area_migration_exhausted": VALUE_AREA_MIGRATION_EXHAUSTED,',
        '"value_area_migration_exhausted": VALUE_AREA_MIGRATION_EXHAUSTED,\n'
        '        "composite_profile_exhausted": COMPOSITE_PROFILE_EXHAUSTED,',
    )
    text = text.replace(
        '"value_area_migration_exhausted_honored": VALUE_AREA_MIGRATION_EXHAUSTED,',
        '"value_area_migration_exhausted_honored": VALUE_AREA_MIGRATION_EXHAUSTED,\n'
        '            "composite_profile_exhausted_honored": COMPOSITE_PROFILE_EXHAUSTED,',
    )

    # Drop VP-only knobs (bracket uses OHLC day extremes, not bin/VA%)
    text = text.replace(
        "from a6research.bracketed_auction_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    BIN_WIDTH_ATR,\n"
        "    VALUE_AREA_FRAC,\n"
        "    LOOKBACK_DAYS,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_bracketed_auction_htf_geometry,\n"
        "    register_bracketed_auction_htf_runners,\n"
        ")",
        "from a6research.bracketed_auction_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    LOOKBACK_DAYS,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_bracketed_auction_htf_geometry,\n"
        "    register_bracketed_auction_htf_runners,\n"
        ")",
    )

    # Remove bin/VA from TF_SPECS blocks
    text = text.replace(
        '        "lookback_days": LOOKBACK_DAYS,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "value_area_frac": VALUE_AREA_FRAC,\n'
        '        "modes": list(MODE_NAMES),\n',
        '        "lookback_days": LOOKBACK_DAYS,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
    )
    text = text.replace(
        '                "lookback_days": int(_tf["lookback_days"]),\n'
        '                "min_dev_atr": float(_tf["min_dev_atr"]),\n'
        '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
        '                "value_area_frac": float(_tf["value_area_frac"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "lookback_days": int(_tf["lookback_days"]),\n'
        '                "min_dev_atr": float(_tf["min_dev_atr"]),\n'
        '                "mode_name": str(_mode),\n',
    )
    text = text.replace(
        '            "lookback_days": int(spec["lookback_days"]),\n'
        '            "min_dev_atr": float(spec["min_dev_atr"]),\n'
        '            "bin_width_atr": float(spec["bin_width_atr"]),\n'
        '            "value_area_frac": float(spec["value_area_frac"]),\n',
        '            "lookback_days": int(spec["lookback_days"]),\n'
        '            "min_dev_atr": float(spec["min_dev_atr"]),\n',
    )

    # Scope dict leftovers
    text = text.replace(
        '        "lookback_days": LOOKBACK_DAYS,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "value_area_frac": VALUE_AREA_FRAC,\n',
        '        "lookback_days": LOOKBACK_DAYS,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n',
    )

    text = text.replace(
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; lookback=5d; min_dev=0.50·ATR; "
        "bin=0.05·ATR; VA=0.70; mode∈{BrkBreak,BrkFade,BrkBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/lookback/dev/bin/VA; same modes)",
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; lookback=5d; min_dev=0.50·ATR; "
        "mode∈{BrkBreak,BrkFade,BrkBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/lookback/dev; same modes)",
    )

    text = text.replace(
        "Setup: Dalton multi-day composite VP (LOOKBACK finished UTC days) locked → "
        "ACCEPT beyond composite VAH/VAL / REJECT fade composite-edge overshoot\n"
        "         (≠ VA migration single-day mid; ≠ static VAH-VAL reclaim; ≠ ledge shelf; ≠ BR box; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type)\n"
        "         ≠ value-area-migration; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
        "Setup: Dalton multi-day OHLC bracket (LOOKBACK finished UTC day hi/lo) locked → "
        "BREAK beyond bracket / FADE overshoot back to edge\n"
        "         (≠ composite VP VAH/VAL; ≠ VA migration single-day mid; ≠ static VAH-VAL reclaim; ≠ ledge shelf; ≠ BR same-day overlap; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type)\n"
        "         ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
    )
    # After rename path may already say Bracketed Auction / Brk*
    text = text.replace(
        "Setup: Dalton multi-day composite VP (LOOKBACK finished UTC days) locked → "
        "BrkBreak beyond composite VAH/VAL / BrkFade fade composite-edge overshoot\n"
        "         (≠ VA migration single-day mid; ≠ static VAH-VAL reclaim; ≠ ledge shelf; ≠ BR box; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type)\n"
        "         ≠ value-area-migration; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
        "Setup: Dalton multi-day OHLC bracket (LOOKBACK finished UTC day hi/lo) locked → "
        "BREAK beyond bracket / FADE overshoot back to edge\n"
        "         (≠ composite VP VAH/VAL; ≠ VA migration single-day mid; ≠ static VAH-VAL reclaim; ≠ ledge shelf; ≠ BR same-day overlap; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type)\n"
        "         ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
    )

    text = text.replace(
        "ledge-reclaim / value-area-migration variants",
        "ledge-reclaim / value-area-migration / composite-profile variants",
    )
    text = text.replace(
        "one-time-framing / balance-rotation / ledge-reclaim / value-area-migration variants",
        "one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile variants",
    )

    text = text.replace(
        "（bracketed-auction-htf；多日括價拍賣／括號區間突破或回歸；≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
        "（profile-shape-htf；剖面形狀 P／b／D 不對稱；≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
    )
    text = text.replace(
        "非 ledge-reclaim／非 value-area-migration／非 composite-profile＝`",
        "非 ledge-reclaim／非 value-area-migration／非 composite-profile／非 bracketed-auction＝`",
    )
    text = text.replace(
        "下一非 composite-profile＝bracketed-auction-htf",
        "下一非 bracketed-auction＝profile-shape-htf",
    )
    text = text.replace(
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE",
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); "
        "composite-profile-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE",
    )

    text = text.replace(
        '"uses_bracketed_auction": True,\n'
        '            "not_value_area_migration": True,\n'
        '            "not_vah_val_static_reclaim": True,',
        '"uses_bracketed_auction": True,\n'
        '            "not_composite_profile": True,\n'
        '            "not_value_area_migration": True,\n'
        '            "not_vah_val_static_reclaim": True,',
    )

    # Mechanism strings after Comp→Brk rename
    text = text.replace(
        "Dalton multi-day composite VP (LOOKBACK finished UTC days) locked → "
        "ACCEPT beyond composite VAH/VAL / REJECT fade composite-edge overshoot",
        "Dalton multi-day OHLC bracket (LOOKBACK finished UTC day hi/lo) locked → "
        "BREAK beyond bracket / FADE overshoot back to edge",
    )
    text = text.replace(
        "Dalton multi-day composite VP (LOOKBACK finished UTC days) locked → "
        "BrkBreak beyond composite VAH/VAL / BrkFade fade composite-edge overshoot",
        "Dalton multi-day OHLC bracket (LOOKBACK finished UTC day hi/lo) locked → "
        "BREAK beyond bracket / FADE overshoot back to edge",
    )
    text = text.replace(
        "UTC-day Dalton composite profile (LOOKBACK-day VP) → ACCEPT / REJECT ",
        "UTC-day Dalton bracketed auction (LOOKBACK-day OHLC hi/lo) → BREAK / FADE ",
    )
    text = text.replace(
        "UTC-day Dalton bracketed auction (LOOKBACK-day VP) → BrkBreak / BrkFade ",
        "UTC-day Dalton bracketed auction (LOOKBACK-day OHLC hi/lo) → BREAK / FADE ",
    )
    text = text.replace(
        "UTC-day Dalton bracketed auction (LOOKBACK-day VP) → ACCEPT / REJECT ",
        "UTC-day Dalton bracketed auction (LOOKBACK-day OHLC hi/lo) → BREAK / FADE ",
    )

    text = text.replace(
        "Bracketed Auction HTF: LOOKBACK-day composite VA locked at day-roll → "
        "BrkBreak beyond composite VAH/VAL / "
        "BrkFade fade composite-edge±{TOUCH_BAND_ATR}·ATR / BrkBoth; ",
        "Bracketed Auction HTF: LOOKBACK-day OHLC bracket locked at day-roll → "
        "BrkBreak beyond bracket hi/lo / "
        "BrkFade fade bracket-edge±{TOUCH_BAND_ATR}·ATR / BrkBoth; ",
    )
    text = text.replace(
        "Composite Profile HTF: LOOKBACK-day composite VA locked at day-roll → "
        "CompAccept beyond composite VAH/VAL / "
        "CompReject fade composite-edge±{TOUCH_BAND_ATR}·ATR / CompBoth; ",
        "Bracketed Auction HTF: LOOKBACK-day OHLC bracket locked at day-roll → "
        "BrkBreak beyond bracket hi/lo / "
        "BrkFade fade bracket-edge±{TOUCH_BAND_ATR}·ATR / BrkBoth; ",
    )

    # Print helpers that still mention va=
    text = text.replace(
        'f"band={TOUCH_BAND_ATR} lb={LOOKBACK_DAYS} '
        'dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1} va={VALUE_AREA_FRAC}"',
        'f"band={TOUCH_BAND_ATR} lb={LOOKBACK_DAYS} '
        'dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1}"',
    )

    # Hypothesis leftovers
    text = text.replace(
        "≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
        "≠ composite-profile; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
    )

    return text


def transform_run(text: str) -> str:
    repls = [
        ("composite_profile_htf", "bracketed_auction_htf"),
        ("Composite Profile", "Bracketed Auction"),
        ("CompAccept / CompReject", "BrkBreak / BrkFade"),
    ]
    for a, b in repls:
        text = text.replace(a, b)
    if "composite_profile_exhausted" not in text:
        text = text.replace(
            '                "value_area_migration_exhausted": summary.get("value_area_migration_exhausted"),\n',
            '                "value_area_migration_exhausted": summary.get("value_area_migration_exhausted"),\n'
            '                "composite_profile_exhausted": summary.get("composite_profile_exhausted"),\n',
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
    for needle in (
        "BIN_WIDTH_ATR",
        "VALUE_AREA_FRAC",
        "CompAccept",
        "COMPROFHTF",
        "composite_profile_htf",
        "bin_width_atr",
        "value_area_frac",
    ):
        c = dst.count(needle)
        if c:
            print(f"REMAINING {needle}={c}")
    for needle in (
        "LOOKBACK_DAYS",
        "BrkBreak",
        "COMPOSITE_PROFILE_EXHAUSTED",
        "profile-shape-htf",
        "bracketed_auction_htf",
        "uses_bracketed_auction",
    ):
        print(f"HAS {needle}={needle in dst}")


if __name__ == "__main__":
    main()
