"""One-shot: generate rollover_liquidity_htf_* from event_window templates.

Geometry lives in rollover_liquidity_htf_strats_v1.py (authored via transforms).
Harness / CLI rewritten from event_window_liquidity_htf_v1 + runner.
NEXT after this family → asia-london-handoff-htf.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_STRATS = REPO / "lib" / "a6research" / "event_window_liquidity_htf_strats_v1.py"
DST_STRATS = REPO / "lib" / "a6research" / "rollover_liquidity_htf_strats_v1.py"
SRC_V1 = REPO / "lib" / "a6research" / "event_window_liquidity_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "rollover_liquidity_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_event_window_liquidity_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_rollover_liquidity_htf_v1.py"
PROBE_SRC = REPO / "lib" / "a6research" / "scripts" / "_probe_ewl_freq.py"
PROBE_DST = REPO / "lib" / "a6research" / "scripts" / "_probe_rl_freq.py"


def _bulk(text: str, repls: list[tuple[str, str]]) -> str:
    for a, b in repls:
        text = text.replace(a, b)
    return text


def transform_strats(text: str) -> str:
    text = _bulk(
        text,
        [
            ("event_window_liquidity_htf", "rollover_liquidity_htf"),
            ("event-window-liquidity-htf", "rollover-liquidity-htf"),
            ("event-window-liquidity", "rollover-liquidity"),
            ("EVENT_WINDOW_LIQUIDITY_HTF", "ROLLOVER_LIQUIDITY_HTF"),
            ("Event Window Liquidity", "Rollover Liquidity"),
            ("event window liquidity", "rollover liquidity"),
            ("event-window release", "day-end rollover"),
            ("event-window", "rollover"),
            ("Event-window", "Rollover"),
            ("EVENT hours", "ROLLOVER hours"),
            ("event hours", "rollover hours"),
            ("event hour", "rollover hour"),
            ("event bars", "rollover bars"),
            ("event bar", "rollover bar"),
            ("Event-window =", "Rollover ="),
            ("Event Window =", "Rollover ="),
            ("first_event_open", "first_rollover_open"),
            ("ew_open", "rl_open"),
            ("in_ev", "in_rl"),
            ("ev_hours", "rl_hours"),
            ("event_hours", "rollover_hours"),
            ("quiet_hours", "quiet_hours"),
            ("EVENT_HOURS", "ROLLOVER_HOURS"),
            ("QUIET_HOURS", "QUIET_HOURS"),
            ("QUIET_LOOK", "QUIET_LOOK"),
            ("QuietLook", "QuietLook"),
            ("quiet_look", "quiet_look"),
            ("quiet_mask", "quiet_mask"),
            ("quiet_med", "quiet_med"),
            ("quiet_median", "quiet_median"),
            ("EWL_MIN", "RL_MIN"),
            ("EwlMin", "RlMin"),
            ("ewl_min", "rl_min"),
            ("ewl_streak", "rl_streak"),
            ("EwlFail", "RlFail"),
            ("EwlClear", "RlClear"),
            ("EwlBoth", "RlBoth"),
            ("ewl_direction", "rl_direction"),
            ("event_impulse_series", "rollover_impulse_series"),
            ("event impulse", "rollover impulse"),
            ("event thick", "rollover thick"),
            ("thick-event", "thick-rollover"),
            ("Trade event-window thick-liquidity", "Trade day-end rollover thick-liquidity"),
            ("Trade rollover thick-liquidity", "Trade day-end rollover thick-liquidity"),
            ("Return (event_hours, quiet_hours)", "Return (rollover_hours, quiet_hours)"),
            ("while in event hours; else NaN", "while in rollover hours; else NaN"),
            ("ewl_min must stay", "rl_min must stay"),
            ("quiet_look must stay", "quiet_look must stay"),
            ("discrete high-impact release", "day-end FX swap/rollover"),
            ("discrete release pack", "day-end rollover pack"),
            ("non-event complement", "non-rollover mid-session pack"),
            ("non-event hours", "non-rollover mid-session hours"),
            ("Quiet baseline = non-event", "Quiet baseline = mid-session non-rollover"),
        ],
    )

    old_hours = """# Event-window discrete release hours (UTC) — ≠ LN-NY continuous overlap [13,17).
