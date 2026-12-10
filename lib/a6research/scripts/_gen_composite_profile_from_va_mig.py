"""One-shot: generate composite_profile_htf_v1.py + runner from value-area-migration templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "value_area_migration_htf_v1.py"
DST = REPO / "lib" / "a6research" / "composite_profile_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_value_area_migration_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_composite_profile_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("value_area_migration_htf", "composite_profile_htf"),
        ("value-area-migration-htf", "composite-profile-htf"),
        ("VALUE_AREA_MIGRATION_HTF", "COMPOSITE_PROFILE_HTF"),
        ("Value Area Migration", "Composite Profile"),
        ("value area migration", "composite profile"),
        ("VaMigFollow", "CompAccept"),
        ("VaMigReject", "CompReject"),
        ("VaMigBoth", "CompBoth"),
        ("VAMIGHTF", "COMPROFHTF"),
        ("THICK_EDGE_VALUE_AREA_MIGRATION", "THICK_EDGE_COMPOSITE_PROFILE"),
        ("thick_edge_value_area_migration", "thick_edge_composite_profile"),
        ("uses_value_area_migration", "uses_composite_profile"),
        ("value_area_migration", "composite_profile"),
        ("assert_value_area_migration_htf_geometry", "assert_composite_profile_htf_geometry"),
        ("register_value_area_migration_htf_runners", "register_composite_profile_htf_runners"),
        ("utc_day_va_migration_follow_or_reject", "utc_day_composite_profile_accept_or_reject"),
        ("H-COMPROFHTF-", "H-COMPROFHTF-"),  # noop after VAMIGHTF→COMPROFHTF
        ("THICK_EDGE_COMPROFHTF", "THICK_EDGE_COMPROFHTF"),
        ("Market Profile Composite Profile HTF", "Market Profile Multi-Day Composite HTF"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace(
        'NEXT_FAMILY = "composite-profile-htf"',
        'NEXT_FAMILY = "bracketed-auction-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "composite-profile-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "bracketed-auction-htf"',
    )

    if "VALUE_AREA_MIGRATION_EXHAUSTED" not in text:
        text = text.replace(
            "LEDGE_RECLAIM_EXHAUSTED = True\n",
            "LEDGE_RECLAIM_EXHAUSTED = True\n"
            "VALUE_AREA_MIGRATION_EXHAUSTED = True\n",
        )

    text = text.replace(
        '"ledge_reclaim_exhausted": LEDGE_RECLAIM_EXHAUSTED,',
        '"ledge_reclaim_exhausted": LEDGE_RECLAIM_EXHAUSTED,\n'
        '        "value_area_migration_exhausted": VALUE_AREA_MIGRATION_EXHAUSTED,',
    )
    text = text.replace(
        '"ledge_reclaim_exhausted_honored": LEDGE_RECLAIM_EXHAUSTED,',
        '"ledge_reclaim_exhausted_honored": LEDGE_RECLAIM_EXHAUSTED,\n'
        '            "value_area_migration_exhausted_honored": VALUE_AREA_MIGRATION_EXHAUSTED,',
    )

    text = text.replace(
        "from a6research.composite_profile_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    TOUCH_BAND_ATR,\n"
        "    MIN_MIG_ATR,\n"
        "    MIN_DEV_ATR,\n"
        "    BIN_WIDTH_ATR,\n"
        "    VALUE_AREA_FRAC,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_composite_profile_htf_geometry,\n"
        "    register_composite_profile_htf_runners,\n"
        ")",
        "from a6research.composite_profile_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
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
        "    assert_composite_profile_htf_geometry,\n"
        "    register_composite_profile_htf_runners,\n"
        ")",
    )

    text = text.replace('"min_mig_atr": MIN_MIG_ATR,', '"lookback_days": LOOKBACK_DAYS,')
    text = text.replace(
        '"min_mig_atr": float(_tf["min_mig_atr"]),',
        '"lookback_days": int(_tf["lookback_days"]),',
    )
    text = text.replace(
        '"min_mig_atr": float(spec["min_mig_atr"]),',
        '"lookback_days": int(spec["lookback_days"]),',
    )
    text = text.replace(
        'f"-Mig{float(spec[\'min_mig_atr\']):.2f}"',
        'f"-LB{int(spec[\'lookback_days\'])}"',
    )
    text = text.replace(
        'f"min_mig={spec[\'min_mig_atr\']} "',
        'f"lookback={spec[\'lookback_days\']} "',
    )
    text = text.replace('"min_mig_atr":', '"lookback_days":')
    text = text.replace("min_mig_atr", "lookback_days")
    text = text.replace("MIN_MIG_ATR", "LOOKBACK_DAYS")
    text = text.replace("mig={LOOKBACK_DAYS}", "lb={LOOKBACK_DAYS}")

    text = text.replace(
        "Dalton VA migration (prior-day VA mid → today mid ≥min_mig·ATR) → "
        "FOLLOW accept beyond prior edge / REJECT fade today-edge overshoot",
        "Dalton multi-day composite VP (LOOKBACK finished UTC days) locked → "
        "ACCEPT beyond composite VAH/VAL / REJECT fade composite-edge overshoot",
    )
    # After rename the above may already be partially transformed; also cover renamed form:
    text = text.replace(
        "Dalton composite profile (prior-day VA mid → today mid ≥min_mig·ATR) → "
        "FOLLOW accept beyond prior edge / REJECT fade today-edge overshoot",
        "Dalton multi-day composite VP (LOOKBACK finished UTC days) locked → "
        "ACCEPT beyond composite VAH/VAL / REJECT fade composite-edge overshoot",
    )
    text = text.replace(
        "UTC-day Dalton VA migration (prior mid → today mid ≥min_mig) → FOLLOW / REJECT ",
        "UTC-day Dalton composite profile (LOOKBACK-day VP) → ACCEPT / REJECT ",
    )
    text = text.replace(
        "UTC-day Dalton composite profile (prior mid → today mid ≥min_mig) → FOLLOW / REJECT ",
        "UTC-day Dalton composite profile (LOOKBACK-day VP) → ACCEPT / REJECT ",
    )

    # Mechanism block (post MIN_MIG→LOOKBACK rewrite can leave odd strings)
    text = text.replace(
        "Composite Profile HTF: prior-day VA mid locked; today mid migrates ≥"
        f"{'{LOOKBACK_DAYS}'}·ATR → CompAccept accept beyond prior VAH/VAL / "
        f"CompReject fade today-edge overshoot±{'{TOUCH_BAND_ATR}'}·ATR / CompBoth; ",
        "Composite Profile HTF: LOOKBACK-day composite VA locked at day-roll → "
        "CompAccept beyond composite VAH/VAL / "
        f"CompReject fade composite-edge±{'{TOUCH_BAND_ATR}'}·ATR / CompBoth; ",
    )
    # Simpler direct replace of common mangled form:
    mangled = (
        "Composite Profile HTF: prior-day VA mid locked; today mid migrates ≥"
        "{LOOKBACK_DAYS}·ATR → CompAccept accept beyond prior VAH/VAL / "
        "CompReject fade today-edge overshoot±{TOUCH_BAND_ATR}·ATR / CompBoth; "
    )
    clean = (
        "Composite Profile HTF: LOOKBACK-day composite VA locked at day-roll → "
        "CompAccept beyond composite VAH/VAL / "
        "CompReject fade composite-edge±{TOUCH_BAND_ATR}·ATR / CompBoth; "
    )
    text = text.replace(mangled, clean)
    # Also after rename path used "Composite Profile HTF: prior..." from original "Value Area..."
    mangled2 = (
        "Value Area Migration HTF: prior-day VA mid locked; today mid migrates ≥"
    )
    # already renamed to Composite Profile HTF...

    text = text.replace(
        "（composite-profile-htf；多日複合 VP／複合價值區；≠ value-area-migration／≠ ledge-reclaim",
        "（bracketed-auction-htf；多日括價拍賣／括號區間突破或回歸；≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim",
    )
    text = text.replace(
        "非 ledge-reclaim／非 value-area-migration＝`",
        "非 ledge-reclaim／非 value-area-migration／非 composite-profile＝`",
    )
    text = text.replace(
        "下一非 value-area-migration＝composite-profile-htf",
        "下一非 composite-profile＝bracketed-auction-htf",
    )
    text = text.replace(
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE",
        "ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE",
    )
    text = text.replace(
        "／非 ledge-reclaim／非 value-area-migration＝`",
        "／非 ledge-reclaim／非 value-area-migration／非 composite-profile＝`",
    )
    text = text.replace(
        "／非 value-area-migration＝`",
        "／非 value-area-migration／非 composite-profile＝`",
    )

    text = text.replace(
        '"uses_composite_profile": True,\n'
        '            "not_vah_val_static_reclaim": True,',
        '"uses_composite_profile": True,\n'
        '            "not_value_area_migration": True,\n'
        '            "not_vah_val_static_reclaim": True,',
    )

    text = text.replace(
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; min_mig=0.50·ATR; min_dev=0.50·ATR; "
        "bin=0.05·ATR; VA=0.70; mode∈{CompAccept,CompReject,CompBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/mig/dev/bin/VA; same modes)",
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; lookback=5d; min_dev=0.50·ATR; "
        "bin=0.05·ATR; VA=0.70; mode∈{CompAccept,CompReject,CompBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/lookback/dev/bin/VA; same modes)",
    )
    # After lookback_days global replace, min_mig may already be lookback in docstring
    text = text.replace(
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; lookback_days=0.50·ATR; min_dev=0.50·ATR; "
        "bin=0.05·ATR; VA=0.70; mode∈{CompAccept,CompReject,CompBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/mig/dev/bin/VA; same modes)",
        "TF: H1 (TS=48; RT=48; Ready=4; band=0.10·ATR; lookback=5d; min_dev=0.50·ATR; "
        "bin=0.05·ATR; VA=0.70; mode∈{CompAccept,CompReject,CompBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; same band/lookback/dev/bin/VA; same modes)",
    )

    text = text.replace(
        "Setup: Dalton multi-day composite VP (LOOKBACK finished UTC days) locked → "
        "ACCEPT beyond composite VAH/VAL / REJECT fade composite-edge overshoot\n"
        "         (≠ static VAH-VAL reclaim; ≠ ledge shelf; ≠ BR box; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type)\n"
        "         ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
        "Setup: Dalton multi-day composite VP (LOOKBACK finished UTC days) locked → "
        "ACCEPT beyond composite VAH/VAL / REJECT fade composite-edge overshoot\n"
        "         (≠ VA migration single-day mid; ≠ static VAH-VAL reclaim; ≠ ledge shelf; ≠ BR box; ≠ OTF; ≠ BST; ≠ IR; ≠ Spike; ≠ DD/TD/NV day-type)\n"
        "         ≠ value-area-migration; ≠ ledge-reclaim; ≠ vah-val static; ≠ balance-rotation;",
    )

    # Header exhausted list: add value-area-migration
    text = text.replace(
        "one-time-framing / balance-rotation / ledge-reclaim variants",
        "one-time-framing / balance-rotation / ledge-reclaim / value-area-migration variants",
    )

    # Fix int() wrapping for lookback in row dumps that still say float(
    text = text.replace(
        '"lookback_days": float(row.get("lookback_days")',
        '"lookback_days": int(row.get("lookback_days") or 0',
    )
    # disclosure_closest field
    text = text.replace(
        '"lookback_days": row.get("lookback_days"),\n'
        '                "touch_band_atr": row.get("touch_band_atr"),',
        '"lookback_days": row.get("lookback_days"),\n'
        '                "touch_band_atr": row.get("touch_band_atr"),',
    )

    # scope key that became "lookback_days": LOOKBACK_DAYS after replace of min_mig — good
    # But "ready_min" print may still say mig=
    text = text.replace(
        'f"band={TOUCH_BAND_ATR} lb={LOOKBACK_DAYS} '
        'dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1} va={VALUE_AREA_FRAC}"',
        'f"band={TOUCH_BAND_ATR} lb={LOOKBACK_DAYS} '
        'dev={MIN_DEV_ATR} ready_h1={READY_MIN_H1} va={VALUE_AREA_FRAC}"',
    )

    # Remove leftover min_mig references in mechanism that used LOOKBACK as ATR thresh
    text = text.replace(
        "today mid migrates ≥{LOOKBACK_DAYS}·ATR",
        "composite locked over LOOKBACK days",
    )
    text = text.replace(
        "CompAccept accept beyond prior VAH/VAL",
        "CompAccept beyond composite VAH/VAL",
    )
    text = text.replace(
        "CompReject fade today-edge overshoot",
        "CompReject fade composite-edge overshoot",
    )
    text = text.replace(
        "≠ static VAH-VAL reclaim; ≠ ledge shelf;",
        "≠ VA migration single-day mid; ≠ static VAH-VAL reclaim; ≠ ledge shelf;",
    )

    return text


def transform_run(text: str) -> str:
    repls = [
        ("value_area_migration_htf", "composite_profile_htf"),
        ("Value Area Migration", "Composite Profile"),
        ("VaMigFollow / VaMigReject", "CompAccept / CompReject"),
    ]
    for a, b in repls:
        text = text.replace(a, b)
    if "value_area_migration_exhausted" not in text:
        text = text.replace(
            '                "ledge_reclaim_exhausted": summary.get("ledge_reclaim_exhausted"),\n',
            '                "ledge_reclaim_exhausted": summary.get("ledge_reclaim_exhausted"),\n'
            '                "value_area_migration_exhausted": summary.get("value_area_migration_exhausted"),\n',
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
        "MIN_MIG_ATR",
        "VaMig",
        "VAMIGHTF",
        "value_area_migration_htf",
        "min_mig_atr",
    ):
        c = dst.count(needle)
        if c:
            print(f"REMAINING {needle}={c}")
    for needle in (
        "LOOKBACK_DAYS",
        "CompAccept",
        "VALUE_AREA_MIGRATION_EXHAUSTED",
        "bracketed-auction-htf",
        "composite_profile_htf",
    ):
        print(f"HAS {needle}={needle in dst}")


if __name__ == "__main__":
    main()
