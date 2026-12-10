"""One-shot: generate event_window_liquidity_htf_* from session_overlap templates.

Geometry lives in event_window_liquidity_htf_strats_v1.py (authored here).
Harness / CLI rewritten from session_overlap_liquidity_htf_v1 + runner.
NEXT after this family → rollover-liquidity-htf.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_STRATS = REPO / "lib" / "a6research" / "session_overlap_liquidity_htf_strats_v1.py"
DST_STRATS = REPO / "lib" / "a6research" / "event_window_liquidity_htf_strats_v1.py"
SRC_V1 = REPO / "lib" / "a6research" / "session_overlap_liquidity_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "event_window_liquidity_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_session_overlap_liquidity_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_event_window_liquidity_htf_v1.py"


def _bulk(text: str, repls: list[tuple[str, str]]) -> str:
    for a, b in repls:
        text = text.replace(a, b)
    return text


def transform_strats(text: str) -> str:
    text = _bulk(
        text,
        [
            ("session_overlap_liquidity_htf", "event_window_liquidity_htf"),
            ("session-overlap-liquidity-htf", "event-window-liquidity-htf"),
            ("session-overlap-liquidity", "event-window-liquidity"),
            ("SESSION_OVERLAP_LIQUIDITY_HTF", "EVENT_WINDOW_LIQUIDITY_HTF"),
            ("Session Overlap Liquidity", "Event Window Liquidity"),
            ("session overlap liquidity", "event window liquidity"),
            ("London–NY overlap", "event-window release"),
            ("London-NY overlap", "event-window release"),
            ("LN-NY overlap", "event-window"),
            ("LN–NY overlap", "event-window"),
            ("Asia thin", "quiet non-event"),
            ("Asia window", "quiet non-event window"),
            ("thin-session", "quiet-session"),
            ("thin session", "quiet session"),
            ("thin-window", "quiet-window"),
            ("thin window", "quiet window"),
            ("overlap thick", "event thick"),
            ("thick-overlap", "thick-event"),
            ("first_overlap_open", "first_event_open"),
            ("ov_open", "ew_open"),
            ("in_ov", "in_ev"),
            ("ov_hours", "ev_hours"),
            ("overlap_hours", "event_hours"),
            ("thin_hours", "quiet_hours"),
            ("OVERLAP_HOURS", "EVENT_HOURS"),
            ("THIN_HOURS", "QUIET_HOURS"),
            ("THIN_LOOK", "QUIET_LOOK"),
            ("ThinLook", "QuietLook"),
            ("thin_look", "quiet_look"),
            ("thin_mask", "quiet_mask"),
            ("thin_med", "quiet_med"),
            ("thin_median", "quiet_median"),
            ("SOL_MIN", "EWL_MIN"),
            ("SolMin", "EwlMin"),
            ("sol_min", "ewl_min"),
            ("sol_streak", "ewl_streak"),
            ("SolFail", "EwlFail"),
            ("SolClear", "EwlClear"),
            ("SolBoth", "EwlBoth"),
            ("sol_direction", "ewl_direction"),
            ("overlap_impulse_series", "event_impulse_series"),
            ("overlap impulse", "event impulse"),
            ("Trade event-window release thick-liquidity", "Trade event-window thick-liquidity"),
            ("Return (overlap_hours, thin_hours)", "Return (event_hours, quiet_hours)"),
            ("while in overlap; else NaN", "while in event hours; else NaN"),
            ("sol_min must stay", "ewl_min must stay"),
            ("thin_look must stay", "quiet_look must stay"),
        ],
    )

    old_hours = """# event-window release / quiet non-event open-hour packs (UTC).
EVENT_HOURS_H1: Tuple[int, ...] = (13, 14, 15, 16)
QUIET_HOURS_H1: Tuple[int, ...] = (0, 1, 2, 3, 4, 5, 6)
EVENT_HOURS_H4: Tuple[int, ...] = (12, 16)
QUIET_HOURS_H4: Tuple[int, ...] = (0, 4)"""
    new_hours = """# Event-window discrete release hours (UTC) — ≠ LN-NY continuous overlap [13,17).
