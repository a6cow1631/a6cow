"""One-shot: generate wick_asymmetry_trend_htf_v1.py + runner from body-dominance templates."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "lib" / "a6research" / "body_dominance_trend_htf_v1.py"
DST = REPO / "lib" / "a6research" / "wick_asymmetry_trend_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_body_dominance_trend_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_wick_asymmetry_trend_htf_v1.py"


def transform(text: str) -> str:
    repls = [
        ("body_dominance_trend_htf", "wick_asymmetry_trend_htf"),
        ("body-dominance-trend-htf", "wick-asymmetry-trend-htf"),
        ("BODY_DOMINANCE_TREND_HTF", "WICK_ASYMMETRY_TREND_HTF"),
        ("Body Dominance Trend", "Wick Asymmetry Trend"),
        ("body dominance trend", "wick asymmetry trend"),
        ("BdWith", "WaWith"),
        ("BdFade", "WaFade"),
        ("BdBoth", "WaBoth"),
        ("BODYDOMHTF", "WICKASYMHTF"),
        ("THICK_EDGE_BODY_DOMINANCE_TREND", "THICK_EDGE_WICK_ASYMMETRY_TREND"),
        ("thick_edge_body_dominance_trend", "thick_edge_wick_asymmetry_trend"),
        ("uses_body_dominance_trend", "uses_wick_asymmetry_trend"),
        ("uses_body_dominance", "uses_wick_asymmetry"),
        ("uses_mean_bd", "uses_mean_wa"),
        (
            "assert_body_dominance_trend_htf_geometry",
            "assert_wick_asymmetry_trend_htf_geometry",
        ),
        (
            "register_body_dominance_trend_htf_runners",
            "register_wick_asymmetry_trend_htf_runners",
        ),
        ("body_dominance_ratio_trend", "wick_asymmetry_ratio_trend"),
        ("Body-dominance |C−O|/(H−L) Trend HTF", "Wick-asymmetry (UW−LW)/(H−L) Trend HTF"),
        ("mean_bd_dominance_with_fade", "mean_wa_asymmetry_with_fade"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Next family after this one
    text = text.replace(
        'NEXT_FAMILY = "wick-asymmetry-trend-htf"',
        'NEXT_FAMILY = "open-location-trend-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "wick-asymmetry-trend-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "open-location-trend-htf"',
    )

    # Mark upstream body-dominance exhausted
    if "BODY_DOMINANCE_EXHAUSTED" not in text:
        text = text.replace(
            "CLOSE_LOCATION_EXHAUSTED = True  # mean-BD; ≠ this |C−O|/(H−L)\n",
            "CLOSE_LOCATION_EXHAUSTED = True  # mean-CLV; ≠ this (UW−LW)/(H−L)\n"
            "BODY_DOMINANCE_EXHAUSTED = True  # |C−O|/(H−L); ≠ this wick asymmetry\n",
        )
        # After remap CLOSE_LOCATION comment may already say body-dominance path
        text = text.replace(
            "CLOSE_LOCATION_EXHAUSTED = True  # mean-CLV; ≠ this |C−O|/(H−L)\n",
            "CLOSE_LOCATION_EXHAUSTED = True  # mean-CLV; ≠ this (UW−LW)/(H−L)\n"
            "BODY_DOMINANCE_EXHAUSTED = True  # |C−O|/(H−L); ≠ this wick asymmetry\n",
        )

    text = text.replace(
        '"close_location_exhausted": CLOSE_LOCATION_EXHAUSTED,',
        '"close_location_exhausted": CLOSE_LOCATION_EXHAUSTED,\n'
        '        "body_dominance_exhausted": BODY_DOMINANCE_EXHAUSTED,',
    )
    text = text.replace(
        '"close_location_exhausted_honored": CLOSE_LOCATION_EXHAUSTED,',
        '"close_location_exhausted_honored": CLOSE_LOCATION_EXHAUSTED,\n'
        '            "body_dominance_exhausted_honored": BODY_DOMINANCE_EXHAUSTED,',
    )

    # Imports: map BD_* → WA_*
    text = text.replace(
        "from a6research.wick_asymmetry_trend_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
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
        "    assert_wick_asymmetry_trend_htf_geometry,\n"
        "    register_wick_asymmetry_trend_htf_runners,\n"
        ")",
        "from a6research.wick_asymmetry_trend_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    EXT_MIN_ATR,\n"
        "    WA_HI,\n"
        "    WA_FADE,\n"
        "    WA_LOOK,\n"
        "    WA_MIN_H1,\n"
        "    WA_MIN_H4,\n"
        "    BOX_N_H1,\n"
        "    BOX_N_H4,\n"
        "    FADE_MAX_H1,\n"
        "    FADE_MAX_H4,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    assert_wick_asymmetry_trend_htf_geometry,\n"
        "    register_wick_asymmetry_trend_htf_runners,\n"
        ")",
    )

    # TF_SPECS field names
    text = text.replace("bd_min_bars", "wa_min_bars")
    text = text.replace("bd_hi", "wa_hi")
    text = text.replace("bd_fade", "wa_fade")
    text = text.replace("bd_look", "wa_look")
    text = text.replace("BD_MIN_H1", "WA_MIN_H1")
    text = text.replace("BD_MIN_H4", "WA_MIN_H4")
    text = text.replace("BD_HI", "WA_HI")
    text = text.replace("BD_FADE", "WA_FADE")
    text = text.replace("BD_LOOK", "WA_LOOK")
    text = text.replace("Bmin", "Wmin")

    # Description strings
    text = text.replace("mean-BD", "mean-WA")
    text = text.replace("SMA(|C−O|/(H−L)", "SMA((UW−LW)/(H−L)")
    text = text.replace("BD-collapse", "WA-collapse")
    text = text.replace(
        "≠ close-location CLV; ≠ path-efficiency",
        "≠ body-dominance BD; ≠ close-location CLV; ≠ path-efficiency",
    )
    text = text.replace(
        "≠ body-dominance BD; ≠ body-dominance BD; ≠ close-location CLV; ≠ path-efficiency",
        "≠ body-dominance BD; ≠ close-location CLV; ≠ path-efficiency",
    )

    if '"not_body_dominance"' not in text:
        text = text.replace(
            '"not_close_location": True,',
            '"not_close_location": True,\n'
            '            "not_body_dominance": True,',
        )

    # Status prose
    text = text.replace(
        "本族耗盡 → 下一非 body-dominance＝wick-asymmetry-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 wick-asymmetry＝open-location-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "本族耗盡 → 下一非 wick-asymmetry＝wick-asymmetry-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 wick-asymmetry＝open-location-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "非 failed-auction／非 acceptance-rejection／非 volatility-compression／非 path-efficiency／非 close-location／非 body-dominance＝`",
        "非 failed-auction／非 acceptance-rejection／非 volatility-compression／非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry＝`",
    )
    text = text.replace(
        "close-location-trend-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
        "close-location-trend-htf (FAMILY_EXHAUSTED); "
        "body-dominance-trend-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
    )

    # Docstring knobs (after name remap)
    text = text.replace(
        "BdMin=4; Box=12; FadeMax=6; BdHi=0.50; BdFade=0.35; BdLook=8",
        "WaMin=4; Box=12; FadeMax=6; WaHi=0.20; WaFade=0.08; WaLook=8",
    )
    text = text.replace(
        "BdMin=3; Box=6; FadeMax=3; same BdHi/Fade/Look/ext",
        "WaMin=3; Box=6; FadeMax=3; same WaHi/Fade/Look/ext",
    )
    text = text.replace(
        "mean-WA=SMA((UW−LW)/(H−L),8) ≥0.50 × BdMin + same-dir body → lock dir+BOX → EXT WITH / BD≤0.35 FADE",
        "mean-WA=SMA((UW−LW)/(H−L),8) |mean|≥0.20 × WaMin → lock rejection-dir+BOX → EXT WITH / |WA|≤0.08 FADE",
    )
    text = text.replace(
        "mean-WA=SMA((UW−LW)/(H−L),8) ≥0.50 × WaMin + same-dir body → lock dir+BOX → EXT WITH / WA≤0.35 FADE",
        "mean-WA=SMA((UW−LW)/(H−L),8) |mean|≥0.20 × WaMin → lock rejection-dir+BOX → EXT WITH / |WA|≤0.08 FADE",
    )
    # Also catch if BD numbers still present after partial remap
    text = text.replace(
        "≥0.50 × WaMin + same-dir body → lock dir+BOX → EXT WITH / WA≤0.35 FADE",
        "|mean|≥0.20 × WaMin → lock rejection-dir+BOX → EXT WITH / |WA|≤0.08 FADE",
    )
    text = text.replace(
        "BdHi=0.50; BdFade=0.35; BdLook=8",
        "WaHi=0.20; WaFade=0.08; WaLook=8",
    )

    text = text.replace(
        "# THIS FAMILY = mean |C−O|/(H−L) body-dominance → locked BOX break/fade — distinct geometry.\n",
        "# THIS FAMILY = mean (UW−LW)/(H−L) wick-asymmetry → locked BOX break/fade — distinct geometry.\n",
    )
    text = text.replace(
        "# Prior close-location = mean-CLV (FAMILY_EXHAUSTED). Prior path-efficiency / vol-compression exhausted.\n",
        "# Prior body-dominance = |C−O|/(H−L) (FAMILY_EXHAUSTED). Prior close-location / path-efficiency / vol-compression exhausted.\n",
    )

    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction / acceptance-rejection / volatility-compression / path-efficiency / close-location variants\n",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction / acceptance-rejection / volatility-compression / path-efficiency / close-location / body-dominance variants\n",
    )

    # Narrative next-family mention in capability prose (after family name remapped wrongly)
    text = text.replace(
        "（wick-asymmetry-trend-htf；影線不對稱 (UW−LW)/(H−L) 延續；≠ body-dominance／≠ close-location CLV／≠ path-efficiency",
        "（open-location-trend-htf；開盤位置 (O−L)/(H−L) 延續；≠ wick-asymmetry／≠ body-dominance／≠ close-location CLV／≠ path-efficiency",
    )
    # The body-dominance source already had next=wick; after family remap NEXT prose may say wick as THIS
    text = text.replace(
        "（open-location-trend-htf；影線不對稱 (UW−LW)/(H−L) 延續；≠ body-dominance／≠ close-location CLV／≠ path-efficiency",
        "（open-location-trend-htf；開盤位置 (O−L)/(H−L) 延續；≠ wick-asymmetry／≠ body-dominance／≠ close-location CLV／≠ path-efficiency",
    )

    # Hypothesis / setup f-strings
    text = text.replace(
        "mean-WA (SMA((UW−LW)/(H−L),{WA_LOOK})≥{WA_HI} ×{spec['wa_min_bars']}+dir) → box{spec['box_n']} WITH / WA≤{WA_FADE} FADE ",
        "mean-WA (SMA((UW−LW)/(H−L),{WA_LOOK}) |m|≥{WA_HI} ×{spec['wa_min_bars']}) → box{spec['box_n']} WITH / |WA|≤{WA_FADE} FADE ",
    )
    text = text.replace(
        '            f"Wick Asymmetry Trend HTF: mean-WA=SMA((UW−LW)/(H−L),{WA_LOOK}) ≥{WA_HI} for WA_MIN bars + same-dir body "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (WaWith) / "\n'
        '            f"WA-collapse ≤{WA_FADE} FADE (WaFade) / WaBoth; "\n',
        '            f"Wick Asymmetry Trend HTF: mean-WA=SMA((UW−LW)/(H−L),{WA_LOOK}) |m|≥{WA_HI} for WA_MIN bars "\n'
        '            f"→ lock rejection-dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (WaWith) / "\n'
        '            f"WA-collapse |m|≤{WA_FADE} FADE (WaFade) / WaBoth; "\n',
    )

    text = text.replace(
        "非 path-efficiency／非 close-location／非 body-dominance＝`",
        "非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry＝`",
    )
    text = text.replace(
        "非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry／非 wick-asymmetry＝`",
        "非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry＝`",
    )

    # Fix "≠ body-dominance BD" double if source already had close-location prefix after remap of family string that contained body-dominance in NEXT prose only
    return text


def transform_runner(text: str) -> str:
    text = text.replace("body_dominance_trend_htf", "wick_asymmetry_trend_htf")
    text = text.replace("Body Dominance Trend", "Wick Asymmetry Trend")
    text = text.replace("BdFade / BdWith", "WaFade / WaWith")
    if "body_dominance_exhausted" not in text:
        text = text.replace(
            '                "close_location_exhausted": summary.get("close_location_exhausted"),\n',
            '                "close_location_exhausted": summary.get("close_location_exhausted"),\n'
            '                "body_dominance_exhausted": summary.get("body_dominance_exhausted"),\n',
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
            "BD_HI",
            "BD_FADE",
            "BD_LOOK",
            "BD_MIN",
            "bd_hi",
            "bd_fade",
            "bd_look",
            "bd_min",
            "BdWith",
            "BdFade",
            "BdBoth",
            "BODYDOMHTF",
            "UNUSED",
        )
        if tok in out
    ]
    if bad:
        print("WARNING leftover tokens:", bad)
    if 'NEXT_FAMILY = "open-location-trend-htf"' not in out:
        print("WARNING: NEXT_FAMILY not set to open-location")
    if "BODY_DOMINANCE_EXHAUSTED" not in out:
        print("WARNING: BODY_DOMINANCE_EXHAUSTED missing")


if __name__ == "__main__":
    main()