# H1: London/EU open data (7,8); US 08:30/10:00 ET proxies (12,14); FOMC/US close (18,19).
# Quiet baseline = non-event hours (≠ Asia-only thin pack).
ROLLOVER_HOURS_H1: Tuple[int, ...] = (7, 8, 12, 14, 18, 19)
QUIET_HOURS_H1: Tuple[int, ...] = (0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 13, 15, 16, 17, 20, 21, 22, 23)
ROLLOVER_HOURS_H4: Tuple[int, ...] = (8, 12)
QUIET_HOURS_H4: Tuple[int, ...] = (0, 4, 16, 20)"""
    # After rename EVENT→ROLLOVER the comment may still say Event-window or Rollover
    if old_hours not in text:
        old_hours = """# Rollover discrete release hours (UTC) — ≠ LN-NY continuous overlap [13,17).
# H1: London/EU open data (7,8); US 08:30/10:00 ET proxies (12,14); FOMC/US close (18,19).
# Quiet baseline = mid-session non-rollover hours (≠ Asia-only thin pack).
ROLLOVER_HOURS_H1: Tuple[int, ...] = (7, 8, 12, 14, 18, 19)
QUIET_HOURS_H1: Tuple[int, ...] = (0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 13, 15, 16, 17, 20, 21, 22, 23)
ROLLOVER_HOURS_H4: Tuple[int, ...] = (8, 12)
QUIET_HOURS_H4: Tuple[int, ...] = (0, 4, 16, 20)"""
    if old_hours not in text:
        # Find by ROLLOVER_HOURS_H1 assignment after rename
        needle = "ROLLOVER_HOURS_H1: Tuple[int, ...] = (7, 8, 12, 14, 18, 19)"
        if needle not in text:
            raise RuntimeError("hour pack block not found after rename")
        # Replace from comment block start
        start = text.rfind("#", 0, text.find(needle))
        # walk back to line start of that comment
        while start > 0 and text[start - 1] != "\n":
            start -= 1
        end = text.find("\n\n", text.find("QUIET_HOURS_H4", text.find(needle)))
        if end < 0:
            raise RuntimeError("hour pack end not found")
        new_hours = """# Day-end FX rollover hours (UTC) — ≠ event-window {7,8,12,14,18,19}; ≠ LN-NY [13,17).
# Broker winter pin = 22:00 UTC (NY 17:00 EST); summer EDT → 21:00 UTC.
# H1 pack covers 21–23 (rollover ±1h); H4 open ∈ {20} spans 20–24 incl. rollover.
# Quiet baseline = mid-session hours far from rollover (London–NY day), ≠ Asia-only thin.
ROLLOVER_HOURS_H1: Tuple[int, ...] = (21, 22, 23)
QUIET_HOURS_H1: Tuple[int, ...] = (6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16)
ROLLOVER_HOURS_H4: Tuple[int, ...] = (20,)
QUIET_HOURS_H4: Tuple[int, ...] = (4, 8, 12)"""
        text = text[:start] + new_hours + text[end:]
    else:
        new_hours = """# Day-end FX rollover hours (UTC) — ≠ event-window {7,8,12,14,18,19}; ≠ LN-NY [13,17).
