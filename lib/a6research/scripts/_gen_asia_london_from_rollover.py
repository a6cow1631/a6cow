"""One-shot: generate asia_london_handoff_htf_* from rollover_liquidity templates.

Geometry lives in asia_london_handoff_htf_strats_v1.py (authored via transforms).
Harness / CLI rewritten from rollover_liquidity_htf_v1 + runner.
NEXT after this family → london-fix-liquidity-htf.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_STRATS = REPO / "lib" / "a6research" / "rollover_liquidity_htf_strats_v1.py"
DST_STRATS = REPO / "lib" / "a6research" / "asia_london_handoff_htf_strats_v1.py"
SRC_V1 = REPO / "lib" / "a6research" / "rollover_liquidity_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "asia_london_handoff_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_rollover_liquidity_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_asia_london_handoff_htf_v1.py"
PROBE_SRC = REPO / "lib" / "a6research" / "scripts" / "_probe_rl_freq.py"
PROBE_DST = REPO / "lib" / "a6research" / "scripts" / "_probe_alh_freq.py"


def _bulk(text: str, repls: list[tuple[str, str]]) -> str:
    for a, b in repls:
        text = text.replace(a, b)
    return text


def transform_strats(text: str) -> str:
    text = _bulk(
        text,
        [
            ("rollover_liquidity_htf", "asia_london_handoff_htf"),
            ("rollover-liquidity-htf", "asia-london-handoff-htf"),
            ("rollover-liquidity", "asia-london-handoff"),
            ("ROLLOVER_LIQUIDITY_HTF", "ASIA_LONDON_HANDOFF_HTF"),
            ("Rollover Liquidity", "Asia–London Handoff"),
            ("rollover liquidity", "Asia–London handoff"),
            ("day-end FX swap/rollover", "Asia→London session handoff"),
            ("day-end rollover", "Asia–London handoff"),
            ("Day-end FX rollover", "Asia–London handoff"),
            ("day-end FX rollover", "Asia–London handoff"),
            ("Rollover =", "Handoff ="),
            ("ROLLOVER hours", "HANDOFF hours"),
            ("rollover hours", "handoff hours"),
            ("rollover hour", "handoff hour"),
            ("rollover bars", "handoff bars"),
            ("rollover bar", "handoff bar"),
            ("first_rollover_open", "first_handoff_open"),
            ("rl_open", "alh_open"),
            ("in_rl", "in_alh"),
            ("rl_hours", "alh_hours"),
            ("rollover_hours", "handoff_hours"),
            ("ROLLOVER_HOURS", "HANDOFF_HOURS"),
            ("RL_MIN", "ALH_MIN"),
            ("RlMin", "AlhMin"),
            ("rl_min", "alh_min"),
            ("rl_streak", "alh_streak"),
            ("RlFail", "AlhFail"),
            ("RlClear", "AlhClear"),
            ("RlBoth", "AlhBoth"),
            ("rl_direction", "alh_direction"),
            ("rollover_impulse_series", "handoff_impulse_series"),
            ("rollover impulse", "handoff impulse"),
            ("rollover thick", "handoff thick"),
            ("thick-rollover", "thick-handoff"),
            ("Trade day-end rollover thick-liquidity", "Trade Asia–London handoff thick-liquidity"),
            ("Return (rollover_hours, quiet_hours)", "Return (handoff_hours, quiet_hours)"),
            ("while in rollover hours; else NaN", "while in handoff hours; else NaN"),
            ("rl_min must stay", "alh_min must stay"),
            ("H1 rollover hours", "H1 handoff hours"),
            ("H4 rollover", "H4 handoff"),
            ("rollover pack", "handoff pack"),
        ],
    )

    # Hour packs: continuous Asia→London handoff [6,10) ≠ event discrete / LN-NY / rollover.
    needle = "HANDOFF_HOURS_H1: Tuple[int, ...] ="
    if needle not in text:
        raise RuntimeError("HANDOFF_HOURS_H1 missing after rename")
    start = text.rfind("#", 0, text.find(needle))
    while start > 0 and text[start - 1] != "\n":
        start -= 1
    end = text.find("\n\n", text.find("QUIET_HOURS_H4", text.find(needle)))
    if end < 0:
        raise RuntimeError("hour pack end not found")
    new_hours = """# Asia→London continuous handoff hours (UTC) — ≠ event discrete {7,8,12,14,18,19};
