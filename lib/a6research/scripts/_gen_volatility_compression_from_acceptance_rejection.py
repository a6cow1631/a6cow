"""One-shot: generate volatility_compression_htf_v1.py + runner from acceptance-rejection templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "acceptance_rejection_htf_v1.py"
DST = REPO / "lib" / "a6research" / "volatility_compression_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_acceptance_rejection_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_volatility_compression_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("acceptance_rejection_htf", "volatility_compression_htf"),
        ("acceptance-rejection-htf", "volatility-compression-htf"),
        ("ACCEPTANCE_REJECTION_HTF", "VOLATILITY_COMPRESSION_HTF"),
        ("Acceptance Rejection", "Volatility Compression"),
        ("acceptance rejection", "volatility compression"),
        ("ArAccept", "VcBreak"),
        ("ArReject", "VcFade"),
        ("ArBoth", "VcBoth"),
        ("ACCREJHTF", "VOLCOMPHTF"),
        ("THICK_EDGE_ACCEPTANCE_REJECTION", "THICK_EDGE_VOLATILITY_COMPRESSION"),
        ("thick_edge_acceptance_rejection", "thick_edge_volatility_compression"),
        ("uses_acceptance_rejection", "uses_volatility_compression"),
        ("acceptance_rejection", "volatility_compression"),
        (
            "assert_acceptance_rejection_htf_geometry",
            "assert_volatility_compression_htf_geometry",
        ),
        (
            "register_acceptance_rejection_htf_runners",
            "register_volatility_compression_htf_runners",
        ),
        (
            "utc_day_acceptance_rejection_dwell",
            "atr_ratio_compression_box_break",
        ),
        (
            "Market Profile Acceptance Rejection HTF",
            "ATR-ratio Volatility Compression HTF",
        ),
        (
            "UTC-day Market Profile Multi-Day Acceptance Rejection HTF",
            "ATR-ratio Volatility Compression Break HTF",
        ),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Next family after this one = return-autocorr-fade (BAR_PATTERN pause guidance)
    text = text.replace(
        'NEXT_FAMILY = "volatility-compression-htf"',
        'NEXT_FAMILY = "return-autocorr-fade-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "volatility-compression-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "return-autocorr-fade-htf"',
    )

    if "ACCEPTANCE_REJECTION_PASS_BELOW" not in text:
        text = text.replace(
            "FAILED_AUCTION_EXHAUSTED = True\n",
            "FAILED_AUCTION_EXHAUSTED = True\n"
            "ACCEPTANCE_REJECTION_PASS_BELOW = True\n",
        )

    text = text.replace(
        '"failed_auction_exhausted": FAILED_AUCTION_EXHAUSTED,',
        '"failed_auction_exhausted": FAILED_AUCTION_EXHAUSTED,\n'
        '        "acceptance_rejection_pass_below": ACCEPTANCE_REJECTION_PASS_BELOW,',
    )
    text = text.replace(
        '"failed_auction_exhausted_honored": FAILED_AUCTION_EXHAUSTED,',
        '"failed_auction_exhausted_honored": FAILED_AUCTION_EXHAUSTED,\n'
        '            "acceptance_rejection_pass_below_honored": ACCEPTANCE_REJECTION_PASS_BELOW,',
    )

    # Imports: map ACCEPT_MIN→FADE_MAX / READY→COMP_MIN; add COMP_/BOX_
    text = text.replace(
        "from a6research.volatility_compression_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    EXT_MIN_ATR,\n"
        "    ACCEPT_MIN_H1,\n"
        "    ACCEPT_MIN_H4,\n"
        "    READY_MIN_H1,\n"
        "    READY_MIN_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_volatility_compression_htf_geometry,\n"
        "    register_volatility_compression_htf_runners,\n"
        ")",
        "from a6research.volatility_compression_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    EXT_MIN_ATR,\n"
        "    COMP_RATIO,\n"
        "    COMP_LOOK,\n"
        "    COMP_MIN_H1,\n"
        "    COMP_MIN_H4,\n"
        "    BOX_N_H1,\n"
        "    BOX_N_H4,\n"
        "    FADE_MAX_H1,\n"
        "    FADE_MAX_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_volatility_compression_htf_geometry,\n"
        "    register_volatility_compression_htf_runners,\n"
        ")",
    )

    # TF_SPECS H1
    text = text.replace(
        '        "time_stop_bars": 48,\n'
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "ready_min_bars": READY_MIN_H1,\n'
        '        "accept_min_bars": ACCEPT_MIN_H1,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
        '        "time_stop_bars": 48,\n'
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "comp_min_bars": COMP_MIN_H1,\n'
        '        "fade_max_bars": FADE_MAX_H1,\n'
        '        "box_n": BOX_N_H1,\n'
        '        "comp_ratio": COMP_RATIO,\n'
        '        "comp_look": COMP_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
    )
    text = text.replace(
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "ready_min_bars": READY_MIN_H4,\n'
        '        "accept_min_bars": ACCEPT_MIN_H4,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "comp_min_bars": COMP_MIN_H4,\n'
        '        "fade_max_bars": FADE_MAX_H4,\n'
        '        "box_n": BOX_N_H4,\n'
        '        "comp_ratio": COMP_RATIO,\n'
        '        "comp_look": COMP_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
    )

    # SPECS_BUILD fields
    text = text.replace(
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "ready_min_bars": int(_tf["ready_min_bars"]),\n'
        '                "ext_min_atr": float(_tf["ext_min_atr"]),\n'
        '                "accept_min_bars": int(_tf["accept_min_bars"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "comp_min_bars": int(_tf["comp_min_bars"]),\n'
        '                "fade_max_bars": int(_tf["fade_max_bars"]),\n'
        '                "box_n": int(_tf["box_n"]),\n'
        '                "comp_ratio": float(_tf["comp_ratio"]),\n'
        '                "comp_look": int(_tf["comp_look"]),\n'
        '                "ext_min_atr": float(_tf["ext_min_atr"]),\n'
        '                "mode_name": str(_mode),\n',
    )

    # cell_id
    text = text.replace(
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-Ready{int(spec[\'ready_min_bars\'])}"\n'
        '        f"-E{float(spec[\'ext_min_atr\']):.2f}"\n'
        '        f"-A{int(spec[\'accept_min_bars\'])}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-Cmin{int(spec[\'comp_min_bars\'])}"\n'
        '        f"-Box{int(spec[\'box_n\'])}"\n'
        '        f"-E{float(spec[\'ext_min_atr\']):.2f}"\n'
        '        f"-Fade{int(spec[\'fade_max_bars\'])}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
    )

    # build_books params
    text = text.replace(
        '                        "mode_name": str(spec["mode_name"]),\n'
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "ready_min_bars": int(spec["ready_min_bars"]),\n'
        '                        "ext_min_atr": float(spec["ext_min_atr"]),\n'
        '                        "accept_min_bars": int(spec["accept_min_bars"]),\n',
        '                        "mode_name": str(spec["mode_name"]),\n'
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "comp_min_bars": int(spec["comp_min_bars"]),\n'
        '                        "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '                        "box_n": int(spec["box_n"]),\n'
        '                        "comp_ratio": float(spec["comp_ratio"]),\n'
        '                        "comp_look": int(spec["comp_look"]),\n'
        '                        "ext_min_atr": float(spec["ext_min_atr"]),\n',
    )

    text = text.replace(
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"ready_min={spec[\'ready_min_bars\']} "\n'
        '                        f"ext={spec[\'ext_min_atr\']} "\n'
        '                        f"accept_min={spec[\'accept_min_bars\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n'
        "                        f\"UTC-day Dalton acceptance/rejection (prior-day H/L EXT probe + dwell → VcBreak WITH / VcFade short-dwell FADE) \"\n"
        '                        f"(≠ failed-auction; ≠ overnight-inventory; ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ ledge-reclaim; ≠ initiative-responsive; ≠ excess; ≠ spike-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA H/L); "\n',
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"comp_min={spec[\'comp_min_bars\']} "\n'
        '                        f"box_n={spec[\'box_n\']} "\n'
        '                        f"ext={spec[\'ext_min_atr\']} "\n'
        '                        f"fade_max={spec[\'fade_max_bars\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n'
        "                        f\"ATR-ratio compression (ATR/SMA(ATR)≤{COMP_RATIO} ×{spec['comp_min_bars']}) → box{spec['box_n']} break WITH / failed-expansion FADE \"\n"
        '                        f"(≠ NR7/inside bar-pattern; ≠ session-range; ≠ atr-expansion high-pct; ≠ acceptance-rejection; ≠ failed-auction; ≠ overnight-inventory; ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ ledge-reclaim; ≠ initiative-responsive; ≠ excess; ≠ spike-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ session-range; ≠ IPDA H/L); "\n',
    )

    # run_book need + evidence fields
    text = text.replace(
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["ready_min_bars"]) + 16\n',
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["comp_min_bars"]) + int(spec["box_n"]) + 16\n',
    )
    text = text.replace(
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "ready_min_bars": int(spec["ready_min_bars"]),\n'
        '            "ext_min_atr": float(spec["ext_min_atr"]),\n'
        '            "accept_min_bars": int(spec["accept_min_bars"]),\n',
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "comp_min_bars": int(spec["comp_min_bars"]),\n'
        '            "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '            "box_n": int(spec["box_n"]),\n'
        '            "comp_ratio": float(spec["comp_ratio"]),\n'
        '            "comp_look": int(spec["comp_look"]),\n'
        '            "ext_min_atr": float(spec["ext_min_atr"]),\n',
    )
    text = text.replace(
        '            "not_vol_compression": True,\n',
        '            "not_vol_compression": False,\n'
        '            "uses_vol_compression": True,\n',
    )
    text = text.replace(
        '            "not_nr7": True,\n'
        '            "not_outside_bar": True,\n'
        '            "not_inside_bar": True,\n',
        '            "not_nr7": True,\n'
        '            "not_outside_bar": True,\n'
        '            "not_inside_bar": True,\n'
        '            "bar_pattern_pause_honored": True,\n',
    )

    # scope declared knobs
    text = text.replace(
        '        "retest_max_h1": RETEST_MAX_H1,\n'
        '        "retest_max_h4": RETEST_MAX_H4,\n'
        '        "accept_min_h1": ACCEPT_MIN_H1,\n'
        '        "accept_min_h4": ACCEPT_MIN_H4,\n'
        '        "ready_min_bars_h1": READY_MIN_H1,\n'
        '        "ready_min_bars_h4": READY_MIN_H4,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n',
        '        "retest_max_h1": RETEST_MAX_H1,\n'
        '        "retest_max_h4": RETEST_MAX_H4,\n'
        '        "comp_min_h1": COMP_MIN_H1,\n'
        '        "comp_min_h4": COMP_MIN_H4,\n'
        '        "fade_max_h1": FADE_MAX_H1,\n'
        '        "fade_max_h4": FADE_MAX_H4,\n'
        '        "box_n_h1": BOX_N_H1,\n'
        '        "box_n_h4": BOX_N_H4,\n'
        '        "comp_ratio": COMP_RATIO,\n'
        '        "comp_look": COMP_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n',
    )

    text = text.replace(
        '            f"Acceptance Rejection HTF: prior-day H/L reference → EXT_MIN≥{EXT_MIN_ATR}·ATR probe "\n'
        '            f"beyond extreme → dwell bars beyond reference → "\n'
        '            f"VcBreak (dwell≥AcceptMin WITH) / VcFade (short-dwell reclaim FADE) / VcBoth; "\n'
        '            "mode∈{VcFade,VcBreak,VcBoth}; invalidate on UTC-day roll; "\n'
        '            "≠ failed-auction instant re-pierce; ≠ overnight-inventory ovn_mid vs prior_close; ≠ ORR day-open; ≠ UA single-bar wick; "\n',
        '            f"Volatility Compression HTF: ATR(14)/SMA(ATR,{COMP_LOOK})≤{COMP_RATIO} for COMP_MIN bars "\n'
        '            f"→ lock prior BOX_N high/low → EXT_MIN≥{EXT_MIN_ATR}·ATR box break WITH (VcBreak) / "\n'
        '            f"failed-expansion reclaim FADE (VcFade) / VcBoth; "\n'
        '            "mode∈{VcFade,VcBreak,VcBoth}; ≠ NR7/inside bar-pattern; ≠ session-range; ≠ atr-expansion high-pct; "\n'
        '            "≠ acceptance-rejection dwell; ≠ failed-auction instant re-pierce; ≠ overnight-inventory; ≠ ORR; ≠ UA; "\n',
    )

    # print / status next-family prose
    text = text.replace(
        '        f"accept_h1={ACCEPT_MIN_H1} accept_h4={ACCEPT_MIN_H4} "\n'
        '        f"ext={EXT_MIN_ATR} ready_h1={READY_MIN_H1}",\n',
        '        f"comp_h1={COMP_MIN_H1} comp_h4={COMP_MIN_H4} "\n'
        '        f"box_h1={BOX_N_H1} fade_h1={FADE_MAX_H1} "\n'
        '        f"ext={EXT_MIN_ATR} ratio={COMP_RATIO}",\n',
    )

    # Update next-family descriptions in status branches
    text = text.replace(
        "（volatility-compression-htf；波動壓縮突破；≠ acceptance-rejection／≠ failed-auction／≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL 靜態／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（return-autocorr-fade-htf；回報自相關消退；≠ volatility-compression／≠ NR7／inside bar／≠ acceptance-rejection／≠ failed-auction／≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL 靜態／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 acceptance-rejection＝volatility-compression-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 volatility-compression＝return-autocorr-fade-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "非 failed-auction／非 acceptance-rejection＝`",
        "非 failed-auction／非 acceptance-rejection／非 volatility-compression＝`",
    )
    # Ensure exhausted list mentions acceptance-rejection PASS_BELOW
    text = text.replace(
        "failed-auction-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
        "failed-auction-htf (FAMILY_EXHAUSTED); acceptance-rejection-htf (PASS_BELOW_0P61); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
    )

    # Docstring header declare knobs
    text = text.replace(
        "  TF: H1 (TS=48; RT=48; Ready=4; AcceptMin=3; ext_min=0.35·ATR; mode∈{VcFade,VcBreak,VcBoth})\n"
        "       H4 (TS=18; RT=18; Ready=2; AcceptMin=2; same ext_min; same modes)\n"
        "  Setup: Dalton acceptance/rejection vs prior-day H/L — EXT_MIN·ATR probe then DWELL bars beyond reference:\n"
        "         VcBreak=dwell≥AcceptMin WITH continuation; VcFade=short-dwell reclaim FADE (≠ FaFade instant-only)\n"
        "         (≠ failed-auction instant re-pierce; ≠ overnight inventory; ≠ ORR; ≠ UA)\n",
        "  TF: H1 (TS=48; RT=48; CompMin=6; Box=12; FadeMax=6; CompRatio=0.65; ext_min=0.20·ATR; mode∈{VcFade,VcBreak,VcBoth})\n"
        "       H4 (TS=18; RT=18; CompMin=3; Box=6; FadeMax=3; same CompRatio/ext; same modes)\n"
        "  Setup: ATR-ratio compression (ATR/SMA(ATR,20)≤0.65 × CompMin) → lock BOX_N → EXT break WITH / fail FADE\n"
        "         (≠ NR7/inside; ≠ session-range; ≠ atr-expansion high-pct; ≠ acceptance-rejection; ≠ failed-auction)\n",
    )

    # Fix leftover READY/ACCEPT refs if any remain as undefined
    # Map row fields that still use ready_min / accept_min from scanned rows
    text = text.replace(
        '        "ready_min_bars": int(spec["ready_min_bars"]),\n'
        '        "accept_min_bars": int(spec["accept_min_bars"]),\n',
        '        "comp_min_bars": int(spec["comp_min_bars"]),\n'
        '        "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '        "box_n": int(spec["box_n"]),\n',
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("acceptance_rejection_htf", "volatility_compression_htf")
    text = text.replace("Acceptance Rejection", "Volatility Compression")
    text = text.replace("ArReject / ArAccept", "VcFade / VcBreak")
    if "acceptance_rejection_pass_below" not in text:
        text = text.replace(
            '                "failed_auction_exhausted": summary.get("failed_auction_exhausted"),\n',
            '                "failed_auction_exhausted": summary.get("failed_auction_exhausted"),\n'
            '                "acceptance_rejection_pass_below": summary.get("acceptance_rejection_pass_below"),\n',
        )
    return text


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    out = transform(raw)
    DST.write_text(out, encoding="utf-8")
    run_raw = RUN_SRC.read_text(encoding="utf-8")
    RUN_DST.write_text(transform_runner(run_raw), encoding="utf-8")
    print(f"wrote {DST}")
    print(f"wrote {RUN_DST}")


if __name__ == "__main__":
    main()
