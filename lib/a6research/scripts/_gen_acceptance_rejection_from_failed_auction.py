"""One-shot: generate acceptance_rejection_htf_v1.py + runner from failed-auction templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "failed_auction_htf_v1.py"
DST = REPO / "lib" / "a6research" / "acceptance_rejection_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_failed_auction_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_acceptance_rejection_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("failed_auction_htf", "acceptance_rejection_htf"),
        ("failed-auction-htf", "acceptance-rejection-htf"),
        ("FAILED_AUCTION_HTF", "ACCEPTANCE_REJECTION_HTF"),
        ("Failed Auction", "Acceptance Rejection"),
        ("failed auction", "acceptance rejection"),
        ("FaWith", "ArAccept"),
        ("FaFade", "ArReject"),
        ("FaBoth", "ArBoth"),
        ("FAILAUCHTF", "ACCREJHTF"),
        ("THICK_EDGE_FAILED_AUCTION", "THICK_EDGE_ACCEPTANCE_REJECTION"),
        ("thick_edge_failed_auction", "thick_edge_acceptance_rejection"),
        ("uses_failed_auction", "uses_acceptance_rejection"),
        ("failed_auction", "acceptance_rejection"),
        ("assert_failed_auction_htf_geometry", "assert_acceptance_rejection_htf_geometry"),
        ("register_failed_auction_htf_runners", "register_acceptance_rejection_htf_runners"),
        ("utc_day_failed_auction_fade_or_with", "utc_day_acceptance_rejection_dwell"),
        (
            "Market Profile Failed Auction HTF",
            "Market Profile Acceptance Rejection HTF",
        ),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace(
        'NEXT_FAMILY = "acceptance-rejection-htf"',
        'NEXT_FAMILY = "volatility-compression-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "acceptance-rejection-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "volatility-compression-htf"',
    )

    if "FAILED_AUCTION_EXHAUSTED" not in text:
        text = text.replace(
            "OVERNIGHT_INVENTORY_PASS_BELOW = True\n",
            "OVERNIGHT_INVENTORY_PASS_BELOW = True\n"
            "FAILED_AUCTION_EXHAUSTED = True\n",
        )

    text = text.replace(
        '"overnight_inventory_pass_below": OVERNIGHT_INVENTORY_PASS_BELOW,',
        '"overnight_inventory_pass_below": OVERNIGHT_INVENTORY_PASS_BELOW,\n'
        '        "failed_auction_exhausted": FAILED_AUCTION_EXHAUSTED,',
    )
    text = text.replace(
        '"overnight_inventory_pass_below_honored": OVERNIGHT_INVENTORY_PASS_BELOW,',
        '"overnight_inventory_pass_below_honored": OVERNIGHT_INVENTORY_PASS_BELOW,\n'
        '            "failed_auction_exhausted_honored": FAILED_AUCTION_EXHAUSTED,',
    )

    # Imports: drop TOUCH_BAND; keep EXT_MIN; add ACCEPT_MIN
    text = text.replace(
        "from a6research.acceptance_rejection_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    EXT_MIN_ATR,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_acceptance_rejection_htf_geometry,\n"
        "    register_acceptance_rejection_htf_runners,\n"
        ")",
        "from a6research.acceptance_rejection_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    EXT_MIN_ATR,\n"
        "    ACCEPT_MIN_H1,\n"
        "    ACCEPT_MIN_H4,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_acceptance_rejection_htf_geometry,\n"
        "    register_acceptance_rejection_htf_runners,\n"
        ")",
    )

    text = text.replace(
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
    )
    # H1 ready accept_min
    text = text.replace(
        '        "ready_min_bars": READY_MIN_H1,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
        '        "ready_min_bars": READY_MIN_H1,\n'
        '        "accept_min_bars": ACCEPT_MIN_H1,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
    )
    text = text.replace(
        '        "ready_min_bars": READY_MIN_H4,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
        '        "ready_min_bars": READY_MIN_H4,\n'
        '        "accept_min_bars": ACCEPT_MIN_H4,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
    )

    text = text.replace(
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "ext_min_atr": float(_tf["ext_min_atr"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "ext_min_atr": float(_tf["ext_min_atr"]),\n'
        '                "accept_min_bars": int(_tf["accept_min_bars"]),\n'
        '                "mode_name": str(_mode),\n',
    )
    text = text.replace(
        '            "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '            "ext_min_atr": float(spec["ext_min_atr"]),\n',
        '            "ext_min_atr": float(spec["ext_min_atr"]),\n'
        '            "accept_min_bars": int(spec["accept_min_bars"]),\n',
    )

    text = text.replace(
        '        "ext_min_atr": EXT_MIN_ATR,\n',
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "accept_min_h1": ACCEPT_MIN_H1,\n'
        '        "accept_min_h4": ACCEPT_MIN_H4,\n',
        1,
    )

    text = text.replace(
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; ext_min=0.35·ATR; "
        "mode∈{ArReject,ArAccept,ArBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/ext_min; same modes)",
        "TF: H1 (TS=48; RT=48; Ready=4; AcceptMin=3; ext_min=0.35·ATR; "
        "mode∈{ArReject,ArAccept,ArBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; AcceptMin=2; same ext_min; same modes)",
    )

    text = text.replace(
        "Setup: Dalton acceptance rejection vs prior-day H/L — EXT_MIN·ATR probe beyond reference then FADE reclaim through / WITH reverse retest\n"
        "         (≠ overnight inventory ovn_mid vs prior_close; ≠ ORR day-open; ≠ UA single-bar wick; ≠ TurtleSoup; ≠ MMXM)\n"
        "         ≠ overnight-inventory; ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim;",
        "Setup: Dalton acceptance/rejection vs prior-day H/L — EXT_MIN·ATR probe then DWELL bars beyond reference:\n"
        "         ArAccept=dwell≥AcceptMin WITH continuation; ArReject=short-dwell reclaim FADE (≠ FaFade instant-only)\n"
        "         (≠ failed-auction instant re-pierce; ≠ overnight inventory; ≠ ORR; ≠ UA)\n"
        "         ≠ failed-auction; ≠ overnight-inventory; ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim;",
    )

    text = text.replace(
        "ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory variants",
        "ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction variants",
    )

    text = text.replace(
        "（volatility-compression-htf；接受／拒絕；≠ failed-auction／≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
        "（volatility-compression-htf；波動壓縮突破；≠ acceptance-rejection／≠ failed-auction／≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
    )
    # Fix over-replaced NEXT Chinese from Fa→Ar rename path
    text = text.replace(
        "（acceptance-rejection-htf；接受／拒絕；≠ failed-auction／≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
        "（volatility-compression-htf；波動壓縮突破；≠ acceptance-rejection／≠ failed-auction／≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
    )

    text = text.replace(
        "非 ledge-reclaim／非 value-area-migration／非 composite-profile／非 bracketed-auction／非 profile-shape／非 overnight-inventory／非 failed-auction＝`",
        "非 ledge-reclaim／非 value-area-migration／非 composite-profile／非 bracketed-auction／非 profile-shape／非 overnight-inventory／非 failed-auction／非 acceptance-rejection＝`",
    )
    text = text.replace(
        "下一非 failed-auction＝acceptance-rejection-htf",
        "下一非 acceptance-rejection＝volatility-compression-htf",
    )
    text = text.replace(
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); "
        "composite-profile-htf (FAMILY_EXHAUSTED); bracketed-auction-htf (PASS_BELOW_0P61); "
        "profile-shape-htf (FAMILY_EXHAUSTED); overnight-inventory-htf (PASS_BELOW_0P61); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); "
        "composite-profile-htf (FAMILY_EXHAUSTED); bracketed-auction-htf (PASS_BELOW_0P61); "
        "profile-shape-htf (FAMILY_EXHAUSTED); overnight-inventory-htf (PASS_BELOW_0P61); "
        "failed-auction-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
    )

    text = text.replace(
        '"uses_acceptance_rejection": True,\n'
        '            "not_overnight_inventory": True,\n'
        '            "not_open_rejection_reverse": True,\n'
        '            "not_unfinished_auction": True,\n',
        '"uses_acceptance_rejection": True,\n'
        '            "not_failed_auction": True,\n'
        '            "not_overnight_inventory": True,\n'
        '            "not_open_rejection_reverse": True,\n'
        '            "not_unfinished_auction": True,\n',
    )

    text = text.replace(
        "Dalton acceptance rejection (prior-day H/L EXT_MIN probe) → "
        "FADE reclaim through / WITH reverse retest",
        "Dalton acceptance/rejection (prior-day H/L EXT_MIN probe + dwell) → "
        "ArAccept WITH / ArReject short-dwell FADE",
    )

    # Cell id markers: B0.10-E0.35 → E0.35-A{accept}
    text = text.replace(
        "B{TOUCH_BAND_ATR:.2f}-E{EXT_MIN_ATR:.2f}",
        "E{EXT_MIN_ATR:.2f}-A{accept_min}",
    )
    text = text.replace(
        'f"B{float(spec[\'touch_band_atr\']):.2f}-E{float(spec[\'ext_min_atr\']):.2f}"',
        'f"E{float(spec[\'ext_min_atr\']):.2f}-A{int(spec[\'accept_min_bars\'])}"',
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("failed_auction_htf", "acceptance_rejection_htf")
    text = text.replace("Failed Auction", "Acceptance Rejection")
    text = text.replace("ArReject / ArAccept", "ArReject / ArAccept")
    text = text.replace("FaFade / FaWith", "ArReject / ArAccept")
    if "failed_auction_exhausted" not in text:
        text = text.replace(
            '                "overnight_inventory_pass_below": summary.get("overnight_inventory_pass_below"),\n',
            '                "overnight_inventory_pass_below": summary.get("overnight_inventory_pass_below"),\n'
            '                "failed_auction_exhausted": summary.get("failed_auction_exhausted"),\n',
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
