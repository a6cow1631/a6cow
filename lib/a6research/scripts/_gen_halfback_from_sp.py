"""One-shot: generate halfback_reclaim_htf_v1.py + runner from SP templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "single_prints_reclaim_htf_v1.py"
DST = REPO / "lib" / "a6research" / "halfback_reclaim_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_single_prints_reclaim_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_halfback_reclaim_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("single_prints_reclaim_htf", "halfback_reclaim_htf"),
        ("single-prints-reclaim-htf", "halfback-reclaim-htf"),
        ("SINGLE_PRINTS_RECLAIM_HTF", "HALFBACK_RECLAIM_HTF"),
        ("Single Prints", "Halfback"),
        ("single-print", "halfback"),
        ("SPHTF", "HBHTF"),
        ("SpBoth", "HbBoth"),
        ("SpLong", "HbLong"),
        ("SpShort", "HbShort"),
        ("BIN0.05-SP3-", ""),
        ("-BIN{float(spec.get('bin_width_atr', 0.05)):.2f}", ""),
        ("-SP{int(spec.get('min_sp_bins', 3))}", ""),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT family after halfback
    text = text.replace(
        'NEXT_FAMILY = "halfback-reclaim-htf"',
        'NEXT_FAMILY = "excess-reclaim-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "halfback-reclaim-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "excess-reclaim-htf"',
    )

    # Add SP_EXHAUSTED flag next to IB_EXHAUSTED
    if "SP_EXHAUSTED" not in text:
        text = text.replace(
            "IB_EXHAUSTED = True\n",
            "IB_EXHAUSTED = True\nSP_EXHAUSTED = True\n",
        )
    if '"sp_exhausted"' not in text:
        text = text.replace(
            '"ib_exhausted": IB_EXHAUSTED,',
            '"ib_exhausted": IB_EXHAUSTED,\n        "sp_exhausted": SP_EXHAUSTED,',
        )
        text = text.replace(
            '"ib_exhausted_honored": IB_EXHAUSTED,',
            '"ib_exhausted_honored": IB_EXHAUSTED,\n            "sp_exhausted_honored": SP_EXHAUSTED,',
        )

    # Fix imports: drop BIN/MIN_SP; keep geometry assert helpers available from strats
    old_imp = """from a6research.halfback_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    BIN_WIDTH_ATR,
    MIN_SP_BINS,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_halfback_reclaim_htf_geometry,
    register_halfback_reclaim_htf_runners,
)"""
    new_imp = """from a6research.halfback_reclaim_htf_strats_v1 import (  # type: ignore  # noqa: E402
    MIN_DEV_ATR,
    TOUCH_BAND_ATR,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_halfback_reclaim_htf_geometry,
    register_halfback_reclaim_htf_runners,
)"""
    if old_imp in text:
        text = text.replace(old_imp, new_imp)
    else:
        # Fallback: strip leftover BIN/MIN_SP import lines
        text = text.replace("    BIN_WIDTH_ATR,\n", "")
        text = text.replace("    MIN_SP_BINS,\n", "")

    # Strip bin/min_sp from TF specs / cell_id / params if still present
    text = text.replace(
        '        "bin_width_atr": BIN_WIDTH_ATR,\n',
        "",
    )
    text = text.replace(
        '        "min_sp_bins": MIN_SP_BINS,\n',
        "",
    )
    text = text.replace(
        '                "bin_width_atr": float(_tf["bin_width_atr"]),\n',
        "",
    )
    text = text.replace(
        '                "min_sp_bins": int(_tf["min_sp_bins"]),\n',
        "",
    )
    text = text.replace(
        '                        "bin_width_atr": float(spec["bin_width_atr"]),\n',
        "",
    )
    text = text.replace(
        '                        "min_sp_bins": int(spec["min_sp_bins"]),\n',
        "",
    )

    # Mechanism / hypothesis wording
    text = text.replace(
        "TPO interior halfback voids",
        "UTC prior/current day range halfback",
    )
    text = text.replace(
        "interior halfback mid",
        "day-range halfback mid",
    )
    text = text.replace(
        "utc_day_interior_sp_extension_then_mid_band_touch_with_reclaim",
        "utc_day_prior_or_developing_halfback_extension_then_mid_band_touch_with_reclaim",
    )
    text = text.replace(
        '"uses_single_prints_reclaim": True',
        '"uses_halfback_reclaim": True,\n            "not_single_prints": True,\n            "not_initial_balance": True',
    )
    text = text.replace(
        '"uses_halfback_reclaim": True',
        '"uses_halfback_reclaim": True',
    )  # noop safety

    # Fix next-family prose that still describes halfback-as-next after rename
    # After family rename, NEXT strings that were halfback became excess only on NEXT_* assigns.
    # Remaining prose in next_step still says halfback description for the NEXT family — rewrite.
    text = text.replace(
        "（excess-reclaim-htf；非缺口：UTC 日前日／當日半途（range halfback）偏離收復；≠ SP／≠ IB／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆季節／超短；oil_mass=0）",
        "（excess-reclaim-htf；Market Profile buying/selling excess／extreme tail 收復；≠ halfback／≠ SP／≠ IB／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM；oil_mass=0）",
    )
    text = text.replace(
        "（excess-reclaim-htf；非缺口：UTC 日前日／當日半途（range halfback）偏離收復；≠ SP／≠ IB／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／LSR／failed-BO／BO-retest／Kaufman ER／meanrev-stat／bar-range／session-range／日曆季節／超短；中低頻；oil_mass=0）",
        "（excess-reclaim-htf；Market Profile buying/selling excess／extreme tail 收復；≠ halfback／≠ SP／≠ IB／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM；中低頻；oil_mass=0）",
    )
    text = text.replace(
        "本族耗盡 → 下一非 SP＝excess-reclaim-htf",
        "本族耗盡 → 下一非 halfback＝excess-reclaim-htf",
    )
    text = text.replace(
        "非 IB／非 SP＝`{NEXT_FAMILY}",
        "非 IB／非 SP／非 halfback＝`{NEXT_FAMILY}",
    )
    text = text.replace(
        "非 IB／非 SP＝`{NEXT_FAMILY_IF_PASS_BELOW}",
        "非 IB／非 SP／非 halfback＝`{NEXT_FAMILY_IF_PASS_BELOW}",
    )
    # Fix double-path: after SP→HB rename, "下一非 SP" may remain
    text = text.replace("下一非 SP＝excess-reclaim-htf", "下一非 halfback＝excess-reclaim-htf")
    text = text.replace("handoff_to", "handoff_to")  # keep

    # Docstring setup line
    text = text.replace(
        "Setup: UTC-day TPO interior halfback",
        "Setup: UTC prior-day (fallback developing current-day) range halfback",
    )
    text = text.replace(
        "visitation count==1 contiguous bins",
        "day H/L midpoint",
    )
    text = text.replace(
        "bin_width=0.05·ATR; min_sp=3; ",
        "",
    )
    text = text.replace(
        "bin_width=0.05·ATR; min_sp_bins=3; ",
        "",
    )

    # Scope mechanism leftover SP language
    text = text.replace(
        "Halfback reclaim HTF: UTC-day TPO bins@",
        "Halfback reclaim HTF: UTC prior-day range mid (fallback developing day mid); frozen knobs; was-SP-template:",
    )

    # Remove leftover references to BIN_WIDTH_ATR / MIN_SP_BINS in prints / scope
    text = text.replace(
        " f\"bin={BIN_WIDTH_ATR} min_sp={MIN_SP_BINS}\"",
        ' ""',
    )
    text = text.replace(
        '        "bin_width_atr": BIN_WIDTH_ATR,\n',
        "",
    )
    text = text.replace(
        '        "min_sp_bins": MIN_SP_BINS,\n',
        "",
    )
    text = text.replace(
        "f\"bin={BIN_WIDTH_ATR} min_sp={MIN_SP_BINS} \"",
        '""',
    )
    text = text.replace(
        "bin={BIN_WIDTH_ATR} min_sp={MIN_SP_BINS} ",
        "",
    )

    # Hypothesis should mention halfback distinctly
    text = text.replace(
        "halfback-reclaim ",
        "halfback-reclaim ",
    )
    text = text.replace(
        "UTC-day-TPO-interior-SP",
        "UTC-prior-or-developing-day-range-halfback",
    )
    text = text.replace(
        "≠ IB; ≠ HVN/LVN",
        "≠ SP; ≠ IB; ≠ HVN/LVN",
    )
    text = text.replace(
        "≠ halfback-reclaim / vah-val",
        "≠ single-prints-reclaim / initial-balance-reclaim / vah-val",
    )
    # After rename, exhausted list may say halfback-reclaim-htf (FAMILY_EXHAUSTED) wrongly for SP
    # Restore SP exhaustion in exhausted_context if it got renamed
    text = text.replace(
        "hvn-lvn-reclaim-htf (FAMILY_EXHAUSTED); halfback-reclaim-htf (FAMILY_EXHAUSTED)",
        "hvn-lvn-reclaim-htf (FAMILY_EXHAUSTED); initial-balance-reclaim-htf (FAMILY_EXHAUSTED); single-prints-reclaim-htf (FAMILY_EXHAUSTED)",
    )
    # If IB was renamed away from exhausted context:
    if "initial-balance-reclaim-htf (FAMILY_EXHAUSTED)" not in text:
        text = text.replace(
            "hvn-lvn-reclaim-htf (FAMILY_EXHAUSTED)",
            "hvn-lvn-reclaim-htf (FAMILY_EXHAUSTED); initial-balance-reclaim-htf (FAMILY_EXHAUSTED); single-prints-reclaim-htf (FAMILY_EXHAUSTED)",
        )

    # no_sp_restart / no_ib_restart in red lines
    if '"no_sp_restart"' not in text:
        text = text.replace(
            '"no_hvn_lvn_restart": True,',
            '"no_hvn_lvn_restart": True,\n            "no_ib_restart": True,\n            "no_sp_restart": True,',
        )

    # uses flags: not_single_prints already added; ensure not_initial_balance
    if '"not_initial_balance"' not in text:
        text = text.replace(
            '"not_hvn_lvn": True,',
            '"not_hvn_lvn": True,\n            "not_initial_balance": True,\n            "not_single_prints": True,',
        )

    # Remove leftover bin_width / min_sp from summary passers / closest if present
    text = text.replace(
        '                "bin_width_atr": r.get("bin_width_atr"),\n',
        "",
    )
    text = text.replace(
        '                "min_sp_bins": r.get("min_sp_bins"),\n',
        "",
    )
    text = text.replace(
        '            "bin_width_atr": int(spec["bin_width_atr"]) if False else float(spec.get("bin_width_atr") or 0),\n',
        "",
    )

    # Fix cell_id builder leftovers
    # After removing BIN/SP fragments, cell_id should be clean HBHTF form.
    # Also remove params that reference missing keys
    text = text.replace(
        '                        "bin_width_atr": float(spec.get("bin_width_atr", 0.05)),\n',
        "",
    )
    text = text.replace(
        '                        "min_sp_bins": int(spec.get("min_sp_bins", 3)),\n',
        "",
    )

    # Print line cleanup
    text = text.replace(
        " f\"bin={spec.get('bin_width_atr')} min_sp={spec.get('min_sp_bins')}\"",
        "",
    )

    # Evidence kind / wave already renamed via SINGLE_PRINTS→HALFBACK

    # Doc header upstream note
    text = text.replace(
        "hvn-lvn / vah-val / poc / vwap / nyog",
        "single-prints / ib / hvn-lvn / vah-val / poc / vwap / nyog",
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("single_prints_reclaim_htf", "halfback_reclaim_htf")
    text = text.replace("single-prints", "halfback")
    text = text.replace("SP / IB", "halfback / SP / IB")
    # Add sp_exhausted / ib_exhausted to runner print keys if present
    if "ib_exhausted" not in text:
        text = text.replace(
            '"hvn_lvn_exhausted": summary.get("hvn_lvn_exhausted"),',
            '"hvn_lvn_exhausted": summary.get("hvn_lvn_exhausted"),\n                "ib_exhausted": summary.get("ib_exhausted"),\n                "sp_exhausted": summary.get("sp_exhausted"),',
        )
    else:
        if "sp_exhausted" not in text:
            text = text.replace(
                '"ib_exhausted": summary.get("ib_exhausted"),',
                '"ib_exhausted": summary.get("ib_exhausted"),\n                "sp_exhausted": summary.get("sp_exhausted"),',
            )
    text = text.replace(
        "UTC-day Initial Balance",
        "UTC-day prior/current range halfback",
    )
    text = text.replace(
        "Thick-edge UTC-day TPO interior single-print",
        "Thick-edge UTC-day prior/current range halfback",
    )
    # After first replace, title may be halfback already
    if "CLI:" in text and "halfback" not in text.split("\n", 1)[0].lower():
        text = '"""CLI: thick-edge UTC-day prior/current range halfback reclaim IS-stable scan."""\n' + "\n".join(
            text.split("\n")[1:]
        )
    return text


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    out = transform(raw)
    DST.write_text(out, encoding="utf-8")
    print(f"wrote {DST} ({len(out)} chars)")

    run_raw = RUN_SRC.read_text(encoding="utf-8")
    run_out = transform_runner(run_raw)
    RUN_DST.write_text(run_out, encoding="utf-8")
    print(f"wrote {RUN_DST} ({len(run_out)} chars)")


if __name__ == "__main__":
    main()
