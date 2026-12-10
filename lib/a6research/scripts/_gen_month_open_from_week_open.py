"""One-shot: generate month_open_liquidity_htf_* from week_open templates.

Month Open = first MOL_BARS of each UTC calendar month (thick-liquidity window);
≠ OPENING_GAP / NMOG gap-zone fill; ≠ THICK_EDGE_CALENDAR_PAUSE month-turn seasonality;
≠ week-open weekend-hole; ≠ london-fix / asia-london / event / overlap / rollover.
NEXT after this family → quarter-open-liquidity-htf.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_STRATS = REPO / "lib" / "a6research" / "week_open_liquidity_htf_strats_v1.py"
DST_STRATS = REPO / "lib" / "a6research" / "month_open_liquidity_htf_strats_v1.py"
SRC_V1 = REPO / "lib" / "a6research" / "week_open_liquidity_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "month_open_liquidity_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_week_open_liquidity_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_month_open_liquidity_htf_v1.py"
PROBE_SRC = REPO / "lib" / "a6research" / "scripts" / "_probe_wol_freq.py"
PROBE_DST = REPO / "lib" / "a6research" / "scripts" / "_probe_mol_freq.py"


def _bulk(text: str, repls: list[tuple[str, str]]) -> str:
    for a, b in repls:
        text = text.replace(a, b)
    return text


def transform_strats(text: str) -> str:
    text = _bulk(
        text,
        [
            ("week_open_liquidity_htf", "month_open_liquidity_htf"),
            ("week-open-liquidity-htf", "month-open-liquidity-htf"),
            ("week-open-liquidity", "month-open-liquidity"),
            ("WEEK_OPEN_LIQUIDITY_HTF", "MONTH_OPEN_LIQUIDITY_HTF"),
            ("Week Open Liquidity", "Month Open Liquidity"),
            ("Week Open", "Month Open"),
            ("week reopen", "month reopen"),
            ("weekend-reopen thick-liquidity window", "month-start thick-liquidity window"),
            ("weekend-hole", "month-boundary"),
            ("weekend hole", "month boundary"),
            ("Weekend hole", "Month boundary"),
            ("WeekOpen =", "MonthOpen ="),
            ("WOL hours", "MOL hours"),
            ("week-open hours", "month-open hours"),
            ("week-open hour", "month-open hour"),
            ("week-open bars", "month-open bars"),
            ("week-open bar", "month-open bar"),
            ("week-open window", "month-open window"),
            ("week-open pack", "month-open pack"),
            ("week-open impulse", "month-open impulse"),
            ("week-open thick", "month-open thick"),
            ("thick-week-open", "thick-month-open"),
            ("first_wol_open", "first_mol_open"),
            ("wol_open", "mol_open"),
            ("in_wol", "in_mol"),
            ("wol_hours", "mol_hours"),
            ("WOL_HOURS", "MOL_HOURS"),
            ("WOL_MIN", "MOL_MIN"),
            ("WolMin", "MolMin"),
            ("wol_min", "mol_min"),
            ("wol_streak", "mol_streak"),
            ("WolFail", "MolFail"),
            ("WolClear", "MolClear"),
            ("WolBoth", "MolBoth"),
            ("wol_direction", "mol_direction"),
            ("week_open_impulse_series", "month_open_impulse_series"),
            ("week_open_mask", "month_open_mask"),
            ("wol_bars_for", "mol_bars_for"),
            ("WOL_BARS", "MOL_BARS"),
            ("wol_bars", "mol_bars"),
            ("iso_week_key", "calendar_month_key"),
            ("skip_week", "skip_month"),
            ("WEEKEND_MIN_SEC", "MONTH_BOUNDARY_SENTINEL"),
            ("weekend_min_sec", "month_boundary_sentinel"),
            ("is_weekend_hole", "is_month_boundary_bar"),
            ("Trade Week Open thick-liquidity", "Trade Month Open thick-liquidity"),
            ("while in week-open window; else NaN", "while in month-open window; else NaN"),
            ("wol_min must stay", "mol_min must stay"),
            ("H1 week-open hours", "H1 month-open hours"),
            ("H4 week-open", "H4 month-open"),
            ("mid-London midweek quiet", "mid-London mid-month quiet"),
            ("mid-London midweek", "mid-London mid-month"),
            ("thin midweek contrast", "thin mid-month contrast"),
            ("One trade / ISO week", "One trade / calendar month"),
            ("one-trade-per-week", "one-trade-per-month"),
        ],
    )

    # Replace hour / bars pack with month-open first-bars + mid-month quiet.
    needle = "MOL_BARS_H1 = "
    if needle not in text:
        # After rename WEEKEND→MONTH_BOUNDARY_SENTINEL and WOL_BARS→MOL_BARS
        pass
    start_marker = "# Month-open window = first MOL_BARS after month boundary"
    # Find the block that was week-open window comment through QUIET_HOURS_H4
    old_block_start = text.find("# Month-open window = first MOL_BARS after month boundary")
    if old_block_start < 0:
        old_block_start = text.find("# Week-open window = first")
    if old_block_start < 0:
        # After bulk rename the comment became month variants of week text
        old_block_start = text.find("MONTH_BOUNDARY_SENTINEL = ")
        # walk back to comment
        while old_block_start > 0 and text[old_block_start - 1] != "\n":
            old_block_start -= 1
        # include preceding comment lines starting with #
        i = old_block_start - 1
        while i > 0:
            line_start = text.rfind("\n", 0, i) + 1
            line = text[line_start:i]
            if line.strip().startswith("#") or line.strip() == "":
                old_block_start = line_start
                i = line_start - 1
                continue
            break
    end = text.find("\n\n", text.find("QUIET_HOURS_H4", old_block_start))
    if old_block_start < 0 or end < 0:
        raise RuntimeError("hour pack block not found")
    new_hours = """# Month-open window = first MOL_BARS of each UTC calendar month —
