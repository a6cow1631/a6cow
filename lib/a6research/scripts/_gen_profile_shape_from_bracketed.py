"""One-shot: generate profile_shape_htf_v1.py + runner from bracketed-auction templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "bracketed_auction_htf_v1.py"
DST = REPO / "lib" / "a6research" / "profile_shape_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_bracketed_auction_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_profile_shape_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("bracketed_auction_htf", "profile_shape_htf"),
        ("bracketed-auction-htf", "profile-shape-htf"),
        ("BRACKETED_AUCTION_HTF", "PROFILE_SHAPE_HTF"),
        ("Bracketed Auction", "Profile Shape"),
        ("bracketed auction", "profile shape"),
        ("BrkBreak", "ShapeWith"),
        ("BrkFade", "ShapeFade"),
        ("BrkBoth", "ShapeBoth"),
        ("BRKAUCHTF", "PROFSHPHTF"),
        ("THICK_EDGE_BRACKETED_AUCTION", "THICK_EDGE_PROFILE_SHAPE"),
        ("thick_edge_bracketed_auction", "thick_edge_profile_shape"),
        ("uses_bracketed_auction", "uses_profile_shape"),
        ("bracketed_auction", "profile_shape"),
        ("assert_bracketed_auction_htf_geometry", "assert_profile_shape_htf_geometry"),
        ("register_bracketed_auction_htf_runners", "register_profile_shape_htf_runners"),
        ("utc_day_bracketed_auction_break_or_fade", "utc_day_profile_shape_with_or_fade"),
        ("Market Profile Multi-Day Bracketed Auction HTF", "Market Profile Shape P/b/D Asymmetry HTF"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace(
        'NEXT_FAMILY = "profile-shape-htf"',
        'NEXT_FAMILY = "overnight-inventory-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "profile-shape-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "overnight-inventory-htf"',
    )

    if "BRACKETED_AUCTION_PASS_BELOW" not in text:
        text = text.replace(
            "COMPOSITE_PROFILE_EXHAUSTED = True\n",
            "COMPOSITE_PROFILE_EXHAUSTED = True\n"
            "BRACKETED_AUCTION_PASS_BELOW = True\n",
        )

    text = text.replace(
        '"composite_profile_exhausted": COMPOSITE_PROFILE_EXHAUSTED,',
        '"composite_profile_exhausted": COMPOSITE_PROFILE_EXHAUSTED,\n'
        '        "bracketed_auction_pass_below": BRACKETED_AUCTION_PASS_BELOW,',
    )
    text = text.replace(
        '"composite_profile_exhausted_honored": COMPOSITE_PROFILE_EXHAUSTED,',
        '"composite_profile_exhausted_honored": COMPOSITE_PROFILE_EXHAUSTED,\n'
        '            "bracketed_auction_pass_below_honored": BRACKETED_AUCTION_PASS_BELOW,',
    )

    # Imports: drop LOOKBACK; add BIN/ASYM
    text = text.replace(
        "from a6research.profile_shape_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    LOOKBACK_DAYS,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_profile_shape_htf_geometry,\n"
        "    register_profile_shape_htf_runners,\n"
        ")",
        "from a6research.profile_shape_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    BIN_WIDTH_ATR,\n"
        "    ASYM_THRESH,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_profile_shape_htf_geometry,\n"
        "    register_profile_shape_htf_runners,\n"
        ")",
    )

    # TF_SPECS: lookback → asym/bin
    text = text.replace(
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "lookback_days": LOOKBACK_DAYS,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "asym_thresh": ASYM_THRESH,\n'
        '        "modes": list(MODE_NAMES),\n',
    )
    text = text.replace(
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "lookback_days": int(_tf["lookback_days"]),\n'
        '                "min_dev_atr": float(_tf["min_dev_atr"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "min_dev_atr": float(_tf["min_dev_atr"]),\n'
        '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
        '                "asym_thresh": float(_tf["asym_thresh"]),\n'
        '                "mode_name": str(_mode),\n',
    )
    text = text.replace(
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "lookback_days": int(spec["lookback_days"]),\n'
        '            "min_dev_atr": float(spec["min_dev_atr"]),\n',
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "min_dev_atr": float(spec["min_dev_atr"]),\n'
        '            "bin_width_atr": float(spec["bin_width_atr"]),\n'
        '            "asym_thresh": float(spec["asym_thresh"]),\n',
    )

    # Scope leftovers
    text = text.replace(
        '        "lookback_days": LOOKBACK_DAYS,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n',
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "asym_thresh": ASYM_THRESH,\n',
    )

    text = text.replace(
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; lookback=5d; min_dev=0.50·ATR; "
        "mode∈{ShapeWith,ShapeFade,ShapeBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/lookback/dev; same modes)",
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; min_dev=0.50·ATR; bin=0.05·ATR; "
        "asym=0.62; mode∈{ShapeWith,ShapeFade,ShapeBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/dev/bin/asym; same modes)",
    )

    text = text.replace(
        "Setup: Dalton multi-day OHLC bracket (LOOKBACK finished UTC day hi/lo) locked → "
        "BREAK beyond bracket / FADE overshoot back to edge\n"
        "         (≠ composite VP VAH/VAL; ≠ VA migration single-day mid; ≠ static VAH-VAL reclaim; ≠ ledge shelf; ≠ BR same-day overlap; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type)\n"
        "         ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
        "Setup: Dalton single-day VP mass asymmetry (P upper / b lower / D balanced) locked → "
        "WITH shape-conditioned day-extreme break / FADE overshoot back to extreme\n"
        "         (≠ multi-day OHLC bracket; ≠ multi-day composite VP VAH/VAL; ≠ VA migration mid; ≠ static VAH-VAL; ≠ ledge; ≠ BR; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type labels)\n"
        "         ≠ bracketed-auction; ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
    )
    text = text.replace(
        "Setup: Dalton multi-day OHLC bracket (LOOKBACK finished UTC day hi/lo) locked → "
        "ShapeWith beyond bracket / ShapeFade overshoot back to edge\n"
        "         (≠ composite VP VAH/VAL; ≠ VA migration single-day mid; ≠ static VAH-VAL reclaim; ≠ ledge shelf; ≠ BR same-day overlap; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type)\n"
        "         ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
        "Setup: Dalton single-day VP mass asymmetry (P upper / b lower / D balanced) locked → "
        "WITH shape-conditioned day-extreme break / FADE overshoot back to extreme\n"
        "         (≠ multi-day OHLC bracket; ≠ multi-day composite VP VAH/VAL; ≠ VA migration mid; ≠ static VAH-VAL; ≠ ledge; ≠ BR; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type labels)\n"
        "         ≠ bracketed-auction; ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
    )

    text = text.replace(
        "ledge-reclaim / value-area-migration / composite-profile variants",
        "ledge-reclaim / value-area-migration / composite-profile / bracketed-auction variants",
    )
    text = text.replace(
        "one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile variants",
        "one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction variants",
    )

    text = text.replace(
        "（profile-shape-htf；剖面形狀 P／b／D 不對稱；≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
        "（overnight-inventory-htf；隔夜庫存失衡；≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
    )
    text = text.replace(
        "非 ledge-reclaim／非 value-area-migration／非 composite-profile／非 bracketed-auction＝`",
        "非 ledge-reclaim／非 value-area-migration／非 composite-profile／非 bracketed-auction／非 profile-shape＝`",
    )
    text = text.replace(
        "下一非 bracketed-auction＝profile-shape-htf",
        "下一非 profile-shape＝overnight-inventory-htf",
    )
    text = text.replace(
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); "
        "composite-profile-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE",
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); "
        "composite-profile-htf (FAMILY_EXHAUSTED); bracketed-auction-htf (PASS_BELOW_0P61); MP_DAYTYPE_PAUSE",
    )

    text = text.replace(
        '"uses_profile_shape": True,\n'
        '            "not_composite_profile": True,\n'
        '            "not_value_area_migration": True,\n'
        '            "not_vah_val_static_reclaim": True,',
        '"uses_profile_shape": True,\n'
        '            "not_bracketed_auction": True,\n'
        '            "not_composite_profile": True,\n'
        '            "not_value_area_migration": True,\n'
        '            "not_vah_val_static_reclaim": True,',
    )

    text = text.replace(
        "Dalton multi-day OHLC bracket (LOOKBACK finished UTC day hi/lo) locked → "
        "BREAK beyond bracket / FADE overshoot back to edge",
        "Dalton single-day VP mass asymmetry (P/b/D) locked → "
        "WITH shape-conditioned extreme break / FADE overshoot",
    )
    text = text.replace(
        "Dalton multi-day OHLC bracket (LOOKBACK finished UTC day hi/lo) locked → "
        "ShapeWith beyond bracket / ShapeFade overshoot back to edge",
        "Dalton single-day VP mass asymmetry (P/b/D) locked → "
        "WITH shape-conditioned extreme break / FADE overshoot",
    )
    text = text.replace(
        "UTC-day Dalton bracketed auction (LOOKBACK-day OHLC hi/lo) → BREAK / FADE ",
        "UTC-day Dalton profile shape (single-day VP mass P/b/D) → WITH / FADE ",
    )
    text = text.replace(
        "UTC-day Dalton profile shape (LOOKBACK-day OHLC hi/lo) → ShapeWith / ShapeFade ",
        "UTC-day Dalton profile shape (single-day VP mass P/b/D) → WITH / FADE ",
    )
    text = text.replace(
        "UTC-day Dalton profile shape (LOOKBACK-day OHLC hi/lo) → BREAK / FADE ",
        "UTC-day Dalton profile shape (single-day VP mass P/b/D) → WITH / FADE ",
    )

    text = text.replace(
        "Profile Shape HTF: LOOKBACK-day OHLC bracket locked at day-roll → "
        "ShapeWith beyond bracket hi/lo / "
        "ShapeFade fade bracket-edge±{TOUCH_BAND_ATR}·ATR / ShapeBoth; ",
        "Profile Shape HTF: prior-day VP mass P/b/D locked at day-roll → "
        "ShapeWith beyond shape-conditioned day extreme / "
        "ShapeFade fade extreme±{TOUCH_BAND_ATR}·ATR / ShapeBoth; ",
    )
    text = text.replace(
        "Bracketed Auction HTF: LOOKBACK-day OHLC bracket locked at day-roll → "
        "ShapeWith beyond bracket hi/lo / "
        "ShapeFade fade bracket-edge±{TOUCH_BAND_ATR}·ATR / ShapeBoth; ",
        "Profile Shape HTF: prior-day VP mass P/b/D locked at day-roll → "
        "ShapeWith beyond shape-conditioned day extreme / "
        "ShapeFade fade extreme±{TOUCH_BAND_ATR}·ATR / ShapeBoth; ",
    )

    text = text.replace(
        'f"band={TOUCH_BAND_ATR} lb={LOOKBACK_DAYS} '
        'dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1}"',
        'f"band={TOUCH_BAND_ATR} asym={ASYM_THRESH} '
        'dev={MIN_DEV_ATR} bin={BIN_WIDTH_ATR} ready_h1={READY_MIN_H1}"',
    )

    text = text.replace(
        "≠ composite-profile; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
        "≠ bracketed-auction; ≠ composite-profile; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
    )

    # Mechanism Chinese blurb leftovers pointing at profile-shape as NEXT should already be overnight
    text = text.replace(
        "（profile-shape-htf；剖面形狀 P／b／D 不對稱；≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL 靜態／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（overnight-inventory-htf；隔夜庫存失衡；≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL 靜態／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )

    return text


def transform_run(text: str) -> str:
    repls = [
        ("bracketed_auction_htf", "profile_shape_htf"),
        ("Bracketed Auction", "Profile Shape"),
        ("BrkBreak / BrkFade", "ShapeWith / ShapeFade"),
    ]
    for a, b in repls:
        text = text.replace(a, b)
    if "bracketed_auction_pass_below" not in text:
        text = text.replace(
            '                "composite_profile_exhausted": summary.get("composite_profile_exhausted"),\n',
            '                "composite_profile_exhausted": summary.get("composite_profile_exhausted"),\n'
            '                "bracketed_auction_pass_below": summary.get("bracketed_auction_pass_below"),\n',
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
        "LOOKBACK_DAYS",
        "BrkBreak",
        "BRKAUCHTF",
        "bracketed_auction_htf",
        "lookback_days",
    ):
        c = dst.count(needle)
        if c:
            print(f"REMAINING {needle}={c}")
    for needle in (
        "ASYM_THRESH",
        "BIN_WIDTH_ATR",
        "ShapeWith",
        "BRACKETED_AUCTION_PASS_BELOW",
        "overnight-inventory-htf",
        "profile_shape_htf",
        "uses_profile_shape",
    ):
        print(f"HAS {needle}={needle in dst}")


if __name__ == "__main__":
    main()
