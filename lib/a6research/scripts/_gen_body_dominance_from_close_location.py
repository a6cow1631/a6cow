"""One-shot: generate body_dominance_trend_htf_v1.py + runner from close-location templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "close_location_trend_htf_v1.py"
DST = REPO / "lib" / "a6research" / "body_dominance_trend_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_close_location_trend_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_body_dominance_trend_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("close_location_trend_htf", "body_dominance_trend_htf"),
        ("close-location-trend-htf", "body-dominance-trend-htf"),
        ("CLOSE_LOCATION_TREND_HTF", "BODY_DOMINANCE_TREND_HTF"),
        ("Close Location Trend", "Body Dominance Trend"),
        ("close location trend", "body dominance trend"),
        ("ClWith", "BdWith"),
        ("ClFade", "BdFade"),
        ("ClBoth", "BdBoth"),
        ("CLOSELOCHTF", "BODYDOMHTF"),
        ("THICK_EDGE_CLOSE_LOCATION_TREND", "THICK_EDGE_BODY_DOMINANCE_TREND"),
        ("thick_edge_close_location_trend", "thick_edge_body_dominance_trend"),
        ("uses_close_location_trend", "uses_body_dominance_trend"),
        ("uses_close_location", "uses_body_dominance"),
        ("uses_mean_clv", "uses_mean_bd"),
        (
            "assert_close_location_trend_htf_geometry",
            "assert_body_dominance_trend_htf_geometry",
        ),
        (
            "register_close_location_trend_htf_runners",
            "register_body_dominance_trend_htf_runners",
        ),
        ("close_location_value_trend", "body_dominance_ratio_trend"),
        ("Close-location CLV Trend HTF", "Body-dominance |C−O|/(H−L) Trend HTF"),
        ("mean_clv_skew_with_fade", "mean_bd_dominance_with_fade"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Next family after this one
    text = text.replace(
        'NEXT_FAMILY = "body-dominance-trend-htf"',
        'NEXT_FAMILY = "wick-asymmetry-trend-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "body-dominance-trend-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "wick-asymmetry-trend-htf"',
    )

    # Mark upstream close-location exhausted
    if "CLOSE_LOCATION_EXHAUSTED" not in text:
        text = text.replace(
            "PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this mean-CLV\n",
            "PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this body-dominance\n"
            "CLOSE_LOCATION_EXHAUSTED = True  # mean-CLV; ≠ this |C−O|/(H−L)\n",
        )

    text = text.replace(
        '"path_efficiency_exhausted": PATH_EFFICIENCY_EXHAUSTED,',
        '"path_efficiency_exhausted": PATH_EFFICIENCY_EXHAUSTED,\n'
        '        "close_location_exhausted": CLOSE_LOCATION_EXHAUSTED,',
    )
    text = text.replace(
        '"path_efficiency_exhausted_honored": PATH_EFFICIENCY_EXHAUSTED,',
        '"path_efficiency_exhausted_honored": PATH_EFFICIENCY_EXHAUSTED,\n'
        '            "close_location_exhausted_honored": CLOSE_LOCATION_EXHAUSTED,',
    )

    # Imports: map CLV_* → BD_*
    text = text.replace(
        "from a6research.body_dominance_trend_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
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
        "    assert_body_dominance_trend_htf_geometry,\n"
        "    register_body_dominance_trend_htf_runners,\n"
        ")",
        "from a6research.body_dominance_trend_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    EXT_MIN_ATR,\n"
        "    BD_HI,\n"
        "    BD_FADE,\n"
        "    BD_LOOK,\n"
        "    BD_MIN_H1,\n"
        "    BD_MIN_H4,\n"
        "    BOX_N_H1,\n"
        "    BOX_N_H4,\n"
        "    FADE_MAX_H1,\n"
        "    FADE_MAX_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_body_dominance_trend_htf_geometry,\n"
        "    register_body_dominance_trend_htf_runners,\n"
        ")",
    )

    # TF_SPECS H1 then H4 — after name remap clv_* may still be present from close_location source
    text = text.replace(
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
        '        "time_stop_bars": 48,\n'
        '        "retest_max": RETEST_MAX_H1,\n'
        '        "bd_min_bars": BD_MIN_H1,\n'
        '        "fade_max_bars": FADE_MAX_H1,\n'
        '        "box_n": BOX_N_H1,\n'
        '        "bd_hi": BD_HI,\n'
        '        "bd_fade": BD_FADE,\n'
        '        "bd_look": BD_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n'
        "    },\n"
        "    {\n"
        '        "tf": "H4",\n',
    )
    text = text.replace(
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
        '        "time_stop_bars": 18,\n'
        '        "retest_max": RETEST_MAX_H4,\n'
        '        "bd_min_bars": BD_MIN_H4,\n'
        '        "fade_max_bars": FADE_MAX_H4,\n'
        '        "box_n": BOX_N_H4,\n'
        '        "bd_hi": BD_HI,\n'
        '        "bd_fade": BD_FADE,\n'
        '        "bd_look": BD_LOOK,\n'
        '        "ext_min_atr": EXT_MIN_ATR,\n'
        '        "modes": list(MODE_NAMES),\n',
    )

    # SPECS_BUILD / cell_id / build_books / run_book fields
    text = text.replace("clv_min_bars", "bd_min_bars")
    text = text.replace("clv_hi", "bd_hi")
    text = text.replace("clv_lo", "bd_lo_UNUSED")  # temp then strip
    text = text.replace("clv_fade_hi", "bd_fade_hi_UNUSED")
    text = text.replace("clv_fade_lo", "bd_fade_lo_UNUSED")
    text = text.replace("clv_look", "bd_look")
    text = text.replace("CLV_MIN_H1", "BD_MIN_H1")
    text = text.replace("CLV_MIN_H4", "BD_MIN_H4")
    text = text.replace("CLV_HI", "BD_HI")
    text = text.replace("CLV_LO", "BD_LO_UNUSED")
    text = text.replace("CLV_FADE_HI", "BD_FADE_HI_UNUSED")
    text = text.replace("CLV_FADE_LO", "BD_FADE_LO_UNUSED")
    text = text.replace("CLV_LOOK", "BD_LOOK")
    text = text.replace("CLV_FADE", "BD_FADE")  # after FADE_HI/LO already replaced
    text = text.replace("Cmin", "Bmin")

    # Clean unused CLV dual-band leftovers → single BD_FADE
    # Remove bd_lo / fade_hi / fade_lo lines from dicts
    import re

    text = re.sub(r'\s*"bd_lo_UNUSED":[^,\n]+,\n', "\n", text)
    text = re.sub(r'\s*"bd_fade_hi_UNUSED":[^,\n]+,\n', "\n", text)
    text = re.sub(r'\s*"bd_fade_lo_UNUSED":[^,\n]+,\n', "\n", text)
    text = re.sub(r"\s*BD_LO_UNUSED,[^\n]*\n", "\n", text)
    text = re.sub(r"\s*BD_FADE_HI_UNUSED,[^\n]*\n", "\n", text)
    text = re.sub(r"\s*BD_FADE_LO_UNUSED,[^\n]*\n", "\n", text)
    # Ensure bd_fade present where bd_hi is
    # Fix any leftover unused tokens in f-strings
    text = text.replace("BD_LO_UNUSED", "BD_FADE")
    text = text.replace("BD_FADE_HI_UNUSED", "BD_FADE")
    text = text.replace("BD_FADE_LO_UNUSED", "BD_FADE")
    text = text.replace("bd_lo_UNUSED", "bd_fade")
    text = text.replace("bd_fade_hi_UNUSED", "bd_fade")
    text = text.replace("bd_fade_lo_UNUSED", "bd_fade")

    # Add bd_fade alongside bd_hi in TF if missing (after cleanup)
    if '"bd_fade"' not in text.split("TF_SPECS")[1].split("SPECS_BUILD")[0]:
        text = text.replace(
            '"bd_hi": BD_HI,\n        "bd_look": BD_LOOK,',
            '"bd_hi": BD_HI,\n        "bd_fade": BD_FADE,\n        "bd_look": BD_LOOK,',
        )

    # Description strings
    text = text.replace(
        "mean-CLV",
        "mean-BD",
    )
    text = text.replace(
        "SMA((C−L)/(H−L)",
        "SMA(|C−O|/(H−L)",
    )
    text = text.replace(
        "mid-band collapse",
        "BD-collapse",
    )
    text = text.replace(
        "≠ path-efficiency",
        "≠ close-location CLV; ≠ path-efficiency",
    )
    # Avoid double-prefix if already transformed twice
    text = text.replace(
        "≠ close-location CLV; ≠ close-location CLV; ≠ path-efficiency",
        "≠ close-location CLV; ≠ path-efficiency",
    )

    text = text.replace(
        "not_path_efficiency",
        "not_path_efficiency",
    )
    if '"not_close_location"' not in text:
        text = text.replace(
            '"not_path_efficiency": True,',
            '"not_path_efficiency": True,\n'
            '            "not_close_location": True,',
        )

    # Status prose next family
    text = text.replace(
        "（wick-asymmetry-trend-htf；",
        "（wick-asymmetry-trend-htf；",
    )
    # Fix NEXT prose that still says body-dominance as next after remap of family name
    text = text.replace(
        "本族耗盡 → 下一非 close-location＝body-dominance-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 body-dominance＝wick-asymmetry-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "本族耗盡 → 下一非 body-dominance＝body-dominance-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 body-dominance＝wick-asymmetry-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "非 failed-auction／非 acceptance-rejection／非 volatility-compression／非 path-efficiency／非 close-location＝`",
        "非 failed-auction／非 acceptance-rejection／非 volatility-compression／非 path-efficiency／非 close-location／非 body-dominance＝`",
    )
    text = text.replace(
        "path-efficiency-trend-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
        "path-efficiency-trend-htf (FAMILY_EXHAUSTED); "
        "close-location-trend-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
    )

    # Docstring knobs
    text = text.replace(
        "  Family: body-dominance-trend-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; RT=48; ClvMin=4; Box=12; FadeMax=6; ClvHi=0.62; ClvLo=0.38; FadeHi=0.55; FadeLo=0.45; ClvLook=8; ext_min=0.20·ATR; mode∈{BdFade,BdWith,BdBoth})\n"
        "       H4 (TS=18; RT=18; ClvMin=3; Box=6; FadeMax=3; same ClvHi/Lo/Fade/Look/ext; same modes)\n"
        "  Setup: mean-BD=SMA(|C−O|/(H−L),8) ≥0.62/≤0.38 × ClvMin → lock dir+BOX → EXT WITH / BD-collapse FADE\n"
        "         (≠ close-location CLV; ≠ path-efficiency |ΔC|/Σ(H−L); ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
        "  Family: body-dominance-trend-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; RT=48; BdMin=4; Box=12; FadeMax=6; BdHi=0.55; BdFade=0.35; BdLook=8; ext_min=0.20·ATR; mode∈{BdFade,BdWith,BdBoth})\n"
        "       H4 (TS=18; RT=18; BdMin=3; Box=6; FadeMax=3; same BdHi/Fade/Look/ext; same modes)\n"
        "  Setup: mean-BD=SMA(|C−O|/(H−L),8) ≥0.55 × BdMin + same-dir body → lock dir+BOX → EXT WITH / BD≤0.35 FADE\n"
        "         (≠ close-location CLV; ≠ path-efficiency |ΔC|/Σ(H−L); ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
    )

    # Also fix if ClvMin already became something else or docstring still has old CLV numbers
    text = text.replace(
        "ClvMin=4; Box=12; FadeMax=6; ClvHi=0.62; ClvLo=0.38; FadeHi=0.55; FadeLo=0.45; ClvLook=8",
        "BdMin=4; Box=12; FadeMax=6; BdHi=0.55; BdFade=0.35; BdLook=8",
    )
    text = text.replace(
        "ClvMin=3; Box=6; FadeMax=3; same ClvHi/Lo/Fade/Look/ext",
        "BdMin=3; Box=6; FadeMax=3; same BdHi/Fade/Look/ext",
    )
    text = text.replace(
        "mean-BD=SMA(|C−O|/(H−L),8) ≥0.62/≤0.38 × ClvMin → lock dir+BOX → EXT WITH / BD-collapse FADE",
        "mean-BD=SMA(|C−O|/(H−L),8) ≥0.55 × BdMin + same-dir body → lock dir+BOX → EXT WITH / BD≤0.35 FADE",
    )

    text = text.replace(
        "# THIS FAMILY = mean Close-Location-Value skew → locked BOX break/fade — distinct geometry.\n",
        "# THIS FAMILY = mean |C−O|/(H−L) body-dominance → locked BOX break/fade — distinct geometry.\n",
    )
    text = text.replace(
        "# Prior path-efficiency = range-path PE (FAMILY_EXHAUSTED). Prior VCB / vol-compression exhausted.\n",
        "# Prior close-location = mean-CLV (FAMILY_EXHAUSTED). Prior path-efficiency / vol-compression exhausted.\n",
    )

    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction / acceptance-rejection / volatility-compression / path-efficiency variants\n",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction / acceptance-rejection / volatility-compression / path-efficiency / close-location variants\n",
    )

    # need = line
    text = text.replace(
        'need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["bd_min_bars"]) + int(spec["box_n"]) + int(spec["bd_look"]) + 16\n',
        'need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["bd_min_bars"]) + int(spec["box_n"]) + int(spec["bd_look"]) + 16\n',
    )

    # Scope / log lines that still mention clv_hi/lo bands
    text = text.replace(
        '        f"bd_h1={BD_MIN_H1} bd_h4={BD_MIN_H4} "\n'
        '        f"box_h1={BOX_N_H1} fade_h1={FADE_MAX_H1} "\n'
        '        f"ext={EXT_MIN_ATR} bd_hi={BD_HI} bd_lo={BD_FADE}",\n',
        '        f"bd_h1={BD_MIN_H1} bd_h4={BD_MIN_H4} "\n'
        '        f"box_h1={BOX_N_H1} fade_h1={FADE_MAX_H1} "\n'
        '        f"ext={EXT_MIN_ATR} bd_hi={BD_HI} bd_fade={BD_FADE}",\n',
    )
    # After remaps the log line may look like:
    text = text.replace(
        'f"ext={EXT_MIN_ATR} bd_hi={BD_HI} bd_lo={BD_FADE}"',
        'f"ext={EXT_MIN_ATR} bd_hi={BD_HI} bd_fade={BD_FADE}"',
    )
    text = text.replace(
        'f"ext={EXT_MIN_ATR} clv_hi={BD_HI} clv_lo={BD_FADE}"',
        'f"ext={EXT_MIN_ATR} bd_hi={BD_HI} bd_fade={BD_FADE}"',
    )

    # Narrative that still says close-location as THIS family after wrong remap of NEXT
    text = text.replace(
        "（body-dominance-trend-htf；實體主導 |C−O|/(H−L) 延續；≠ close-location CLV／≠ path-efficiency",
        "（wick-asymmetry-trend-htf；影線不對稱 (UW−LW)/(H−L) 延續；≠ body-dominance／≠ close-location CLV／≠ path-efficiency",
    )

    # Fix setup f-string in build_books if still CLV-shaped
    text = text.replace(
        "mean-BD (SMA(CLV,{BD_LOOK})≥{BD_HI}/≤{BD_FADE} ×{spec['bd_min_bars']}) → box{spec['box_n']} WITH / BD-collapse FADE ",
        "mean-BD (SMA(|C−O|/(H−L),{BD_LOOK})≥{BD_HI} ×{spec['bd_min_bars']}+dir) → box{spec['box_n']} WITH / BD≤{BD_FADE} FADE ",
    )
    text = text.replace(
        "mean-BD (SMA(BD,{BD_LOOK})≥{BD_HI}/≤{BD_FADE} ×{spec['bd_min_bars']}) → box{spec['box_n']} WITH / BD-collapse FADE ",
        "mean-BD (SMA(|C−O|/(H−L),{BD_LOOK})≥{BD_HI} ×{spec['bd_min_bars']}+dir) → box{spec['box_n']} WITH / BD≤{BD_FADE} FADE ",
    )
    # Common leftover from CLV dual threshold in f-string after partial remap:
    text = text.replace(
        "f\"mean-BD (SMA(CLV,{BD_LOOK})≥{BD_HI}/≤{BD_FADE} ×{spec['bd_min_bars']}) → box{spec['box_n']} WITH / BD-collapse FADE \"\n",
        "f\"mean-BD (SMA(|C−O|/(H−L),{BD_LOOK})≥{BD_HI} ×{spec['bd_min_bars']}+dir) → box{spec['box_n']} WITH / BD≤{BD_FADE} FADE \"\n",
    )

    # Header declare after remap may still have dual band wording
    text = text.replace(
        f"Body Dominance Trend HTF: mean-BD=SMA((C−L)/(H−L),{{BD_LOOK}}) ≥{{BD_HI}}/≤{{BD_FADE}} for BD_MIN bars ",
        f"Body Dominance Trend HTF: mean-BD=SMA(|C−O|/(H−L),{{BD_LOOK}}) ≥{{BD_HI}} for BD_MIN bars + same-dir body ",
    )
    text = text.replace(
        '            f"Body Dominance Trend HTF: mean-BD=SMA((C−L)/(H−L),{BD_LOOK}) ≥{BD_HI}/≤{BD_FADE} for BD_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (BdWith) / "\n'
        '            f"BD-collapse ≤{BD_FADE}/≥{BD_FADE} FADE (BdFade) / BdBoth; "\n',
        '            f"Body Dominance Trend HTF: mean-BD=SMA(|C−O|/(H−L),{BD_LOOK}) ≥{BD_HI} for BD_MIN bars + same-dir body "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (BdWith) / "\n'
        '            f"BD-collapse ≤{BD_FADE} FADE (BdFade) / BdBoth; "\n',
    )
    text = text.replace(
        '            f"Body Dominance Trend HTF: mean-BD=SMA(|C−O|/(H−L),{BD_LOOK}) ≥{BD_HI}/≤{BD_FADE} for BD_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (BdWith) / "\n'
        '            f"BD-collapse ≤{BD_FADE}/≥{BD_FADE} FADE (BdFade) / BdBoth; "\n',
        '            f"Body Dominance Trend HTF: mean-BD=SMA(|C−O|/(H−L),{BD_LOOK}) ≥{BD_HI} for BD_MIN bars + same-dir body "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (BdWith) / "\n'
        '            f"BD-collapse ≤{BD_FADE} FADE (BdFade) / BdBoth; "\n',
    )

    # distance_zh next mentions — ensure close-location in exclusion list before body
    text = text.replace(
        "非 path-efficiency／非 close-location＝`",
        "非 path-efficiency／非 close-location／非 body-dominance＝`",
    )
    # May have already been expanded
    text = text.replace(
        "非 path-efficiency／非 close-location／非 body-dominance／非 body-dominance＝`",
        "非 path-efficiency／非 close-location／非 body-dominance＝`",
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("close_location_trend_htf", "body_dominance_trend_htf")
    text = text.replace("Close Location Trend", "Body Dominance Trend")
    text = text.replace("ClFade / ClWith", "BdFade / BdWith")
    if "close_location_exhausted" not in text:
        text = text.replace(
            '                "path_efficiency_exhausted": summary.get("path_efficiency_exhausted"),\n',
            '                "path_efficiency_exhausted": summary.get("path_efficiency_exhausted"),\n'
            '                "close_location_exhausted": summary.get("close_location_exhausted"),\n',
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
            "CLV_HI",
            "CLV_LO",
            "CLV_FADE",
            "CLV_LOOK",
            "CLV_MIN",
            "clv_hi",
            "clv_lo",
            "clv_fade",
            "clv_look",
            "clv_min",
            "ClWith",
            "ClFade",
            "ClBoth",
            "CLOSELOCHTF",
            "UNUSED",
        )
        if tok in out
    ]
    if bad:
        print("WARNING leftover tokens:", bad)
    # Sanity: next family
    if 'NEXT_FAMILY = "wick-asymmetry-trend-htf"' not in out:
        print("WARNING: NEXT_FAMILY not set to wick-asymmetry")
    if "CLOSE_LOCATION_EXHAUSTED" not in out:
        print("WARNING: CLOSE_LOCATION_EXHAUSTED missing")


if __name__ == "__main__":
    main()