# ≠ LN-NY overlap [13,17); ≠ day-end rollover {21,22,23}; ≠ SESSION_RANGE HH/LL.
# H1 ∈ {6,7,8,9} = late Asia into London open (inventory handoff, not news pack).
# H4 open ∈ {4,8} spans 04–08 (Asia late) and 08–12 (London morning).
# Quiet baseline = deep Asia overnight {0..5} / H4 ∈ {0,20} (thin before handoff thicken).
HANDOFF_HOURS_H1: Tuple[int, ...] = (6, 7, 8, 9)
QUIET_HOURS_H1: Tuple[int, ...] = (0, 1, 2, 3, 4, 5)
HANDOFF_HOURS_H4: Tuple[int, ...] = (4, 8)
QUIET_HOURS_H4: Tuple[int, ...] = (0, 20)"""
    text = text[:start] + new_hours + text[end:]

    # Mechanism docstring
    text = text.replace(
        """  - Handoff = Asia→London session handoff hours (UTC), ≠ event-window / LN-NY overlap:
      H1 ∈ {21,22,23}; H4 open hour ∈ {20}.
  - Quiet baseline = Asia overnight {0..5} / H4 ∈ {0,4} (thin reference; active ≠ overlap).""",
        """  - Handoff = Asia→London continuous session handoff (UTC), ≠ event / LN-NY / rollover:
      H1 ∈ {6,7,8,9}; H4 open hour ∈ {4,8}.
  - Quiet baseline = deep Asia overnight {0..5} / H4 ∈ {0,20} (thin before handoff).""",
    )
    if "H1 ∈ {6,7,8,9}" not in text:
        text = text.replace(
            "H1 ∈ {21,22,23}; H4 open hour ∈ {20}.",
            "H1 ∈ {6,7,8,9}; H4 open hour ∈ {4,8}.",
        )
        text = text.replace(
            "Quiet baseline = Asia overnight {0..5} / H4 ∈ {0,4} (thin reference; active ≠ overlap).",
            "Quiet baseline = deep Asia overnight {0..5} / H4 ∈ {0,20} (thin before handoff).",
        )
        text = text.replace(
            "Quiet baseline = mid-session hours {6..16}, ≠ Asia-only thin / ≠ event pack.",
            "Quiet baseline = deep Asia overnight {0..5} / H4 ∈ {0,20} (thin before handoff).",
        )

    # Assert block for hours + knobs (LIQ/IMP filled after probe; keep placeholders then patch)
    if "if HANDOFF_HOURS_H1 !=" in text:
        start = text.find("if HANDOFF_HOURS_H1 !=")
        end = text.find("\n\n    forbidden", start)
        if end < 0:
            end = text.find("\n    forbidden", start)
        new_assert = """if HANDOFF_HOURS_H1 != (6, 7, 8, 9):
        raise RuntimeError("H1 handoff hours must stay Asia→London continuous [6,10)")
    if QUIET_HOURS_H1 != (0, 1, 2, 3, 4, 5):
        raise RuntimeError("H1 quiet hours must stay deep Asia overnight [0,6)")
    if HANDOFF_HOURS_H1 == (7, 8, 12, 14, 18, 19):
        raise RuntimeError("must not equal event-window discrete release pack")
    if HANDOFF_HOURS_H1 == (13, 14, 15, 16):
        raise RuntimeError("must not equal continuous LN-NY overlap pack")
    if HANDOFF_HOURS_H1 == (21, 22, 23):
        raise RuntimeError("must not equal day-end rollover pack")
    if set(HANDOFF_HOURS_H1) & {13, 14, 15, 16}:
        raise RuntimeError("must not reuse continuous LN-NY overlap bulk hours")
    if set(HANDOFF_HOURS_H1) & {21, 22, 23}:
        raise RuntimeError("must not reuse day-end rollover hours")
    if HANDOFF_HOURS_H4 != (4, 8) or QUIET_HOURS_H4 != (0, 20):
        raise RuntimeError("H4 handoff/quiet hour packs must stay locked")
    if HANDOFF_HOURS_H4 == (12, 16):
        raise RuntimeError("H4 handoff pack must not equal session-overlap pack")
    if HANDOFF_HOURS_H4 == (8, 12):
        raise RuntimeError("H4 handoff pack must not equal event-window pack")
    if HANDOFF_HOURS_H4 == (20,):
        raise RuntimeError("H4 handoff pack must not equal rollover pack")