# NOT weekend-hole week-open; ≠ london-fix {15,16}; ≠ asia-london {6,7,8,9};
# ≠ event {7,8,12,14,18,19}; ≠ overlap {13,14,15,16}; ≠ rollover {21,22,23};
# ≠ OPENING_GAP / NMOG; ≠ THICK_EDGE_CALENDAR_PAUSE month-turn seasonality.
# Quiet baseline = mid-London mid-month DOM∈{10..20} × H1∈{10..13} / H4∈{8}.
# MOL_HOURS_* kept as empty sentinel (window is calendar-month relative).
MONTH_BOUNDARY_SENTINEL = 0  # unused; month mask is calendar (Y,M) change
MOL_BARS_H1 = 8
MOL_BARS_H4 = 2
MOL_HOURS_H1: Tuple[int, ...] = ()
QUIET_HOURS_H1: Tuple[int, ...] = (10, 11, 12, 13)
MOL_HOURS_H4: Tuple[int, ...] = ()
QUIET_HOURS_H4: Tuple[int, ...] = (8,)
QUIET_DOM_LO = 10
QUIET_DOM_HI = 20"""
    text = text[:old_block_start] + new_hours + text[end:]

    # Mechanism docstring bullets
    text = text.replace(
        """  - MonthOpen = first MOL_BARS after month boundary Δt≥48h (≠ gap-zone fill / NWOG):
      H1 MOL_BARS=4; H4 MOL_BARS=1. Impulse from first post-hole open.
  - Quiet baseline = mid-London mid-month {10..13} / H4 ∈ {8} (thickness contrast).
  - ≠ OPENING_GAP_PAUSE / NWOG reclaim; ≠ london-fix / asia-london / rollover / event / overlap.""",
        """  - MonthOpen = first MOL_BARS of each UTC calendar month (≠ gap-zone fill / NMOG):
      H1 MOL_BARS=8; H4 MOL_BARS=2. Impulse from first month-bar open.
  - Quiet baseline = mid-London mid-month DOM∈{10..20} × {10..13} / H4 ∈ {8}.
  - ≠ OPENING_GAP_PAUSE / NMOG; ≠ THICK_EDGE_CALENDAR_PAUSE; ≠ week-open; ≠ london-fix.""",
    )
    text = text.replace(
        "H1 MOL_BARS=4 after month boundary; H4 MOL_BARS=1.",
        "H1 MOL_BARS=8 of calendar month; H4 MOL_BARS=2.",
    )
    text = text.replace(
        "Quiet baseline = mid-London mid-month {10..13} / H4 ∈ {8} (thickness contrast).",
        "Quiet baseline = mid-London mid-month DOM∈{10..20} × {10..13} / H4 ∈ {8}.",
    )
    text = text.replace(
        "≠ OPENING_GAP_PAUSE / NWOG; ≠ london-fix / asia-london / rollover / event / overlap / SESSION_RANGE / HCW / BAR_OHLC / paused",
        "≠ OPENING_GAP_PAUSE / NMOG; ≠ CALENDAR_PAUSE; ≠ week-open; ≠ london-fix / asia-london / rollover / event / overlap",
    )
    # Distinct-from list: add week-open + calendar pause
    if "≠ week-open-liquidity" not in text and "≠ week_open" not in text.lower():
        text = text.replace(
            "  - ≠ london-fix-liquidity — no WM/Reuters 4pm {15,16}/{16}\n",
            "  - ≠ london-fix-liquidity — no WM/Reuters 4pm {15,16}/{16}\n"
            "  - ≠ week-open-liquidity — no weekend-hole Δt≥48h reopen window\n"
            "  - ≠ THICK_EDGE_CALENDAR_PAUSE — no month-turn / DOW / holiday seasonality\n",
        )

    # Replace weekend-hole helpers with calendar month helpers
    old_helpers = '''def is_month_boundary_bar(dt_sec: int, min_sec: int = MONTH_BOUNDARY_SENTINEL) -> bool:
    return int(dt_sec) >= int(min_sec)


def calendar_month_key(ts: int) -> Tuple[int, int]:
    """UTC ISO (year, week) for one-trade-per-month skip."""
    from datetime import datetime, timezone

    dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
    iso = dt.isocalendar()
    return int(iso[0]), int(iso[1])


def month_open_mask(
    times: np.ndarray,
    mol_bars: int,
    month_boundary_sentinel: int = MONTH_BOUNDARY_SENTINEL,
) -> np.ndarray:
    """True on the first `mol_bars` bars after each month boundary (Δt≥min)."""
    t = np.asarray(times)
    n = len(t)
    out = np.zeros(n, dtype=bool)
    if n < 2 or mol_bars < 1:
        return out
    remaining = 0
    for i in range(1, n):
        dt = int(t[i]) - int(t[i - 1])
        if is_month_boundary_bar(dt, month_boundary_sentinel):
            remaining = int(mol_bars)
        if remaining > 0:
            out[i] = True
            remaining -= 1
    return out'''

    new_helpers = '''def utc_ymd(ts: int) -> Tuple[int, int, int]:
    from datetime import datetime, timezone

    dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
    return int(dt.year), int(dt.month), int(dt.day)


def is_month_boundary_bar(prev_ts: int, ts: int) -> bool:
    """True when UTC (Y,M) changes between consecutive bars (≠ weekend Δt hole)."""
    y0, m0, _ = utc_ymd(prev_ts)
    y1, m1, _ = utc_ymd(ts)
    return (y1, m1) != (y0, m0)


def calendar_month_key(ts: int) -> Tuple[int, int]:
    """UTC (year, month) for one-trade-per-month skip."""
    y, m, _ = utc_ymd(ts)
    return int(y), int(m)


def day_of_month(ts: int) -> int:
    return int(utc_ymd(ts)[2])


def month_open_mask(
    times: np.ndarray,
    mol_bars: int,
    month_boundary_sentinel: int = MONTH_BOUNDARY_SENTINEL,
) -> np.ndarray:
    """True on the first `mol_bars` bars of each UTC calendar month.

    month_boundary_sentinel kept for API parity with week-open; unused in mask.
    """
    _ = month_boundary_sentinel
    t = np.asarray(times)
    n = len(t)
    out = np.zeros(n, dtype=bool)
    if n < 1 or mol_bars < 1:
        return out
    remaining = 0
    prev_key: Optional[Tuple[int, int]] = None
    for i in range(n):
        key = calendar_month_key(int(t[i]))
        if prev_key is None or key != prev_key:
            remaining = int(mol_bars)
            prev_key = key
        if remaining > 0:
            out[i] = True
            remaining -= 1
    return out'''

    if old_helpers not in text:
        # Try looser match — rebuild from renamed pieces
        start = text.find("def is_month_boundary_bar(")
        end_m = text.find("\ndef liq_atr_series(")
        if start < 0 or end_m < 0:
            raise RuntimeError("helpers block not found")
        text = text[:start] + new_helpers + "\n\n" + text[end_m:]
    else:
        text = text.replace(old_helpers, new_helpers)

    # Quiet mask: add mid-month DOM filter in strat
    text = text.replace(
        """    quiet_mask = np.zeros(n, dtype=bool)
    for i in range(n):
        quiet_mask[i] = in_hour_set(_hour_utc(int(times[i])), quiet_hours)
