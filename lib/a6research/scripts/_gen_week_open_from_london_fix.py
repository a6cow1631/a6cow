"""One-shot: generate week_open_liquidity_htf_* from london_fix templates.

Week Open = first thick-liquidity window after weekend market hole (Δt≥48h);
≠ OPENING_GAP / NWOG gap-zone fill or open-bar gap continuation;
≠ london-fix {15,16}; ≠ asia-london {6,7,8,9}; ≠ event / overlap / rollover.
NEXT after this family → month-open-liquidity-htf.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_STRATS = REPO / "lib" / "a6research" / "london_fix_liquidity_htf_strats_v1.py"
DST_STRATS = REPO / "lib" / "a6research" / "week_open_liquidity_htf_strats_v1.py"
SRC_V1 = REPO / "lib" / "a6research" / "london_fix_liquidity_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "week_open_liquidity_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_london_fix_liquidity_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_week_open_liquidity_htf_v1.py"
PROBE_SRC = REPO / "lib" / "a6research" / "scripts" / "_probe_lfx_freq.py"
PROBE_DST = REPO / "lib" / "a6research" / "scripts" / "_probe_wol_freq.py"


def _bulk(text: str, repls: list[tuple[str, str]]) -> str:
    for a, b in repls:
        text = text.replace(a, b)
    return text


def transform_strats(text: str) -> str:
    text = _bulk(
        text,
        [
            ("london_fix_liquidity_htf", "week_open_liquidity_htf"),
            ("london-fix-liquidity-htf", "week-open-liquidity-htf"),
            ("london-fix-liquidity", "week-open-liquidity"),
            ("LONDON_FIX_LIQUIDITY_HTF", "WEEK_OPEN_LIQUIDITY_HTF"),
            ("London Fix Liquidity", "Week Open Liquidity"),
            ("London Fix", "Week Open"),
            ("London WM/Reuters 4pm fix window", "weekend-reopen thick-liquidity window"),
            ("London 4pm fix", "week reopen"),
            ("Fix =", "WeekOpen ="),
            ("FIX hours", "WOL hours"),
            ("fix hours", "week-open hours"),
            ("fix hour", "week-open hour"),
            ("fix bars", "week-open bars"),
            ("fix bar", "week-open bar"),
            ("first_fix_open", "first_wol_open"),
            ("lfx_open", "wol_open"),
            ("in_lfx", "in_wol"),
            ("lfx_hours", "wol_hours"),
            ("fix_hours", "wol_hours"),
            ("FIX_HOURS", "WOL_HOURS"),
            ("LFX_MIN", "WOL_MIN"),
            ("LfxMin", "WolMin"),
            ("lfx_min", "wol_min"),
            ("lfx_streak", "wol_streak"),
            ("LfxFail", "WolFail"),
            ("LfxClear", "WolClear"),
            ("LfxBoth", "WolBoth"),
            ("lfx_direction", "wol_direction"),
            ("fix_impulse_series", "week_open_impulse_series"),
            ("fix impulse", "week-open impulse"),
            ("fix thick", "week-open thick"),
            ("thick-fix", "thick-week-open"),
            ("Trade London Fix thick-liquidity", "Trade Week Open thick-liquidity"),
            ("Return (fix_hours, quiet_hours)", "Return (wol_hours, quiet_hours)"),
            ("while in fix hours; else NaN", "while in week-open window; else NaN"),
            ("lfx_min must stay", "wol_min must stay"),
            ("H1 fix hours", "H1 week-open hours"),
            ("H4 fix", "H4 week-open"),
            ("fix pack", "week-open pack"),
            ("mid-London pre-fix", "mid-London midweek quiet"),
            ("thin before fix", "thin midweek contrast"),
            ("4pm fix", "week reopen"),
            ("WM/Reuters", "weekend-hole"),
        ],
    )

    # Replace hour packs with week-open reopen window length + quiet baseline.
    needle = "WOL_HOURS_H1: Tuple[int, ...] ="
    if needle not in text:
        raise RuntimeError("WOL_HOURS_H1 missing after rename")
    start = text.rfind("#", 0, text.find(needle))
    while start > 0 and text[start - 1] != "\n":
        start -= 1
    end = text.find("\n\n", text.find("QUIET_HOURS_H4", text.find(needle)))
    if end < 0:
        raise RuntimeError("hour pack end not found")
    new_hours = """# Week-open window = first WOL_BARS after weekend hole (Δt≥48h) — NOT a fixed
