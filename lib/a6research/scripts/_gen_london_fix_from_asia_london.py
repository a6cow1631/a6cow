"""One-shot: generate london_fix_liquidity_htf_* from asia_london_handoff templates.

London Fix = WM/Reuters 4pm + LBMA PM adjacency (UTC H1∈{15,16}); ≠ continuous LN–NY
overlap pack {13,14,15,16}; ≠ Asia→London handoff {6,7,8,9}; ≠ event/rollover.
NEXT after this family → week-open-liquidity-htf.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_STRATS = REPO / "lib" / "a6research" / "asia_london_handoff_htf_strats_v1.py"
DST_STRATS = REPO / "lib" / "a6research" / "london_fix_liquidity_htf_strats_v1.py"
SRC_V1 = REPO / "lib" / "a6research" / "asia_london_handoff_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "london_fix_liquidity_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_asia_london_handoff_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_london_fix_liquidity_htf_v1.py"
PROBE_SRC = REPO / "lib" / "a6research" / "scripts" / "_probe_alh_freq.py"
PROBE_DST = REPO / "lib" / "a6research" / "scripts" / "_probe_lfx_freq.py"


def _bulk(text: str, repls: list[tuple[str, str]]) -> str:
    for a, b in repls:
        text = text.replace(a, b)
    return text


def transform_strats(text: str) -> str:
    text = _bulk(
        text,
        [
            ("asia_london_handoff_htf", "london_fix_liquidity_htf"),
            ("asia-london-handoff-htf", "london-fix-liquidity-htf"),
            ("asia-london-handoff", "london-fix-liquidity"),
            ("ASIA_LONDON_HANDOFF_HTF", "LONDON_FIX_LIQUIDITY_HTF"),
            ("Asia–London Handoff", "London Fix Liquidity"),
            ("Asia–London handoff", "London Fix"),
            ("Asia→London continuous session handoff", "London WM/Reuters 4pm fix window"),
            ("Asia→London session handoff", "London 4pm fix"),
            ("Asia→London continuous handoff", "London Fix"),
            ("Asia→London handoff", "London Fix"),
            ("Handoff =", "Fix ="),
            ("HANDOFF hours", "FIX hours"),
            ("handoff hours", "fix hours"),
            ("handoff hour", "fix hour"),
            ("handoff bars", "fix bars"),
            ("handoff bar", "fix bar"),
            ("first_handoff_open", "first_fix_open"),
            ("alh_open", "lfx_open"),
            ("in_alh", "in_lfx"),
            ("alh_hours", "lfx_hours"),
            ("handoff_hours", "fix_hours"),
            ("HANDOFF_HOURS", "FIX_HOURS"),
            ("ALH_MIN", "LFX_MIN"),
            ("AlhMin", "LfxMin"),
            ("alh_min", "lfx_min"),
            ("alh_streak", "lfx_streak"),
            ("AlhFail", "LfxFail"),
            ("AlhClear", "LfxClear"),
            ("AlhBoth", "LfxBoth"),
            ("alh_direction", "lfx_direction"),
            ("handoff_impulse_series", "fix_impulse_series"),
            ("handoff impulse", "fix impulse"),
            ("handoff thick", "fix thick"),
            ("thick-handoff", "thick-fix"),
            ("Trade Asia–London handoff thick-liquidity", "Trade London Fix thick-liquidity"),
            ("Return (handoff_hours, quiet_hours)", "Return (fix_hours, quiet_hours)"),
            ("while in handoff hours; else NaN", "while in fix hours; else NaN"),
            ("alh_min must stay", "lfx_min must stay"),
            ("H1 handoff hours", "H1 fix hours"),
            ("H4 handoff", "H4 fix"),
            ("handoff pack", "fix pack"),
            ("deep Asia overnight", "mid-London pre-fix"),
            ("thin before handoff", "thin before fix"),
        ],
    )

    needle = "FIX_HOURS_H1: Tuple[int, ...] ="
    if needle not in text:
        raise RuntimeError("FIX_HOURS_H1 missing after rename")
    start = text.rfind("#", 0, text.find(needle))
    while start > 0 and text[start - 1] != "\n":
        start -= 1
    end = text.find("\n\n", text.find("QUIET_HOURS_H4", text.find(needle)))
    if end < 0:
        raise RuntimeError("hour pack end not found")
    new_hours = """# London WM/Reuters 4pm fix hours (UTC) — ≠ continuous LN–NY overlap {13,14,15,16};