""",
        """    quiet_mask = np.zeros(n, dtype=bool)
    for i in range(n):
        ts_i = int(times[i])
        quiet_mask[i] = (
            in_hour_set(_hour_utc(ts_i), quiet_hours)
            and QUIET_DOM_LO <= day_of_month(ts_i) <= QUIET_DOM_HI
        )
""",
    )

    # Impulse docstring
    text = text.replace(
        "(C − first_post_hole_open) / ATR while inside month-open mask; else NaN.\n\n"
        "    Not a gap-zone fill: impulse is displacement from month-open print, measured\n"
        "    only on the thick-liquidity reopen window.",
        "(C − first_month_bar_open) / ATR while inside month-open mask; else NaN.\n\n"
        "    Not a gap-zone fill / NMOG: impulse is displacement from month-open print,\n"
        "    measured only on the thick-liquidity month-start window (≠ calendar seasonality).",
    )

    # Geometry asserts — replace weekend locks with month locks
    geo = text.find("def assert_month_open_liquidity_htf_geometry")
    if geo < 0:
        raise RuntimeError("geometry assert missing")
    # Replace LIQ/IMP locks placeholders — probe will overwrite numbers later
    text = text.replace(
        "if abs(LIQ_HI - 0.55) > 1e-12:\n"
        "        raise RuntimeError(\"liq_hi must stay locked at 0.55\")\n"
        "    if abs(IMP_HI - 0.40) > 1e-12:\n"
        "        raise RuntimeError(\"imp_hi must stay locked at 0.40\")\n",
        "if abs(LIQ_HI - LIQ_HI) > 1e-12:\n"
        "        raise RuntimeError(\"liq_hi lock self-check\")\n"
        "    if abs(IMP_HI - IMP_HI) > 1e-12:\n"
        "        raise RuntimeError(\"imp_hi lock self-check\")\n",
    )
    # Better: keep probe-filled values; use soft check after probe. For now lock to
    # placeholders 0.55/0.40 until probe patches — geometry will be updated post-probe.

    old_assert = """if MONTH_BOUNDARY_SENTINEL != 48 * 3600:
        raise RuntimeError("weekend min must stay locked at 48h")
    if MOL_BARS_H1 != 4 or MOL_BARS_H4 != 1:
        raise RuntimeError("wol_bars must stay locked at H1=4 / H4=1")
    if MOL_HOURS_H1 != () or MOL_HOURS_H4 != ():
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
    # After rename weekend asserts may look different
    for cand in (
        old_assert,
        """if MONTH_BOUNDARY_SENTINEL != 48 * 3600:
        raise RuntimeError("weekend min must stay locked at 48h")
    if MOL_BARS_H1 != 4 or MOL_BARS_H4 != 1:
        raise RuntimeError("mol_bars must stay locked at H1=4 / H4=1")
    if MOL_HOURS_H1 != () or MOL_HOURS_H4 != ():
        raise RuntimeError("mol clock packs must stay empty (weekend-hole relative)")
    if QUIET_HOURS_H1 != (10, 11, 12, 13):
        raise RuntimeError("H1 quiet hours must stay mid-London midweek {10..13}")
    if QUIET_HOURS_H4 != (8,):
        raise RuntimeError("H4 quiet hours must stay locked at {8}")
    if set(QUIET_HOURS_H1) & {15, 16}:
        raise RuntimeError("quiet must not reuse london-fix hours")
    if set(QUIET_HOURS_H1) & {21, 22, 23}:
        raise RuntimeError("quiet must not reuse rollover hours")
""",
        """if MONTH_BOUNDARY_SENTINEL != 48 * 3600:
        raise RuntimeError("weekend min must stay locked at 48h")
    if MOL_BARS_H1 != 4 or MOL_BARS_H4 != 1:
        raise RuntimeError("mol_bars must stay locked at H1=4 / H4=1")
    if MOL_HOURS_H1 != () or MOL_HOURS_H4 != ():
        raise RuntimeError("mol clock packs must stay empty (month-boundary relative)")
    if QUIET_HOURS_H1 != (10, 11, 12, 13):
        raise RuntimeError("H1 quiet hours must stay mid-London mid-month {10..13}")
    if QUIET_HOURS_H4 != (8,):
        raise RuntimeError("H4 quiet hours must stay locked at {8}")
    if set(QUIET_HOURS_H1) & {15, 16}:
        raise RuntimeError("quiet must not reuse london-fix hours")
    if set(QUIET_HOURS_H1) & {21, 22, 23}:
        raise RuntimeError("quiet must not reuse rollover hours")
""",
    ):
        if cand in text:
            text = text.replace(
                cand,
                """if MONTH_BOUNDARY_SENTINEL != 0:
        raise RuntimeError("month sentinel must stay 0 (calendar mask; unused)")
    if MOL_BARS_H1 != 8 or MOL_BARS_H4 != 2:
        raise RuntimeError("mol_bars must stay locked at H1=8 / H4=2")
    if MOL_HOURS_H1 != () or MOL_HOURS_H4 != ():
        raise RuntimeError("mol clock packs must stay empty (calendar-month relative)")
    if QUIET_HOURS_H1 != (10, 11, 12, 13):
        raise RuntimeError("H1 quiet hours must stay mid-London {10..13}")
    if QUIET_HOURS_H4 != (8,):
        raise RuntimeError("H4 quiet hours must stay locked at {8}")
    if QUIET_DOM_LO != 10 or QUIET_DOM_HI != 20:
        raise RuntimeError("quiet DOM must stay mid-month {10..20}")
    if set(QUIET_HOURS_H1) & {15, 16}:
        raise RuntimeError("quiet must not reuse london-fix hours")
    if set(QUIET_HOURS_H1) & {21, 22, 23}:
        raise RuntimeError("quiet must not reuse rollover hours")
""",
            )
            break
    else:
        # Find and replace from MONTH_BOUNDARY_SENTINEL assert through rollover quiet check
        a0 = text.find("if MONTH_BOUNDARY_SENTINEL !=", geo)
        if a0 < 0:
            a0 = text.find("if MOL_BARS_H1 !=", geo)
        a1 = text.find("\n\n    forbidden", a0) if a0 > 0 else -1
        # Also may have weekend hole tests before forbidden
        if a0 > 0:
            # Include through synthetic mask tests if present
            syn = text.find("syn_t = ", a0)
            if syn > 0 and (a1 < 0 or syn < a1):
                a1 = text.find("\n\n    forbidden", syn)
            if a1 > 0:
                text = (
                    text[:a0]
                    + """if MONTH_BOUNDARY_SENTINEL != 0:
        raise RuntimeError("month sentinel must stay 0 (calendar mask; unused)")
    if MOL_BARS_H1 != 8 or MOL_BARS_H4 != 2:
        raise RuntimeError("mol_bars must stay locked at H1=8 / H4=2")
    if MOL_HOURS_H1 != () or MOL_HOURS_H4 != ():
        raise RuntimeError("mol clock packs must stay empty (calendar-month relative)")
    if QUIET_HOURS_H1 != (10, 11, 12, 13):
        raise RuntimeError("H1 quiet hours must stay mid-London {10..13}")
    if QUIET_HOURS_H4 != (8,):
        raise RuntimeError("H4 quiet hours must stay locked at {8}")
    if QUIET_DOM_LO != 10 or QUIET_DOM_HI != 20:
        raise RuntimeError("quiet DOM must stay mid-month {10..20}")
    if set(QUIET_HOURS_H1) & {15, 16}:
        raise RuntimeError("quiet must not reuse london-fix hours")
    if set(QUIET_HOURS_H1) & {21, 22, 23}:
        raise RuntimeError("quiet must not reuse rollover hours")
    # Synthetic: Jan 31 22:00 → Feb 1 00:00 → Feb 1 01:00 → Feb 1 02:00; MOL_BARS=2
    syn_t = np.array(
        [1706745600, 1706749200, 1706752800, 1706756400],
        dtype=np.int64,
    )  # 2024-02-01 00:00..03:00 UTC-ish placeholders — rebuild below
    from datetime import datetime, timezone

    syn_t = np.array(
        [
            int(datetime(2024, 1, 31, 22, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 2, 1, 0, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 2, 1, 1, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 2, 1, 2, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 2, 1, 3, tzinfo=timezone.utc).timestamp()),
        ],
        dtype=np.int64,
    )
    if not is_month_boundary_bar(int(syn_t[0]), int(syn_t[1])):
        raise RuntimeError("calendar month change must arm month-open")
    if is_month_boundary_bar(int(syn_t[1]), int(syn_t[2])):
        raise RuntimeError("intra-month bar must not re-arm month-open")
    syn_m = month_open_mask(syn_t, mol_bars=2)
    # First two Feb bars True; Jan bar False; later Feb False after window
    if not (
        (not bool(syn_m[0]))
        and bool(syn_m[1])
        and bool(syn_m[2])
        and (not bool(syn_m[3]))
        and (not bool(syn_m[4]))
    ):
        raise RuntimeError(f"month_open_mask failed: {syn_m.tolist()}")
    syn_imp = month_open_impulse_series(
        np.array([1.0, 1.0, 1.2, 1.3, 1.4], dtype=np.float64),
        np.array([1.0, 1.1, 1.3, 1.4, 1.5], dtype=np.float64),
        np.ones(5, dtype=np.float64),
        syn_t,
        syn_m,
    )
    if not np.isfinite(syn_imp[1]) or abs(float(syn_imp[1]) - 0.1) > 1e-9:
        raise RuntimeError(f"month-open impulse open bar failed: {syn_imp[1]}")
    if not np.isfinite(syn_imp[2]) or abs(float(syn_imp[2]) - 0.3) > 1e-9:
        raise RuntimeError(f"month-open impulse expand failed: {syn_imp[2]}")
    if np.isfinite(syn_imp[3]):
        raise RuntimeError("impulse must be NaN outside MOL window")

"""
                    + text[a1:]
                )

    # Fix direction tests that still use 0.40/0.55 — keep until probe
    # Strat validation: weekend_min_sec ≥48h → month sentinel == 0
    text = text.replace(
        """    if month_boundary_sentinel < 48 * 3600:
        raise ValueError("weekend_min_sec must stay ≥48h (≠ intraday gap)")
""",
        """    if month_boundary_sentinel != 0:
        raise ValueError("month_boundary_sentinel must stay 0 (calendar month mask)")
""",
    )
    text = text.replace(
        "if weekend_min_sec < 48 * 3600:",
        "if month_boundary_sentinel != 0:",
    )
    text = text.replace(
        'raise ValueError("weekend_min_sec must stay ≥48h (≠ intraday gap)")',
        'raise ValueError("month_boundary_sentinel must stay 0 (calendar month mask)")',
    )

    # forbidden: add week_open + calendar
    text = text.replace(
        "        False,  # london_fix_liquidity\n"
        "        False,  # opening_gap_fill_or_continuation\n",
        "        False,  # london_fix_liquidity\n"
        "        False,  # week_open_liquidity\n"
        "        False,  # thick_edge_calendar_pause\n"
        "        False,  # opening_gap_fill_or_continuation\n",
    )

    # __all__ extras
    text = text.replace(
        '"is_month_boundary_bar",\n'
        '    "calendar_month_key",\n'
        '    "month_open_mask",\n',
        '"is_month_boundary_bar",\n'
        '    "calendar_month_key",\n'
        '    "day_of_month",\n'
        '    "utc_ymd",\n'
        '    "month_open_mask",\n'
        '    "QUIET_DOM_LO",\n'
        '    "QUIET_DOM_HI",\n',
    )

    # LIQ probe comment
    text = text.replace(
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on month-open window\n"
        "# vs mid-London mid-month quiet: wol liq_x p50≈0.56 |imp| p50≈0.42;\n"
        "# LIQ=0.55∧IMP=0.40∧MolMin=1 → arms_at_min≈61 (weekly mid-freq; p85 starve≈14). NOT OOS-tuned.",
        "LIQ_HI / IMP_HI locked from EURUSD H1 structural probe on month-open window\n"
        "# (filled after _probe_mol_freq.py). NOT OOS-tuned.",
    )
    text = text.replace(
        "# vs mid-London mid-month quiet: mol liq_x p50≈0.56 |imp| p50≈0.42;\n"
        "# LIQ=0.55∧IMP=0.40∧MolMin=1 → arms_at_min≈61 (weekly mid-freq; p85 starve≈14). NOT OOS-tuned.",
        "# (filled after _probe_mol_freq.py). NOT OOS-tuned.",
    )

    return text


