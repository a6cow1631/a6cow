"""One-shot: generate failed_auction_htf_v1.py + runner from overnight-inventory templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "overnight_inventory_htf_v1.py"
DST = REPO / "lib" / "a6research" / "failed_auction_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_overnight_inventory_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_failed_auction_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("overnight_inventory_htf", "failed_auction_htf"),
        ("overnight-inventory-htf", "failed-auction-htf"),
        ("OVERNIGHT_INVENTORY_HTF", "FAILED_AUCTION_HTF"),
        ("Overnight Inventory", "Failed Auction"),
        ("overnight inventory", "failed auction"),
        ("InvWith", "FaWith"),
        ("InvFade", "FaFade"),
        ("InvBoth", "FaBoth"),
        ("OVNINVHTF", "FAILAUCHTF"),
        ("THICK_EDGE_OVERNIGHT_INVENTORY", "THICK_EDGE_FAILED_AUCTION"),
        ("thick_edge_overnight_inventory", "thick_edge_failed_auction"),
        ("uses_overnight_inventory", "uses_failed_auction"),
        ("overnight_inventory", "failed_auction"),
        ("assert_overnight_inventory_htf_geometry", "assert_failed_auction_htf_geometry"),
        ("register_overnight_inventory_htf_runners", "register_failed_auction_htf_runners"),
        ("utc_day_overnight_inventory_with_or_fade", "utc_day_failed_auction_fade_or_with"),
        (
            "Market Profile Overnight Inventory Imbalance HTF",
            "Market Profile Failed Auction HTF",
        ),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace(
        'NEXT_FAMILY = "failed-auction-htf"',
        'NEXT_FAMILY = "acceptance-rejection-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "failed-auction-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "acceptance-rejection-htf"',
    )

    if "OVERNIGHT_INVENTORY_PASS_BELOW" not in text:
        text = text.replace(
            "PROFILE_SHAPE_EXHAUSTED = True\n",
            "PROFILE_SHAPE_EXHAUSTED = True\n"
            "OVERNIGHT_INVENTORY_PASS_BELOW = True\n",
        )

    text = text.replace(
        '"profile_shape_exhausted": PROFILE_SHAPE_EXHAUSTED,',
        '"profile_shape_exhausted": PROFILE_SHAPE_EXHAUSTED,\n'
        '        "overnight_inventory_pass_below": OVERNIGHT_INVENTORY_PASS_BELOW,',
    )
    text = text.replace(
        '"profile_shape_exhausted_honored": PROFILE_SHAPE_EXHAUSTED,',
        '"profile_shape_exhausted_honored": PROFILE_SHAPE_EXHAUSTED,\n'
        '            "overnight_inventory_pass_below_honored": OVERNIGHT_INVENTORY_PASS_BELOW,',
    )

    # Imports: drop INV_THRESH / MIN_DEV; add EXT_MIN
    text = text.replace(
        "from a6research.failed_auction_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    INV_THRESH_ATR,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_failed_auction_htf_geometry,\n"
        "    register_failed_auction_htf_runners,\n"
        ")",
        "from a6research.failed_auction_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    EXT_MIN_ATR,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_failed_auction_htf_geometry,\n"
        "    register_failed_auction_htf_runners,\n"
        ")",
    )

    text = text.replace(
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "inv_thresh_atr": INV_THRESH_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
    )
    text = text.replace(
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "min_dev_atr": float(_tf["min_dev_atr"]),\n'
        '                "inv_thresh_atr": float(_tf["inv_thresh_atr"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "ext_min_atr": float(_tf["ext_min_atr"]),\n'
        '                "mode_name": str(_mode),\n',
    )
    text = text.replace(
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "min_dev_atr": float(spec["min_dev_atr"]),\n'
        '            "inv_thresh_atr": float(spec["inv_thresh_atr"]),\n',
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "ext_min_atr": float(spec["ext_min_atr"]),\n',
    )

    text = text.replace(
        '        "min_dev_atr": MIN_DEV_ATR,\n'
        '        "inv_thresh_atr": INV_THRESH_ATR,\n',
        '        "ext_min_atr": EXT_MIN_ATR,\n',
    )

    text = text.replace(
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; min_dev=0.50·ATR; inv_thresh=0.35·ATR; "
        "mode∈{FaWith,FaFade,FaBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/dev/inv_thresh; same modes)",
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; ext_min=0.35·ATR; "
        "mode∈{FaFade,FaWith,FaBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/ext_min; same modes)",
    )

    text = text.replace(
        "Setup: Dalton overnight inventory vs prior close (InvLong/InvShort/InvBal) locked after overnight window → "
        "WITH inventory-conditioned overnight-extreme break / FADE back to prior close\n"
        "         (≠ opening-gap fill/continuation; ≠ single-day VP P/b/D; ≠ multi-day OHLC bracket; ≠ composite VP; ≠ VA migration; ≠ ORR/OTD/OD)\n"
        "         ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim;",
        "Setup: Dalton failed auction vs prior-day H/L — EXT_MIN·ATR probe beyond reference then FADE reclaim through / WITH reverse retest\n"
        "         (≠ overnight inventory ovn_mid vs prior_close; ≠ ORR day-open; ≠ UA single-bar wick; ≠ TurtleSoup; ≠ MMXM)\n"
        "         ≠ overnight-inventory; ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim;",
    )

    text = text.replace(
        "ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape variants",
        "ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory variants",
    )
    text = text.replace(
        "one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape variants",
        "one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory variants",
    )

    text = text.replace(
        "（failed-auction-htf；失敗拍賣；≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
        "（acceptance-rejection-htf；接受／拒絕；≠ failed-auction／≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
    )
    text = text.replace(
        "非 ledge-reclaim／非 value-area-migration／非 composite-profile／非 bracketed-auction／非 profile-shape／非 overnight-inventory＝`",
        "非 ledge-reclaim／非 value-area-migration／非 composite-profile／非 bracketed-auction／非 profile-shape／非 overnight-inventory／非 failed-auction＝`",
    )
    text = text.replace(
        "下一非 overnight-inventory＝failed-auction-htf",
        "下一非 failed-auction＝acceptance-rejection-htf",
    )
    text = text.replace(
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); "
        "composite-profile-htf (FAMILY_EXHAUSTED); bracketed-auction-htf (PASS_BELOW_0P61); "
        "profile-shape-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); "
        "composite-profile-htf (FAMILY_EXHAUSTED); bracketed-auction-htf (PASS_BELOW_0P61); "
        "profile-shape-htf (FAMILY_EXHAUSTED); overnight-inventory-htf (PASS_BELOW_0P61); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
    )

    text = text.replace(
        '"uses_failed_auction": True,\n'
        '            "not_opening_gap": True,\n'
        '            "not_profile_shape": True,\n'
        '            "not_bracketed_auction": True,\n'
        '            "not_composite_profile": True,\n'
        '            "not_value_area_migration": True,\n'
        '            "not_vah_val_static_reclaim": True,',
        '"uses_failed_auction": True,\n'
        '            "not_overnight_inventory": True,\n'
        '            "not_open_rejection_reverse": True,\n'
        '            "not_unfinished_auction": True,\n'
        '            "not_opening_gap": True,\n'
        '            "not_profile_shape": True,\n'
        '            "not_bracketed_auction": True,\n'
        '            "not_composite_profile": True,\n'
        '            "not_value_area_migration": True,\n'
        '            "not_vah_val_static_reclaim": True,',
    )

    text = text.replace(
        "Dalton overnight inventory (InvLong/InvShort/InvBal) locked → "
        "WITH overnight-extreme break / FADE to prior close",
        "Dalton failed auction (prior-day H/L EXT_MIN probe) → "
        "FADE reclaim through / WITH reverse retest",
    )

    # Cell id / evidence filename markers that used I0.35-D0.50 → E0.35
    text = text.replace(
        "B{TOUCH_BAND_ATR:.2f}-I{INV_THRESH_ATR:.2f}-D{MIN_DEV_ATR:.2f}",
        "B{TOUCH_BAND_ATR:.2f}-E{EXT_MIN_ATR:.2f}",
    )
    text = text.replace(
        'f"B{float(spec[\'touch_band_atr\']):.2f}-I{float(spec[\'inv_thresh_atr\']):.2f}-D{float(spec[\'min_dev_atr\']):.2f}"',
        'f"B{float(spec[\'touch_band_atr\']):.2f}-E{float(spec[\'ext_min_atr\']):.2f}"',
    )

    # Runner: add overnight_inventory_pass_below to print keys
    return text


def transform_runner(text: str) -> str:
    text = text.replace("overnight_inventory_htf", "failed_auction_htf")
    text = text.replace("Overnight Inventory", "Failed Auction")
    text = text.replace("InvWith / InvFade", "FaFade / FaWith")
    if "overnight_inventory_pass_below" not in text:
        text = text.replace(
            '                "profile_shape_exhausted": summary.get("profile_shape_exhausted"),\n',
            '                "profile_shape_exhausted": summary.get("profile_shape_exhausted"),\n'
            '                "overnight_inventory_pass_below": summary.get("overnight_inventory_pass_below"),\n',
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