# ≠ Asia→London handoff {6,7,8,9}; ≠ event discrete {7,8,12,14,18,19}; ≠ rollover {21,22,23}.
# H1 ∈ {15,16} = classic 4pm fix band (covers GMT 16:00 / BST 15:00 + LBMA PM adjacency).
# H4 open ∈ {16} = 16:00–20:00 bar containing the 4pm fix (≠ overlap H4 {12,16}).
# Quiet baseline = mid-London pre-fix {10..13} / H4 ∈ {8} (thin before fix thicken).
FIX_HOURS_H1: Tuple[int, ...] = (15, 16)
QUIET_HOURS_H1: Tuple[int, ...] = (10, 11, 12, 13)
FIX_HOURS_H4: Tuple[int, ...] = (16,)
QUIET_HOURS_H4: Tuple[int, ...] = (8,)"""
    text = text[:start] + new_hours + text[end:]

    text = text.replace(
        """  - Fix = London WM/Reuters 4pm fix window (UTC), ≠ event / LN-NY / rollover:
      H1 ∈ {6,7,8,9}; H4 open hour ∈ {4,8}.
  - Quiet baseline = mid-London pre-fix {0..5} / H4 ∈ {0,20} (thin before fix).""",
        """  - Fix = London WM/Reuters 4pm fix window (UTC), ≠ handoff / event / LN-NY / rollover:
      H1 ∈ {15,16}; H4 open hour ∈ {16}.
  - Quiet baseline = mid-London pre-fix {10..13} / H4 ∈ {8} (thin before fix).""",
    )
    if "H1 ∈ {15,16}" not in text:
        text = text.replace(
            "H1 ∈ {6,7,8,9}; H4 open hour ∈ {4,8}.",
            "H1 ∈ {15,16}; H4 open hour ∈ {16}.",
        )
        text = text.replace(
            "Quiet baseline = mid-London pre-fix {0..5} / H4 ∈ {0,20} (thin before fix).",
            "Quiet baseline = mid-London pre-fix {10..13} / H4 ∈ {8} (thin before fix).",
        )
        text = text.replace(
            "Quiet baseline = mid-London pre-fix {0..5} / H4 ∈ {0,20} (thin before handoff).",
            "Quiet baseline = mid-London pre-fix {10..13} / H4 ∈ {8} (thin before fix).",
        )

    if "if FIX_HOURS_H1 !=" in text:
        start = text.find("if FIX_HOURS_H1 !=")
        end = text.find("\n\n    forbidden", start)
        if end < 0:
            end = text.find("\n    forbidden", start)
        new_assert = """if FIX_HOURS_H1 != (15, 16):
        raise RuntimeError("H1 fix hours must stay London 4pm band {15,16}")
    if QUIET_HOURS_H1 != (10, 11, 12, 13):
        raise RuntimeError("H1 quiet hours must stay mid-London pre-fix {10..13}")
    if FIX_HOURS_H1 == (7, 8, 12, 14, 18, 19):
        raise RuntimeError("must not equal event-window discrete release pack")
    if FIX_HOURS_H1 == (13, 14, 15, 16):
        raise RuntimeError("must not equal continuous LN-NY overlap pack")
    if FIX_HOURS_H1 == (6, 7, 8, 9):
        raise RuntimeError("must not equal Asia–London handoff pack")
    if FIX_HOURS_H1 == (21, 22, 23):
        raise RuntimeError("must not equal day-end rollover pack")
    if set(FIX_HOURS_H1) & {6, 7, 8, 9}:
        raise RuntimeError("must not reuse Asia–London handoff hours")
    if set(FIX_HOURS_H1) & {21, 22, 23}:
        raise RuntimeError("must not reuse day-end rollover hours")
    if FIX_HOURS_H4 != (16,) or QUIET_HOURS_H4 != (8,):
        raise RuntimeError("H4 fix/quiet hour packs must stay locked")
    if FIX_HOURS_H4 == (12, 16):
        raise RuntimeError("H4 fix pack must not equal session-overlap pack")
    if FIX_HOURS_H4 == (8, 12):
        raise RuntimeError("H4 fix pack must not equal event-window pack")
    if FIX_HOURS_H4 == (4, 8):
        raise RuntimeError("H4 fix pack must not equal asia-london-handoff pack")
    if FIX_HOURS_H4 == (20,):
        raise RuntimeError("H4 fix pack must not equal rollover pack")