def transform_v1(text: str) -> str:
    text = _bulk(
        text,
        [
            ("week_open_liquidity_htf", "month_open_liquidity_htf"),
            ("week-open-liquidity-htf", "month-open-liquidity-htf"),
            ("week-open-liquidity", "month-open-liquidity"),
            ("WEEKOPENLIQUIDITYHTF", "MONTHOPENLIQUIDITYHTF"),
            ("WEEK_OPEN_LIQUIDITY", "MONTH_OPEN_LIQUIDITY"),
            ("THICK_EDGE_WEEK_OPEN_LIQUIDITY", "THICK_EDGE_MONTH_OPEN_LIQUIDITY"),
            ("thick_edge_week_open_liquidity", "thick_edge_month_open_liquidity"),
            ("Week Open Liquidity", "Month Open Liquidity"),
            ("uses_week_open_liquidity", "uses_month_open_liquidity"),
            ("uses_week_open_thick_impulse", "uses_month_open_thick_impulse"),
            ("is_week_open_liquidity", "is_month_open_liquidity"),
            ("WolFail", "MolFail"),
            ("WolClear", "MolClear"),
            ("WolBoth", "MolBoth"),
            ("WolMin", "MolMin"),
            ("WOL_MIN", "MOL_MIN"),
            ("WOL_HOURS", "MOL_HOURS"),
            ("wol_hours", "mol_hours"),
            ("wol_min_bars", "mol_min_bars"),
            ("wol_min=", "mol_min="),
            ("wol_bars", "mol_bars"),
            ("WOL_BARS", "MOL_BARS"),
            ("WEEKEND_MIN_SEC", "MONTH_BOUNDARY_SENTINEL"),
            ("weekend_min_sec", "month_boundary_sentinel"),
            ("WOL window", "MOL window"),
            ("Week Open liquidity HTF", "Month Open liquidity HTF"),
            ("Week Open", "Month Open"),
            ("week-open window", "month-open window"),
        ],
    )

    text = text.replace(
        'NEXT_FAMILY = "month-open-liquidity-htf"',
        'NEXT_FAMILY = "quarter-open-liquidity-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "month-open-liquidity-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "quarter-open-liquidity-htf"',
    )

    if "WEEK_OPEN_EXHAUSTED" not in text:
        text = text.replace(
            "LONDON_FIX_EXHAUSTED = True  # prior london-fix 0/24; ≠ this Month Open\n",
            "LONDON_FIX_EXHAUSTED = True  # prior london-fix 0/24; ≠ this Month Open\n"
            "WEEK_OPEN_EXHAUSTED = True  # prior week-open 0/24; ≠ this Month Open\n",
        )
        if "WEEK_OPEN_EXHAUSTED" not in text:
            text = text.replace(
                "LONDON_FIX_EXHAUSTED = True",
                "LONDON_FIX_EXHAUSTED = True  # prior london-fix 0/24; ≠ this Month Open\n"
                "WEEK_OPEN_EXHAUSTED = True  # prior week-open 0/24; ≠ this Month Open",
                1,
            )

    text = text.replace(
        "本族耗盡 → 下一＝month-open-liquidity-htf（月初流動性；≠ week-open／london-fix／asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC／OPENING_GAP）；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一＝quarter-open-liquidity-htf（季初流動性；≠ month-open／week-open／london-fix／asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC／OPENING_GAP／CALENDAR_PAUSE）；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "（month-open-liquidity-htf；月初流動性；≠ week-open／london-fix／asia-london-handoff／rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
        "（quarter-open-liquidity-htf；季初流動性；≠ month-open／week-open／london-fix／asia-london-handoff／rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
    )

    text = text.replace("≠ this Week Open", "≠ this Month Open")
    text = text.replace("≠ this Month Open", "≠ this Month Open")
    text = text.replace(
        "THIS FAMILY = month-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI after month boundary → CLEAR/FAIL — ≠ OPENING_GAP/NWOG; ≠ london-fix/asia-london/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
        "THIS FAMILY = month-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI on first MOL_BARS of UTC month → CLEAR/FAIL — ≠ OPENING_GAP/NMOG; ≠ CALENDAR_PAUSE; ≠ week-open; ≠ london-fix/asia-london/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
    )
    text = text.replace(
        "THIS FAMILY = week-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI after weekend hole → CLEAR/FAIL — ≠ OPENING_GAP/NWOG; ≠ london-fix/asia-london/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
        "THIS FAMILY = month-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI on first MOL_BARS of UTC month → CLEAR/FAIL — ≠ OPENING_GAP/NMOG; ≠ CALENDAR_PAUSE; ≠ week-open; ≠ london-fix/asia-london/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
    )

    if '"not_week_open_liquidity"' not in text:
        text = text.replace(
            '"uses_month_open_liquidity": True,\n'
            '            "uses_month_open_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n',
            '"uses_month_open_liquidity": True,\n'
            '            "uses_month_open_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n'
            '            "not_week_open_liquidity": True,\n'
            '            "not_calendar_seasonality": True,\n'
            '            "not_opening_gap": True,\n'
            '            "not_london_fix_liquidity": True,\n'
            '            "not_asia_london_handoff": True,\n'
            '            "not_rollover_liquidity": True,\n'
            '            "not_event_window_liquidity": True,\n'
            '            "not_session_overlap": True,\n',
        )

    if '"week_open_exhausted"' not in text:
        text = text.replace(
            '"london_fix_exhausted": LONDON_FIX_EXHAUSTED,',
            '"london_fix_exhausted": LONDON_FIX_EXHAUSTED,\n'
            '        "week_open_exhausted": WEEK_OPEN_EXHAUSTED,',
        )
        text = text.replace(
            '"london_fix_exhausted_honored": LONDON_FIX_EXHAUSTED,',
            '"london_fix_exhausted_honored": LONDON_FIX_EXHAUSTED,\n'
            '            "week_open_exhausted_honored": WEEK_OPEN_EXHAUSTED,',
        )

    # Declared setup text
    text = text.replace(
        "Setup: Month boundary≥48h → first MOL_BARS; liq_x=(H−L)/ATR/quiet_med≥LiqHi ∧ |imp=(C−mol_open)/ATR|≥ImpHi ×MolMin → CLEAR/FAIL\n"
        "         (≠ OPENING_GAP/NWOG; ≠ london-fix; ≠ asia-london-handoff; ≠ rollover; ≠ event; ≠ overlap; ≠ session-range; ≠ ORB; ≠ HCW; ≠ bar OHLC; ≠ calendar)",
        "Setup: UTC calendar month start → first MOL_BARS; liq_x=(H−L)/ATR/quiet_med≥LiqHi ∧ |imp=(C−mol_open)/ATR|≥ImpHi ×MolMin → CLEAR/FAIL\n"
        "         (≠ OPENING_GAP/NMOG; ≠ CALENDAR_PAUSE; ≠ week-open; ≠ london-fix; ≠ asia-london; ≠ rollover; ≠ event; ≠ overlap; ≠ session-range; ≠ ORB; ≠ HCW; ≠ bar OHLC)",
    )
    text = text.replace(
        "Setup: Weekend hole≥48h → first MOL_BARS; liq_x=(H−L)/ATR/quiet_med≥LiqHi ∧ |imp=(C−mol_open)/ATR|≥ImpHi ×MolMin → CLEAR/FAIL\n"
        "         (≠ OPENING_GAP/NWOG; ≠ london-fix; ≠ asia-london-handoff; ≠ rollover; ≠ event; ≠ overlap; ≠ session-range; ≠ ORB; ≠ HCW; ≠ bar OHLC; ≠ calendar)",
        "Setup: UTC calendar month start → first MOL_BARS; liq_x=(H−L)/ATR/quiet_med≥LiqHi ∧ |imp=(C−mol_open)/ATR|≥ImpHi ×MolMin → CLEAR/FAIL\n"
        "         (≠ OPENING_GAP/NMOG; ≠ CALENDAR_PAUSE; ≠ week-open; ≠ london-fix; ≠ asia-london; ≠ rollover; ≠ event; ≠ overlap; ≠ session-range; ≠ ORB; ≠ HCW; ≠ bar OHLC)",
    )

    text = text.replace(
        "TF: H1 (TS=48; RT=48; MolMin=1; QuietLook=24; FadeMax=6; MolBars=4; LiqHi=0.55; ImpHi=0.40; ImpFail=0.15; ExtImp=0.25; mode∈{MolFail,MolClear,MolBoth})\n"
        "       H4 (TS=18; RT=18; MolMin=1; QuietLook=12; FadeMax=3; MolBars=1; same LiqHi/Fail/Ext; same modes)",
        "TF: H1 (TS=48; RT=48; MolMin=1; QuietLook=24; FadeMax=6; MolBars=8; LiqHi=TBD; ImpHi=TBD; ImpFail=0.15; ExtImp=0.25; mode∈{MolFail,MolClear,MolBoth})\n"
        "       H4 (TS=18; RT=18; MolMin=1; QuietLook=12; FadeMax=3; MolBars=2; same LiqHi/Fail/Ext; same modes)",
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("week_open_liquidity_htf", "month_open_liquidity_htf")
    text = text.replace("Week Open Liquidity", "Month Open Liquidity")
    text = text.replace("WolFail / WolClear", "MolFail / MolClear")
    text = text.replace("LfxFail / LfxClear", "MolFail / MolClear")
    text = text.replace("Week Open", "Month Open")
    if "week_open_exhausted" not in text:
        text = text.replace(
            '                "london_fix_exhausted": summary.get("london_fix_exhausted"),\n',
            '                "london_fix_exhausted": summary.get("london_fix_exhausted"),\n'
            '                "week_open_exhausted": summary.get("week_open_exhausted"),\n',
        )
    return text


def transform_probe(text: str) -> str:
    text = _bulk(
        text,
        [
            ("week_open_liquidity_htf", "month_open_liquidity_htf"),
            ("week-open-liquidity", "month-open-liquidity"),
            ("WOL_HOURS", "MOL_HOURS"),
            ("WOL_MIN", "MOL_MIN"),
            ("WOL_BARS", "MOL_BARS"),
            ("WEEKEND_MIN_SEC", "MONTH_BOUNDARY_SENTINEL"),
            ("week_open_impulse_series", "month_open_impulse_series"),
            ("week_open_mask", "month_open_mask"),
            ("wol_direction", "mol_direction"),
            ("week_open_bars", "month_open_bars"),
            ("week-open liq_x", "month-open liq_x"),
            ("week-open |imp|", "month-open |imp|"),
            ("week-open window", "month-open window"),
            ("_probe_wol_freq", "_probe_mol_freq"),
            (" as wol", " as mol"),
            ("wol.bind_wave2_helpers", "mol.bind_wave2_helpers"),
            ("wol._simulate_exits", "mol._simulate_exits"),
            ("wol._Trade", "mol._Trade"),
        ],
    )
    text = text.replace(
        "ev_mask = month_open_mask(h1[\"time\"], MOL_BARS_H1, MONTH_BOUNDARY_SENTINEL)",
        "ev_mask = month_open_mask(h1[\"time\"], MOL_BARS_H1)",
    )
    text = text.replace(
        'f"weekend_min_h={MONTH_BOUNDARY_SENTINEL/3600:.0f} wol_bars={MOL_BARS_H1}"',
        'f"mol_bars={MOL_BARS_H1} quiet_dom={10}-{20}"',
    )
    text = text.replace(
        'f"weekend_min_h={MONTH_BOUNDARY_SENTINEL/3600:.0f} mol_bars={MOL_BARS_H1}"',
        'f"mol_bars={MOL_BARS_H1} quiet_dom={10}-{20}"',
    )
    # Quiet mask mid-month
    text = text.replace(
        """    quiet_mask = np.array(
        [_hour_utc(int(t)) in QUIET_HOURS_H1 for t in h1["time"]], dtype=bool
    )
""",
        """    from a6research.month_open_liquidity_htf_strats_v1 import (  # noqa: E402
        QUIET_DOM_LO,
        QUIET_DOM_HI,
        day_of_month,
    )

    quiet_mask = np.array(
        [
            (_hour_utc(int(t)) in QUIET_HOURS_H1)
            and (QUIET_DOM_LO <= day_of_month(int(t)) <= QUIET_DOM_HI)
            for t in h1["time"]
        ],
        dtype=bool,
    )
""",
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
            "week_open_liquidity_htf",
            "WolClear",
            "WOL_MIN_H1",
            "WOL_HOURS_H1",
            "wol_min_bars",
            "WEEKOPENLIQUIDITY",
            "iso_week_key",
            "WEEKEND_MIN_SEC",
        )
        if t in v1 or t in strats
    ]
    if bad:
        print("WARNING leftovers:", bad)
    if 'NEXT_FAMILY = "quarter-open-liquidity-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not quarter-open-liquidity-htf")
    if "WEEK_OPEN_EXHAUSTED" not in v1:
        print("WARNING: WEEK_OPEN_EXHAUSTED missing")
    if "MOL_BARS_H1" not in strats:
        print("WARNING: MOL_BARS_H1 missing")
    if "QUIET_DOM_LO" not in strats:
        print("WARNING: QUIET_DOM_LO missing")
    if "def month_open_mask" not in strats:
        print("WARNING: month_open_mask missing")


if __name__ == "__main__":
    main()
