"""One-shot: generate buying_selling_tail_htf_v1.py + runner from IR templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "initiative_responsive_htf_v1.py"
DST = REPO / "lib" / "a6research" / "buying_selling_tail_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_initiative_responsive_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_buying_selling_tail_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("initiative_responsive_htf", "buying_selling_tail_htf"),
        ("initiative-responsive-htf", "buying-selling-tail-htf"),
        ("INITIATIVE_RESPONSIVE_HTF", "BUYING_SELLING_TAIL_HTF"),
        ("InitiativeResponsive", "BuyingSellingTail"),
        ("Initiative/Responsive", "Buying/Selling Tail"),
        ("initiative/responsive", "buying/selling tail"),
        ("Initiative WITH", "Tail WITH"),
        ("Responsive FADE", "early-tail WITH"),
        ("IRHTF", "BSTHTF"),
        ("IrBoth", "TailBoth"),
        ("IrInit", "TailBuy"),
        ("IrResp", "TailSell"),
        ("THICK_EDGE_INITIATIVE_RESPONSIVE", "THICK_EDGE_BUYING_SELLING_TAIL"),
        ("thick_edge_initiative_responsive", "thick_edge_buying_selling_tail"),
        ("uses_initiative_responsive_activity", "uses_buying_selling_tail_early"),
        ("initiative_responsive_activity", "buying_selling_tail_early"),
        ("assert_initiative_responsive_htf_geometry", "assert_buying_selling_tail_htf_geometry"),
        ("register_initiative_responsive_htf_runners", "register_buying_selling_tail_htf_runners"),
        ("H-IRHTF-", "H-BSTHTF-"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # NEXT after BST → one-time-framing (Dalton activity; ≠ early tail)
    text = text.replace(
        'NEXT_FAMILY = "buying-selling-tail-htf"',
        'NEXT_FAMILY = "one-time-framing-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "buying-selling-tail-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "one-time-framing-htf"',
    )

    # Mark IR exhausted
    if "INITIATIVE_RESPONSIVE_EXHAUSTED" not in text:
        text = text.replace(
            "SPIKE_DAY_EXHAUSTED = True\n"
            "MP_DAYTYPE_PAUSED = True\n",
            "SPIKE_DAY_EXHAUSTED = True\n"
            "MP_DAYTYPE_PAUSED = True\n"
            "INITIATIVE_RESPONSIVE_EXHAUSTED = True\n",
        )
    if '"initiative_responsive_exhausted"' not in text:
        text = text.replace(
            '"mp_daytype_paused": MP_DAYTYPE_PAUSED,',
            '"mp_daytype_paused": MP_DAYTYPE_PAUSED,\n'
            '        "initiative_responsive_exhausted": INITIATIVE_RESPONSIVE_EXHAUSTED,',
        )
        text = text.replace(
            '"mp_daytype_pause_honored": MP_DAYTYPE_PAUSED,',
            '"mp_daytype_pause_honored": MP_DAYTYPE_PAUSED,\n'
            '            "initiative_responsive_exhausted_honored": INITIATIVE_RESPONSIVE_EXHAUSTED,',
        )

    # Import block → BST knobs
    text = text.replace(
        "from a6research.buying_selling_tail_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_EXT_ATR,\n"
        "    MAX_OPP_EXT_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_buying_selling_tail_htf_geometry,\n"
        "    register_buying_selling_tail_htf_runners,\n"
        ")",
        "from a6research.buying_selling_tail_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    MIN_LEAVE_ATR,\n"
        "    TOUCH_BAND_ATR,\n"
        "    BIN_WIDTH_ATR,\n"
        "    MIN_TAIL_BINS,\n"
        "    FORM_WINDOW_H1,\n"
        "    FORM_WINDOW_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_buying_selling_tail_htf_geometry,\n"
        "    register_buying_selling_tail_htf_runners,\n"
        ")",
    )

    # TF_SPECS
    text = text.replace(
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "ready_min_bars": READY_MIN_H1,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n'
        '        "minutes": 240,\n'
        '        "min_children": 8,\n'
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "ready_min_bars": READY_MIN_H4,\n'
        '        "min_ext_atr": MIN_EXT_ATR,\n'
        '        "max_opp_ext_atr": MAX_OPP_EXT_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "form_window_bars": FORM_WINDOW_H1,\n'
        '        "min_leave_atr": MIN_LEAVE_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "min_tail_bins": MIN_TAIL_BINS,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n'
        '        "minutes": 240,\n'
        '        "min_children": 8,\n'
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "form_window_bars": FORM_WINDOW_H4,\n'
        '        "min_leave_atr": MIN_LEAVE_ATR,\n'
        '        "touch_band_atr": TOUCH_BAND_ATR,\n'
        '        "bin_width_atr": BIN_WIDTH_ATR,\n'
        '        "min_tail_bins": MIN_TAIL_BINS,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "]",
    )

    # SPECS build loop
    text = text.replace(
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "ready_min_bars": int(_tf["ready_min_bars"]),\n'
        '                "min_ext_atr": float(_tf["min_ext_atr"]),\n'
        '                "max_opp_ext_atr": float(_tf["max_opp_ext_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n',
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "form_window_bars": int(_tf["form_window_bars"]),\n'
        '                "min_leave_atr": float(_tf["min_leave_atr"]),\n'
        '                "touch_band_atr": float(_tf["touch_band_atr"]),\n'
        '                "bin_width_atr": float(_tf["bin_width_atr"]),\n'
        '                "min_tail_bins": int(_tf["min_tail_bins"]),\n',
    )

    # cell_id
    text = text.replace(
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-Ready{int(spec[\'ready_min_bars\'])}"\n'
        '        f"-E{float(spec[\'min_ext_atr\']):.2f}"\n'
        '        f"-O{float(spec[\'max_opp_ext_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n',
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-FW{int(spec[\'form_window_bars\'])}"\n'
        '        f"-L{float(spec[\'min_leave_atr\']):.2f}"\n'
        '        f"-B{float(spec[\'touch_band_atr\']):.2f}"\n'
        '        f"-Bin{float(spec[\'bin_width_atr\']):.2f}"\n'
        '        f"-T{int(spec[\'min_tail_bins\'])}"\n',
    )

    # book params
    text = text.replace(
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "ready_min_bars": int(spec["ready_min_bars"]),\n'
        '                        "min_ext_atr": float(spec["min_ext_atr"]),\n'
        '                        "max_opp_ext_atr": float(spec["max_opp_ext_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n',
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "form_window_bars": int(spec["form_window_bars"]),\n'
        '                        "min_leave_atr": float(spec["min_leave_atr"]),\n'
        '                        "touch_band_atr": float(spec["touch_band_atr"]),\n'
        '                        "bin_width_atr": float(spec["bin_width_atr"]),\n'
        '                        "min_tail_bins": int(spec["min_tail_bins"]),\n',
    )
    text = text.replace(
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"ready_min={spec[\'ready_min_bars\']} "\n'
        '                        f"min_ext={spec[\'min_ext_atr\']} "\n'
        '                        f"max_opp={spec[\'max_opp_ext_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n',
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"form_window={spec[\'form_window_bars\']} "\n'
        '                        f"min_leave={spec[\'min_leave_atr\']} "\n'
        '                        f"touch_band={spec[\'touch_band_atr\']} "\n'
        '                        f"bin={spec[\'bin_width_atr\']} "\n'
        '                        f"min_tail={spec[\'min_tail_bins\']} "\n',
    )

    # Docstring / mechanism blurbs that still say prior-day mid after rename
    text = text.replace(
        "prior-day mid as *value* proxy ∧ extension beyond that value → Tail WITH *or*\n"
        "      early-tail WITH (auction activity type — not a day-type label).",
        "early UTC-day FORM_WINDOW TPO buying/selling tail lock → leave ≥min_leave →\n"
        "      WITH retest (buy-tail→long / sell-tail→short; ≠ excess full-day ≥2).",
    )
    text = text.replace(
        "Setup: prior UTC-day mid = value; one-sided extension ≥min_ext → Initiative WITH or Responsive FADE on value_mid±band retest\n"
        "         (≠ Spike late-body fade; ≠ DD/TD/NV/Normal/Neutral day-type; ≠ RE beyond-IB; ≠ Excess residual)",
        "Setup: early FORM_WINDOW TPO extreme singles (MIN_TAIL=1) → leave ≥min_leave → WITH retest of locked tail mid\n"
        "         (≠ Spike late-body fade; ≠ IR prior-mid activity; ≠ Excess full-day ≥2 reclaim; ≠ DD/TD/NV day-type)",
    )
    # Fix remaining IR wording after IrInit/IrResp rename may have broken Chinese next strings
    text = text.replace(
        "非 initiative-responsive",
        "非 buying-selling-tail",
    )
    text = text.replace(
        "非 initiative-responsive＝",
        "非 buying-selling-tail＝",
    )
    # Ensure exhausted list mentions IR
    if "initiative-responsive-htf (FAMILY_EXHAUSTED)" not in text and "initiative-responsive" in text:
        text = text.replace(
            "spike-day-htf (FAMILY_EXHAUSTED)",
            "spike-day-htf (FAMILY_EXHAUSTED); initiative-responsive-htf (FAMILY_EXHAUSTED)",
        )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("initiative_responsive_htf", "buying_selling_tail_htf")
    text = text.replace(
        "UTC-day Dalton Initiative/Responsive (prior-day mid Init WITH / Resp FADE)",
        "UTC-day Dalton early Buying/Selling Tail (early TPO WITH leave/retest)",
    )
    # Add IR exhausted to CLI print if present
    if "initiative_responsive_exhausted" not in text:
        text = text.replace(
            '"mp_daytype_paused": summary.get("mp_daytype_paused"),',
            '"mp_daytype_paused": summary.get("mp_daytype_paused"),\n'
            '                "initiative_responsive_exhausted": summary.get("initiative_responsive_exhausted"),',
        )
    return text


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    DST.write_text(transform(raw), encoding="utf-8")
    run_raw = RUN_SRC.read_text(encoding="utf-8")
    RUN_DST.write_text(transform_runner(run_raw), encoding="utf-8")
    print(f"wrote {DST}")
    print(f"wrote {RUN_DST}")


if __name__ == "__main__":
    main()