# clock pack every day; ≠ london-fix {15,16}; ≠ asia-london {6,7,8,9};
# ≠ event {7,8,12,14,18,19}; ≠ overlap {13,14,15,16}; ≠ rollover {21,22,23}.
# Quiet baseline = mid-London midweek {10..13} / H4 ∈ {8} (thickness contrast).
# WOL_HOURS_* kept as empty sentinel (window is weekend-hole relative).
WEEKEND_MIN_SEC = 48 * 3600
WOL_BARS_H1 = 4
WOL_BARS_H4 = 1
WOL_HOURS_H1: Tuple[int, ...] = ()
QUIET_HOURS_H1: Tuple[int, ...] = (10, 11, 12, 13)
WOL_HOURS_H4: Tuple[int, ...] = ()
QUIET_HOURS_H4: Tuple[int, ...] = (8,)"""
    text = text[:start] + new_hours + text[end:]

    text = text.replace(
        """  - WeekOpen = weekend-reopen thick-liquidity window (UTC), ≠ handoff / event / LN-NY / rollover:
      H1 ∈ {15,16}; H4 open hour ∈ {16}.
  - Quiet baseline = mid-London midweek quiet {10..13} / H4 ∈ {8} (thin midweek contrast).""",
        """  - WeekOpen = first WOL_BARS after weekend hole Δt≥48h (≠ gap-zone fill / NWOG):
      H1 WOL_BARS=4; H4 WOL_BARS=1. Impulse from first post-hole open.
  - Quiet baseline = mid-London midweek {10..13} / H4 ∈ {8} (thickness contrast).
  - ≠ OPENING_GAP_PAUSE / NWOG reclaim; ≠ london-fix / asia-london / rollover / event / overlap.""",
    )
    text = text.replace(
        "H1 ∈ {15,16}; H4 open hour ∈ {16}.",
        "H1 WOL_BARS=4 after weekend hole; H4 WOL_BARS=1.",
    )
    text = text.replace(
        "Quiet baseline = mid-London midweek quiet {10..13} / H4 ∈ {8} (thin midweek contrast).",
        "Quiet baseline = mid-London midweek {10..13} / H4 ∈ {8} (thickness contrast).",
    )

    # Geometry assert: replace locked hour checks with weekend-hole / WOL_BARS locks.
    if "if WOL_HOURS_H1 !=" in text or "if WOL_HOURS_H1 !=" in text:
        pass
    # After rename, old assert still has FIX→WOL hour equality checks — rewrite block.
    marker = "if WOL_HOURS_H1 !="
    alt = "if abs(LIQ_HI"
    # Find geometry function's hour-lock section near QUIET_LOOK checks end
    geo = text.find("def assert_week_open_liquidity_htf_geometry")
    if geo < 0:
        raise RuntimeError("geometry assert missing")
    # Replace LIQ/IMP locked values placeholders stay until probe.
    # Replace hour pack asserts
    old_assert_start = text.find("if WOL_HOURS_H1 !=", geo)
    if old_assert_start < 0:
        old_assert_start = text.find("if WOL_HOURS_H1 ==", geo)
    # london had `if FIX_HOURS_H1 != (15, 16):` → after rename `if WOL_HOURS_H1 != (15, 16):`
    old_assert_start = text.find("if WOL_HOURS_H1 != (15, 16):", geo)
    if old_assert_start < 0:
        old_assert_start = text.find("if WOL_HOURS_H1 != (15, 16)", geo)
    if old_assert_start > 0:
        end_a = text.find("\n\n    forbidden", old_assert_start)
        new_assert = """if WEEKEND_MIN_SEC != 48 * 3600:
        raise RuntimeError("weekend min must stay locked at 48h")
    if WOL_BARS_H1 != 4 or WOL_BARS_H4 != 1:
        raise RuntimeError("wol_bars must stay locked at H1=4 / H4=1")
    if WOL_HOURS_H1 != () or WOL_HOURS_H4 != ():
        raise RuntimeError("wol clock packs must stay empty (weekend-hole relative)")
    if QUIET_HOURS_H1 != (10, 11, 12, 13):
        raise RuntimeError("H1 quiet hours must stay mid-London midweek {10..13}")
    if QUIET_HOURS_H4 != (8,):
        raise RuntimeError("H4 quiet hours must stay locked at {8}")
    if set(QUIET_HOURS_H1) & {15, 16}:
        raise RuntimeError("quiet must not reuse london-fix hours")
    if set(QUIET_HOURS_H1) & {21, 22, 23}:
        raise RuntimeError("quiet must not reuse rollover hours")