# H1: London/EU open data (7,8); US 08:30/10:00 ET proxies (12,14); FOMC/US close (18,19).
# Quiet baseline = non-event hours (≠ Asia-only thin pack).
EVENT_HOURS_H1: Tuple[int, ...] = (7, 8, 12, 14, 18, 19)
QUIET_HOURS_H1: Tuple[int, ...] = (0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 13, 15, 16, 17, 20, 21, 22, 23)
EVENT_HOURS_H4: Tuple[int, ...] = (8, 12)
QUIET_HOURS_H4: Tuple[int, ...] = (0, 4, 16, 20)"""
    if old_hours not in text:
        raise RuntimeError("hour pack block not found after rename")
    text = text.replace(old_hours, new_hours)

    text = text.replace(
        """  - event-window release = thick FX liquidity window (UTC hours):
      H1: [13,17); H4 bars whose open hour ∈ {12,16}.
  - Thin reference = quiet non-event: H1 [0,7); H4 open hour ∈ {0,4}.
  - liq_atr = (H−L)/ATR — activity proxy (not a session-range break level).
  - quiet_med = rolling median of liq_atr on quiet-window bars (LOOK).
  - liq_x = liq_atr / quiet_med — thickness vs quiet session.
  - On first overlap bar of UTC day: lock ew_open = that bar's open.
  - imp = (C − ew_open) / ATR while in overlap (else NaN).
  - After EwlMin consecutive overlap bars with""",
        """  - Event-window = discrete high-impact release hours (UTC), ≠ LN-NY continuous overlap:
      H1 ∈ {7,8,12,14,18,19}; H4 open hour ∈ {8,12}.
  - Quiet baseline = non-event hours (complement), ≠ Asia-only thin pack.
  - liq_atr = (H−L)/ATR — activity proxy (not a session-range break level).
  - quiet_med = rolling median of liq_atr on quiet-window bars (LOOK).
  - liq_x = liq_atr / quiet_med — thickness vs quiet baseline.
  - On first event bar of UTC day: lock ew_open = that bar's open.
  - imp = (C − ew_open) / ATR while in event hours (else NaN).
  - After EwlMin consecutive event bars with""",
    )

    old_assert = """    if EVENT_HOURS_H1 != (13, 14, 15, 16):
        raise RuntimeError("H1 overlap hours must stay London–NY [13,17)")
    if QUIET_HOURS_H1 != (0, 1, 2, 3, 4, 5, 6):
        raise RuntimeError("H1 thin hours must stay Asia [0,7)")
    if EVENT_HOURS_H4 != (12, 16) or QUIET_HOURS_H4 != (0, 4):
        raise RuntimeError("H4 hour packs must stay locked")"""
    # After rename the error strings may already be partially changed; try both
    if old_assert not in text:
        old_assert = """    if EVENT_HOURS_H1 != (13, 14, 15, 16):
        raise RuntimeError("H1 event hours must stay London–NY [13,17)")
    if QUIET_HOURS_H1 != (0, 1, 2, 3, 4, 5, 6):
        raise RuntimeError("H1 quiet hours must stay Asia [0,7)")
    if EVENT_HOURS_H4 != (12, 16) or QUIET_HOURS_H4 != (0, 4):
        raise RuntimeError("H4 hour packs must stay locked")"""
    if old_assert not in text:
        # Find by unique line
        needle = "if EVENT_HOURS_H1 != (13, 14, 15, 16):"
        if needle not in text:
            raise RuntimeError("EVENT_HOURS assert block not found")
        start = text.find(needle)
        end = text.find("\n\n    forbidden", start)
        if end < 0:
            end = text.find("\n    forbidden", start)
        new_assert = """if EVENT_HOURS_H1 != (7, 8, 12, 14, 18, 19):
        raise RuntimeError("H1 event hours must stay discrete release pack")
    if QUIET_HOURS_H1 != (0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 13, 15, 16, 17, 20, 21, 22, 23):
        raise RuntimeError("H1 quiet hours must stay non-event complement")
    if set(EVENT_HOURS_H1) & {13, 15, 16}:
        raise RuntimeError("must not reuse continuous LN-NY overlap bulk hours as event pack")
    if EVENT_HOURS_H4 != (8, 12) or QUIET_HOURS_H4 != (0, 4, 16, 20):
        raise RuntimeError("H4 event/quiet hour packs must stay locked")
    if EVENT_HOURS_H4 == (12, 16):
        raise RuntimeError("H4 event pack must not equal session-overlap pack")
