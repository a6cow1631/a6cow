"""One-shot: generate holding_cost_wall_htf_v1 + runner from range-return templates.

Geometry lives in holding_cost_wall_htf_strats_v1.py (hand-authored).
This rewrites the IS-stable scan harness + CLI only.
NEXT after this family → session-overlap-liquidity-htf.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_V1 = REPO / "lib" / "a6research" / "range_return_trend_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "holding_cost_wall_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_range_return_trend_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_holding_cost_wall_htf_v1.py"


def _rename(text: str) -> str:
    repls = [
        ("range_return_trend_htf", "holding_cost_wall_htf"),
        ("range-return-trend-htf", "holding-cost-wall-htf"),
        ("RANGE_RETURN_TREND_HTF", "HOLDING_COST_WALL_HTF"),
        ("Range Return Trend", "Holding Cost Wall"),
        ("range-return trend", "holding-cost-wall"),
        ("Range-return", "Holding-cost-wall"),
        ("range return trend", "holding cost wall"),
        ("Range Return", "Holding Cost Wall"),
        ("range return", "holding cost wall"),
        ("RANGERETURNHTF", "HOLDINGCOSTWALLHTF"),
        ("THICK_EDGE_RANGE_RETURN_TREND", "THICK_EDGE_HOLDING_COST_WALL"),
        ("thick_edge_range_return_trend", "thick_edge_holding_cost_wall"),
        ("uses_range_return_trend", "uses_holding_cost_wall"),
        ("uses_range_return", "uses_holding_cost_wall"),
        ("uses_mean_rr", "uses_cost_wall_excess"),
        ("assert_range_return_trend_htf_geometry", "assert_holding_cost_wall_htf_geometry"),
        ("register_range_return_trend_htf_runners", "register_holding_cost_wall_htf_runners"),
        ("RrWith", "HcwClear"),
        ("RrFade", "HcwFail"),
        ("RrBoth", "HcwBoth"),
        ("RrMin", "HcwMin"),
        ("RrHi", "WallHi"),
        ("RrLo", "WallFailNeg"),  # temporary; patched below
        ("RrLook", "HcwLook"),
        ("mean-RR", "cost-wall-excess"),
        ("mean_rr", "excess"),
        ("SMA((C−C_prev)/(H−L)", "excess=disp_atr/wall_atr"),
    ]
    for a, b in repls:
        text = text.replace(a, b)
    return text


def transform_v1(text: str) -> str:
    text = _rename(text)

    # Import constants from hand-authored strats
    old_imp = """from a6research.holding_cost_wall_htf_strats_v1 import (  # type: ignore  # noqa: E402
    EXT_MIN_ATR,
    RR_HI,
    RR_LO,
    RR_FADE_HI,
    RR_FADE_LO,
    RR_LOOK,
    RR_MIN_H1,
    RR_MIN_H4,
    BOX_N_H1,
    BOX_N_H4,
    FADE_MAX_H1,
    FADE_MAX_H4,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    MODE_NAMES,
    assert_holding_cost_wall_htf_geometry,
    register_holding_cost_wall_htf_runners,
)"""
    new_imp = """from a6research.holding_cost_wall_htf_strats_v1 import (  # type: ignore  # noqa: E402
    EXT_WALL,
    WALL_HI,
    WALL_FAIL,
    WALL_FLOOR_ATR,
    HCW_LOOK_H1,
    HCW_LOOK_H4,
    HCW_MIN_H1,
    HCW_MIN_H4,
    FADE_MAX_H1,
    FADE_MAX_H4,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    EURUSD_RTC_X1P5,
    MODE_NAMES,
    assert_holding_cost_wall_htf_geometry,
    register_holding_cost_wall_htf_runners,
)
from a6research.wave9_wf_v1 import stress_cost_price  # type: ignore  # noqa: E402"""
    if old_imp not in text:
        # After rename RR_* may still be there if rename didn't hit import (RR_ not renamed)
        # Fix by searching for the import block start
        start = text.find("from a6research.holding_cost_wall_htf_strats_v1 import")
        if start < 0:
            raise RuntimeError("import block missing")
        end = text.find(")\n", start)
        end = text.find("\n", end) + 1
        text = text[:start] + new_imp + "\n" + text[end:]
    else:
        text = text.replace(old_imp, new_imp)

    # NEXT → session-overlap-liquidity
    text = text.replace(
        'NEXT_FAMILY = "holding-cost-wall-htf"',
        'NEXT_FAMILY = "session-overlap-liquidity-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "holding-cost-wall-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "session-overlap-liquidity-htf"',
    )

    # Mark range-return exhausted + BAR_OHLC_GEOM_PAUSE
    if "RANGE_RETURN_EXHAUSTED" not in text:
        text = text.replace(
            "SIGNED_BODY_EXHAUSTED = True  # (C−O)/(H−L); ≠ this holding cost wall (C−C_prev)/(H−L)\n",
            "SIGNED_BODY_EXHAUSTED = True  # (C−O)/(H−L); ≠ this holding-cost-wall\n"
            "RANGE_RETURN_EXHAUSTED = True  # (C−C_prev)/(H−L); ≠ this holding-cost-wall\n"
            "BAR_OHLC_GEOM_PAUSED = True  # single-bar OHLC micro-variants paused\n",
        )
    if "RANGE_RETURN_EXHAUSTED" not in text:
        text = text.replace(
            "SIGNED_BODY_EXHAUSTED = True",
            "SIGNED_BODY_EXHAUSTED = True  # ≠ holding-cost-wall\n"
            "RANGE_RETURN_EXHAUSTED = True  # (C−C_prev)/(H−L); ≠ holding-cost-wall\n"
            "BAR_OHLC_GEOM_PAUSED = True  # single-bar OHLC micro-variants paused\n"
            "_SIGNED_BODY_PLACEHOLDER = True",
        )
        text = text.replace(
            "_SIGNED_BODY_PLACEHOLDER = True",
            "",
        )

    # TF_SPECS rewrite
    old_tf = """TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "rr_min_bars": RR_MIN_H1,
        "fade_max_bars": FADE_MAX_H1,
        "box_n": BOX_N_H1,
        "rr_hi": RR_HI,
        "rr_lo": RR_LO,
        "rr_fade_hi": RR_FADE_HI,
        "rr_fade_lo": RR_FADE_LO,
        "rr_look": RR_LOOK,
        "ext_min_atr": EXT_MIN_ATR,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "rr_min_bars": RR_MIN_H4,
        "fade_max_bars": FADE_MAX_H4,
        "box_n": BOX_N_H4,
        "rr_hi": RR_HI,
        "rr_lo": RR_LO,
        "rr_fade_hi": RR_FADE_HI,
        "rr_fade_lo": RR_FADE_LO,
        "rr_look": RR_LOOK,
        "ext_min_atr": EXT_MIN_ATR,
        "modes": list(MODE_NAMES),
    },
]"""
    new_tf = """TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "hcw_min_bars": HCW_MIN_H1,
        "fade_max_bars": FADE_MAX_H1,
        "hcw_look": HCW_LOOK_H1,
        "wall_hi": WALL_HI,
        "wall_fail": WALL_FAIL,
        "ext_wall": EXT_WALL,
        "wall_floor_atr": WALL_FLOOR_ATR,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "hcw_min_bars": HCW_MIN_H4,
        "fade_max_bars": FADE_MAX_H4,
        "hcw_look": HCW_LOOK_H4,
        "wall_hi": WALL_HI,
        "wall_fail": WALL_FAIL,
        "ext_wall": EXT_WALL,
        "wall_floor_atr": WALL_FLOOR_ATR,
        "modes": list(MODE_NAMES),
    },
]"""
    if old_tf in text:
        text = text.replace(old_tf, new_tf)
    else:
        # Fallback: locate TF_SPECS block
        start = text.find("TF_SPECS: List[Dict[str, Any]] = [")
        end = text.find("\n_SPECS_BUILD:", start)
        if start < 0 or end < 0:
            raise RuntimeError("TF_SPECS block not found")
        text = text[:start] + new_tf + text[end:]

    # _SPECS_BUILD fields
    old_build_inner = """                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "rr_min_bars": int(_tf["rr_min_bars"]),
                "fade_max_bars": int(_tf["fade_max_bars"]),
                "box_n": int(_tf["box_n"]),
                "rr_hi": float(_tf["rr_hi"]),
                "rr_lo": float(_tf["rr_lo"]),
                "rr_fade_hi": float(_tf["rr_fade_hi"]),
                "rr_fade_lo": float(_tf["rr_fade_lo"]),
                "rr_look": int(_tf["rr_look"]),
                "ext_min_atr": float(_tf["ext_min_atr"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,"""
    new_build_inner = """                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "hcw_min_bars": int(_tf["hcw_min_bars"]),
                "fade_max_bars": int(_tf["fade_max_bars"]),
                "hcw_look": int(_tf["hcw_look"]),
                "wall_hi": float(_tf["wall_hi"]),
                "wall_fail": float(_tf["wall_fail"]),
                "ext_wall": float(_tf["ext_wall"]),
                "wall_floor_atr": float(_tf["wall_floor_atr"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,"""
    if old_build_inner not in text:
        raise RuntimeError("_SPECS_BUILD inner not found after TF rewrite")
    text = text.replace(old_build_inner, new_build_inner)

    # cell_id
    text = text.replace(
        """def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-HOLDINGCOSTWALLHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}"
        f"-Rmin{int(spec['rr_min_bars'])}"
        f"-Box{int(spec['box_n'])}"
        f"-E{float(spec['ext_min_atr']):.2f}"
        f"-Fade{int(spec['fade_max_bars'])}"
        f"-TS{int(spec['time_stop_bars'])}"
    )""",
        """def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-HOLDINGCOSTWALLHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}"
        f"-Hmin{int(spec['hcw_min_bars'])}"
        f"-Look{int(spec['hcw_look'])}"
        f"-W{float(spec['wall_hi']):.2f}"
        f"-E{float(spec['ext_wall']):.2f}"
        f"-Fade{int(spec['fade_max_bars'])}"
        f"-TS{int(spec['time_stop_bars'])}"
    )""",
    )

    # build_books params + rtc injection
    old_books_params = """                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "retest_max": int(spec["retest_max"]),
                        "rr_min_bars": int(spec["rr_min_bars"]),
                        "fade_max_bars": int(spec["fade_max_bars"]),
                        "box_n": int(spec["box_n"]),
                        "rr_hi": float(spec["rr_hi"]),
                        "rr_lo": float(spec["rr_lo"]),
                        "rr_fade_hi": float(spec["rr_fade_hi"]),
                        "rr_fade_lo": float(spec["rr_fade_lo"]),
                        "rr_look": int(spec["rr_look"]),
                        "ext_min_atr": float(spec["ext_min_atr"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },"""
    new_books_params = """                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "retest_max": int(spec["retest_max"]),
                        "hcw_min_bars": int(spec["hcw_min_bars"]),
                        "fade_max_bars": int(spec["fade_max_bars"]),
                        "hcw_look": int(spec["hcw_look"]),
                        "wall_hi": float(spec["wall_hi"]),
                        "wall_fail": float(spec["wall_fail"]),
                        "ext_wall": float(spec["ext_wall"]),
                        "wall_floor_atr": float(spec["wall_floor_atr"]),
                        "rtc_price": float(
                            stress_cost_price(symbol, mult=COST_MULT)[1]
                        ),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },"""
    if old_books_params not in text:
        raise RuntimeError("build_books params block not found")
    text = text.replace(old_books_params, new_books_params)

    # run_book need / evidence fields — soften leftover rr_* references
    text = text.replace(
        'need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["rr_min_bars"]) + int(spec["box_n"]) + int(spec["rr_look"]) + 16',
        'need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["hcw_min_bars"]) + int(spec["hcw_look"]) + 16',
    )
    text = text.replace('"entry_rule": "excess_skew_with_fade"', '"entry_rule": "cost_wall_excess_clear_fail"')
    text = text.replace('"entry_rule": "mean_rr_skew_with_fade"', '"entry_rule": "cost_wall_excess_clear_fail"')

    # Evidence knobs
    for old, new in [
        ('"rr_min_bars": int(spec["rr_min_bars"]),', '"hcw_min_bars": int(spec["hcw_min_bars"]),'),
        ('"box_n": int(spec["box_n"]),', '"hcw_look": int(spec["hcw_look"]),'),
        ('"rr_hi": float(spec["rr_hi"]),', '"wall_hi": float(spec["wall_hi"]),'),
        ('"rr_lo": float(spec["rr_lo"]),', '"wall_fail": float(spec["wall_fail"]),'),
        ('"rr_fade_hi": float(spec["rr_fade_hi"]),', '"ext_wall": float(spec["ext_wall"]),'),
        ('"rr_fade_lo": float(spec["rr_fade_lo"]),', '"wall_floor_atr": float(spec["wall_floor_atr"]),'),
        ('"rr_look": int(spec["rr_look"]),', '"rtc_note": "per-symbol a6cost×1.5",'),
        ('"ext_min_atr": float(spec["ext_min_atr"]),', '"not_range_return": True,'),
    ]:
        text = text.replace(old, new)

    # Flag fields
    text = text.replace(
        '"uses_holding_cost_wall": True,\n            "uses_cost_wall_excess": True,',
        '"uses_holding_cost_wall": True,\n'
        '            "uses_cost_wall_excess": True,\n'
        '            "not_range_return": True,\n'
        '            "bar_ohlc_geom_pause_honored": True,',
    )
    if '"not_range_return": True,' not in text:
        text = text.replace(
            '"not_signed_body": True,',
            '"not_signed_body": True,\n'
            '            "not_range_return": True,\n'
            '            "bar_ohlc_geom_pause_honored": BAR_OHLC_GEOM_PAUSED,',
        )

    # Summary exhausted flags
    if '"range_return_exhausted"' not in text:
        text = text.replace(
            '"signed_body_exhausted": SIGNED_BODY_EXHAUSTED,',
            '"signed_body_exhausted": SIGNED_BODY_EXHAUSTED,\n'
            '        "range_return_exhausted": RANGE_RETURN_EXHAUSTED,\n'
            '        "bar_ohlc_geom_paused": BAR_OHLC_GEOM_PAUSED,',
        )
    if '"range_return_exhausted_honored"' not in text:
        text = text.replace(
            '"signed_body_exhausted_honored": SIGNED_BODY_EXHAUSTED,',
            '"signed_body_exhausted_honored": SIGNED_BODY_EXHAUSTED,\n'
            '            "range_return_exhausted_honored": RANGE_RETURN_EXHAUSTED,\n'
            '            "bar_ohlc_geom_paused_honored": BAR_OHLC_GEOM_PAUSED,',
        )

    # Declared knobs header
    text = text.replace(
        "  TF: H1 (TS=48; RT=48; HcwMin=4; Box=12; FadeMax=6; WallHi=0.22; WallFailNeg=-0.23; FadeHi=-0.05; FadeLo=+0.05; HcwLook=8; ext_min=0.20·ATR; mode∈{HcwFail,HcwClear,HcwBoth})\n"
        "       H4 (TS=18; RT=18; HcwMin=3; Box=6; FadeMax=3; same WallHi/WallFailNeg/Fade/Look/ext; same modes)\n"
        "  Setup: excess=disp_atr/wall_atr,8) ≥0.22/≤-0.23 × HcwMin → lock dir+BOX → EXT WITH / near-zero collapse FADE\n"
        "         (≠ signed-body (C−O); ≠ |C−O| BD; ≠ open-location OL; ≠ close-location CLV; ≠ wick-asymmetry; ≠ path-efficiency; ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
        "  TF: H1 (TS=48; RT=48; HcwMin=3; Look=12; FadeMax=6; WallHi=2.50; WallFail=0.50; ExtWall=0.50; mode∈{HcwFail,HcwClear,HcwBoth})\n"
        "       H4 (TS=18; RT=18; HcwMin=2; Look=6; FadeMax=3; same WallHi/Fail/Ext; same modes)\n"
        "  Setup: excess=(C−C_look)/ATR / max(rtc×1.5/ATR,floor) ≥WallHi × HcwMin → lock dir+excess_ref → EXT CLEAR / FAIL collapse FADE\n"
        "         (≠ range-return; ≠ signed-body; ≠ OL; ≠ CLV; ≠ BD; ≠ WA; ≠ PE; ≠ Kaufman; ≠ MQ; ≠ vol-compression; ≠ bar OHLC geom; ≠ NR7/inside)\n",
    )

    # Print line knobs
    text = text.replace(
        '        f"ol_h1={RR_MIN_H1} ol_h4={RR_MIN_H4} "\n'
        '        f"box_h1={BOX_N_H1} fade_h1={FADE_MAX_H1} "\n'
        '        f"ext={EXT_MIN_ATR} rr_hi={RR_HI} rr_lo={RR_LO}",',
        '        f"hcw_h1={HCW_MIN_H1} hcw_h4={HCW_MIN_H4} "\n'
        '        f"look_h1={HCW_LOOK_H1} fade_h1={FADE_MAX_H1} "\n'
        '        f"ext={EXT_WALL} wall_hi={WALL_HI} wall_fail={WALL_FAIL}",',
    )
    # Broader fallback if rename left RR_* names
    text = text.replace("RR_MIN_H1", "HCW_MIN_H1")
    text = text.replace("RR_MIN_H4", "HCW_MIN_H4")
    text = text.replace("BOX_N_H1", "HCW_LOOK_H1")
    text = text.replace("BOX_N_H4", "HCW_LOOK_H4")
    text = text.replace("EXT_MIN_ATR", "EXT_WALL")
    text = text.replace("RR_HI", "WALL_HI")
    text = text.replace("RR_LO", "WALL_FAIL")
    text = text.replace("RR_FADE_HI", "WALL_FAIL")
    text = text.replace("RR_FADE_LO", "WALL_FAIL")
    text = text.replace("RR_LOOK", "HCW_LOOK_H1")

    # Chinese next-family blurbs
    text = text.replace(
        "本族耗盡 → 下一非單 bar OHLC＝session-overlap-liquidity-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一＝session-overlap-liquidity-htf（時段重疊流動性；≠ holding-cost-wall／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "本族耗盡 → 下一非單 bar OHLC＝holding-cost-wall-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一＝session-overlap-liquidity-htf（時段重疊流動性；≠ holding-cost-wall／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "（session-overlap-liquidity-htf；持倉成本牆／非單 bar OHLC 幾何；≠ range-return／SB／OL／CLV／BD／WA／PE",
        "（session-overlap-liquidity-htf；時段重疊流動性；≠ holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
    )
    text = text.replace(
        "（holding-cost-wall-htf；持倉成本牆／非單 bar OHLC 幾何；≠ range-return／SB／OL／CLV／BD／WA／PE",
        "（session-overlap-liquidity-htf；時段重疊流動性；≠ holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
    )

    # THIS FAMILY comment
    text = text.replace(
        "# THIS FAMILY = mean Range-Return (C−C_prev)/(H−L) skew → locked BOX break/fade — ≠ SB (C−O) / OL / CLV / BD / WA / PE.\n",
        "# THIS FAMILY = holding-cost-wall excess=(C−C_look)/ATR / max(rtc×1.5/ATR,floor) → CLEAR/FAIL — ≠ RR/SB/OL/CLV/BD/WA/PE.\n",
    )
    text = text.replace(
        "# Prior signed-body / open-location / wick-asymmetry / body-dominance / close-location / path-efficiency / vol-compression = FAMILY_EXHAUSTED.\n",
        "# Prior range-return / signed-body / open-location / wick-asymmetry / body-dominance / close-location / path-efficiency / vol-compression = FAMILY_EXHAUSTED; BAR_OHLC_GEOM_PAUSE.\n",
    )

    # Hypothesis text cleanup
    text = text.replace(
        "f\"mean-RR (SMA((C−C_prev)/(H−L),{RR_LOOK})≥{RR_HI}/≤{RR_LO} ×{spec['rr_min_bars']}) → box{spec['box_n']} WITH / near-zero collapse FADE \"",
        "f\"excess=((C−C_look)/ATR)/wall ≥{WALL_HI} ×{spec['hcw_min_bars']} look={spec['hcw_look']} → CLEAR/FAIL \"",
    )
    # After RR_*→WALL_* rename the format string may already be broken; rewrite whole hypothesis snippet loosely
    text = text.replace(
        "f\"mean-RR (SMA((C−C_prev)/(H−L),{HCW_LOOK_H1})≥{WALL_HI}/≤{WALL_FAIL} ×{spec['rr_min_bars']}) → box{spec['box_n']} WITH / near-zero collapse FADE \"",
        "f\"excess=((C−C_look)/ATR)/wall ≥{WALL_HI} ×{spec['hcw_min_bars']} look={spec['hcw_look']} → CLEAR/FAIL \"",
    )
    text = text.replace(
        "f\"ol_min={spec['rr_min_bars']} \"\n"
        "                        f\"box_n={spec['box_n']} \"\n"
        "                        f\"ext={spec['ext_min_atr']} \"",
        "f\"hcw_min={spec['hcw_min_bars']} \"\n"
        "                        f\"look={spec['hcw_look']} \"\n"
        "                        f\"ext={spec['ext_wall']} \"",
    )
    # Broader if keys already partially renamed
    text = text.replace("spec['rr_min_bars']", "spec['hcw_min_bars']")
    text = text.replace("spec['box_n']", "spec['hcw_look']")
    text = text.replace("spec['ext_min_atr']", "spec['ext_wall']")
    text = text.replace("spec['rr_look']", "spec['hcw_look']")
    text = text.replace("spec['rr_hi']", "spec['wall_hi']")
    text = text.replace("spec['rr_lo']", "spec['wall_fail']")
    text = text.replace("spec['rr_fade_hi']", "spec['wall_fail']")
    text = text.replace("spec['rr_fade_lo']", "spec['wall_fail']")

    # Scope / declare modes line leftover WallFailNeg
    text = text.replace("WallFailNeg", "WallFail")

    # Header declare string near main
    text = text.replace(
        '            f"Holding Cost Wall HTF: excess=disp_atr/wall_atr,{HCW_LOOK_H1}) ≥{WALL_HI}/≤{WALL_FAIL} for RR_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_WALL}·ATR WITH (HcwClear) / "\n'
        '            f"near-zero collapse ≤{WALL_FAIL}/≥{WALL_FAIL} FADE (HcwFail) / HcwBoth; "\n',
        '            f"Holding Cost Wall HTF: excess=(C−C_look)/ATR / max(rtc×1.5/ATR,floor) ≥{WALL_HI} for HCW_MIN bars "\n'
        '            f"→ lock dir + excess_ref → EXT≥{EXT_WALL} CLEAR (HcwClear) / "\n'
        '            f"|excess|≤{WALL_FAIL} FAIL FADE (HcwFail) / HcwBoth; "\n',
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("range_return_trend_htf", "holding_cost_wall_htf")
    text = text.replace("Range Return Trend", "Holding Cost Wall")
    text = text.replace("RrFade / RrWith", "HcwFail / HcwClear")
    text = text.replace("Range Return", "Holding Cost Wall")
    if "range_return_exhausted" not in text:
        text = text.replace(
            '                "signed_body_exhausted": summary.get("signed_body_exhausted"),\n',
            '                "signed_body_exhausted": summary.get("signed_body_exhausted"),\n'
            '                "range_return_exhausted": summary.get("range_return_exhausted"),\n'
            '                "bar_ohlc_geom_paused": summary.get("bar_ohlc_geom_paused"),\n',
        )
    return text


def main() -> None:
    v1 = transform_v1(SRC_V1.read_text(encoding="utf-8"))
    DST_V1.write_text(v1, encoding="utf-8")
    RUN_DST.write_text(transform_runner(RUN_SRC.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"wrote {DST_V1}")
    print(f"wrote {RUN_DST}")

    bad = [t for t in ("RR_HI", "rr_min_bars", "RrWith", "BOX_N_H1", "EXT_MIN_ATR", "range_return_trend_htf") if t in v1]
    if bad:
        print("WARNING v1 leftovers:", bad)
    if 'NEXT_FAMILY = "session-overlap-liquidity-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not session-overlap-liquidity-htf")
    if "RANGE_RETURN_EXHAUSTED" not in v1:
        print("WARNING: RANGE_RETURN_EXHAUSTED missing")
    if "BAR_OHLC_GEOM_PAUSED" not in v1:
        print("WARNING: BAR_OHLC_GEOM_PAUSED missing")
    if "rtc_price" not in v1:
        print("WARNING: rtc_price injection missing")
    if "stress_cost_price" not in v1:
        print("WARNING: stress_cost_price import missing")


if __name__ == "__main__":
    main()