# Broker winter pin = 22:00 UTC (NY 17:00 EST); summer EDT → 21:00 UTC.
# H1 pack covers 21–23 (rollover ±1h); H4 open ∈ {20} spans 20–24 incl. rollover.
# Quiet baseline = mid-session hours far from rollover (London–NY day), ≠ Asia-only thin.
ROLLOVER_HOURS_H1: Tuple[int, ...] = (21, 22, 23)
QUIET_HOURS_H1: Tuple[int, ...] = (6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16)
ROLLOVER_HOURS_H4: Tuple[int, ...] = (20,)
QUIET_HOURS_H4: Tuple[int, ...] = (4, 8, 12)"""
        text = text.replace(old_hours, new_hours)

    # Mechanism docstring block
    text = text.replace(
        """  - Rollover = discrete high-impact release hours (UTC), ≠ LN-NY continuous overlap:
      H1 ∈ {7,8,12,14,18,19}; H4 open hour ∈ {8,12}.
  - Quiet baseline = mid-session non-rollover hours (complement), ≠ Asia-only thin pack.""",
        """  - Rollover = day-end FX swap/rollover hours (UTC), ≠ event-window / LN-NY overlap:
      H1 ∈ {21,22,23}; H4 open hour ∈ {20}.
  - Quiet baseline = mid-session hours {6..16}, ≠ Asia-only thin / ≠ event pack.""",
    )
    text = text.replace(
        """  - Rollover = day-end FX swap/rollover hours (UTC), ≠ LN-NY continuous overlap:
      H1 ∈ {7,8,12,14,18,19}; H4 open hour ∈ {8,12}.
  - Quiet baseline = mid-session non-rollover hours (complement), ≠ Asia-only thin pack.""",
        """  - Rollover = day-end FX swap/rollover hours (UTC), ≠ event-window / LN-NY overlap:
      H1 ∈ {21,22,23}; H4 open hour ∈ {20}.
  - Quiet baseline = mid-session hours {6..16}, ≠ Asia-only thin / ≠ event pack.""",
    )
    # Fallback: rewrite any residual event-window mechanism lines
    if "H1 ∈ {21,22,23}" not in text:
        text = text.replace(
            "H1 ∈ {7,8,12,14,18,19}; H4 open hour ∈ {8,12}.",
            "H1 ∈ {21,22,23}; H4 open hour ∈ {20}.",
        )

    # Assert block
    needle = "if ROLLOVER_HOURS_H1 != (7, 8, 12, 14, 18, 19):"
    if needle not in text:
        needle = "if ROLLOVER_HOURS_H1 != (7, 8, 12, 14, 18, 19):"
    if "if ROLLOVER_HOURS_H1 !=" in text:
        start = text.find("if ROLLOVER_HOURS_H1 !=")
        end = text.find("\n\n    forbidden", start)
        if end < 0:
            end = text.find("\n    forbidden", start)
        new_assert = """if ROLLOVER_HOURS_H1 != (21, 22, 23):
        raise RuntimeError("H1 rollover hours must stay day-end pack 21–23 UTC")
    if QUIET_HOURS_H1 != (6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16):
        raise RuntimeError("H1 quiet hours must stay mid-session 6–16 UTC")
    if set(ROLLOVER_HOURS_H1) & {7, 8, 12, 14, 18, 19}:
        raise RuntimeError("must not reuse event-window discrete release hours")
    if set(ROLLOVER_HOURS_H1) & {13, 14, 15, 16}:
        raise RuntimeError("must not reuse continuous LN-NY overlap bulk hours")
    if ROLLOVER_HOURS_H4 != (20,) or QUIET_HOURS_H4 != (4, 8, 12):
        raise RuntimeError("H4 rollover/quiet hour packs must stay locked")
    if ROLLOVER_HOURS_H4 == (12, 16):
        raise RuntimeError("H4 rollover pack must not equal session-overlap pack")
    if ROLLOVER_HOURS_H4 == (8, 12):
        raise RuntimeError("H4 rollover pack must not equal event-window pack")