"""
        text = text[:start] + new_assert + text[end:]
    else:
        text = text.replace(
            old_assert,
            """    if EVENT_HOURS_H1 != (7, 8, 12, 14, 18, 19):
        raise RuntimeError("H1 event hours must stay discrete release pack")
    if QUIET_HOURS_H1 != (0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 13, 15, 16, 17, 20, 21, 22, 23):
        raise RuntimeError("H1 quiet hours must stay non-event complement")
    if set(EVENT_HOURS_H1) & {13, 15, 16}:
        raise RuntimeError("must not reuse continuous LN-NY overlap bulk hours as event pack")
    if EVENT_HOURS_H4 != (8, 12) or QUIET_HOURS_H4 != (0, 4, 16, 20):
        raise RuntimeError("H4 event/quiet hour packs must stay locked")
    if EVENT_HOURS_H4 == (12, 16):
        raise RuntimeError("H4 event pack must not equal session-overlap pack")""",
        )

    text = text.replace(
        "        False,  # holding_cost_wall\n",
        "        False,  # holding_cost_wall\n"
        "        False,  # session_overlap_liquidity\n",
    )

    # Distinctiveness comment in header
    if "≠ session-overlap" not in text[:1200]:
        text = text.replace(
            "  - ≠ holding-cost-wall — no rtc×1.5 / ATR wall excess\n",
            "  - ≠ holding-cost-wall — no rtc×1.5 / ATR wall excess\n"
            "  - ≠ session-overlap-liquidity — no LN-NY continuous [13,17) / Asia-thin pack\n",
        )

    # Probe-lock comment placeholder (knobs may be updated after probe)
    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe:\n"
        "# overlap liq_x p50≈1.57; |imp| p50≈0.86; LIQ=1.35∧IMP=0.55 → arms_at_min≈161\n"
        "# (mid-freq band; p85 would starve arms≈3). NOT OOS-tuned.",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on EVENT hours:\n"
        "# (filled after _probe_ewl_freq.py). NOT OOS-tuned.",
    )

    return text


def transform_v1(text: str) -> str:
    text = _bulk(
        text,
        [
            ("session_overlap_liquidity_htf", "event_window_liquidity_htf"),
            ("session-overlap-liquidity-htf", "event-window-liquidity-htf"),
            ("session-overlap-liquidity", "event-window-liquidity"),
            ("SESSIONOVERLAPLIQUIDITYHTF", "EVENTWINDOWLIQUIDITYHTF"),
            ("SESSION_OVERLAP_LIQUIDITY", "EVENT_WINDOW_LIQUIDITY"),
            ("THICK_EDGE_SESSION_OVERLAP_LIQUIDITY", "THICK_EDGE_EVENT_WINDOW_LIQUIDITY"),
            ("thick_edge_session_overlap_liquidity", "thick_edge_event_window_liquidity"),
            ("Session Overlap Liquidity", "Event Window Liquidity"),
            ("uses_session_overlap_liquidity", "uses_event_window_liquidity"),
            ("uses_overlap_thick_impulse", "uses_event_thick_impulse"),
            ("SolFail", "EwlFail"),
            ("SolClear", "EwlClear"),
            ("SolBoth", "EwlBoth"),
            ("SolMin", "EwlMin"),
            ("ThinLook", "QuietLook"),
            ("SOL_MIN", "EWL_MIN"),
            ("THIN_LOOK", "QUIET_LOOK"),
            ("OVERLAP_HOURS", "EVENT_HOURS"),
            ("THIN_HOURS", "QUIET_HOURS"),
            ("overlap_hours", "event_hours"),
            ("thin_hours", "quiet_hours"),
            ("thin_look", "quiet_look"),
            ("sol_min_bars", "ewl_min_bars"),
            ("sol_min=", "ewl_min="),
            ("LN-NY overlap", "event-window"),
            ("LN–NY", "event-window"),
        ],
    )

    text = text.replace(
        'NEXT_FAMILY = "event-window-liquidity-htf"',
        'NEXT_FAMILY = "rollover-liquidity-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "event-window-liquidity-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "rollover-liquidity-htf"',
    )

    if "SESSION_OVERLAP_EXHAUSTED" not in text:
        text = text.replace(
            "HOLDING_COST_WALL_PASS_BELOW = True  # prior cost-wall; ≠ this overlap liquidity\n",
            "HOLDING_COST_WALL_PASS_BELOW = True  # prior cost-wall; ≠ this event-window liquidity\n"
            "SESSION_OVERLAP_EXHAUSTED = True  # prior session-overlap 0/24; ≠ this event-window\n",
        )
        # Also try after rename path
        if "SESSION_OVERLAP_EXHAUSTED" not in text:
            text = text.replace(
                "HOLDING_COST_WALL_PASS_BELOW = True  # prior cost-wall; ≠ this event-window liquidity\n",
                "HOLDING_COST_WALL_PASS_BELOW = True  # prior cost-wall; ≠ this event-window liquidity\n"
                "SESSION_OVERLAP_EXHAUSTED = True  # prior session-overlap 0/24; ≠ this event-window\n",
            )

    text = text.replace(
        "本族耗盡 → 下一＝event-window-liquidity-htf（事件窗口流動性；≠ session-overlap／session-range／HCW／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一＝rollover-liquidity-htf（日終換倉流動性；≠ event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "（event-window-liquidity-htf；事件窗口流動性；≠ session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
        "（rollover-liquidity-htf；日終換倉流動性；≠ event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
    )

    # Evidence flags
    if '"not_session_overlap"' not in text:
        text = text.replace(
            '"uses_event_window_liquidity": True,\n'
            '            "uses_event_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n'
            '            "not_session_range": True,\n'
            '            "not_session_orb": True,\n',
            '"uses_event_window_liquidity": True,\n'
            '            "uses_event_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n'
            '            "not_session_overlap": True,\n'
            '            "not_session_range": True,\n'
            '            "not_session_orb": True,\n',
        )

    if '"session_overlap_exhausted"' not in text:
        text = text.replace(
            '"holding_cost_wall_pass_below": HOLDING_COST_WALL_PASS_BELOW,',
            '"holding_cost_wall_pass_below": HOLDING_COST_WALL_PASS_BELOW,\n'
            '        "session_overlap_exhausted": SESSION_OVERLAP_EXHAUSTED,',
        )
        text = text.replace(
            '"holding_cost_wall_pass_below_honored": HOLDING_COST_WALL_PASS_BELOW,',
            '"holding_cost_wall_pass_below_honored": HOLDING_COST_WALL_PASS_BELOW,\n'
            '            "session_overlap_exhausted_honored": SESSION_OVERLAP_EXHAUSTED,',
        )

    # Hypothesis / declare strings
    text = text.replace(
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['ewl_min_bars']} quiet_look={spec['quiet_look']} event-window → CLEAR/FAIL ",
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['ewl_min_bars']} quiet_look={spec['quiet_look']} EVENT hours → CLEAR/FAIL ",
    )
    text = text.replace(
        '            f"Session Overlap Liquidity HTF: LN-NY overlap liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for SOL_MIN bars "\n'
        '            f"→ lock dir + imp_ref → EXT≥{EXT_IMP} CLEAR (SolClear) / "\n'
        '            f"|imp|≤{IMP_FAIL} FAIL FADE (SolFail) / SolBoth; "\n',
        '            f"Event Window Liquidity HTF: EVENT hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for EWL_MIN bars "\n'
        '            f"→ lock dir + imp_ref → EXT≥{EXT_IMP} CLEAR (EwlClear) / "\n'
        '            f"|imp|≤{IMP_FAIL} FAIL FADE (EwlFail) / EwlBoth; "\n',
    )
    # After rename Sol→Ewl already; catch residual Session Overlap declare
    text = text.replace(
        '            f"Event Window Liquidity HTF: event-window liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for EWL_MIN bars "\n'
        '            f"→ lock dir + imp_ref → EXT≥{EXT_IMP} CLEAR (EwlClear) / "\n'
        '            f"|imp|≤{IMP_FAIL} FAIL FADE (EwlFail) / EwlBoth; "\n',
        '            f"Event Window Liquidity HTF: EVENT hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for EWL_MIN bars "\n'
        '            f"→ lock dir + imp_ref → EXT≥{EXT_IMP} CLEAR (EwlClear) / "\n'
        '            f"|imp|≤{IMP_FAIL} FAIL FADE (EwlFail) / EwlBoth; "\n',
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("session_overlap_liquidity_htf", "event_window_liquidity_htf")
    text = text.replace("Session Overlap Liquidity", "Event Window Liquidity")
    text = text.replace("SolFail / SolClear", "EwlFail / EwlClear")
    if "session_overlap_exhausted" not in text:
        text = text.replace(
            '                "holding_cost_wall_pass_below": summary.get("holding_cost_wall_pass_below"),\n',
            '                "holding_cost_wall_pass_below": summary.get("holding_cost_wall_pass_below"),\n'
            '                "session_overlap_exhausted": summary.get("session_overlap_exhausted"),\n',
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

    bad = [
        t
        for t in (
            "session_overlap_liquidity_htf",
            "SolClear",
            "SOL_MIN_H1",
            "OVERLAP_HOURS_H1",
            "THIN_LOOK_H1",
            "thin_look",
            "sol_min_bars",
            "SESSIONOVERLAP",
        )
        if t in v1
    ]
    if bad:
        print("WARNING v1 leftovers:", bad)
    if 'NEXT_FAMILY = "rollover-liquidity-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not rollover-liquidity-htf")
    if "SESSION_OVERLAP_EXHAUSTED" not in v1:
        print("WARNING: SESSION_OVERLAP_EXHAUSTED missing")
    if "ewl_min_bars" not in v1:
        print("WARNING: ewl_min_bars missing")
    if "EVENT_HOURS_H1" not in strats:
        print("WARNING: EVENT_HOURS_H1 missing in strats")
    if "(7, 8, 12, 14, 18, 19)" not in strats:
        print("WARNING: event hour pack not locked")


if __name__ == "__main__":
    main()
