"""One-shot: generate session_overlap_liquidity_htf_v1 + runner from HCW templates.

Geometry lives in session_overlap_liquidity_htf_strats_v1.py (hand-authored).
This rewrites the IS-stable scan harness + CLI only.
NEXT after this family → event-window-liquidity-htf.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_V1 = REPO / "lib" / "a6research" / "holding_cost_wall_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "session_overlap_liquidity_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_holding_cost_wall_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_session_overlap_liquidity_htf_v1.py"


def _rename(text: str) -> str:
    repls = [
        ("holding_cost_wall_htf", "session_overlap_liquidity_htf"),
        ("holding-cost-wall-htf", "session-overlap-liquidity-htf"),
        ("HOLDING_COST_WALL_HTF", "SESSION_OVERLAP_LIQUIDITY_HTF"),
        ("Holding Cost Wall", "Session Overlap Liquidity"),
        ("holding-cost-wall", "session-overlap-liquidity"),
        ("Holding-cost-wall", "Session-overlap-liquidity"),
        ("holding cost wall", "session overlap liquidity"),
        ("HOLDINGCOSTWALLHTF", "SESSIONOVERLAPLIQUIDITYHTF"),
        ("THICK_EDGE_HOLDING_COST_WALL", "THICK_EDGE_SESSION_OVERLAP_LIQUIDITY"),
        ("thick_edge_holding_cost_wall", "thick_edge_session_overlap_liquidity"),
        ("uses_holding_cost_wall", "uses_session_overlap_liquidity"),
        ("uses_cost_wall_excess", "uses_overlap_thick_impulse"),
        ("assert_holding_cost_wall_htf_geometry", "assert_session_overlap_liquidity_htf_geometry"),
        ("register_holding_cost_wall_htf_runners", "register_session_overlap_liquidity_htf_runners"),
        ("HcwClear", "SolClear"),
        ("HcwFail", "SolFail"),
        ("HcwBoth", "SolBoth"),
        ("HcwMin", "SolMin"),
        ("HcwLook", "ThinLook"),
        ("WallHi", "LiqHi"),
        ("WallFail", "ImpFail"),
        ("ExtWall", "ExtImp"),
        ("cost-wall-excess", "overlap-thick-impulse"),
        ("cost_wall_excess_clear_fail", "overlap_thick_impulse_clear_fail"),
    ]
    for a, b in repls:
        text = text.replace(a, b)
    return text


def transform_v1(text: str) -> str:
    text = _rename(text)

    old_imp = """from a6research.session_overlap_liquidity_htf_strats_v1 import (  # type: ignore  # noqa: E402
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
    assert_session_overlap_liquidity_htf_geometry,
    register_session_overlap_liquidity_htf_runners,
)
from a6research.wave9_wf_v1 import stress_cost_price  # type: ignore  # noqa: E402"""
    new_imp = """from a6research.session_overlap_liquidity_htf_strats_v1 import (  # type: ignore  # noqa: E402
    EXT_IMP,
    LIQ_HI,
    IMP_HI,
    IMP_FAIL,
    THIN_LOOK_H1,
    THIN_LOOK_H4,
    SOL_MIN_H1,
    SOL_MIN_H4,
    FADE_MAX_H1,
    FADE_MAX_H4,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    OVERLAP_HOURS_H1,
    THIN_HOURS_H1,
    OVERLAP_HOURS_H4,
    THIN_HOURS_H4,
    MODE_NAMES,
    assert_session_overlap_liquidity_htf_geometry,
    register_session_overlap_liquidity_htf_runners,
)
from a6research.wave9_wf_v1 import stress_cost_price  # type: ignore  # noqa: E402"""
    start = text.find("from a6research.session_overlap_liquidity_htf_strats_v1 import")
    if start < 0:
        raise RuntimeError("import block missing")
    # Find end of stress_cost_price import line if present, else end of strats import
    end = text.find("from a6research.wave9_wf_v1 import stress_cost_price", start)
    if end < 0:
        end = text.find(")\n", start)
        end = text.find("\n", end) + 1
        text = text[:start] + new_imp + "\n" + text[end:]
    else:
        end = text.find("\n", end) + 1
        text = text[:start] + new_imp + "\n" + text[end:]

    # NEXT → event-window-liquidity
    text = text.replace(
        'NEXT_FAMILY = "session-overlap-liquidity-htf"',
        'NEXT_FAMILY = "event-window-liquidity-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "session-overlap-liquidity-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "event-window-liquidity-htf"',
    )

    # Mark holding-cost-wall PASS_BELOW
    if "HOLDING_COST_WALL_PASS_BELOW" not in text:
        text = text.replace(
            "BAR_OHLC_GEOM_PAUSED = True  # single-bar OHLC micro-variants paused\n",
            "BAR_OHLC_GEOM_PAUSED = True  # single-bar OHLC micro-variants paused\n"
            "HOLDING_COST_WALL_PASS_BELOW = True  # prior cost-wall; ≠ this overlap liquidity\n",
        )

    # TF_SPECS rewrite
    start = text.find("TF_SPECS: List[Dict[str, Any]] = [")
    end = text.find("\n_SPECS_BUILD:", start)
    if start < 0 or end < 0:
        raise RuntimeError("TF_SPECS block not found")
    new_tf = """TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "sol_min_bars": SOL_MIN_H1,
        "fade_max_bars": FADE_MAX_H1,
        "thin_look": THIN_LOOK_H1,
        "liq_hi": LIQ_HI,
        "imp_hi": IMP_HI,
        "imp_fail": IMP_FAIL,
        "ext_imp": EXT_IMP,
        "overlap_hours": list(OVERLAP_HOURS_H1),
        "thin_hours": list(THIN_HOURS_H1),
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "sol_min_bars": SOL_MIN_H4,
        "fade_max_bars": FADE_MAX_H4,
        "thin_look": THIN_LOOK_H4,
        "liq_hi": LIQ_HI,
        "imp_hi": IMP_HI,
        "imp_fail": IMP_FAIL,
        "ext_imp": EXT_IMP,
        "overlap_hours": list(OVERLAP_HOURS_H4),
        "thin_hours": list(THIN_HOURS_H4),
        "modes": list(MODE_NAMES),
    },
]"""
    text = text[:start] + new_tf + text[end:]

    # _SPECS_BUILD inner
    start = text.find('                "tf": _tf["tf"],')
    end = text.find('                "stop_atr_mult": STOP_ATR,', start)
    if start < 0 or end < 0:
        raise RuntimeError("_SPECS_BUILD inner not found")
    end = text.find("\n", end) + 1
    new_build = """                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "sol_min_bars": int(_tf["sol_min_bars"]),
                "fade_max_bars": int(_tf["fade_max_bars"]),
                "thin_look": int(_tf["thin_look"]),
                "liq_hi": float(_tf["liq_hi"]),
                "imp_hi": float(_tf["imp_hi"]),
                "imp_fail": float(_tf["imp_fail"]),
                "ext_imp": float(_tf["ext_imp"]),
                "overlap_hours": list(_tf["overlap_hours"]),
                "thin_hours": list(_tf["thin_hours"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
"""
    text = text[:start] + new_build + text[end:]

    # cell_id
    start = text.find("def cell_id(symbol: str, spec: Dict[str, Any]) -> str:")
    end = text.find("\n\ndef has_m5_cache", start)
    if start < 0 or end < 0:
        raise RuntimeError("cell_id not found")
    new_cell = """def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-SESSIONOVERLAPLIQUIDITYHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}"
        f"-Smin{int(spec['sol_min_bars'])}"
        f"-Look{int(spec['thin_look'])}"
        f"-L{float(spec['liq_hi']):.2f}"
        f"-I{float(spec['imp_hi']):.2f}"
        f"-E{float(spec['ext_imp']):.2f}"
        f"-Fade{int(spec['fade_max_bars'])}"
        f"-TS{int(spec['time_stop_bars'])}"
    )"""
    text = text[:start] + new_cell + text[end:]

    # build_books params
    start = text.find('                    "params": {')
    # first occurrence in build_books
    books_fn = text.find("def build_books")
    start = text.find('                    "params": {', books_fn)
    end = text.find('                    },', start)
    end = text.find("\n", end) + 1
    if start < 0 or books_fn < 0:
        raise RuntimeError("build_books params not found")
    new_params = """                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "retest_max": int(spec["retest_max"]),
                        "sol_min_bars": int(spec["sol_min_bars"]),
                        "fade_max_bars": int(spec["fade_max_bars"]),
                        "thin_look": int(spec["thin_look"]),
                        "liq_hi": float(spec["liq_hi"]),
                        "imp_hi": float(spec["imp_hi"]),
                        "imp_fail": float(spec["imp_fail"]),
                        "ext_imp": float(spec["ext_imp"]),
                        "overlap_hours": list(spec["overlap_hours"]),
                        "thin_hours": list(spec["thin_hours"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
"""
    text = text[:start] + new_params + text[end:]

    # Soften leftover HCW param keys in need / evidence
    text = text.replace(
        'need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["hcw_min_bars"]) + int(spec["hcw_look"]) + 16',
        'need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["sol_min_bars"]) + int(spec["thin_look"]) + 16',
    )
    # After rename hcw_* may already be gone; also catch sol leftovers from partial
    text = text.replace('spec["hcw_min_bars"]', 'spec["sol_min_bars"]')
    text = text.replace('spec["hcw_look"]', 'spec["thin_look"]')
    text = text.replace('spec["wall_hi"]', 'spec["liq_hi"]')
    text = text.replace('spec["wall_fail"]', 'spec["imp_fail"]')
    text = text.replace('spec["ext_wall"]', 'spec["ext_imp"]')
    text = text.replace('spec["wall_floor_atr"]', 'spec["imp_hi"]')

    # Evidence / knobs string replacements for leftover HCW field names in JSON dumps
    for old, new in [
        ('"hcw_min_bars": int(spec["sol_min_bars"]),', '"sol_min_bars": int(spec["sol_min_bars"]),'),
        ('"hcw_look": int(spec["thin_look"]),', '"thin_look": int(spec["thin_look"]),'),
        ('"wall_hi": float(spec["liq_hi"]),', '"liq_hi": float(spec["liq_hi"]),'),
        ('"wall_fail": float(spec["imp_fail"]),', '"imp_fail": float(spec["imp_fail"]),'),
        ('"ext_wall": float(spec["ext_imp"]),', '"ext_imp": float(spec["ext_imp"]),'),
        ('"wall_floor_atr": float(spec["imp_hi"]),', '"imp_hi": float(spec["imp_hi"]),'),
        ('"rtc_note": "per-symbol a6cost×1.5",', '"overlap_hours": list(spec["overlap_hours"]),'),
        ('"not_range_return": True,', '"thin_hours": list(spec["thin_hours"]),'),
    ]:
        text = text.replace(old, new)

    # Ensure not_holding_cost_wall flags
    if '"not_holding_cost_wall"' not in text:
        text = text.replace(
            '"uses_session_overlap_liquidity": True,\n'
            '            "uses_overlap_thick_impulse": True,',
            '"uses_session_overlap_liquidity": True,\n'
            '            "uses_overlap_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n'
            '            "not_session_range": True,\n'
            '            "not_session_orb": True,\n'
            '            "session_range_pause_honored": SESSION_RANGE_PAUSED,\n'
            '            "holding_cost_wall_pass_below_honored": HOLDING_COST_WALL_PASS_BELOW,',
        )

    if '"holding_cost_wall_pass_below"' not in text:
        text = text.replace(
            '"bar_ohlc_geom_paused": BAR_OHLC_GEOM_PAUSED,',
            '"bar_ohlc_geom_paused": BAR_OHLC_GEOM_PAUSED,\n'
            '        "holding_cost_wall_pass_below": HOLDING_COST_WALL_PASS_BELOW,',
        )
    if '"holding_cost_wall_pass_below_honored"' not in text:
        text = text.replace(
            '"bar_ohlc_geom_paused_honored": BAR_OHLC_GEOM_PAUSED,',
            '"bar_ohlc_geom_paused_honored": BAR_OHLC_GEOM_PAUSED,\n'
            '            "holding_cost_wall_pass_below_honored": HOLDING_COST_WALL_PASS_BELOW,',
        )

    # Chinese next-family blurbs
    text = text.replace(
        "本族耗盡 → 下一＝session-overlap-liquidity-htf（時段重疊流動性；≠ holding-cost-wall／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一＝event-window-liquidity-htf（事件窗口流動性；≠ session-overlap／session-range／HCW／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "（session-overlap-liquidity-htf；時段重疊流動性；≠ holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
        "（event-window-liquidity-htf；事件窗口流動性；≠ session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
    )

    # THIS FAMILY comment
    text = text.replace(
        "# THIS FAMILY = session-overlap-liquidity excess=(C−C_look)/ATR / max(rtc×1.5/ATR,floor) → CLEAR/FAIL — ≠ RR/SB/OL/CLV/BD/WA/PE.\n",
        "# THIS FAMILY = session-overlap-liquidity liq_x=(H−L)/ATR / thin_med × |imp|≥IMP_HI → CLEAR/FAIL — ≠ session-range/ORB/HCW/bar OHLC.\n",
    )
    text = text.replace(
        "# Prior range-return / signed-body / open-location / wick-asymmetry / body-dominance / close-location / path-efficiency / vol-compression = FAMILY_EXHAUSTED; BAR_OHLC_GEOM_PAUSE.\n",
        "# Prior holding-cost-wall PASS_BELOW; range-return… BAR_OHLC_GEOM_PAUSE; SESSION_RANGE_PAUSE.\n",
    )

    # Setup declare header (best-effort)
    text = text.replace(
        "excess=(C−C_look)/ATR / max(rtc×1.5/ATR,floor) ≥WallHi × SolMin → lock dir+excess_ref → EXT CLEAR / FAIL collapse FADE",
        "liq_x=(H−L)/ATR/thin_med≥LiqHi ∧ |imp=(C−ov_open)/ATR|≥ImpHi ×SolMin → lock dir+imp_ref → EXT CLEAR / FAIL collapse FADE",
    )
    text = text.replace(
        "excess=((C−C_look)/ATR)/wall ≥",
        "liq_x≥LiqHi ∧ |imp|≥",
    )

    # Print knobs
    text = text.replace("HCW_MIN_H1", "SOL_MIN_H1")
    text = text.replace("HCW_MIN_H4", "SOL_MIN_H4")
    text = text.replace("HCW_LOOK_H1", "THIN_LOOK_H1")
    text = text.replace("HCW_LOOK_H4", "THIN_LOOK_H4")
    text = text.replace("EXT_WALL", "EXT_IMP")
    text = text.replace("WALL_HI", "LIQ_HI")
    text = text.replace("WALL_FAIL", "IMP_FAIL")
    text = text.replace("WALL_FLOOR_ATR", "IMP_HI")
    text = text.replace("EURUSD_RTC_X1P5", "LIQ_HI")

    # Drop rtc_price leftovers if any remain in params dumps
    text = text.replace(
        '"rtc_price": float(\n'
        "                            stress_cost_price(symbol, mult=COST_MULT)[1]\n"
        "                        ),\n",
        "",
    )

    # Hypothesis cleanup
    text = text.replace(
        "f\"excess=((C−C_look)/ATR)/wall ≥{LIQ_HI} ×{spec['sol_min_bars']} look={spec['thin_look']} → CLEAR/FAIL \"",
        "f\"liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['sol_min_bars']} thin_look={spec['thin_look']} LN-NY overlap → CLEAR/FAIL \"",
    )
    text = text.replace(
        "f\"hcw_min={spec['sol_min_bars']} \"\n"
        "                        f\"look={spec['thin_look']} \"\n"
        "                        f\"ext={spec['ext_imp']} \"",
        "f\"sol_min={spec['sol_min_bars']} \"\n"
        "                        f\"thin_look={spec['thin_look']} \"\n"
        "                        f\"ext={spec['ext_imp']} \"",
    )

    # Header main declare
    text = text.replace(
        '            f"Session Overlap Liquidity HTF: excess=(C−C_look)/ATR / max(rtc×1.5/ATR,floor) ≥{LIQ_HI} for HCW_MIN bars "\n'
        '            f"→ lock dir + excess_ref → EXT≥{EXT_IMP} CLEAR (SolClear) / "\n'
        '            f"|excess|≤{IMP_FAIL} FAIL FADE (SolFail) / SolBoth; "\n',
        '            f"Session Overlap Liquidity HTF: LN-NY overlap liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for SOL_MIN bars "\n'
        '            f"→ lock dir + imp_ref → EXT≥{EXT_IMP} CLEAR (SolClear) / "\n'
        '            f"|imp|≤{IMP_FAIL} FAIL FADE (SolFail) / SolBoth; "\n',
    )

    # Remove stress_cost dependency note in docstring if leftover rtc wording
    text = text.replace(
        "≠ range-return; ≠ signed-body; ≠ OL; ≠ CLV; ≠ BD; ≠ WA; ≠ PE; ≠ Kaufman; ≠ MQ; ≠ vol-compression; ≠ bar OHLC geom; ≠ NR7/inside",
        "≠ session-range; ≠ ORB; ≠ holding-cost-wall; ≠ bar OHLC geom; ≠ calendar; ≠ RR/SB/OL/CLV/BD/WA/PE",
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("holding_cost_wall_htf", "session_overlap_liquidity_htf")
    text = text.replace("Holding Cost Wall", "Session Overlap Liquidity")
    text = text.replace("HcwFail / HcwClear", "SolFail / SolClear")
    if "holding_cost_wall_pass_below" not in text:
        text = text.replace(
            '                "bar_ohlc_geom_paused": summary.get("bar_ohlc_geom_paused"),\n',
            '                "bar_ohlc_geom_paused": summary.get("bar_ohlc_geom_paused"),\n'
            '                "holding_cost_wall_pass_below": summary.get("holding_cost_wall_pass_below"),\n',
        )
    return text


def main() -> None:
    v1 = transform_v1(SRC_V1.read_text(encoding="utf-8"))
    DST_V1.write_text(v1, encoding="utf-8")
    RUN_DST.write_text(transform_runner(RUN_SRC.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"wrote {DST_V1}")
    print(f"wrote {RUN_DST}")

    bad = [
        t
        for t in (
            "WALL_HI",
            "hcw_min_bars",
            "HcwClear",
            "HCW_LOOK_H1",
            "EXT_WALL",
            "holding_cost_wall_htf",
            "EURUSD_RTC",
        )
        if t in v1
    ]
    if bad:
        print("WARNING v1 leftovers:", bad)
    if 'NEXT_FAMILY = "event-window-liquidity-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not event-window-liquidity-htf")
    if "HOLDING_COST_WALL_PASS_BELOW" not in v1:
        print("WARNING: HOLDING_COST_WALL_PASS_BELOW missing")
    if "sol_min_bars" not in v1:
        print("WARNING: sol_min_bars missing")
    if "IMP_HI" not in v1:
        print("WARNING: IMP_HI missing")


if __name__ == "__main__":
    main()