"""
        text = text[:old_assert_start] + new_assert + text[end_a:]

    text = text.replace(
        "        False,  # asia_london_handoff\n",
        "        False,  # asia_london_handoff\n"
        "        False,  # london_fix_liquidity\n"
        "        False,  # opening_gap_fill_or_continuation\n",
    )

    # Docstring mechanism block cleanup if still mentioning 15,16
    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on WOL hours\n"
        "# vs mid-London midweek quiet: fix liq_x p50≈0.86 |imp| p50≈0.61;\n"
        "# LIQ=0.85∧IMP=0.60∧LfxMin=1 → arms_at_min≈191 (mid-freq; p85 starve≈46). NOT OOS-tuned.\n"
        "LIQ_HI = 0.85\n"
        "IMP_HI = 0.60\n",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on week-open window\n"
        "# (filled after _probe_wol_freq.py). NOT OOS-tuned.\n"
        "LIQ_HI = 0.85\n"
        "IMP_HI = 0.60\n",
    )
    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on WOL hours\n"
        "# vs mid-London midweek quiet: fix liq_x p50≈0.86 |imp| p50≈0.61;\n"
        "# LIQ=0.85∧IMP=0.60∧WolMin=1 → arms_at_min≈191 (mid-freq; p85 starve≈46). NOT OOS-tuned.",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on week-open window\n"
        "# (filled after _probe_wol_freq.py). NOT OOS-tuned.",
    )
    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on FIX hours\n"
        "# vs mid-London midweek quiet: fix liq_x p50≈0.86 |imp| p50≈0.61;\n"
        "# LIQ=0.85∧IMP=0.60∧WolMin=1 → arms_at_min≈191 (mid-freq; p85 starve≈46). NOT OOS-tuned.",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on week-open window\n"
        "# (filled after _probe_wol_freq.py). NOT OOS-tuned.",
    )

    return text


def transform_v1(text: str) -> str:
    text = _bulk(
        text,
        [
            ("london_fix_liquidity_htf", "week_open_liquidity_htf"),
            ("london-fix-liquidity-htf", "week-open-liquidity-htf"),
            ("london-fix-liquidity", "week-open-liquidity"),
            ("LONDONFIXLIQUIDITYHTF", "WEEKOPENLIQUIDITYHTF"),
            ("LONDON_FIX_LIQUIDITY", "WEEK_OPEN_LIQUIDITY"),
            ("THICK_EDGE_LONDON_FIX_LIQUIDITY", "THICK_EDGE_WEEK_OPEN_LIQUIDITY"),
            ("thick_edge_london_fix_liquidity", "thick_edge_week_open_liquidity"),
            ("London Fix Liquidity", "Week Open Liquidity"),
            ("uses_london_fix_liquidity", "uses_week_open_liquidity"),
            ("uses_fix_thick_impulse", "uses_week_open_thick_impulse"),
            ("is_london_fix_liquidity", "is_week_open_liquidity"),
            ("WolFail", "WolFail"),  # already from Lfx→Wol if double? keep
            ("LfxFail", "WolFail"),
            ("LfxClear", "WolClear"),
            ("LfxBoth", "WolBoth"),
            ("LfxMin", "WolMin"),
            ("LFX_MIN", "WOL_MIN"),
            ("FIX_HOURS", "WOL_HOURS"),
            ("fix_hours", "wol_hours"),
            ("lfx_min_bars", "wol_min_bars"),
            ("lfx_min=", "wol_min="),
            ("FIX hours", "WOL window"),
            ("London Fix liquidity HTF", "Week Open liquidity HTF"),
            ("London Fix", "Week Open"),
        ],
    )

    text = text.replace(
        'NEXT_FAMILY = "week-open-liquidity-htf"',
        'NEXT_FAMILY = "month-open-liquidity-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "week-open-liquidity-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "month-open-liquidity-htf"',
    )

    if "LONDON_FIX_EXHAUSTED" not in text:
        text = text.replace(
            "ASIA_LONDON_HANDOFF_EXHAUSTED = True  # prior asia-london-handoff 0/24; ≠ this Week Open\n",
            "ASIA_LONDON_HANDOFF_EXHAUSTED = True  # prior asia-london-handoff 0/24; ≠ this Week Open\n"
            "LONDON_FIX_EXHAUSTED = True  # prior london-fix 0/24; ≠ this Week Open\n",
        )
        if "LONDON_FIX_EXHAUSTED" not in text:
            text = text.replace(
                "ASIA_LONDON_HANDOFF_EXHAUSTED = True",
                "ASIA_LONDON_HANDOFF_EXHAUSTED = True  # prior asia-london-handoff 0/24; ≠ this Week Open\n"
                "LONDON_FIX_EXHAUSTED = True  # prior london-fix 0/24; ≠ this Week Open",
                1,
            )

    text = text.replace(
        "本族耗盡 → 下一＝week-open-liquidity-htf（週開流動性；≠ london-fix／asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一＝month-open-liquidity-htf（月初流動性；≠ week-open／london-fix／asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC／OPENING_GAP）；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "（week-open-liquidity-htf；週開流動性；≠ london-fix／asia-london-handoff／rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
        "（month-open-liquidity-htf；月初流動性；≠ week-open／london-fix／asia-london-handoff／rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
    )

    text = text.replace("≠ this London Fix", "≠ this Week Open")
    text = text.replace("≠ this Week Open", "≠ this Week Open")
    text = text.replace(
        "THIS FAMILY = week-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI → CLEAR/FAIL — ≠ asia-london-handoff/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
        "THIS FAMILY = week-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI after weekend hole → CLEAR/FAIL — ≠ OPENING_GAP/NWOG; ≠ london-fix/asia-london/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
    )
    text = text.replace(
        "THIS FAMILY = london-fix-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI → CLEAR/FAIL — ≠ asia-london-handoff/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
        "THIS FAMILY = week-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI after weekend hole → CLEAR/FAIL — ≠ OPENING_GAP/NWOG; ≠ london-fix/asia-london/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
    )

    if '"not_london_fix_liquidity"' not in text:
        text = text.replace(
            '"uses_week_open_liquidity": True,\n'
            '            "uses_week_open_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n',
            '"uses_week_open_liquidity": True,\n'
            '            "uses_week_open_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n'
            '            "not_opening_gap": True,\n'
            '            "not_london_fix_liquidity": True,\n'
            '            "not_asia_london_handoff": True,\n'
            '            "not_rollover_liquidity": True,\n'
            '            "not_event_window_liquidity": True,\n'
            '            "not_session_overlap": True,\n',
        )

    if '"london_fix_exhausted"' not in text:
        text = text.replace(
            '"asia_london_handoff_exhausted": ASIA_LONDON_HANDOFF_EXHAUSTED,',
            '"asia_london_handoff_exhausted": ASIA_LONDON_HANDOFF_EXHAUSTED,\n'
            '        "london_fix_exhausted": LONDON_FIX_EXHAUSTED,',
        )
        text = text.replace(
            '"asia_london_handoff_exhausted_honored": ASIA_LONDON_HANDOFF_EXHAUSTED,',
            '"asia_london_handoff_exhausted_honored": ASIA_LONDON_HANDOFF_EXHAUSTED,\n'
            '            "london_fix_exhausted_honored": LONDON_FIX_EXHAUSTED,',
        )

    # TF specs: replace fix_hours lists with wol_bars
    text = text.replace(
        '"wol_hours": list(WOL_HOURS_H1),\n'
        '        "quiet_hours": list(QUIET_HOURS_H1),',
        '"wol_bars": WOL_BARS_H1,\n'
        '        "weekend_min_sec": WEEKEND_MIN_SEC,\n'
        '        "quiet_hours": list(QUIET_HOURS_H1),',
    )
    text = text.replace(
        '"wol_hours": list(WOL_HOURS_H4),\n'
        '        "quiet_hours": list(QUIET_HOURS_H4),',
        '"wol_bars": WOL_BARS_H4,\n'
        '        "weekend_min_sec": WEEKEND_MIN_SEC,\n'
        '        "quiet_hours": list(QUIET_HOURS_H4),',
    )

    # Import WOL_BARS / WEEKEND_MIN_SEC
    text = text.replace(
        "    WOL_HOURS_H1,\n"
        "    QUIET_HOURS_H1,\n"
        "    WOL_HOURS_H4,\n"
        "    QUIET_HOURS_H4,\n",
        "    WOL_HOURS_H1,\n"
        "    QUIET_HOURS_H1,\n"
        "    WOL_HOURS_H4,\n"
        "    QUIET_HOURS_H4,\n"
        "    WOL_BARS_H1,\n"
        "    WOL_BARS_H4,\n"
        "    WEEKEND_MIN_SEC,\n",
    )

    text = text.replace(
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['wol_min_bars']} quiet_look={spec['quiet_look']} WOL window → CLEAR/FAIL ",
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['wol_min_bars']} quiet_look={spec['quiet_look']} week-open window → CLEAR/FAIL ",
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("london_fix_liquidity_htf", "week_open_liquidity_htf")
    text = text.replace("London Fix Liquidity", "Week Open Liquidity")
    text = text.replace("LfxFail / LfxClear", "WolFail / WolClear")
    text = text.replace("London Fix", "Week Open")
    if "london_fix_exhausted" not in text:
        text = text.replace(
            '                "asia_london_handoff_exhausted": summary.get("asia_london_handoff_exhausted"),\n',
            '                "asia_london_handoff_exhausted": summary.get("asia_london_handoff_exhausted"),\n'
            '                "london_fix_exhausted": summary.get("london_fix_exhausted"),\n',
        )
    return text


def transform_probe(text: str) -> str:
    text = _bulk(
        text,
        [
            ("london_fix_liquidity_htf", "week_open_liquidity_htf"),
            ("london-fix-liquidity", "week-open-liquidity"),
            ("FIX_HOURS", "WOL_HOURS"),
            ("LFX_MIN", "WOL_MIN"),
            ("fix_impulse_series", "week_open_impulse_series"),
            ("lfx_direction", "wol_direction"),
            ("fix_bars", "week_open_bars"),
            ("fix liq_x", "week-open liq_x"),
            ("fix |imp|", "week-open |imp|"),
            ("FIX hours", "week-open window"),
            ("_probe_lfx_freq", "_probe_wol_freq"),
        ],
    )
    text = text.replace(
        "from a6research import week_open_liquidity_htf_strats_v1 as lfx",
        "from a6research import week_open_liquidity_htf_strats_v1 as wol",
    )
    text = text.replace("lfx.bind_wave2_helpers", "wol.bind_wave2_helpers")
    text = text.replace("lfx._simulate_exits", "wol._simulate_exits")
    text = text.replace("lfx._Trade", "wol._Trade")
    return text


def main() -> None:
    strats = transform_strats(SRC_STRATS.read_text(encoding="utf-8"))
    DST_STRATS.write_text(strats, encoding="utf-8")
    print(f"wrote {DST_STRATS}")

    v1 = transform_v1(SRC_V1.read_text(encoding="utf-8"))
    DST_V1.write_text(v1, encoding="utf-8")
    print(f"wrote {DST_V1}")

    RUN_DST.write_text(transform_runner(RUN_SRC.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"wrote {RUN_DST}")

    PROBE_DST.write_text(transform_probe(PROBE_SRC.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"wrote {PROBE_DST}")

    bad = [
        t
        for t in (
            "london_fix_liquidity_htf",
            "LfxClear",
            "LFX_MIN_H1",
            "FIX_HOURS_H1",
            "lfx_min_bars",
            "LONDONFIXLIQUIDITY",
        )
        if t in v1
    ]
    if bad:
        print("WARNING v1 leftovers:", bad)
    if 'NEXT_FAMILY = "month-open-liquidity-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not month-open-liquidity-htf")
    if "LONDON_FIX_EXHAUSTED" not in v1:
        print("WARNING: LONDON_FIX_EXHAUSTED missing")
    if "wol_min_bars" not in v1:
        print("WARNING: wol_min_bars missing")
    if "WEEKEND_MIN_SEC" not in strats:
        print("WARNING: WEEKEND_MIN_SEC missing in strats")
    if "WOL_BARS_H1" not in strats:
        print("WARNING: WOL_BARS_H1 missing")


if __name__ == "__main__":
    main()
