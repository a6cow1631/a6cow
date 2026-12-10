"""One-shot: generate overnight_inventory_htf_v1.py + runner from profile-shape templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "profile_shape_htf_v1.py"
DST = REPO / "lib" / "a6research" / "overnight_inventory_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_profile_shape_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_overnight_inventory_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("profile_shape_htf", "overnight_inventory_htf"),
        ("profile-shape-htf", "overnight-inventory-htf"),
        ("PROFILE_SHAPE_HTF", "OVERNIGHT_INVENTORY_HTF"),
        ("Profile Shape", "Overnight Inventory"),
        ("profile shape", "overnight inventory"),
        ("ShapeWith", "InvWith"),
        ("ShapeFade", "InvFade"),
        ("ShapeBoth", "InvBoth"),
        ("PROFSHPHTF", "OVNINVHTF"),
        ("THICK_EDGE_PROFILE_SHAPE", "THICK_EDGE_OVERNIGHT_INVENTORY"),
        ("thick_edge_profile_shape", "thick_edge_overnight_inventory"),
        ("uses_profile_shape", "uses_overnight_inventory"),
        ("profile_shape", "overnight_inventory"),
        ("assert_profile_shape_htf_geometry", "assert_overnight_inventory_htf_geometry"),
        ("register_profile_shape_htf_runners", "register_overnight_inventory_htf_runners"),
        ("utc_day_profile_shape_with_or_fade", "utc_day_overnight_inventory_with_or_fade"),
        ("Market Profile Shape P/b/D Asymmetry HTF", "Market Profile Overnight Inventory Imbalance HTF"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace(
        'NEXT_FAMILY = "overnight-inventory-htf"',
        'NEXT_FAMILY = "failed-auction-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "overnight-inventory-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "failed-auction-htf"',
    )

    if "PROFILE_SHAPE_EXHAUSTED" not in text:
        text = text.replace(
            "BRACKETED_AUCTION_PASS_BELOW = True\n",
            "BRACKETED_AUCTION_PASS_BELOW = True\n"
            "PROFILE_SHAPE_EXHAUSTED = True\n",
        )

    text = text.replace(
        '"bracketed_auction_pass_below": BRACKETED_AUCTION_PASS_BELOW,',
        '"bracketed_auction_pass_below": BRACKETED_AUCTION_PASS_BELOW,\n'
        '        "profile_shape_exhausted": PROFILE_SHAPE_EXHAUSTED,',
    )
    text = text.replace(
        '"bracketed_auction_pass_below_honored": BRACKETED_AUCTION_PASS_BELOW,',
        '"bracketed_auction_pass_below_honored": BRACKETED_AUCTION_PASS_BELOW,\n'
        '            "profile_shape_exhausted_honored": PROFILE_SHAPE_EXHAUSTED,',
    )

    # Imports: drop BIN/ASYM; add INV_THRESH
    text = text.replace(
        "from a6research.overnight_inventory_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    BIN_WIDTH_ATR,\n"
        "    ASYM_THRESH,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_overnight_inventory_htf_geometry,\n"
        "    register_overnight_inventory_htf_runners,\n"
        ")",
        "from a6research.overnight_inventory_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    INV_THRESH_ATR,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_overnight_inventory_htf_geometry,\n"
        "    register_overnight_inventory_htf_runners,\n"
        ")",
    )

    text = text.replace(
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "asym_thresh": ASYM_THRESH,\n'
        '        "modes": list(MODE_NAMES),\n',
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "inv_thresh_atr": INV_THRESH_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
    )
    text = text.replace(
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "min_dev_atr": float(_tf["min_dev_atr"]),\n'
        '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
        '                "asym_thresh": float(_tf["asym_thresh"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "min_dev_atr": float(_tf["min_dev_atr"]),\n'
        '                "inv_thresh_atr": float(_tf["inv_thresh_atr"]),\n'
        '                "mode_name": str(_mode),\n',
    )
    text = text.replace(
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "min_dev_atr": float(spec["min_dev_atr"]),\n'
        '            "bin_width_atr": float(spec["bin_width_atr"]),\n'
        '            "asym_thresh": float(spec["asym_thresh"]),\n',
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "min_dev_atr": float(spec["min_dev_atr"]),\n'
        '            "inv_thresh_atr": float(spec["inv_thresh_atr"]),\n',
    )

    text = text.replace(
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "asym_thresh": ASYM_THRESH,\n',
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "inv_thresh_atr": INV_THRESH_ATR,\n',
    )

    text = text.replace(
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; min_dev=0.50·ATR; bin=0.05·ATR; "
        "asym=0.62; mode∈{InvWith,InvFade,InvBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/dev/bin/asym; same modes)",
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; min_dev=0.50·ATR; inv_thresh=0.35·ATR; "
        "mode∈{InvWith,InvFade,InvBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/dev/inv_thresh; same modes)",
    )

    text = text.replace(
        "Setup: Dalton single-day VP mass asymmetry (P upper / b lower / D balanced) locked → "
        "WITH shape-conditioned day-extreme break / FADE overshoot back to extreme\n"
        "         (≠ multi-day OHLC bracket; ≠ multi-day composite VP VAH/VAL; ≠ VA migration mid; ≠ static VAH-VAL; ≠ ledge; ≠ BR; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type labels)\n"
        "         ≠ bracketed-auction; ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
        "Setup: Dalton overnight inventory vs prior close (InvLong/InvShort/InvBal) locked after overnight window → "
        "WITH inventory-conditioned overnight-extreme break / FADE back to prior close\n"
        "         (≠ opening-gap fill/continuation; ≠ single-day VP P/b/D; ≠ multi-day OHLC bracket; ≠ composite VP; ≠ VA migration; ≠ ORR/OTD/OD)\n"
        "         ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim;",
    )

    text = text.replace(
        "ledge-reclaim / value-area-migration / composite-profile / bracketed-auction variants",
        "ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape variants",
    )
    text = text.replace(
        "one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction variants",
        "one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape variants",
    )

    text = text.replace(
        "（overnight-inventory-htf；隔夜庫存失衡；≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
        "（failed-auction-htf；失敗拍賣；≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
    )
    text = text.replace(
        "非 ledge-reclaim／非 value-area-migration／非 composite-profile／非 bracketed-auction／非 profile-shape＝`",
        "非 ledge-reclaim／非 value-area-migration／非 composite-profile／非 bracketed-auction／非 profile-shape／非 overnight-inventory＝`",
    )
    text = text.replace(
        "下一非 profile-shape＝overnight-inventory-htf",
        "下一非 overnight-inventory＝failed-auction-htf",
    )
    text = text.replace(
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); "
        "composite-profile-htf (FAMILY_EXHAUSTED); bracketed-auction-htf (PASS_BELOW_0P61); MP_DAYTYPE_PAUSE",
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); "
        "composite-profile-htf (FAMILY_EXHAUSTED); bracketed-auction-htf (PASS_BELOW_0P61); "
        "profile-shape-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
    )

    text = text.replace(
        '"uses_overnight_inventory": True,\n'
        '            "not_bracketed_auction": True,\n'
        '            "not_composite_profile": True,\n'
        '            "not_value_area_migration": True,\n'
        '            "not_vah_val_static_reclaim": True,',
        '"uses_overnight_inventory": True,\n'
        '            "not_opening_gap": True,\n'
        '            "not_profile_shape": True,\n'
        '            "not_bracketed_auction": True,\n'
        '            "not_composite_profile": True,\n'
        '            "not_value_area_migration": True,\n'
        '            "not_vah_val_static_reclaim": True,',
    )

    text = text.replace(
        "Dalton single-day VP mass asymmetry (P/b/D) locked → "
        "WITH shape-conditioned extreme break / FADE overshoot",
        "Dalton overnight inventory (InvLong/InvShort/InvBal) locked → "
        "WITH overnight-extreme break / FADE to prior close",
    )
    text = text.replace(
        "UTC-day Dalton profile shape (single-day VP mass P/b/D) → WITH / FADE ",
        "UTC-day Dalton overnight inventory (vs prior close) → WITH / FADE ",
    )

    text = text.replace(
        "Overnight Inventory HTF: prior-day VP mass P/b/D locked at day-roll → "
        "InvWith beyond shape-conditioned day extreme / "
        "InvFade fade extreme±{TOUCH_BAND_ATR}·ATR / InvBoth; ",
        "Overnight Inventory HTF: overnight mid vs prior close InvLong/InvShort/InvBal locked after overnight window → "
        "InvWith beyond overnight extreme / "
        "InvFade fade prior_close±{TOUCH_BAND_ATR}·ATR / InvBoth; ",
    )
    text = text.replace(
        "Profile Shape HTF: prior-day VP mass P/b/D locked at day-roll → "
        "InvWith beyond shape-conditioned day extreme / "
        "InvFade fade extreme±{TOUCH_BAND_ATR}·ATR / InvBoth; ",
        "Overnight Inventory HTF: overnight mid vs prior close InvLong/InvShort/InvBal locked after overnight window → "
        "InvWith beyond overnight extreme / "
        "InvFade fade prior_close±{TOUCH_BAND_ATR}·ATR / InvBoth; ",
    )

    text = text.replace(
        'f"band={TOUCH_BAND_ATR} asym={ASYM_THRESH} '
        'dev={MIN_DEV_ATR} bin={BIN_WIDTH_ATR} ready_h1={READY_MIN_H1}"',
        'f"band={TOUCH_BAND_ATR} inv={INV_THRESH_ATR} '
        'dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1}"',
    )

    # leftover asym/bin mentions in f-strings / logs
    text = text.replace(
        "f\"band={TOUCH_BAND_ATR} asym={ASYM_THRESH} "
        "dev={MIN_DEV_ATR} bin={BIN_WIDTH_ATR} ready_h1={READY_MIN_H1}\"",
        "f\"band={TOUCH_BAND_ATR} inv={INV_THRESH_ATR} "
        "dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1}\"",
    )
    text = text.replace(
        'f"band={TOUCH_BAND_ATR} asym={ASYM_THRESH} '
        'dev={MIN_DEV_ATR} bin={BIN_WIDTH_ATR} ready_h1={READY_MIN_H1}"',
        'f"band={TOUCH_BAND_ATR} inv={INV_THRESH_ATR} '
        'dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1}"',
    )

    text = text.replace(
        "≠ bracketed-auction; ≠ composite-profile; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
        "≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ ledge-reclaim;",
    )

    text = text.replace(
        "（overnight-inventory-htf；隔夜庫存失衡；≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL 靜態／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（failed-auction-htf；失敗拍賣；≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL 靜態／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )

    # Fix common leftover asym/bin print lines
    text = text.replace(
        "f\"band={TOUCH_BAND_ATR} asym={ASYM_THRESH} "
        "dev={MIN_DEV_ATR} bin={BIN_WIDTH_ATR} ready_h1={READY_MIN_H1}\",",
        "f\"band={TOUCH_BAND_ATR} inv={INV_THRESH_ATR} "
        "dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1}\",",
    )
    text = text.replace(
        'f"band={TOUCH_BAND_ATR} asym={ASYM_THRESH} '
        'dev={MIN_DEV_ATR} bin={BIN_WIDTH_ATR} ready_h1={READY_MIN_H1}",',
        'f"band={TOUCH_BAND_ATR} inv={INV_THRESH_ATR} '
        'dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1}",',
    )

    # Document header leftover about profile-shape family declaration
    text = text.replace(
        "  Family: overnight-inventory-htf\n",
        "  Family: overnight-inventory-htf\n",
    )
    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction variants",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape variants",
    )

    # Fix any remaining ASYM/BIN references that would break imports
    text = text.replace("ASYM_THRESH", "INV_THRESH_ATR")
    text = text.replace("BIN_WIDTH_ATR", "INV_THRESH_ATR")  # temporary then cleanup
    # Undo double-replace damage: bin_width keys shouldn't exist; clean leftover bin mentions
    text = text.replace(
        '"bin_width_atr": INV_THRESH_ATR,\n',
        "",
    )
    text = text.replace(
        "bin={INV_THRESH_ATR}",
        "inv={INV_THRESH_ATR}",
    )
    text = text.replace(
        "asym={INV_THRESH_ATR}",
        "inv={INV_THRESH_ATR}",
    )
    text = text.replace(
        "asym≥{INV_THRESH_ATR}",
        "inv≥{INV_THRESH_ATR}",
    )
    text = text.replace(
        "prior-day VP mass P/b/D (asym≥",
        "overnight mid vs prior close (inv≥",
    )
    text = text.replace(
        "prior-day VP mass P/b/D (inv≥",
        "overnight mid vs prior close (inv≥",
    )

    return text


def transform_run(text: str) -> str:
    repls = [
        ("profile_shape_htf", "overnight_inventory_htf"),
        ("Profile Shape", "Overnight Inventory"),
        ("ShapeWith / ShapeFade", "InvWith / InvFade"),
    ]
    for a, b in repls:
        text = text.replace(a, b)
    if "profile_shape_exhausted" not in text:
        text = text.replace(
            '                "bracketed_auction_pass_below": summary.get("bracketed_auction_pass_below"),\n',
            '                "bracketed_auction_pass_below": summary.get("bracketed_auction_pass_below"),\n'
            '                "profile_shape_exhausted": summary.get("profile_shape_exhausted"),\n',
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
        "ASYM_THRESH",
        "ShapeWith",
        "PROFSHPHTF",
        "profile_shape_htf",
        "lookback_days",
        "bin_width_atr",
        "asym_thresh",
    ):
        c = dst.count(needle)
        if c:
            print(f"REMAINING {needle}={c}")
    for needle in (
        "INV_THRESH_ATR",
        "InvWith",
        "PROFILE_SHAPE_EXHAUSTED",
        "failed-auction-htf",
        "overnight_inventory_htf",
        "uses_overnight_inventory",
        "not_opening_gap",
    ):
        print(f"HAS {needle}={needle in dst}")


if __name__ == "__main__":
    main()