"""
        text = text[:start] + new_assert + text[end:]

    text = text.replace(
        "        False,  # session_overlap_liquidity\n",
        "        False,  # session_overlap_liquidity\n"
        "        False,  # event_window_liquidity\n",
    )
    if "False,  # event_window_liquidity" not in text:
        text = text.replace(
            "        False,  # holding_cost_wall\n",
            "        False,  # holding_cost_wall\n"
            "        False,  # session_overlap_liquidity\n"
            "        False,  # event_window_liquidity\n",
        )

    if "≠ event-window" not in text[:1500]:
        text = text.replace(
            "  - ≠ session-overlap-liquidity — no LN-NY continuous [13,17) / Asia-thin pack\n",
            "  - ≠ session-overlap-liquidity — no LN-NY continuous [13,17) / Asia-thin pack\n"
            "  - ≠ event-window-liquidity — no discrete release {7,8,12,14,18,19}/{8,12}\n",
        )

    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on EVENT hours:\n"
        "# event liq_x p50≈1.37; |imp| p50≈1.21; LIQ=1.35∧IMP=0.55 → arms_at_min≈127\n"
        "# (mid-freq band; p85 would starve arms≈2). NOT OOS-tuned.",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on ROLLOVER hours:\n"
        "# (filled after _probe_rl_freq.py). NOT OOS-tuned.",
    )
    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on ROLLOVER hours:\n"
        "# event liq_x p50≈1.37; |imp| p50≈1.21; LIQ=1.35∧IMP=0.55 → arms_at_min≈127\n"
        "# (mid-freq band; p85 would starve arms≈2). NOT OOS-tuned.",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on ROLLOVER hours:\n"
        "# (filled after _probe_rl_freq.py). NOT OOS-tuned.",
    )

    return text


def transform_v1(text: str) -> str:
    text = _bulk(
        text,
        [
            ("event_window_liquidity_htf", "rollover_liquidity_htf"),
            ("event-window-liquidity-htf", "rollover-liquidity-htf"),
            ("event-window-liquidity", "rollover-liquidity"),
            ("EVENTWINDOWLIQUIDITYHTF", "ROLLOVERLIQUIDITYHTF"),
            ("EVENT_WINDOW_LIQUIDITY", "ROLLOVER_LIQUIDITY"),
            ("THICK_EDGE_EVENT_WINDOW_LIQUIDITY", "THICK_EDGE_ROLLOVER_LIQUIDITY"),
            ("thick_edge_event_window_liquidity", "thick_edge_rollover_liquidity"),
            ("Event Window Liquidity", "Rollover Liquidity"),
            ("uses_event_window_liquidity", "uses_rollover_liquidity"),
            ("uses_event_thick_impulse", "uses_rollover_thick_impulse"),
            ("is_event_window_liquidity", "is_rollover_liquidity"),
            ("EwlFail", "RlFail"),
            ("EwlClear", "RlClear"),
            ("EwlBoth", "RlBoth"),
            ("EwlMin", "RlMin"),
            ("QuietLook", "QuietLook"),
            ("EWL_MIN", "RL_MIN"),
            ("QUIET_LOOK", "QUIET_LOOK"),
            ("EVENT_HOURS", "ROLLOVER_HOURS"),
            ("QUIET_HOURS", "QUIET_HOURS"),
            ("event_hours", "rollover_hours"),
            ("quiet_hours", "quiet_hours"),
            ("quiet_look", "quiet_look"),
            ("ewl_min_bars", "rl_min_bars"),
            ("ewl_min=", "rl_min="),
            ("EVENT hours", "ROLLOVER hours"),
            ("event-window", "rollover"),
        ],
    )

    text = text.replace(
        'NEXT_FAMILY = "rollover-liquidity-htf"',
        'NEXT_FAMILY = "asia-london-handoff-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "rollover-liquidity-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "asia-london-handoff-htf"',
    )

    if "EVENT_WINDOW_EXHAUSTED" not in text:
        text = text.replace(
            "SESSION_OVERLAP_EXHAUSTED = True  # prior session-overlap 0/24; ≠ this rollover\n",
            "SESSION_OVERLAP_EXHAUSTED = True  # prior session-overlap 0/24; ≠ this rollover\n"
            "EVENT_WINDOW_EXHAUSTED = True  # prior event-window 0/24; ≠ this rollover\n",
        )
        if "EVENT_WINDOW_EXHAUSTED" not in text:
            text = text.replace(
                "SESSION_OVERLAP_EXHAUSTED = True  # prior session-overlap 0/24; ≠ this event-window\n",
                "SESSION_OVERLAP_EXHAUSTED = True  # prior session-overlap 0/24; ≠ this rollover\n"
                "EVENT_WINDOW_EXHAUSTED = True  # prior event-window 0/24; ≠ this rollover\n",
            )
        if "EVENT_WINDOW_EXHAUSTED" not in text:
            text = text.replace(
                "SESSION_OVERLAP_EXHAUSTED = True  # prior session-overlap 0/24; ≠ this rollover\n",
                "SESSION_OVERLAP_EXHAUSTED = True  # prior session-overlap 0/24; ≠ this rollover\n"
                "EVENT_WINDOW_EXHAUSTED = True  # prior event-window 0/24; ≠ this rollover\n",
            )

    text = text.replace(
        "本族耗盡 → 下一＝rollover-liquidity-htf（日終換倉流動性；≠ event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一＝asia-london-handoff-htf（亞歐交接流動性；≠ rollover／event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "（rollover-liquidity-htf；日終換倉流動性；≠ event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
        "（asia-london-handoff-htf；亞歐交接流動性；≠ rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
    )

    if '"not_event_window"' not in text and '"not_event_window_liquidity"' not in text:
        text = text.replace(
            '"uses_rollover_liquidity": True,\n'
            '            "uses_rollover_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n',
            '"uses_rollover_liquidity": True,\n'
            '            "uses_rollover_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n'
            '            "not_event_window_liquidity": True,\n'
            '            "not_session_overlap": True,\n',
        )

    if '"event_window_exhausted"' not in text:
        text = text.replace(
            '"session_overlap_exhausted": SESSION_OVERLAP_EXHAUSTED,',
            '"session_overlap_exhausted": SESSION_OVERLAP_EXHAUSTED,\n'
            '        "event_window_exhausted": EVENT_WINDOW_EXHAUSTED,',
        )
        text = text.replace(
            '"session_overlap_exhausted_honored": SESSION_OVERLAP_EXHAUSTED,',
            '"session_overlap_exhausted_honored": SESSION_OVERLAP_EXHAUSTED,\n'
            '            "event_window_exhausted_honored": EVENT_WINDOW_EXHAUSTED,',
        )

    text = text.replace(
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['rl_min_bars']} quiet_look={spec['quiet_look']} LN-NY → CLEAR/FAIL ",
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['rl_min_bars']} quiet_look={spec['quiet_look']} ROLLOVER hours → CLEAR/FAIL ",
    )
    text = text.replace(
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['rl_min_bars']} quiet_look={spec['quiet_look']} EVENT hours → CLEAR/FAIL ",
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['rl_min_bars']} quiet_look={spec['quiet_look']} ROLLOVER hours → CLEAR/FAIL ",
    )
    text = text.replace(
        '            f"Rollover Liquidity HTF: ROLLOVER hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for EWL_MIN bars "\n',
        '            f"Rollover Liquidity HTF: ROLLOVER hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for RL_MIN bars "\n',
    )
    text = text.replace(
        '            f"Rollover Liquidity HTF: EVENT hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for RL_MIN bars "\n',
        '            f"Rollover Liquidity HTF: ROLLOVER hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for RL_MIN bars "\n',
    )
    text = text.replace(
        '            f"→ lock dir + imp_ref → EXT≥{EXT_IMP} CLEAR (RlClear) / "\n'
        '            f"|imp|≤{IMP_FAIL} FAIL FADE (RlFail) / RlBoth; "\n',
        '            f"→ lock dir + imp_ref → EXT≥{EXT_IMP} CLEAR (RlClear) / "\n'
        '            f"|imp|≤{IMP_FAIL} FAIL FADE (RlFail) / RlBoth; "\n',
    )

    # Scope title residual
    text = text.replace(
        "London–NY session-overlap liquidity HTF",
        "day-end FX rollover liquidity HTF",
    )
    text = text.replace(
        "clock hold≈{hold_h:.0f}h; oil_mass=0; ",
        "clock hold≈{hold_h:.0f}h; oil_mass=0; ",
    )
    return text


def transform_runner(text: str) -> str:
    text = text.replace("event_window_liquidity_htf", "rollover_liquidity_htf")
    text = text.replace("Event Window Liquidity", "Rollover Liquidity")
    text = text.replace("EwlFail / EwlClear", "RlFail / RlClear")
    text = text.replace("UTC-day Dalton", "day-end FX")
    if "event_window_exhausted" not in text:
        text = text.replace(
            '                "session_overlap_exhausted": summary.get("session_overlap_exhausted"),\n',
            '                "session_overlap_exhausted": summary.get("session_overlap_exhausted"),\n'
            '                "event_window_exhausted": summary.get("event_window_exhausted"),\n',
        )
    return text


def transform_probe(text: str) -> str:
    text = _bulk(
        text,
        [
            ("event_window_liquidity_htf", "rollover_liquidity_htf"),
            ("event-window-liquidity", "rollover-liquidity"),
            ("EVENT_HOURS", "ROLLOVER_HOURS"),
            ("QUIET_HOURS", "QUIET_HOURS"),
            ("QUIET_LOOK", "QUIET_LOOK"),
            ("EWL_MIN", "RL_MIN"),
            ("event_impulse_series", "rollover_impulse_series"),
            ("ewl_direction", "rl_direction"),
            ("ewl", "rl"),
            ("event_bars", "rollover_bars"),
            ("event liq_x", "rollover liq_x"),
            ("event |imp|", "rollover |imp|"),
            ("EVENT hours", "ROLLOVER hours"),
            ("_probe_ewl_freq", "_probe_rl_freq"),
        ],
    )
    # fix over-replace of module alias
    text = text.replace("from a6research import rollover_liquidity_htf_strats_v1 as rl", "from a6research import rollover_liquidity_htf_strats_v1 as rl")
    text = text.replace("rl.bind_wave2_helpers", "rl.bind_wave2_helpers")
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
            "event_window_liquidity_htf",
            "EwlClear",
            "EWL_MIN_H1",
            "EVENT_HOURS_H1",
            "ewl_min_bars",
            "EVENTWINDOW",
        )
        if t in v1
    ]
    if bad:
        print("WARNING v1 leftovers:", bad)
    if 'NEXT_FAMILY = "asia-london-handoff-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not asia-london-handoff-htf")
    if "EVENT_WINDOW_EXHAUSTED" not in v1:
        print("WARNING: EVENT_WINDOW_EXHAUSTED missing")
    if "rl_min_bars" not in v1:
        print("WARNING: rl_min_bars missing")
    if "ROLLOVER_HOURS_H1" not in strats:
        print("WARNING: ROLLOVER_HOURS_H1 missing in strats")
    if "(21, 22, 23)" not in strats:
        print("WARNING: rollover hour pack not locked")


if __name__ == "__main__":
    main()