"""
        text = text[:start] + new_assert + text[end:]

    text = text.replace(
        "        False,  # rollover_liquidity\n",
        "        False,  # rollover_liquidity\n"
        "        False,  # asia_london_handoff\n",
    )
    if "False,  # asia_london_handoff" not in text:
        text = text.replace(
            "        False,  # event_window_liquidity\n",
            "        False,  # event_window_liquidity\n"
            "        False,  # rollover_liquidity\n"
            "        False,  # asia_london_handoff\n",
        )

    if "≠ asia-london-handoff" not in text[:2500]:
        text = text.replace(
            "  - ≠ rollover-liquidity — no day-end swap {21,22,23}/{20}\n",
            "  - ≠ rollover-liquidity — no day-end swap {21,22,23}/{20}\n"
            "  - ≠ asia-london-handoff — no Asia→London continuous {6,7,8,9}/{4,8}\n",
        )

    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on FIX hours:\n"
        "# vs mid-London pre-fix quiet: handoff liq_x p50≈1.88 |imp| p50≈0.89;\n"
        "# LIQ=1.35∧IMP=0.55∧AlhMin=1 → arms_at_min≈403 (mid-freq; p85 starve≈62). NOT OOS-tuned.\n"
        "LIQ_HI = 1.35\n"
        "IMP_HI = 0.55\n",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on FIX hours:\n"
        "# (filled after _probe_lfx_freq.py). NOT OOS-tuned.\n"
        "LIQ_HI = 1.35\n"
        "IMP_HI = 0.55\n",
    )
    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on FIX hours:\n"
        "# vs mid-London pre-fix quiet: handoff liq_x p50≈1.88 |imp| p50≈0.89;\n"
        "# LIQ=1.35∧IMP=0.55∧LfxMin=1 → arms_at_min≈403 (mid-freq; p85 starve≈62). NOT OOS-tuned.",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on FIX hours:\n"
        "# (filled after _probe_lfx_freq.py). NOT OOS-tuned.",
    )
    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on HANDOFF hours:\n"
        "# vs mid-London pre-fix: handoff liq_x p50≈1.88 |imp| p50≈0.89;\n"
        "# LIQ=1.35∧IMP=0.55∧LfxMin=1 → arms_at_min≈403 (mid-freq; p85 starve≈62). NOT OOS-tuned.",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on FIX hours:\n"
        "# (filled after _probe_lfx_freq.py). NOT OOS-tuned.",
    )
    # Geometry assert still checks 1.35/0.55 until probe patches.

    return text


def transform_v1(text: str) -> str:
    text = _bulk(
        text,
        [
            ("asia_london_handoff_htf", "london_fix_liquidity_htf"),
            ("asia-london-handoff-htf", "london-fix-liquidity-htf"),
            ("asia-london-handoff", "london-fix-liquidity"),
            ("ASIALONDONHANDOFFHTF", "LONDONFIXLIQUIDITYHTF"),
            ("ASIA_LONDON_HANDOFF", "LONDON_FIX_LIQUIDITY"),
            ("THICK_EDGE_ASIA_LONDON_HANDOFF", "THICK_EDGE_LONDON_FIX_LIQUIDITY"),
            ("thick_edge_asia_london_handoff", "thick_edge_london_fix_liquidity"),
            ("Asia–London Handoff", "London Fix Liquidity"),
            ("uses_asia_london_handoff", "uses_london_fix_liquidity"),
            ("uses_handoff_thick_impulse", "uses_fix_thick_impulse"),
            ("is_asia_london_handoff", "is_london_fix_liquidity"),
            ("AlhFail", "LfxFail"),
            ("AlhClear", "LfxClear"),
            ("AlhBoth", "LfxBoth"),
            ("AlhMin", "LfxMin"),
            ("ALH_MIN", "LFX_MIN"),
            ("HANDOFF_HOURS", "FIX_HOURS"),
            ("handoff_hours", "fix_hours"),
            ("alh_min_bars", "lfx_min_bars"),
            ("alh_min=", "lfx_min="),
            ("HANDOFF hours", "FIX hours"),
            ("Asia–London handoff liquidity HTF", "London Fix liquidity HTF"),
            ("Asia–London", "London Fix"),
        ],
    )

    text = text.replace(
        'NEXT_FAMILY = "london-fix-liquidity-htf"',
        'NEXT_FAMILY = "week-open-liquidity-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "london-fix-liquidity-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "week-open-liquidity-htf"',
    )

    if "ASIA_LONDON_HANDOFF_EXHAUSTED" not in text:
        text = text.replace(
            "ROLLOVER_EXHAUSTED = True  # prior rollover 0/24; ≠ this London Fix\n",
            "ROLLOVER_EXHAUSTED = True  # prior rollover 0/24; ≠ this London Fix\n"
            "ASIA_LONDON_HANDOFF_EXHAUSTED = True  # prior asia-london-handoff 0/24; ≠ this London Fix\n",
        )
        if "ASIA_LONDON_HANDOFF_EXHAUSTED" not in text:
            text = text.replace(
                "ROLLOVER_EXHAUSTED = True  # prior rollover 0/24; ≠ this handoff\n",
                "ROLLOVER_EXHAUSTED = True  # prior rollover 0/24; ≠ this London Fix\n"
                "ASIA_LONDON_HANDOFF_EXHAUSTED = True  # prior asia-london-handoff 0/24; ≠ this London Fix\n",
            )
        if "ASIA_LONDON_HANDOFF_EXHAUSTED" not in text:
            text = text.replace(
                "ROLLOVER_EXHAUSTED = True  # prior rollover 0/24; ≠ this Asia–London handoff\n",
                "ROLLOVER_EXHAUSTED = True  # prior rollover 0/24; ≠ this London Fix\n"
                "ASIA_LONDON_HANDOFF_EXHAUSTED = True  # prior asia-london-handoff 0/24; ≠ this London Fix\n",
            )
        if "ASIA_LONDON_HANDOFF_EXHAUSTED" not in text:
            text = text.replace(
                "ROLLOVER_EXHAUSTED = True",
                "ROLLOVER_EXHAUSTED = True  # prior rollover 0/24; ≠ this London Fix\n"
                "ASIA_LONDON_HANDOFF_EXHAUSTED = True  # prior asia-london-handoff 0/24; ≠ this London Fix",
                1,
            )

    text = text.replace(
        "本族耗盡 → 下一＝london-fix-liquidity-htf（倫敦定盤流動性；≠ asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一＝week-open-liquidity-htf（週開流動性；≠ london-fix／asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC）；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "（london-fix-liquidity-htf；倫敦定盤流動性；≠ asia-london-handoff／rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
        "（week-open-liquidity-htf；週開流動性；≠ london-fix／asia-london-handoff／rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
    )

    text = text.replace("≠ this handoff", "≠ this London Fix")
    text = text.replace("≠ this Asia–London handoff", "≠ this London Fix")
    text = text.replace(
        "THIS FAMILY = london-fix-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI → CLEAR/FAIL — ≠ rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
        "THIS FAMILY = london-fix-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI → CLEAR/FAIL — ≠ asia-london-handoff/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
    )
    text = text.replace(
        "THIS FAMILY = asia-london-handoff liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI → CLEAR/FAIL — ≠ rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
        "THIS FAMILY = london-fix-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI → CLEAR/FAIL — ≠ asia-london-handoff/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
    )

    if '"not_asia_london_handoff"' not in text:
        text = text.replace(
            '"uses_london_fix_liquidity": True,\n'
            '            "uses_fix_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n',
            '"uses_london_fix_liquidity": True,\n'
            '            "uses_fix_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n'
            '            "not_asia_london_handoff": True,\n'
            '            "not_rollover_liquidity": True,\n'
            '            "not_event_window_liquidity": True,\n'
            '            "not_session_overlap": True,\n',
        )

    if '"asia_london_handoff_exhausted"' not in text:
        text = text.replace(
            '"rollover_exhausted": ROLLOVER_EXHAUSTED,',
            '"rollover_exhausted": ROLLOVER_EXHAUSTED,\n'
            '        "asia_london_handoff_exhausted": ASIA_LONDON_HANDOFF_EXHAUSTED,',
        )
        text = text.replace(
            '"rollover_exhausted_honored": ROLLOVER_EXHAUSTED,',
            '"rollover_exhausted_honored": ROLLOVER_EXHAUSTED,\n'
            '            "asia_london_handoff_exhausted_honored": ASIA_LONDON_HANDOFF_EXHAUSTED,',
        )

    text = text.replace(
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['lfx_min_bars']} quiet_look={spec['quiet_look']} HANDOFF hours → CLEAR/FAIL ",
        "liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['lfx_min_bars']} quiet_look={spec['quiet_look']} FIX hours → CLEAR/FAIL ",
    )
    text = text.replace(
        '            f"London Fix Liquidity HTF: HANDOFF hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for ALH_MIN bars "\n',
        '            f"London Fix Liquidity HTF: FIX hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for LFX_MIN bars "\n',
    )
    text = text.replace(
        '            f"London Fix Liquidity HTF: FIX hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for ALH_MIN bars "\n',
        '            f"London Fix Liquidity HTF: FIX hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for LFX_MIN bars "\n',
    )
    text = text.replace(
        '            f"London Fix Liquidity HTF: HANDOFF hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for LFX_MIN bars "\n',
        '            f"London Fix Liquidity HTF: FIX hours liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for LFX_MIN bars "\n',
    )

    # Family docstring modes
    text = text.replace(
        "TF: H1 (TS=48; RT=48; LfxMin=1; QuietLook=24; FadeMax=6; LiqHi=1.35; ImpHi=0.55; ImpFail=0.15; ExtImp=0.25; mode∈{LfxFail,LfxClear,LfxBoth})",
        "TF: H1 (TS=48; RT=48; LfxMin=1; QuietLook=24; FadeMax=6; LiqHi=1.35; ImpHi=0.55; ImpFail=0.15; ExtImp=0.25; mode∈{LfxFail,LfxClear,LfxBoth})",
    )
    text = text.replace(
        "Setup: London Fix liq_x=(H−L)/ATR/quiet_med≥LiqHi ∧ |imp=(C−lfx_open)/ATR|≥ImpHi ×LfxMin → lock dir+imp_ref → EXT CLEAR / FAIL collapse FADE\n"
        "         (≠ rollover; ≠ event-window; ≠ session-overlap; ≠ session-range; ≠ ORB; ≠ HCW; ≠ bar OHLC; ≠ calendar)",
        "Setup: London Fix liq_x=(H−L)/ATR/quiet_med≥LiqHi ∧ |imp=(C−lfx_open)/ATR|≥ImpHi ×LfxMin → lock dir+imp_ref → EXT CLEAR / FAIL collapse FADE\n"
        "         (≠ asia-london-handoff; ≠ rollover; ≠ event-window; ≠ session-overlap; ≠ session-range; ≠ ORB; ≠ HCW; ≠ bar OHLC; ≠ calendar)",
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("asia_london_handoff_htf", "london_fix_liquidity_htf")
    text = text.replace("Asia–London Handoff", "London Fix Liquidity")
    text = text.replace("AlhFail / AlhClear", "LfxFail / LfxClear")
    text = text.replace("Asia–London", "London Fix")
    if "asia_london_handoff_exhausted" not in text:
        text = text.replace(
            '                "rollover_exhausted": summary.get("rollover_exhausted"),\n',
            '                "rollover_exhausted": summary.get("rollover_exhausted"),\n'
            '                "asia_london_handoff_exhausted": summary.get("asia_london_handoff_exhausted"),\n',
        )
    return text


def transform_probe(text: str) -> str:
    text = _bulk(
        text,
        [
            ("asia_london_handoff_htf", "london_fix_liquidity_htf"),
            ("asia-london-handoff", "london-fix-liquidity"),
            ("HANDOFF_HOURS", "FIX_HOURS"),
            ("ALH_MIN", "LFX_MIN"),
            ("handoff_impulse_series", "fix_impulse_series"),
            ("alh_direction", "lfx_direction"),
            ("handoff_bars", "fix_bars"),
            ("handoff liq_x", "fix liq_x"),
            ("handoff |imp|", "fix |imp|"),
            ("HANDOFF hours", "FIX hours"),
            ("_probe_alh_freq", "_probe_lfx_freq"),
        ],
    )
    text = text.replace(
        "from a6research import london_fix_liquidity_htf_strats_v1 as alh",
        "from a6research import london_fix_liquidity_htf_strats_v1 as lfx",
    )
    text = text.replace("alh.bind_wave2_helpers", "lfx.bind_wave2_helpers")
    text = text.replace("alh._simulate_exits", "lfx._simulate_exits")
    text = text.replace("alh._Trade", "lfx._Trade")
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
            "asia_london_handoff_htf",
            "AlhClear",
            "ALH_MIN_H1",
            "HANDOFF_HOURS_H1",
            "alh_min_bars",
            "ASIALONDONHANDOFF",
        )
        if t in v1
    ]
    if bad:
        print("WARNING v1 leftovers:", bad)
    if 'NEXT_FAMILY = "week-open-liquidity-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not week-open-liquidity-htf")
    if "ASIA_LONDON_HANDOFF_EXHAUSTED" not in v1:
        print("WARNING: ASIA_LONDON_HANDOFF_EXHAUSTED missing")
    if "lfx_min_bars" not in v1:
        print("WARNING: lfx_min_bars missing")
    if "FIX_HOURS_H1" not in strats:
        print("WARNING: FIX_HOURS_H1 missing in strats")
    if "(15, 16)" not in strats:
        print("WARNING: fix hour pack not locked")


if __name__ == "__main__":
    main()
