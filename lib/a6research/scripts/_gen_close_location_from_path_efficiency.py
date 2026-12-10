"""One-shot: generate close_location_trend_htf_v1.py + runner from path-efficiency templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "path_efficiency_trend_htf_v1.py"
DST = REPO / "lib" / "a6research" / "close_location_trend_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_path_efficiency_trend_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_close_location_trend_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("path_efficiency_trend_htf", "close_location_trend_htf"),
        ("path-efficiency-trend-htf", "close-location-trend-htf"),
        ("PATH_EFFICIENCY_TREND_HTF", "CLOSE_LOCATION_TREND_HTF"),
        ("Path Efficiency Trend", "Close Location Trend"),
        ("path efficiency trend", "close location trend"),
        ("PeWith", "ClWith"),
        ("PeFade", "ClFade"),
        ("PeBoth", "ClBoth"),
        ("PATHEFFHTF", "CLOSELOCHTF"),
        ("THICK_EDGE_PATH_EFFICIENCY_TREND", "THICK_EDGE_CLOSE_LOCATION_TREND"),
        ("thick_edge_path_efficiency_trend", "thick_edge_close_location_trend"),
        ("uses_path_efficiency_trend", "uses_close_location_trend"),
        ("uses_path_efficiency", "uses_close_location"),
        ("uses_range_path_pe", "uses_mean_clv"),
        ("not_kaufman_er", "not_kaufman_er"),
        ("not_vol_compression_atr_ratio", "not_vol_compression_atr_ratio"),
        (
            "assert_path_efficiency_trend_htf_geometry",
            "assert_close_location_trend_htf_geometry",
        ),
        (
            "register_path_efficiency_trend_htf_runners",
            "register_close_location_trend_htf_runners",
        ),
        (
            "range_path_efficiency_trend",
            "close_location_value_trend",
        ),
        (
            "Range-path Path Efficiency Trend HTF",
            "Close-location CLV Trend HTF",
        ),
        (
            "range_path_efficiency_with_fade",
            "mean_clv_skew_with_fade",
        ),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Next family after this one
    text = text.replace(
        'NEXT_FAMILY = "close-location-trend-htf"',
        'NEXT_FAMILY = "body-dominance-trend-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "close-location-trend-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "body-dominance-trend-htf"',
    )

    # Mark upstream path-efficiency exhausted
    if "PATH_EFFICIENCY_EXHAUSTED" not in text:
        text = text.replace(
            "VOLATILITY_COMPRESSION_EXHAUSTED = True  # ATR-ratio family; ≠ this range-path PE\n",
            "VOLATILITY_COMPRESSION_EXHAUSTED = True  # ATR-ratio family; ≠ this CLV\n"
            "PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this mean-CLV\n",
        )

    text = text.replace(
        '"volatility_compression_exhausted": VOLATILITY_COMPRESSION_EXHAUSTED,',
        '"volatility_compression_exhausted": VOLATILITY_COMPRESSION_EXHAUSTED,\n'
        '        "path_efficiency_exhausted": PATH_EFFICIENCY_EXHAUSTED,',
    )
    text = text.replace(
        '"volatility_compression_exhausted_honored": VOLATILITY_COMPRESSION_EXHAUSTED,',
        '"volatility_compression_exhausted_honored": VOLATILITY_COMPRESSION_EXHAUSTED,\n'
        '            "path_efficiency_exhausted_honored": PATH_EFFICIENCY_EXHAUSTED,',
    )

    # Imports: map PE_* → CLV_*
    text = text.replace(
        "from a6research.close_location_trend_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    EXT_MIN_ATR,\n"
        "    PE_RATIO,\n"
        "    PE_FADE,\n"
        "    PE_LOOK,\n"
        "    PE_MIN_H1,\n"
        "    PE_MIN_H4,\n"
        "    BOX_N_H1,\n"
        "    BOX_N_H4,\n"
        "    FADE_MAX_H1,\n"
        "    FADE_MAX_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_close_location_trend_htf_geometry,\n"
        "    register_close_location_trend_htf_runners,\n"
        ")",
        "from a6research.close_location_trend_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    EXT_MIN_ATR,\n"
        "    CLV_HI,\n"
        "    CLV_LO,\n"
        "    CLV_FADE_HI,\n"
        "    CLV_FADE_LO,\n"
        "    CLV_LOOK,\n"
        "    CLV_MIN_H1,\n"
        "    CLV_MIN_H4,\n"
        "    BOX_N_H1,\n"
        "    BOX_N_H4,\n"
        "    FADE_MAX_H1,\n"
        "    FADE_MAX_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_close_location_trend_htf_geometry,\n"
        "    register_close_location_trend_htf_runners,\n"
        ")",
    )

    # TF_SPECS H1
    text = text.replace(
        '        "time_stop_bars": 48,\n'
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "pe_min_bars": PE_MIN_H1,\n'
        '        "fade_max_bars": FADE_MAX_H1,\n'
        '        "box_n": BOX_N_H1,\n'
        '        "pe_ratio": PE_RATIO,\n'
        '        "pe_fade": PE_FADE,\n'
        '        "pe_look": PE_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
        '        "time_stop_bars": 48,\n'
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "clv_min_bars": CLV_MIN_H1,\n'
        '        "fade_max_bars": FADE_MAX_H1,\n'
        '        "box_n": BOX_N_H1,\n'
        '        "clv_hi": CLV_HI,\n'
        '        "clv_lo": CLV_LO,\n'
        '        "clv_fade_hi": CLV_FADE_HI,\n'
        '        "clv_fade_lo": CLV_FADE_LO,\n'
        '        "clv_look": CLV_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
    )
    text = text.replace(
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "pe_min_bars": PE_MIN_H4,\n'
        '        "fade_max_bars": FADE_MAX_H4,\n'
        '        "box_n": BOX_N_H4,\n'
        '        "pe_ratio": PE_RATIO,\n'
        '        "pe_fade": PE_FADE,\n'
        '        "pe_look": PE_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "clv_min_bars": CLV_MIN_H4,\n'
        '        "fade_max_bars": FADE_MAX_H4,\n'
        '        "box_n": BOX_N_H4,\n'
        '        "clv_hi": CLV_HI,\n'
        '        "clv_lo": CLV_LO,\n'
        '        "clv_fade_hi": CLV_FADE_HI,\n'
        '        "clv_fade_lo": CLV_FADE_LO,\n'
        '        "clv_look": CLV_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
    )

    # SPECS_BUILD fields
    text = text.replace(
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "pe_min_bars": int(_tf["pe_min_bars"]),\n'
        '                "fade_max_bars": int(_tf["fade_max_bars"]),\n'
        '                "box_n": int(_tf["box_n"]),\n'
        '                "pe_ratio": float(_tf["pe_ratio"]),\n'
        '                "pe_fade": float(_tf["pe_fade"]),\n'
        '                "pe_look": int(_tf["pe_look"]),\n'
        '                "ext_min_atr": float(_tf["ext_min_atr"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "clv_min_bars": int(_tf["clv_min_bars"]),\n'
        '                "fade_max_bars": int(_tf["fade_max_bars"]),\n'
        '                "box_n": int(_tf["box_n"]),\n'
        '                "clv_hi": float(_tf["clv_hi"]),\n'
        '                "clv_lo": float(_tf["clv_lo"]),\n'
        '                "clv_fade_hi": float(_tf["clv_fade_hi"]),\n'
        '                "clv_fade_lo": float(_tf["clv_fade_lo"]),\n'
        '                "clv_look": int(_tf["clv_look"]),\n'
        '                "ext_min_atr": float(_tf["ext_min_atr"]),\n'
        '                "mode_name": str(_mode),\n',
    )

    # cell_id
    text = text.replace(
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-Pmin{int(spec[\'pe_min_bars\'])}"\n'
        '        f"-Box{int(spec[\'box_n\'])}"\n'
        '        f"-E{float(spec[\'ext_min_atr\']):.2f}"\n'
        '        f"-Fade{int(spec[\'fade_max_bars\'])}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-Cmin{int(spec[\'clv_min_bars\'])}"\n'
        '        f"-Box{int(spec[\'box_n\'])}"\n'
        '        f"-E{float(spec[\'ext_min_atr\']):.2f}"\n'
        '        f"-Fade{int(spec[\'fade_max_bars\'])}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
    )

    # build_books params
    text = text.replace(
        '                        "mode_name": str(spec["mode_name"]),\n'
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "pe_min_bars": int(spec["pe_min_bars"]),\n'
        '                        "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '                        "box_n": int(spec["box_n"]),\n'
        '                        "pe_ratio": float(spec["pe_ratio"]),\n'
        '                        "pe_fade": float(spec["pe_fade"]),\n'
        '                        "pe_look": int(spec["pe_look"]),\n'
        '                        "ext_min_atr": float(spec["ext_min_atr"]),\n',
        '                        "mode_name": str(spec["mode_name"]),\n'
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "clv_min_bars": int(spec["clv_min_bars"]),\n'
        '                        "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '                        "box_n": int(spec["box_n"]),\n'
        '                        "clv_hi": float(spec["clv_hi"]),\n'
        '                        "clv_lo": float(spec["clv_lo"]),\n'
        '                        "clv_fade_hi": float(spec["clv_fade_hi"]),\n'
        '                        "clv_fade_lo": float(spec["clv_fade_lo"]),\n'
        '                        "clv_look": int(spec["clv_look"]),\n'
        '                        "ext_min_atr": float(spec["ext_min_atr"]),\n',
    )

    text = text.replace(
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"pe_min={spec[\'pe_min_bars\']} "\n'
        '                        f"box_n={spec[\'box_n\']} "\n'
        '                        f"ext={spec[\'ext_min_atr\']} "\n'
        '                        f"fade_max={spec[\'fade_max_bars\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n'
        "                        f\"range-path PE (|ΔC|/Σ(H−L)≥{PE_RATIO} ×{spec['pe_min_bars']}) → box{spec['box_n']} WITH / PE-collapse FADE \"\n"
        '                        f"(≠ Kaufman ER Σ|ΔC|; ≠ MQ; ≠ vol-compression ATR-ratio; ≠ VCB quantile; ≠ return-autocorr; ≠ NR7/inside; ≠ session-range; ≠ acceptance-rejection; ≠ failed-auction; ≠ overnight-inventory; ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ ledge-reclaim; ≠ initiative-responsive; ≠ excess; ≠ spike-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ session-range; ≠ IPDA H/L); "\n',
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"clv_min={spec[\'clv_min_bars\']} "\n'
        '                        f"box_n={spec[\'box_n\']} "\n'
        '                        f"ext={spec[\'ext_min_atr\']} "\n'
        '                        f"fade_max={spec[\'fade_max_bars\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n'
        "                        f\"mean-CLV (SMA(CLV,{CLV_LOOK})≥{CLV_HI}/≤{CLV_LO} ×{spec['clv_min_bars']}) → box{spec['box_n']} WITH / mid-band collapse FADE \"\n"
        '                        f"(≠ path-efficiency |ΔC|/Σ(H−L); ≠ Kaufman ER; ≠ MQ; ≠ vol-compression ATR-ratio; ≠ VCB quantile; ≠ return-autocorr; ≠ NR7/inside; ≠ session-range; ≠ acceptance-rejection; ≠ failed-auction; ≠ overnight-inventory; ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ ledge-reclaim; ≠ initiative-responsive; ≠ excess; ≠ spike-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ session-range; ≠ IPDA H/L); "\n',
    )

    # run_book need + evidence fields
    text = text.replace(
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["pe_min_bars"]) + int(spec["box_n"]) + int(spec["pe_look"]) + 16\n',
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["clv_min_bars"]) + int(spec["box_n"]) + int(spec["clv_look"]) + 16\n',
    )
    text = text.replace(
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "pe_min_bars": int(spec["pe_min_bars"]),\n'
        '            "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '            "box_n": int(spec["box_n"]),\n'
        '            "pe_ratio": float(spec["pe_ratio"]),\n'
        '            "pe_fade": float(spec["pe_fade"]),\n'
        '            "pe_look": int(spec["pe_look"]),\n'
        '            "ext_min_atr": float(spec["ext_min_atr"]),\n',
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "clv_min_bars": int(spec["clv_min_bars"]),\n'
        '            "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '            "box_n": int(spec["box_n"]),\n'
        '            "clv_hi": float(spec["clv_hi"]),\n'
        '            "clv_lo": float(spec["clv_lo"]),\n'
        '            "clv_fade_hi": float(spec["clv_fade_hi"]),\n'
        '            "clv_fade_lo": float(spec["clv_fade_lo"]),\n'
        '            "clv_look": int(spec["clv_look"]),\n'
        '            "ext_min_atr": float(spec["ext_min_atr"]),\n',
    )

    # Fix uses flags
    text = text.replace(
        '            "not_vol_compression_atr_ratio": True,\n'
        '            "not_kaufman_er": True,\n'
        '            "uses_close_location": True,\n'
        '            "uses_mean_clv": True,\n',
        '            "not_vol_compression_atr_ratio": True,\n'
        '            "not_kaufman_er": True,\n'
        '            "not_path_efficiency": True,\n'
        '            "uses_close_location": True,\n'
        '            "uses_mean_clv": True,\n',
    )

    # scope declared knobs
    text = text.replace(
        '        "retest_max_h1": RETEST_MAX_H1,\n'
        '        "retest_max_h4": RETEST_MAX_H4,\n'
        '        "pe_min_h1": PE_MIN_H1,\n'
        '        "pe_min_h4": PE_MIN_H4,\n'
        '        "fade_max_h1": FADE_MAX_H1,\n'
        '        "fade_max_h4": FADE_MAX_H4,\n'
        '        "box_n_h1": BOX_N_H1,\n'
        '        "box_n_h4": BOX_N_H4,\n'
        '        "pe_ratio": PE_RATIO,\n'
        '        "pe_fade": PE_FADE,\n'
        '        "pe_look": PE_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n',
        '        "retest_max_h1": RETEST_MAX_H1,\n'
        '        "retest_max_h4": RETEST_MAX_H4,\n'
        '        "clv_min_h1": CLV_MIN_H1,\n'
        '        "clv_min_h4": CLV_MIN_H4,\n'
        '        "fade_max_h1": FADE_MAX_H1,\n'
        '        "fade_max_h4": FADE_MAX_H4,\n'
        '        "box_n_h1": BOX_N_H1,\n'
        '        "box_n_h4": BOX_N_H4,\n'
        '        "clv_hi": CLV_HI,\n'
        '        "clv_lo": CLV_LO,\n'
        '        "clv_fade_hi": CLV_FADE_HI,\n'
        '        "clv_fade_lo": CLV_FADE_LO,\n'
        '        "clv_look": CLV_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n',
    )

    text = text.replace(
        '            f"Close Location Trend HTF: range-path PE=|ΔC|/Σ(H−L) look={PE_LOOK} ≥{PE_RATIO} for PE_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (ClWith) / "\n'
        '            f"PE-collapse <{PE_FADE} FADE (ClFade) / ClBoth; "\n'
        '            "mode∈{ClFade,ClWith,ClBoth}; ≠ Kaufman ER Σ|ΔC|; ≠ MQ; ≠ vol-compression ATR-ratio; ≠ VCB; ≠ return-autocorr; "\n'
        '            "≠ NR7/inside; ≠ session-range; ≠ acceptance-rejection; ≠ failed-auction; ≠ overnight-inventory; ≠ ORR; ≠ UA; "\n',
        '            f"Close Location Trend HTF: mean-CLV=SMA((C−L)/(H−L),{CLV_LOOK}) ≥{CLV_HI}/≤{CLV_LO} for CLV_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (ClWith) / "\n'
        '            f"mid-band collapse ≤{CLV_FADE_LO}/≥{CLV_FADE_HI} FADE (ClFade) / ClBoth; "\n'
        '            "mode∈{ClFade,ClWith,ClBoth}; ≠ path-efficiency |ΔC|/Σ(H−L); ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; "\n'
        '            "≠ NR7/inside; ≠ session-range; ≠ acceptance-rejection; ≠ failed-auction; ≠ overnight-inventory; ≠ ORR; ≠ UA; "\n',
    )

    text = text.replace(
        '        f"pe_h1={PE_MIN_H1} pe_h4={PE_MIN_H4} "\n'
        '        f"box_h1={BOX_N_H1} fade_h1={FADE_MAX_H1} "\n'
        '        f"ext={EXT_MIN_ATR} pe_ratio={PE_RATIO}",\n',
        '        f"clv_h1={CLV_MIN_H1} clv_h4={CLV_MIN_H4} "\n'
        '        f"box_h1={BOX_N_H1} fade_h1={FADE_MAX_H1} "\n'
        '        f"ext={EXT_MIN_ATR} clv_hi={CLV_HI} clv_lo={CLV_LO}",\n',
    )

    # Status prose: next = body-dominance-trend
    text = text.replace(
        "（close-location-trend-htf；收盤位置價值 CLV 延續；≠ path-efficiency range-path／≠ Kaufman ER／≠ MQ／≠ volatility-compression／≠ VCB／≠ return-autocorr／≠ NR7／inside bar／≠ acceptance-rejection／≠ failed-auction／≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL 靜態／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（body-dominance-trend-htf；實體主導 |C−O|/(H−L) 延續；≠ close-location CLV／≠ path-efficiency／≠ Kaufman ER／≠ MQ／≠ volatility-compression／≠ VCB／≠ return-autocorr／≠ NR7／inside bar／≠ acceptance-rejection／≠ failed-auction／≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL 靜態／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 path-efficiency＝close-location-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 close-location＝body-dominance-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "非 failed-auction／非 acceptance-rejection／非 volatility-compression／非 path-efficiency＝`",
        "非 failed-auction／非 acceptance-rejection／非 volatility-compression／非 path-efficiency／非 close-location＝`",
    )
    text = text.replace(
        "failed-auction-htf (FAMILY_EXHAUSTED); acceptance-rejection-htf (PASS_BELOW_0P61); "
        "volatility-compression-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
        "failed-auction-htf (FAMILY_EXHAUSTED); acceptance-rejection-htf (PASS_BELOW_0P61); "
        "volatility-compression-htf (FAMILY_EXHAUSTED); "
        "path-efficiency-trend-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
    )

    # Docstring header declare knobs
    text = text.replace(
        "  Family: close-location-trend-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; RT=48; PeMin=4; Box=12; FadeMax=6; PeRatio=0.20; PeFade=0.08; PeLook=20; ext_min=0.20·ATR; mode∈{ClFade,ClWith,ClBoth})\n"
        "       H4 (TS=18; RT=18; PeMin=3; Box=6; FadeMax=3; same PeRatio/PeFade/PeLook/ext; same modes)\n"
        "  Setup: range-path PE=|ΔC|/Σ(H−L) ≥0.20 × PeMin → lock dir+BOX → EXT WITH / PE-collapse FADE\n"
        "         (≠ Kaufman ER Σ|ΔC|; ≠ MQ; ≠ vol-compression ATR-ratio; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
        "  Family: close-location-trend-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; RT=48; ClvMin=4; Box=12; FadeMax=6; ClvHi=0.62; ClvLo=0.38; FadeHi=0.55; FadeLo=0.45; ClvLook=8; ext_min=0.20·ATR; mode∈{ClFade,ClWith,ClBoth})\n"
        "       H4 (TS=18; RT=18; ClvMin=3; Box=6; FadeMax=3; same ClvHi/Lo/Fade/Look/ext; same modes)\n"
        "  Setup: mean-CLV=SMA((C−L)/(H−L),8) ≥0.62/≤0.38 × ClvMin → lock dir+BOX → EXT WITH / mid-band collapse FADE\n"
        "         (≠ path-efficiency |ΔC|/Σ(H−L); ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
    )

    # leftover pe_min in scanned row
    text = text.replace(
        '        "pe_min_bars": int(spec["pe_min_bars"]),\n'
        '        "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '        "box_n": int(spec["box_n"]),\n',
        '        "clv_min_bars": int(spec["clv_min_bars"]),\n'
        '        "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '        "box_n": int(spec["box_n"]),\n',
    )

    # Prior comment about THIS FAMILY
    text = text.replace(
        "# THIS FAMILY = ATR/SMA(ATR) ratio squeeze → locked BOX break/fade — distinct geometry.\n",
        "# THIS FAMILY = mean Close-Location-Value skew → locked BOX break/fade — distinct geometry.\n",
    )
    text = text.replace(
        "# Prior VCB = ATR≤q0.25 quantile compression → channel break (FAMILY_EXHAUSTED / then BAR pause).\n",
        "# Prior path-efficiency = range-path PE (FAMILY_EXHAUSTED). Prior VCB / vol-compression exhausted.\n",
    )

    # opening-gap / failed-auction variants line — append path-efficiency
    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction variants\n",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction / acceptance-rejection / volatility-compression / path-efficiency variants\n",
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("path_efficiency_trend_htf", "close_location_trend_htf")
    text = text.replace("Path Efficiency Trend", "Close Location Trend")
    text = text.replace("PeFade / PeWith", "ClFade / ClWith")
    if "path_efficiency_exhausted" not in text:
        text = text.replace(
            '                "volatility_compression_exhausted": summary.get("volatility_compression_exhausted"),\n',
            '                "volatility_compression_exhausted": summary.get("volatility_compression_exhausted"),\n'
            '                "path_efficiency_exhausted": summary.get("path_efficiency_exhausted"),\n',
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
    bad = [
        tok
        for tok in (
            "PE_RATIO",
            "PE_FADE",
            "PE_LOOK",
            "PE_MIN",
            "pe_ratio",
            "pe_fade",
            "pe_look",
            "pe_min",
            "PeWith",
            "PeFade",
            "PeBoth",
            "PATHEFFHTF",
        )
        if tok in out
    ]
    if bad:
        print("WARNING leftover tokens:", bad)


if __name__ == "__main__":
    main()