"""
        text = text[:start] + new_assert + text[end:]

    text = text.replace(
        "        False,  # event_window_liquidity\n",
        "        False,  # event_window_liquidity\n"
        "        False,  # rollover_liquidity\n",
    )
    if "False,  # rollover_liquidity" not in text:
        text = text.replace(
            "        False,  # session_overlap_liquidity\n",
            "        False,  # session_overlap_liquidity\n"
            "        False,  # event_window_liquidity\n"
            "        False,  # rollover_liquidity\n",
        )

    if "≠ rollover-liquidity" not in text[:2000]:
        text = text.replace(
            "  - ≠ event-window-liquidity — no discrete release {7,8,12,14,18,19}/{8,12}\n",
            "  - ≠ event-window-liquidity — pack ≠ discrete release {7,8,12,14,18,19}/{8,12}\n"
            "  - ≠ rollover-liquidity — no day-end swap {21,22,23}/{20}\n",
        )

    # Reset LIQ/IMP comments + temporary values; probe will lock final numbers.
    # Keep geometry assert numbers in sync via post-probe patch; start with rollover-like mid defaults.
    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on ROLLOVER hours:\n"
        "# vs Asia overnight quiet: rollover liq_x p50≈0.62 |imp| p50≈0.21;\n"
        "# LIQ=0.85∧IMP=0.35∧RlMin=1 → arms_at_min≈123 (mid-freq; p85 starve). NOT OOS-tuned.\n"
        "LIQ_HI = 0.85\n"
        "IMP_HI = 0.35\n",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on HANDOFF hours:\n"
        "# (filled after _probe_alh_freq.py). NOT OOS-tuned.\n"
        "LIQ_HI = 0.85\n"
        "IMP_HI = 0.35\n",
    )
    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on HANDOFF hours:\n"
        "# vs Asia overnight quiet: rollover liq_x p50≈0.62 |imp| p50≈0.21;\n"
        "# LIQ=0.85∧IMP=0.35∧RlMin=1 → arms_at_min≈123 (mid-freq; p85 starve). NOT OOS-tuned.",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on HANDOFF hours:\n"
        "# (filled after _probe_alh_freq.py). NOT OOS-tuned.",
    )
    # Geometry assert still checks 0.85/0.35 — OK until probe patches both constants and asserts.

    # ALH_MIN defaults: start H1=1 H4=1 like rollover; probe may keep.
    text = text.replace(
        "ALH_MIN_H1 = 1\nALH_MIN_H4 = 1\n",
        "ALH_MIN_H1 = 1\nALH_MIN_H4 = 1\n",
    )

    return text


def transform_v1(text: str) -> str:
    text = _bulk(
        text,
        [
            ("rollover_liquidity_htf", "asia_london_handoff_htf"),
            ("rollover-liquidity-htf", "asia-london-handoff-htf"),
            ("rollover-liquidity", "asia-london-handoff"),
            ("ROLLOVERLIQUIDITYHTF", "ASIALONDONHANDOFFHTF"),
            ("ROLLOVER_LIQUIDITY", "ASIA_LONDON_HANDOFF"),
            ("THICK_EDGE_ROLLOVER_LIQUIDITY", "THICK_EDGE_ASIA_LONDON_HANDOFF"),
            ("thick_edge_rollover_liquidity", "thick_edge_asia_london_handoff"),
            ("Rollover Liquidity", "Asia–London Handoff"),
            ("uses_rollover_liquidity", "uses_asia_london_handoff"),
            ("uses_rollover_thick_impulse", "uses_handoff_thick_impulse"),
            ("is_rollover_liquidity", "is_asia_london_handoff"),
            ("RlFail", "AlhFail"),
            ("RlClear", "AlhClear"),
            ("RlBoth", "AlhBoth"),
            ("RlMin", "AlhMin"),
            ("RL_MIN", "ALH_MIN"),
            ("ROLLOVER_HOURS", "HANDOFF_HOURS"),
            ("rollover_hours", "handoff_hours"),
            ("rl_min_bars", "alh_min_bars"),
            ("rl_min=", "alh_min="),
            ("ROLLOVER hours", "HANDOFF hours"),
            ("day-end FX rollover liquidity HTF", "Asia–London handoff liquidity HTF"),
            ("day-end FX", "Asia–London"),
        ],
    )

    text = text.replace(
        'NEXT_FAMILY = "asia-london-handoff-htf"',
        'NEXT_FAMILY = "london-fix-liquidity-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "asia-london-handoff-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "london-fix-liquidity-htf"',
    )

    if "ROLLOVER_EXHAUSTED" not in text:
        text = text.replace(
            "EVENT_WINDOW_EXHAUSTED = True  # prior event-window 0/24; ≠ this rollover\n",
            "EVENT_WINDOW_EXHAUSTED = True  # prior event-window 0/24; ≠ this handoff\n"
            "ROLLOVER_EXHAUSTED = True  # prior rollover 0/24; ≠ this Asia–London handoff\n",
        )
        if "ROLLOVER_EXHAUSTED" not in text:
            text = text.replace(
                "EVENT_WINDOW_EXHAUSTED = True  # prior event-window 0/24; ≠ this Asia–London handoff\n",
                "EVENT_WINDOW_EXHAUSTED = True  # prior event-window 0/24; ≠ this handoff\n"
                "ROLLOVER_EXHAUSTED = True  # prior rollover 0/24; ≠ this Asia–London handoff\n",
            )
        if "ROLLOVER_EXHAUSTED" not in text:
            text = text.replace(
                "SESSION_OVERLAP_EXHAUSTED = True  # prior session-overlap 0/24; ≠ this Asia–London handoff\n",
                "SESSION_OVERLAP_EXHAUSTED = True  # prior session-overlap 0/24; ≠ this handoff\n"
                "EVENT_WINDOW_EXHAUSTED = True  # prior event-window 0/24; ≠ this handoff\n"
                "ROLLOVER_EXHAUSTED = True  # prior rollover 0/24; ≠ this Asia–London handoff\n",
            )

    text = text.replace(
        "本族耗盡 → 下一＝asia-london-handoff-htf（亞歐交接流動性；≠ rollover／event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一＝london-fix-liquidity-htf（倫敦定盤流動性；≠ asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "（asia-london-handoff-htf；亞歐交接流動性；≠ rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
        "（london-fix-liquidity-htf；倫敦定盤流動性；≠ asia-london-handoff／rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
    )

    # Fix residual "≠ this rollover" comments after rename
    text = text.replace("≠ this rollover", "≠ this handoff")
    text = text.replace("≠ this Asia–London handoff liquidity", "≠ this handoff")
    text = text.replace(
        "THIS FAMILY = asia-london-handoff liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI → CLEAR/FAIL — ≠ session-overlap/session-range/ORB/HCW/bar OHLC.",
        "THIS FAMILY = asia-london-handoff liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI → CLEAR/FAIL — ≠ rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
    )

    if '"not_rollover_liquidity"' not in text:
        text = text.replace(
            '"uses_asia_london_handoff": True,\n'
            '            "uses_handoff_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n',
            '"uses_asia_london_handoff": True,\n'
            '            "uses_handoff_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n'
            '            "not_rollover_liquidity": True,\n'
            '            "not_event_window_liquidity": True,\n'
            '            "not_session_overlap": True,\n',
        )

    if '"rollover_exhausted"' not in text:
        text = text.replace(
            '"event_window_exhausted": EVENT_WINDOW_EXHAUSTED,',
            '"event_window_exhausted": EVENT_WINDOW_EXHAUSTED,\n'
            '        "rollover_exhausted": ROLLOVER_EXHAUSTED,',
        )
        text = text.replace(
            '"event_window_exhausted_honored": EVENT_WINDOW_EXHAUSTED,',
            '"event_window_exhausted_honored": EVENT_WINDOW_EXHAUSTED,\n'
            '            "rollover_exhausted_honored": ROLLOVER_EXHAUSTED,',
        )

    text = text.replace(
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['alh_min_bars']} quiet_look={spec['quiet_look']} ROLLOVER hours → CLEAR/FAIL ",
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['alh_min_bars']} quiet_look={spec['quiet_look']} HANDOFF hours → CLEAR/FAIL ",
    )
    text = text.replace(
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['alh_min_bars']} quiet_look={spec['quiet_look']} HANDOFF hours → CLEAR/FAIL ",
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['alh_min_bars']} quiet_look={spec['quiet_look']} HANDOFF hours → CLEAR/FAIL ",
    )
    text = text.replace(
        '            f"Asia–London Handoff HTF: HANDOFF hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for RL_MIN bars "\n',
        '            f"Asia–London Handoff HTF: HANDOFF hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for ALH_MIN bars "\n',
    )
    text = text.replace(
        '            f"Asia–London Handoff HTF: ROLLOVER hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for ALH_MIN bars "\n',
        '            f"Asia–London Handoff HTF: HANDOFF hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for ALH_MIN bars "\n',
    )
    text = text.replace(
        '            f"Asia–London Handoff HTF: HANDOFF hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for ALH_MIN bars "\n',
        '            f"Asia–London Handoff HTF: HANDOFF hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for ALH_MIN bars "\n',
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("rollover_liquidity_htf", "asia_london_handoff_htf")
    text = text.replace("Rollover Liquidity", "Asia–London Handoff")
    text = text.replace("RlFail / RlClear", "AlhFail / AlhClear")
    text = text.replace("day-end FX", "Asia–London")
    if "rollover_exhausted" not in text:
        text = text.replace(
            '                "event_window_exhausted": summary.get("event_window_exhausted"),\n',
            '                "event_window_exhausted": summary.get("event_window_exhausted"),\n'
            '                "rollover_exhausted": summary.get("rollover_exhausted"),\n',
        )
    return text


def transform_probe(text: str) -> str:
    text = _bulk(
        text,
        [
            ("rollover_liquidity_htf", "asia_london_handoff_htf"),
            ("rollover-liquidity", "asia-london-handoff"),
            ("ROLLOVER_HOURS", "HANDOFF_HOURS"),
            ("RL_MIN", "ALH_MIN"),
            ("rollover_impulse_series", "handoff_impulse_series"),
            ("rl_direction", "alh_direction"),
            ("rollover_bars", "handoff_bars"),
            ("rollover liq_x", "handoff liq_x"),
            ("rollover |imp|", "handoff |imp|"),
            ("ROLLOVER hours", "HANDOFF hours"),
            ("_probe_rl_freq", "_probe_alh_freq"),
        ],
    )
    # Avoid over-replacing module alias `as rl` → keep as `as alh` carefully
    text = text.replace(
        "from a6research import asia_london_handoff_htf_strats_v1 as rl",
        "from a6research import asia_london_handoff_htf_strats_v1 as alh",
    )
    text = text.replace("rl.bind_wave2_helpers", "alh.bind_wave2_helpers")
    text = text.replace("rl._simulate_exits", "alh._simulate_exits")
    text = text.replace("rl._Trade", "alh._Trade")
    # leftover `as rl` from import line if bulk missed
    text = text.replace(
        "from a6research import asia_london_handoff_htf_strats_v1 as alh",
        "from a6research import asia_london_handoff_htf_strats_v1 as alh",
    )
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
            "rollover_liquidity_htf",
            "RlClear",
            "RL_MIN_H1",
            "ROLLOVER_HOURS_H1",
            "rl_min_bars",
            "ROLLOVERLIQUIDITY",
        )
        if t in v1
    ]
    if bad:
        print("WARNING v1 leftovers:", bad)
    if 'NEXT_FAMILY = "london-fix-liquidity-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not london-fix-liquidity-htf")
    if "ROLLOVER_EXHAUSTED" not in v1:
        print("WARNING: ROLLOVER_EXHAUSTED missing")
    if "alh_min_bars" not in v1:
        print("WARNING: alh_min_bars missing")
    if "HANDOFF_HOURS_H1" not in strats:
        print("WARNING: HANDOFF_HOURS_H1 missing in strats")
    if "(6, 7, 8, 9)" not in strats:
        print("WARNING: handoff hour pack not locked")


if __name__ == "__main__":
    main()
