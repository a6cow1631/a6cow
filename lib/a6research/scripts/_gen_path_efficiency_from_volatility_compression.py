"""One-shot: generate path_efficiency_trend_htf_v1.py + runner from volatility-compression templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "volatility_compression_htf_v1.py"
DST = REPO / "lib" / "a6research" / "path_efficiency_trend_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_volatility_compression_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_path_efficiency_trend_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("volatility_compression_htf", "path_efficiency_trend_htf"),
        ("volatility-compression-htf", "path-efficiency-trend-htf"),
        ("VOLATILITY_COMPRESSION_HTF", "PATH_EFFICIENCY_TREND_HTF"),
        ("Volatility Compression", "Path Efficiency Trend"),
        ("volatility compression", "path efficiency trend"),
        ("VcBreak", "PeWith"),
        ("VcFade", "PeFade"),
        ("VcBoth", "PeBoth"),
        ("VOLCOMPHTF", "PATHEFFHTF"),
        ("THICK_EDGE_VOLATILITY_COMPRESSION", "THICK_EDGE_PATH_EFFICIENCY_TREND"),
        ("thick_edge_volatility_compression", "thick_edge_path_efficiency_trend"),
        ("uses_volatility_compression", "uses_path_efficiency_trend"),
        ("uses_vol_compression", "uses_path_efficiency"),
        ("not_vol_compression", "not_vol_compression_atr_ratio"),
        (
            "assert_volatility_compression_htf_geometry",
            "assert_path_efficiency_trend_htf_geometry",
        ),
        (
            "register_volatility_compression_htf_runners",
            "register_path_efficiency_trend_htf_runners",
        ),
        (
            "atr_ratio_compression_box_break",
            "range_path_efficiency_trend",
        ),
        (
            "ATR-ratio Volatility Compression HTF",
            "Range-path Path Efficiency Trend HTF",
        ),
        (
            "ATR-ratio Volatility Compression Break HTF",
            "Range-path Path Efficiency Trend HTF",
        ),
        ("UTC-day Dalton Volatility Compression", "Range-path Path Efficiency Trend"),
        ("utc_day_volatility_compression_dwell", "range_path_efficiency_with_fade"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Next family after this one
    text = text.replace(
        'NEXT_FAMILY = "path-efficiency-trend-htf"',
        'NEXT_FAMILY = "close-location-trend-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "path-efficiency-trend-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "close-location-trend-htf"',
    )

    # Mark upstream vol-compression exhausted
    if "VOLATILITY_COMPRESSION_EXHAUSTED" not in text:
        text = text.replace(
            "RETURN_AUTOCORR_FADE_EXHAUSTED = True\n",
            "RETURN_AUTOCORR_FADE_EXHAUSTED = True\n"
            "VOLATILITY_COMPRESSION_EXHAUSTED = True  # ATR-ratio family; ≠ this range-path PE\n",
        )

    text = text.replace(
        '"return_autocorr_fade_exhausted": RETURN_AUTOCORR_FADE_EXHAUSTED,',
        '"return_autocorr_fade_exhausted": RETURN_AUTOCORR_FADE_EXHAUSTED,\n'
        '        "volatility_compression_exhausted": VOLATILITY_COMPRESSION_EXHAUSTED,',
    )
    text = text.replace(
        '"return_autocorr_fade_exhausted_honored": RETURN_AUTOCORR_FADE_EXHAUSTED,',
        '"return_autocorr_fade_exhausted_honored": RETURN_AUTOCORR_FADE_EXHAUSTED,\n'
        '            "volatility_compression_exhausted_honored": VOLATILITY_COMPRESSION_EXHAUSTED,',
    )

    # Imports: map COMP_* → PE_*
    text = text.replace(
        "from a6research.path_efficiency_trend_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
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
        "    assert_path_efficiency_trend_htf_geometry,\n"
        "    register_path_efficiency_trend_htf_runners,\n"
        ")",
        "from a6research.path_efficiency_trend_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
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
        "    assert_path_efficiency_trend_htf_geometry,\n"
        "    register_path_efficiency_trend_htf_runners,\n"
        ")",
    )

    # TF_SPECS H1
    text = text.replace(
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
    )
    text = text.replace(
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "comp_min_bars": COMP_MIN_H4,\n'
        '        "fade_max_bars": FADE_MAX_H4,\n'
        '        "box_n": BOX_N_H4,\n'
        '        "comp_ratio": COMP_RATIO,\n'
        '        "comp_look": COMP_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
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
    )

    # SPECS_BUILD fields
    text = text.replace(
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "comp_min_bars": int(_tf["comp_min_bars"]),\n'
        '                "fade_max_bars": int(_tf["fade_max_bars"]),\n'
        '                "box_n": int(_tf["box_n"]),\n'
        '                "comp_ratio": float(_tf["comp_ratio"]),\n'
        '                "comp_look": int(_tf["comp_look"]),\n'
        '                "ext_min_atr": float(_tf["ext_min_atr"]),\n'
        '                "mode_name": str(_mode),\n',
        '                "retest_max": int(_tf["retest_max"]),\n'
        '                "pe_min_bars": int(_tf["pe_min_bars"]),\n'
        '                "fade_max_bars": int(_tf["fade_max_bars"]),\n'
        '                "box_n": int(_tf["box_n"]),\n'
        '                "pe_ratio": float(_tf["pe_ratio"]),\n'
        '                "pe_fade": float(_tf["pe_fade"]),\n'
        '                "pe_look": int(_tf["pe_look"]),\n'
        '                "ext_min_atr": float(_tf["ext_min_atr"]),\n'
        '                "mode_name": str(_mode),\n',
    )

    # cell_id
    text = text.replace(
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-Cmin{int(spec[\'comp_min_bars\'])}"\n'
        '        f"-Box{int(spec[\'box_n\'])}"\n'
        '        f"-E{float(spec[\'ext_min_atr\']):.2f}"\n'
        '        f"-Fade{int(spec[\'fade_max_bars\'])}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
        '        f"-{spec[\'mode_name\']}"\n'
        '        f"-RT{int(spec[\'retest_max\'])}"\n'
        '        f"-Pmin{int(spec[\'pe_min_bars\'])}"\n'
        '        f"-Box{int(spec[\'box_n\'])}"\n'
        '        f"-E{float(spec[\'ext_min_atr\']):.2f}"\n'
        '        f"-Fade{int(spec[\'fade_max_bars\'])}"\n'
        '        f"-TS{int(spec[\'time_stop_bars\'])}"\n',
    )

    # build_books params
    text = text.replace(
        '                        "mode_name": str(spec["mode_name"]),\n'
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "comp_min_bars": int(spec["comp_min_bars"]),\n'
        '                        "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '                        "box_n": int(spec["box_n"]),\n'
        '                        "comp_ratio": float(spec["comp_ratio"]),\n'
        '                        "comp_look": int(spec["comp_look"]),\n'
        '                        "ext_min_atr": float(spec["ext_min_atr"]),\n',
        '                        "mode_name": str(spec["mode_name"]),\n'
        '                        "retest_max": int(spec["retest_max"]),\n'
        '                        "pe_min_bars": int(spec["pe_min_bars"]),\n'
        '                        "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '                        "box_n": int(spec["box_n"]),\n'
        '                        "pe_ratio": float(spec["pe_ratio"]),\n'
        '                        "pe_fade": float(spec["pe_fade"]),\n'
        '                        "pe_look": int(spec["pe_look"]),\n'
        '                        "ext_min_atr": float(spec["ext_min_atr"]),\n',
    )

    text = text.replace(
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"comp_min={spec[\'comp_min_bars\']} "\n'
        '                        f"box_n={spec[\'box_n\']} "\n'
        '                        f"ext={spec[\'ext_min_atr\']} "\n'
        '                        f"fade_max={spec[\'fade_max_bars\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n'
        "                        f\"ATR-ratio compression (ATR/SMA(ATR)≤{COMP_RATIO} ×{spec['comp_min_bars']}) → box{spec['box_n']} break WITH / failed-expansion FADE \"\n"
        '                        f"(≠ NR7/inside bar-pattern; ≠ session-range; ≠ atr-expansion high-pct; ≠ acceptance-rejection; ≠ failed-auction; ≠ overnight-inventory; ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ ledge-reclaim; ≠ initiative-responsive; ≠ excess; ≠ spike-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ session-range; ≠ IPDA H/L); "\n',
        '                        f"retest_max={spec[\'retest_max\']} "\n'
        '                        f"pe_min={spec[\'pe_min_bars\']} "\n'
        '                        f"box_n={spec[\'box_n\']} "\n'
        '                        f"ext={spec[\'ext_min_atr\']} "\n'
        '                        f"fade_max={spec[\'fade_max_bars\']} "\n'
        '                        f"mode={spec[\'mode_name\']} "\n'
        "                        f\"range-path PE (|ΔC|/Σ(H−L)≥{PE_RATIO} ×{spec['pe_min_bars']}) → box{spec['box_n']} WITH / PE-collapse FADE \"\n"
        '                        f"(≠ Kaufman ER Σ|ΔC|; ≠ MQ; ≠ vol-compression ATR-ratio; ≠ VCB quantile; ≠ return-autocorr; ≠ NR7/inside; ≠ session-range; ≠ acceptance-rejection; ≠ failed-auction; ≠ overnight-inventory; ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ ledge-reclaim; ≠ initiative-responsive; ≠ excess; ≠ spike-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ session-range; ≠ IPDA H/L); "\n',
    )

    # run_book need + evidence fields
    text = text.replace(
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["comp_min_bars"]) + int(spec["box_n"]) + 16\n',
        '        need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["pe_min_bars"]) + int(spec["box_n"]) + int(spec["pe_look"]) + 16\n',
    )
    text = text.replace(
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "comp_min_bars": int(spec["comp_min_bars"]),\n'
        '            "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '            "box_n": int(spec["box_n"]),\n'
        '            "comp_ratio": float(spec["comp_ratio"]),\n'
        '            "comp_look": int(spec["comp_look"]),\n'
        '            "ext_min_atr": float(spec["ext_min_atr"]),\n',
        '            "retest_max": int(spec["retest_max"]),\n'
        '            "pe_min_bars": int(spec["pe_min_bars"]),\n'
        '            "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '            "box_n": int(spec["box_n"]),\n'
        '            "pe_ratio": float(spec["pe_ratio"]),\n'
        '            "pe_fade": float(spec["pe_fade"]),\n'
        '            "pe_look": int(spec["pe_look"]),\n'
        '            "ext_min_atr": float(spec["ext_min_atr"]),\n',
    )

    # Fix uses flags after earlier rename
    text = text.replace(
        '            "not_vol_compression_atr_ratio": False,\n'
        '            "uses_path_efficiency": True,\n',
        '            "not_vol_compression_atr_ratio": True,\n'
        '            "not_kaufman_er": True,\n'
        '            "uses_path_efficiency": True,\n'
        '            "uses_range_path_pe": True,\n',
    )
    # Ensure not_kaufman stays True even if duplicated — leave both True OK

    # scope declared knobs
    text = text.replace(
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
    )

    text = text.replace(
        '            f"Path Efficiency Trend HTF: ATR(14)/SMA(ATR,{COMP_LOOK})≤{COMP_RATIO} for COMP_MIN bars "\n'
        '            f"→ lock prior BOX_N high/low → EXT_MIN≥{EXT_MIN_ATR}·ATR box break WITH (PeWith) / "\n'
        '            f"failed-expansion reclaim FADE (PeFade) / PeBoth; "\n'
        '            "mode∈{PeFade,PeWith,PeBoth}; ≠ NR7/inside bar-pattern; ≠ session-range; ≠ atr-expansion high-pct; "\n'
        '            "≠ acceptance-rejection dwell; ≠ failed-auction instant re-pierce; ≠ overnight-inventory; ≠ ORR; ≠ UA; "\n',
        '            f"Path Efficiency Trend HTF: range-path PE=|ΔC|/Σ(H−L) look={PE_LOOK} ≥{PE_RATIO} for PE_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (PeWith) / "\n'
        '            f"PE-collapse <{PE_FADE} FADE (PeFade) / PeBoth; "\n'
        '            "mode∈{PeFade,PeWith,PeBoth}; ≠ Kaufman ER Σ|ΔC|; ≠ MQ; ≠ vol-compression ATR-ratio; ≠ VCB; ≠ return-autocorr; "\n'
        '            "≠ NR7/inside; ≠ session-range; ≠ acceptance-rejection; ≠ failed-auction; ≠ overnight-inventory; ≠ ORR; ≠ UA; "\n',
    )

    text = text.replace(
        '        f"comp_h1={COMP_MIN_H1} comp_h4={COMP_MIN_H4} "\n'
        '        f"box_h1={BOX_N_H1} fade_h1={FADE_MAX_H1} "\n'
        '        f"ext={EXT_MIN_ATR} ratio={COMP_RATIO}",\n',
        '        f"pe_h1={PE_MIN_H1} pe_h4={PE_MIN_H4} "\n'
        '        f"box_h1={BOX_N_H1} fade_h1={FADE_MAX_H1} "\n'
        '        f"ext={EXT_MIN_ATR} pe_ratio={PE_RATIO}",\n',
    )

    # Status prose: next = close-location-trend
    text = text.replace(
        "（path-efficiency-trend-htf；路徑效率趨勢＝位移／路徑長；≠ volatility-compression ATR比／≠ VCB分位／≠ return-autocorr／≠ NR7／inside bar／≠ acceptance-rejection／≠ failed-auction／≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL 靜態／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
        "（close-location-trend-htf；收盤位置價值 CLV 延續；≠ path-efficiency range-path／≠ Kaufman ER／≠ MQ／≠ volatility-compression／≠ VCB／≠ return-autocorr／≠ NR7／inside bar／≠ acceptance-rejection／≠ failed-auction／≠ overnight-inventory／≠ profile-shape／≠ bracketed-auction／≠ composite-profile／≠ value-area-migration／≠ ledge-reclaim／≠ balance-rotation／≠ one-time-framing／≠ buying-selling-tail／≠ initiative-responsive／≠ spike-day／≠ double-distribution／≠ trend-day／≠ normal-variation／≠ normal-day／≠ neutral-day／≠ open-auction／≠ open-rejection-reverse／≠ open-test-drive／≠ open-drive／≠ range-extension／≠ excess／≠ halfback／≠ SP／≠ IB-reclaim／≠ PoorHighLow／≠ HVN／LVN／≠ VAH／VAL 靜態／≠ POC／≠ VWAP／≠ 開盤缺口族；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／",
    )
    text = text.replace(
        "本族耗盡 → 下一非 volatility-compression＝path-efficiency-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 path-efficiency＝close-location-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "非 failed-auction／非 acceptance-rejection／非 volatility-compression＝`",
        "非 failed-auction／非 acceptance-rejection／非 volatility-compression／非 path-efficiency＝`",
    )
    text = text.replace(
        "failed-auction-htf (FAMILY_EXHAUSTED); acceptance-rejection-htf (PASS_BELOW_0P61); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
        "failed-auction-htf (FAMILY_EXHAUSTED); acceptance-rejection-htf (PASS_BELOW_0P61); "
        "volatility-compression-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
    )

    # Docstring header declare knobs
    text = text.replace(
        "  Family: path-efficiency-trend-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; RT=48; CompMin=6; Box=12; FadeMax=6; CompRatio=0.65; ext_min=0.20·ATR; mode∈{PeFade,PeWith,PeBoth})\n"
        "       H4 (TS=18; RT=18; CompMin=3; Box=6; FadeMax=3; same CompRatio/ext; same modes)\n"
        "  Setup: ATR-ratio compression (ATR/SMA(ATR,20)≤0.65 × CompMin) → lock BOX_N → EXT break WITH / fail FADE\n"
        "         (≠ NR7/inside; ≠ session-range; ≠ atr-expansion high-pct; ≠ acceptance-rejection; ≠ failed-auction)\n",
        "  Family: path-efficiency-trend-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; RT=48; PeMin=4; Box=12; FadeMax=6; PeRatio=0.45; PeFade=0.25; PeLook=20; ext_min=0.20·ATR; mode∈{PeFade,PeWith,PeBoth})\n"
        "       H4 (TS=18; RT=18; PeMin=3; Box=6; FadeMax=3; same PeRatio/PeFade/PeLook/ext; same modes)\n"
        "  Setup: range-path PE=|ΔC|/Σ(H−L) ≥0.45 × PeMin → lock dir+BOX → EXT WITH / PE-collapse FADE\n"
        "         (≠ Kaufman ER Σ|ΔC|; ≠ MQ; ≠ vol-compression ATR-ratio; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
    )

    # leftover COMP refs in scanned row copy
    text = text.replace(
        '        "comp_min_bars": int(spec["comp_min_bars"]),\n'
        '        "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '        "box_n": int(spec["box_n"]),\n',
        '        "pe_min_bars": int(spec["pe_min_bars"]),\n'
        '        "fade_max_bars": int(spec["fade_max_bars"]),\n'
        '        "box_n": int(spec["box_n"]),\n',
    )

    # Fix remaining COMP_RATIO/COMP_LOOK/COMP_MIN references if any slipped
    # (should not appear after transforms; leave for post-check)

    return text


def transform_runner(text: str) -> str:
    text = text.replace("volatility_compression_htf", "path_efficiency_trend_htf")
    text = text.replace("Volatility Compression", "Path Efficiency Trend")
    text = text.replace("VcFade / VcBreak", "PeFade / PeWith")
    text = text.replace("acceptance_rejection_pass_below", "acceptance_rejection_pass_below")
    if "volatility_compression_exhausted" not in text:
        text = text.replace(
            '                "acceptance_rejection_pass_below": summary.get("acceptance_rejection_pass_below"),\n',
            '                "acceptance_rejection_pass_below": summary.get("acceptance_rejection_pass_below"),\n'
            '                "volatility_compression_exhausted": summary.get("volatility_compression_exhausted"),\n',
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
    # sanity: leftover COMP_ tokens
    bad = [tok for tok in ("COMP_RATIO", "COMP_LOOK", "COMP_MIN", "comp_ratio", "comp_look", "comp_min") if tok in out]
    if bad:
        print("WARNING leftover tokens:", bad)


if __name__ == "__main__":
    main()
