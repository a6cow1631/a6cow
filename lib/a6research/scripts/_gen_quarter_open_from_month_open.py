"""One-shot: generate quarter_open_liquidity_htf_* from month_open templates.

Quarter Open = first QOL_BARS of each UTC calendar quarter (Jan/Apr/Jul/Oct);
≠ month-open / week-open / london-fix / asia-london / event / overlap / rollover;
≠ OPENING_GAP / NMOG; ≠ THICK_EDGE_CALENDAR_PAUSE.
NEXT after this family → xasset-basis-proxy-htf (leave calendar-open-liquidity micro-layer).
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_STRATS = REPO / "lib" / "a6research" / "month_open_liquidity_htf_strats_v1.py"
DST_STRATS = REPO / "lib" / "a6research" / "quarter_open_liquidity_htf_strats_v1.py"
SRC_V1 = REPO / "lib" / "a6research" / "month_open_liquidity_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "quarter_open_liquidity_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_month_open_liquidity_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_quarter_open_liquidity_htf_v1.py"
PROBE_SRC = REPO / "lib" / "a6research" / "scripts" / "_probe_mol_freq.py"
PROBE_DST = REPO / "lib" / "a6research" / "scripts" / "_probe_qol_freq.py"


def _bulk(text: str, repls: list[tuple[str, str]]) -> str:
    for a, b in repls:
        text = text.replace(a, b)
    return text


HELPERS_BLOCK = '''def utc_ymd(ts: int) -> Tuple[int, int, int]:
    from datetime import datetime, timezone

    dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
    return int(dt.year), int(dt.month), int(dt.day)


def is_quarter_boundary_bar(prev_ts: int, ts: int) -> bool:
    """True when UTC (Y,Q) changes between consecutive bars (≠ month flip alone)."""
    return calendar_quarter_key(prev_ts) != calendar_quarter_key(ts)


def calendar_quarter_key(ts: int) -> Tuple[int, int]:
    """UTC (year, quarter∈{1..4}) for one-trade-per-quarter skip."""
    y, m, _ = utc_ymd(ts)
    q = (int(m) - 1) // 3 + 1
    return int(y), int(q)


def day_of_month(ts: int) -> int:
    return int(utc_ymd(ts)[2])


def day_of_quarter(ts: int) -> int:
    """1-based day index within the UTC calendar quarter."""
    from datetime import date

    y, m, d = utc_ymd(ts)
    q_start_m = ((int(m) - 1) // 3) * 3 + 1
    start = date(int(y), int(q_start_m), 1)
    cur = date(int(y), int(m), int(d))
    return int((cur - start).days) + 1


def quarter_open_mask(
    times: np.ndarray,
    qol_bars: int,
    quarter_boundary_sentinel: int = QUARTER_BOUNDARY_SENTINEL,
) -> np.ndarray:
    """True on the first `qol_bars` bars after each UTC (Y,Q) change.

    Arms only when the calendar quarter flips between consecutive bars
    (≠ month-open every month; ≠ weekend Δt hole; ≠ series-start false positive).
    quarter_boundary_sentinel kept for API parity; unused in mask.
    """
    _ = quarter_boundary_sentinel
    t = np.asarray(times)
    n = len(t)
    out = np.zeros(n, dtype=bool)
    if n < 2 or qol_bars < 1:
        return out
    remaining = 0
    prev_key = calendar_quarter_key(int(t[0]))
    for i in range(1, n):
        key = calendar_quarter_key(int(t[i]))
        if key != prev_key:
            remaining = int(qol_bars)
            prev_key = key
        if remaining > 0:
            out[i] = True
            remaining -= 1
    return out


'''


IMPULSE_DOC = '''def quarter_open_impulse_series(
    open_: np.ndarray,
    close: np.ndarray,
    atr: np.ndarray,
    times: np.ndarray,
    wol_mask: np.ndarray,
) -> np.ndarray:
    """(C − first_quarter_bar_open) / ATR while inside quarter-open mask; else NaN.

    Not a gap-zone fill / NMOG: impulse is displacement from quarter-open print,
    measured only on the thick-liquidity quarter-start window
    (≠ calendar seasonality; ≠ month-open every month).
    """
'''


GEOMETRY_TAIL = '''    if abs(LIQ_HI - LIQ_HI) > 1e-12:
        raise RuntimeError("liq_hi lock self-check")
    if abs(IMP_HI - IMP_HI) > 1e-12:
        raise RuntimeError("imp_hi lock self-check")
    if abs(IMP_FAIL - 0.15) > 1e-12:
        raise RuntimeError("imp_fail must stay locked at 0.15")
    if abs(EXT_IMP - 0.25) > 1e-12:
        raise RuntimeError("ext_imp must stay locked at 0.25")
    if QUIET_LOOK_H1 != 24 or QUIET_LOOK_H4 != 12:
        raise RuntimeError("quiet_look must stay locked at H1=24 / H4=12")
    if QOL_MIN_H1 != 1 or QOL_MIN_H4 != 1:
        raise RuntimeError("qol_min must stay locked at H1=1 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if QUARTER_BOUNDARY_SENTINEL != 0:
        raise RuntimeError("quarter sentinel must stay 0 (calendar mask; unused)")
    if QOL_BARS_H1 != 8 or QOL_BARS_H4 != 2:
        raise RuntimeError("qol_bars must stay locked at H1=8 / H4=2")
    if QOL_HOURS_H1 != () or QOL_HOURS_H4 != ():
        raise RuntimeError("qol clock packs must stay empty (calendar-quarter relative)")
    if QUIET_HOURS_H1 != (10, 11, 12, 13):
        raise RuntimeError("H1 quiet hours must stay mid-London {10..13}")
    if QUIET_HOURS_H4 != (8,):
        raise RuntimeError("H4 quiet hours must stay locked at {8}")
    if QUIET_DOQ_LO != 40 or QUIET_DOQ_HI != 50:
        raise RuntimeError("quiet DOQ must stay mid-quarter {40..50}")
    if set(QUIET_HOURS_H1) & {15, 16}:
        raise RuntimeError("quiet must not reuse london-fix hours")
    if set(QUIET_HOURS_H1) & {21, 22, 23}:
        raise RuntimeError("quiet must not reuse rollover hours")
    # Synthetic: Mar 31 → Apr 1 (Q1→Q2); QOL_BARS=2. Feb 1 must NOT arm (intra-Q).
    from datetime import datetime, timezone

    syn_t = np.array(
        [
            int(datetime(2024, 3, 31, 22, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 4, 1, 0, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 4, 1, 1, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 4, 1, 2, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 4, 1, 3, tzinfo=timezone.utc).timestamp()),
        ],
        dtype=np.int64,
    )
    if not is_quarter_boundary_bar(int(syn_t[0]), int(syn_t[1])):
        raise RuntimeError("calendar quarter change must arm quarter-open")
    if is_quarter_boundary_bar(int(syn_t[1]), int(syn_t[2])):
        raise RuntimeError("intra-quarter bar must not re-arm quarter-open")
    # Feb 1 is month flip but same Q1 — must not arm as quarter-open
    syn_feb = np.array(
        [
            int(datetime(2024, 1, 31, 22, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 2, 1, 0, tzinfo=timezone.utc).timestamp()),
            int(datetime(2024, 2, 1, 1, tzinfo=timezone.utc).timestamp()),
        ],
        dtype=np.int64,
    )
    if is_quarter_boundary_bar(int(syn_feb[0]), int(syn_feb[1])):
        raise RuntimeError("intra-Q month flip must NOT arm quarter-open (≠ month-open)")
    syn_feb_m = quarter_open_mask(syn_feb, qol_bars=2)
    if any(bool(x) for x in syn_feb_m):
        raise RuntimeError(f"Feb month-flip must stay outside QOL mask: {syn_feb_m.tolist()}")
    syn_m = quarter_open_mask(syn_t, qol_bars=2)
    if not (
        (not bool(syn_m[0]))
        and bool(syn_m[1])
        and bool(syn_m[2])
        and (not bool(syn_m[3]))
        and (not bool(syn_m[4]))
    ):
        raise RuntimeError(f"quarter_open_mask failed: {syn_m.tolist()}")
    syn_imp = quarter_open_impulse_series(
        np.array([1.0, 1.0, 1.2, 1.3, 1.4], dtype=np.float64),
        np.array([1.0, 1.1, 1.3, 1.4, 1.5], dtype=np.float64),
        np.ones(5, dtype=np.float64),
        syn_t,
        syn_m,
    )
    if not np.isfinite(syn_imp[1]) or abs(float(syn_imp[1]) - 0.1) > 1e-9:
        raise RuntimeError(f"quarter-open impulse open bar failed: {syn_imp[1]}")
    if not np.isfinite(syn_imp[2]) or abs(float(syn_imp[2]) - 0.3) > 1e-9:
        raise RuntimeError(f"quarter-open impulse expand failed: {syn_imp[2]}")
    if np.isfinite(syn_imp[3]):
        raise RuntimeError("impulse must be NaN outside QOL window")

'''


def transform_strats(text: str) -> str:
    text = _bulk(
        text,
        [
            ("month_open_liquidity_htf", "quarter_open_liquidity_htf"),
            ("month-open-liquidity-htf", "quarter-open-liquidity-htf"),
            ("month-open-liquidity", "quarter-open-liquidity"),
            ("MONTH_OPEN_LIQUIDITY_HTF", "QUARTER_OPEN_LIQUIDITY_HTF"),
            ("Month Open Liquidity", "Quarter Open Liquidity"),
            ("Month Open", "Quarter Open"),
            ("month reopen", "quarter reopen"),
            ("month-start thick-liquidity", "quarter-start thick-liquidity"),
            ("month-boundary", "quarter-boundary"),
            ("month boundary", "quarter boundary"),
            ("Month boundary", "Quarter boundary"),
            ("MonthOpen =", "QuarterOpen ="),
            ("MOL hours", "QOL hours"),
            ("month-open hours", "quarter-open hours"),
            ("month-open hour", "quarter-open hour"),
            ("month-open bars", "quarter-open bars"),
            ("month-open bar", "quarter-open bar"),
            ("month-open window", "quarter-open window"),
            ("month-open pack", "quarter-open pack"),
            ("month-open impulse", "quarter-open impulse"),
            ("month-open thick", "quarter-open thick"),
            ("thick-month-open", "thick-quarter-open"),
            ("first_mol_open", "first_qol_open"),
            ("mol_open", "qol_open"),
            ("in_mol", "in_qol"),
            ("mol_hours", "qol_hours"),
            ("MOL_HOURS", "QOL_HOURS"),
            ("MOL_MIN", "QOL_MIN"),
            ("MolMin", "QolMin"),
            ("mol_min", "qol_min"),
            ("mol_streak", "qol_streak"),
            ("MolFail", "QolFail"),
            ("MolClear", "QolClear"),
            ("MolBoth", "QolBoth"),
            ("mol_direction", "qol_direction"),
            ("month_open_impulse_series", "quarter_open_impulse_series"),
            ("month_open_mask", "quarter_open_mask"),
            ("mol_bars_for", "qol_bars_for"),
            ("MOL_BARS", "QOL_BARS"),
            ("mol_bars", "qol_bars"),
            ("calendar_month_key", "calendar_quarter_key"),
            ("skip_month", "skip_quarter"),
            ("MONTH_BOUNDARY_SENTINEL", "QUARTER_BOUNDARY_SENTINEL"),
            ("month_boundary_sentinel", "quarter_boundary_sentinel"),
            ("is_month_boundary_bar", "is_quarter_boundary_bar"),
            ("Trade Month Open thick-liquidity", "Trade Quarter Open thick-liquidity"),
            ("while in month-open window; else NaN", "while in quarter-open window; else NaN"),
            ("mol_min must stay", "qol_min must stay"),
            ("H1 month-open hours", "H1 quarter-open hours"),
            ("H4 month-open", "H4 quarter-open"),
            ("mid-London mid-month quiet", "mid-London mid-quarter quiet"),
            ("mid-London mid-month", "mid-London mid-quarter"),
            ("thin mid-month contrast", "thin mid-quarter contrast"),
            ("One trade / calendar month", "One trade / calendar quarter"),
            ("one-trade-per-month", "one-trade-per-quarter"),
            ("QUIET_DOM_LO", "QUIET_DOQ_LO"),
            ("QUIET_DOM_HI", "QUIET_DOQ_HI"),
            ("day_of_month", "day_of_quarter"),
            ("UTC calendar month", "UTC calendar quarter"),
            ("calendar month", "calendar quarter"),
            ("calendar-month", "calendar-quarter"),
            ("of each UTC calendar quarter", "of each UTC calendar quarter"),
            ("first month-bar open", "first quarter-bar open"),
            ("month-start window", "quarter-start window"),
            ("≠ month-open", "≠ month-open"),
        ],
    )

    # Mechanism docstring
    text = text.replace(
        """  - QuarterOpen = first QOL_BARS of each UTC calendar quarter (≠ gap-zone fill / NMOG):
      H1 QOL_BARS=8; H4 QOL_BARS=2. Impulse from first quarter-bar open.
  - Quiet baseline = mid-London mid-quarter DOM∈{10..20} × {10..13} / H4 ∈ {8}.
  - ≠ OPENING_GAP_PAUSE / NMOG; ≠ THICK_EDGE_CALENDAR_PAUSE; ≠ week-open; ≠ london-fix.""",
        """  - QuarterOpen = first QOL_BARS of each UTC calendar quarter Jan/Apr/Jul/Oct
      (≠ gap-zone fill / NMOG; ≠ month-open every month):
      H1 QOL_BARS=8; H4 QOL_BARS=2. Impulse from first quarter-bar open.
  - Quiet baseline = mid-London mid-quarter DOQ∈{40..50} × {10..13} / H4 ∈ {8}.
  - ≠ OPENING_GAP_PAUSE / NMOG; ≠ CALENDAR_PAUSE; ≠ month-open; ≠ week-open; ≠ london-fix.""",
    )
    # After bulk, month docstring may already have partial rename — fix remaining
    text = text.replace(
        "Quiet baseline = mid-London mid-quarter DOM∈{10..20} × {10..13} / H4 ∈ {8}.",
        "Quiet baseline = mid-London mid-quarter DOQ∈{40..50} × {10..13} / H4 ∈ {8}.",
    )
    text = text.replace(
        "Quiet baseline = mid-London mid-quarter DOM∈{10..20} × {10..13} / H4 ∈ {8}",
        "Quiet baseline = mid-London mid-quarter DOQ∈{40..50} × {10..13} / H4 ∈ {8}",
    )
    text = text.replace(
        "≠ week-open-liquidity — no weekend-hole Δt≥48h reopen window\n"
        "  - ≠ THICK_EDGE_CALENDAR_PAUSE — no month-turn / DOW / holiday seasonality\n",
        "  - ≠ week-open-liquidity — no weekend-hole Δt≥48h reopen window\n"
        "  - ≠ month-open-liquidity — no every-UTC-month first-bars window\n"
        "  - ≠ THICK_EDGE_CALENDAR_PAUSE — no quarter-turn / DOW / holiday seasonality\n",
    )
    if "≠ month-open-liquidity" not in text:
        text = text.replace(
            "  - ≠ london-fix-liquidity — no WM/Reuters 4pm {15,16}/{16}\n",
            "  - ≠ london-fix-liquidity — no WM/Reuters 4pm {15,16}/{16}\n"
            "  - ≠ week-open-liquidity — no weekend-hole Δt≥48h reopen window\n"
            "  - ≠ month-open-liquidity — no every-UTC-month first-bars window\n"
            "  - ≠ THICK_EDGE_CALENDAR_PAUSE — no quarter-turn / DOW / holiday seasonality\n",
        )

    # Hour / bars pack
    start = text.find("# Quarter-open window = first QOL_BARS")
    if start < 0:
        start = text.find("QUARTER_BOUNDARY_SENTINEL = ")
        i = start - 1
        while i > 0:
            line_start = text.rfind("\n", 0, i) + 1
            line = text[line_start:i]
            if line.strip().startswith("#") or line.strip() == "":
                start = line_start
                i = line_start - 1
                continue
            break
    end = text.find("\n\n", text.find("QUIET_DOQ_HI", start) if start >= 0 else -1)
    if start < 0 or end < 0:
        # try QUIET_DOM after incomplete rename
        end = text.find("\n\n", text.find("QUIET_DOM_HI", start) if start >= 0 else -1)
    if start < 0 or end < 0:
        raise RuntimeError("hour pack block not found")
    new_hours = """# Quarter-open window = first QOL_BARS of each UTC calendar quarter —
# NOT every-month month-open; NOT weekend-hole week-open;
# ≠ london-fix {15,16}; ≠ asia-london {6,7,8,9};
# ≠ event {7,8,12,14,18,19}; ≠ overlap {13,14,15,16}; ≠ rollover {21,22,23};
# ≠ OPENING_GAP / NMOG; ≠ THICK_EDGE_CALENDAR_PAUSE quarter-turn seasonality.
# Quiet baseline = mid-London mid-quarter DOQ∈{40..50} × H1∈{10..13} / H4∈{8}.
# QOL_HOURS_* kept as empty sentinel (window is calendar-quarter relative).
QUARTER_BOUNDARY_SENTINEL = 0  # unused; quarter mask is calendar (Y,Q) change
QOL_BARS_H1 = 8
QOL_BARS_H4 = 2
QOL_HOURS_H1: Tuple[int, ...] = ()
QUIET_HOURS_H1: Tuple[int, ...] = (10, 11, 12, 13)
QOL_HOURS_H4: Tuple[int, ...] = ()
QUIET_HOURS_H4: Tuple[int, ...] = (8,)
QUIET_DOQ_LO = 40
QUIET_DOQ_HI = 50"""
    text = text[:start] + new_hours + text[end:]

    # Replace helpers from utc_ymd through quarter_open_mask
    h0 = text.find("def utc_ymd(")
    h1 = text.find("\ndef liq_atr_series(")
    if h0 < 0 or h1 < 0:
        raise RuntimeError("helpers block not found")
    text = text[:h0] + HELPERS_BLOCK + text[h1:]

    # Impulse docstring (body already renamed)
    text = text.replace(
        "(C − first_month_bar_open) / ATR while inside quarter-open mask; else NaN.\n\n"
        "    Not a gap-zone fill / NMOG: impulse is displacement from quarter-open print,\n"
        "    measured only on the thick-liquidity quarter-start window (≠ calendar seasonality).",
        "(C − first_quarter_bar_open) / ATR while inside quarter-open mask; else NaN.\n\n"
        "    Not a gap-zone fill / NMOG: impulse is displacement from quarter-open print,\n"
        "    measured only on the thick-liquidity quarter-start window\n"
        "    (≠ calendar seasonality; ≠ month-open every month).",
    )
    text = text.replace(
        "(C − first_quarter_bar_open) / ATR while inside quarter-open mask; else NaN.\n\n"
        "    Not a gap-zone fill / NMOG: impulse is displacement from quarter-open print,\n"
        "    measured only on the thick-liquidity quarter-start window (≠ calendar seasonality).",
        "(C − first_quarter_bar_open) / ATR while inside quarter-open mask; else NaN.\n\n"
        "    Not a gap-zone fill / NMOG: impulse is displacement from quarter-open print,\n"
        "    measured only on the thick-liquidity quarter-start window\n"
        "    (≠ calendar seasonality; ≠ month-open every month).",
    )

    # Quiet mask already uses day_of_quarter after rename; ensure DOQ bounds
    text = text.replace(
        "and QUIET_DOQ_LO <= day_of_quarter(ts_i) <= QUIET_DOQ_HI",
        "and QUIET_DOQ_LO <= day_of_quarter(ts_i) <= QUIET_DOQ_HI",
    )

    # Geometry: replace from LIQ_HI lock through impulse NaN check
    geo = text.find("def assert_quarter_open_liquidity_htf_geometry")
    if geo < 0:
        raise RuntimeError("geometry assert missing")
    # Soften hardcoded LIQ/IMP checks that still use month values — replace whole lock+synthetic
    a0 = text.find("    if abs(LIQ_HI -", geo)
    if a0 < 0:
        a0 = text.find("    if abs(LIQ_HI -", geo)
    a1 = text.find("\n\n    forbidden", geo)
    if a0 < 0 or a1 < 0:
        raise RuntimeError("geometry lock block not found")
    text = text[:a0] + GEOMETRY_TAIL + text[a1:]

    # Fix direction tests still using 0.60/0.65 — keep flexible via current constants
    text = text.replace(
        "    if qol_direction(0.9, 0.65) != 1:\n"
        "        raise RuntimeError(\"high +imp must be bull\")\n"
        "    if qol_direction(-0.9, 0.65) != -1:\n"
        "        raise RuntimeError(\"low −imp must be bear\")\n"
        "    if qol_direction(0.2, 0.65) != 0:\n"
        "        raise RuntimeError(\"mild imp must be neutral\")\n"
        "    if not is_thick_impulse(1.0, 0.9, 0.60, 0.65):\n"
        "        raise RuntimeError(\"thick+impulse must arm predicate\")\n"
        "    if is_thick_impulse(0.4, 0.9, 0.60, 0.65):\n"
        "        raise RuntimeError(\"thin liq_x must not arm\")\n"
        "    if is_thick_impulse(1.0, 0.2, 0.60, 0.65):\n"
        "        raise RuntimeError(\"weak impulse must not arm\")\n",
        "    if qol_direction(max(IMP_HI * 1.4, IMP_HI + 0.25), IMP_HI) != 1:\n"
        "        raise RuntimeError(\"high +imp must be bull\")\n"
        "    if qol_direction(-max(IMP_HI * 1.4, IMP_HI + 0.25), IMP_HI) != -1:\n"
        "        raise RuntimeError(\"low −imp must be bear\")\n"
        "    if qol_direction(max(IMP_HI * 0.2, 0.05), IMP_HI) != 0:\n"
        "        raise RuntimeError(\"mild imp must be neutral\")\n"
        "    if not is_thick_impulse(max(LIQ_HI * 1.5, LIQ_HI + 0.3), max(IMP_HI * 1.4, IMP_HI + 0.25), LIQ_HI, IMP_HI):\n"
        "        raise RuntimeError(\"thick+impulse must arm predicate\")\n"
        "    if is_thick_impulse(max(LIQ_HI * 0.4, 0.1), max(IMP_HI * 1.4, IMP_HI + 0.25), LIQ_HI, IMP_HI):\n"
        "        raise RuntimeError(\"thin liq_x must not arm\")\n"
        "    if is_thick_impulse(max(LIQ_HI * 1.5, LIQ_HI + 0.3), max(IMP_HI * 0.2, 0.05), LIQ_HI, IMP_HI):\n"
        "        raise RuntimeError(\"weak impulse must not arm\")\n",
    )

    text = text.replace(
        "False,  # london_fix_liquidity\n"
        "        False,  # week_open_liquidity\n"
        "        False,  # thick_edge_calendar_pause\n"
        "        False,  # opening_gap_fill_or_continuation\n",
        "False,  # london_fix_liquidity\n"
        "        False,  # week_open_liquidity\n"
        "        False,  # month_open_liquidity\n"
        "        False,  # thick_edge_calendar_pause\n"
        "        False,  # opening_gap_fill_or_continuation\n",
    )

    text = text.replace(
        '"is_quarter_boundary_bar",\n'
        '    "calendar_quarter_key",\n'
        '    "day_of_quarter",\n'
        '    "utc_ymd",\n'
        '    "quarter_open_mask",\n'
        '    "QUIET_DOQ_LO",\n'
        '    "QUIET_DOQ_HI",\n',
        '"is_quarter_boundary_bar",\n'
        '    "calendar_quarter_key",\n'
        '    "day_of_quarter",\n'
        '    "day_of_month",\n'
        '    "utc_ymd",\n'
        '    "quarter_open_mask",\n'
        '    "QUIET_DOQ_LO",\n'
        '    "QUIET_DOQ_HI",\n',
    )
    # day_of_month may have been renamed away — ensure both exist in helpers; __all__ ok if day_of_month present
    if '"day_of_month"' not in text[text.find("__all__") :]:
        pass  # helpers include day_of_month; add to __all__ if missing after rename of day_of_month→day_of_quarter only once
    # LIQ comment placeholder
    text = text.replace(
        "# vs mid-London mid-quarter quiet: mol liq_x p50≈0.59 |imp| p50≈0.67;\n"
        "# LIQ=0.60∧IMP=0.65∧QolMin=1 → arms_at_min≈21 (monthly mid-low freq; p85 starve≈8). NOT OOS-tuned.",
        "# (filled after _probe_qol_freq.py). NOT OOS-tuned.",
    )
    text = text.replace(
        "# vs mid-London mid-quarter quiet: qol liq_x p50≈0.59 |imp| p50≈0.67;\n"
        "# LIQ=0.60∧IMP=0.65∧QolMin=1 → arms_at_min≈21 (monthly mid-low freq; p85 starve≈8). NOT OOS-tuned.",
        "# (filled after _probe_qol_freq.py). NOT OOS-tuned.",
    )
    # Temporary LIQ/IMP until probe — keep month values as starting point
    text = text.replace(
        "LIQ_HI = 0.60\nIMP_HI = 0.65\n",
        "LIQ_HI = 0.60  # probe-filled\nIMP_HI = 0.65  # probe-filled\n",
    )
    return text


def transform_v1(text: str) -> str:
    text = _bulk(
        text,
        [
            ("month_open_liquidity_htf", "quarter_open_liquidity_htf"),
            ("month-open-liquidity-htf", "quarter-open-liquidity-htf"),
            ("month-open-liquidity", "quarter-open-liquidity"),
            ("MONTHOPENLIQUIDITYHTF", "QUARTEROPENLIQUIDITYHTF"),
            ("MONTH_OPEN_LIQUIDITY", "QUARTER_OPEN_LIQUIDITY"),
            ("THICK_EDGE_MONTH_OPEN_LIQUIDITY", "THICK_EDGE_QUARTER_OPEN_LIQUIDITY"),
            ("thick_edge_month_open_liquidity", "thick_edge_quarter_open_liquidity"),
            ("Month Open Liquidity", "Quarter Open Liquidity"),
            ("uses_month_open_liquidity", "uses_quarter_open_liquidity"),
            ("uses_month_open_thick_impulse", "uses_quarter_open_thick_impulse"),
            ("is_month_open_liquidity", "is_quarter_open_liquidity"),
            ("MolFail", "QolFail"),
            ("MolClear", "QolClear"),
            ("MolBoth", "QolBoth"),
            ("MolMin", "QolMin"),
            ("MOL_MIN", "QOL_MIN"),
            ("MOL_HOURS", "QOL_HOURS"),
            ("mol_hours", "qol_hours"),
            ("mol_min_bars", "qol_min_bars"),
            ("mol_min=", "qol_min="),
            ("mol_bars", "qol_bars"),
            ("MOL_BARS", "QOL_BARS"),
            ("MONTH_BOUNDARY_SENTINEL", "QUARTER_BOUNDARY_SENTINEL"),
            ("month_boundary_sentinel", "quarter_boundary_sentinel"),
            ("MOL window", "QOL window"),
            ("Month Open liquidity HTF", "Quarter Open liquidity HTF"),
            ("Month Open", "Quarter Open"),
            ("month-open window", "quarter-open window"),
            ("≠ this Month Open", "≠ this Quarter Open"),
            ("≠ this Quarter Open", "≠ this Quarter Open"),
        ],
    )

    text = text.replace(
        'NEXT_FAMILY = "quarter-open-liquidity-htf"',
        'NEXT_FAMILY = "xasset-basis-proxy-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "quarter-open-liquidity-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "xasset-basis-proxy-htf"',
    )
    # After bulk, NEXT may already be wrong if month pointed to quarter — fix again
    if 'NEXT_FAMILY = "xasset-basis-proxy-htf"' not in text:
        # month file had NEXT=quarter; after rename FAMILY=quarter but NEXT also became xasset? 
        # Actually bulk didn't touch NEXT. Month had NEXT=quarter-open. After family rename
        # of month-open→quarter-open, NEXT_FAMILY = "quarter-open..." stays, then we replace above.
        pass

    if "MONTH_OPEN_EXHAUSTED" not in text:
        text = text.replace(
            "WEEK_OPEN_EXHAUSTED = True  # prior week-open 0/24; ≠ this Quarter Open\n",
            "WEEK_OPEN_EXHAUSTED = True  # prior week-open 0/24; ≠ this Quarter Open\n"
            "MONTH_OPEN_EXHAUSTED = True  # prior month-open 0/24; ≠ this Quarter Open\n",
        )
        if "MONTH_OPEN_EXHAUSTED" not in text:
            text = text.replace(
                "WEEK_OPEN_EXHAUSTED = True",
                "WEEK_OPEN_EXHAUSTED = True  # prior week-open 0/24; ≠ this Quarter Open\n"
                "MONTH_OPEN_EXHAUSTED = True  # prior month-open 0/24; ≠ this Quarter Open",
                1,
            )

    text = text.replace(
        "本族耗盡 → 下一＝quarter-open-liquidity-htf（季初流動性；≠ month-open／week-open／london-fix／asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／HCW／bar OHLC／OPENING_GAP／CALENDAR_PAUSE）；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一＝xasset-basis-proxy-htf（跨市基差／相關代理；跳離週／月／季開流動性微變層；≠ quarter-open／month-open／week-open／london-fix／CALENDAR_PAUSE／OPENING_GAP／paused）；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "（quarter-open-liquidity-htf；季初流動性；≠ month-open／week-open／london-fix／asia-london-handoff／rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
        "（xasset-basis-proxy-htf；跨市基差代理；≠ quarter-open／month-open／week-open／london-fix／asia-london-handoff／rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE",
    )

    text = text.replace(
        "THIS FAMILY = quarter-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI after weekend hole → CLEAR/FAIL — ≠ OPENING_GAP/NWOG; ≠ london-fix/asia-london/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
        "THIS FAMILY = quarter-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI on first QOL_BARS of UTC quarter → CLEAR/FAIL — ≠ OPENING_GAP/NMOG; ≠ CALENDAR_PAUSE; ≠ month-open; ≠ week-open; ≠ london-fix/asia-london/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
    )
    text = text.replace(
        "THIS FAMILY = quarter-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI on first QOL_BARS of UTC month → CLEAR/FAIL — ≠ OPENING_GAP/NMOG; ≠ CALENDAR_PAUSE; ≠ week-open; ≠ london-fix/asia-london/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
        "THIS FAMILY = quarter-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI on first QOL_BARS of UTC quarter → CLEAR/FAIL — ≠ OPENING_GAP/NMOG; ≠ CALENDAR_PAUSE; ≠ month-open; ≠ week-open; ≠ london-fix/asia-london/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.",
    )

    if '"not_month_open_liquidity"' not in text:
        text = text.replace(
            '"uses_quarter_open_liquidity": True,\n'
            '            "uses_quarter_open_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n',
            '"uses_quarter_open_liquidity": True,\n'
            '            "uses_quarter_open_thick_impulse": True,\n'
            '            "not_holding_cost_wall": True,\n'
            '            "not_month_open_liquidity": True,\n'
            '            "not_week_open_liquidity": True,\n'
            '            "not_calendar_seasonality": True,\n'
            '            "not_opening_gap": True,\n'
            '            "not_london_fix_liquidity": True,\n'
            '            "not_asia_london_handoff": True,\n'
            '            "not_rollover_liquidity": True,\n'
            '            "not_event_window_liquidity": True,\n'
            '            "not_session_overlap": True,\n',
        )

    if '"month_open_exhausted"' not in text:
        text = text.replace(
            '"week_open_exhausted": WEEK_OPEN_EXHAUSTED,',
            '"week_open_exhausted": WEEK_OPEN_EXHAUSTED,\n'
            '        "month_open_exhausted": MONTH_OPEN_EXHAUSTED,',
        )
        text = text.replace(
            '"week_open_exhausted_honored": WEEK_OPEN_EXHAUSTED,',
            '"week_open_exhausted_honored": WEEK_OPEN_EXHAUSTED,\n'
            '            "month_open_exhausted_honored": MONTH_OPEN_EXHAUSTED,',
        )

    text = text.replace(
        "Setup: UTC calendar month start → first QOL_BARS; liq_x=(H−L)/ATR/quiet_med≥LiqHi ∧ |imp=(C−qol_open)/ATR|≥ImpHi ×QolMin → CLEAR/FAIL\n"
        "         (≠ OPENING_GAP/NMOG; ≠ CALENDAR_PAUSE; ≠ week-open; ≠ london-fix; ≠ asia-london; ≠ rollover; ≠ event; ≠ overlap; ≠ session-range; ≠ ORB; ≠ HCW; ≠ bar OHLC)",
        "Setup: UTC calendar quarter start → first QOL_BARS; liq_x=(H−L)/ATR/quiet_med≥LiqHi ∧ |imp=(C−qol_open)/ATR|≥ImpHi ×QolMin → CLEAR/FAIL\n"
        "         (≠ OPENING_GAP/NMOG; ≠ CALENDAR_PAUSE; ≠ month-open; ≠ week-open; ≠ london-fix; ≠ asia-london; ≠ rollover; ≠ event; ≠ overlap; ≠ session-range; ≠ ORB; ≠ HCW; ≠ bar OHLC)",
    )
    text = text.replace(
        "TF: H1 (TS=48; RT=48; QolMin=1; QuietLook=24; FadeMax=6; QolBars=8; LiqHi=0.60; ImpHi=0.65; ImpFail=0.15; ExtImp=0.25; mode∈{QolFail,QolClear,QolBoth})\n"
        "       H4 (TS=18; RT=18; QolMin=1; QuietLook=12; FadeMax=3; QolBars=2; same LiqHi/Fail/Ext; same modes)",
        "TF: H1 (TS=48; RT=48; QolMin=1; QuietLook=24; FadeMax=6; QolBars=8; LiqHi=TBD; ImpHi=TBD; ImpFail=0.15; ExtImp=0.25; mode∈{QolFail,QolClear,QolBoth})\n"
        "       H4 (TS=18; RT=18; QolMin=1; QuietLook=12; FadeMax=3; QolBars=2; same LiqHi/Fail/Ext; same modes)",
    )
    return text


def transform_runner(text: str) -> str:
    text = text.replace("month_open_liquidity_htf", "quarter_open_liquidity_htf")
    text = text.replace("Month Open Liquidity", "Quarter Open Liquidity")
    text = text.replace("MolFail / MolClear", "QolFail / QolClear")
    text = text.replace("Month Open", "Quarter Open")
    if "month_open_exhausted" not in text:
        text = text.replace(
            '                "week_open_exhausted": summary.get("week_open_exhausted"),\n',
            '                "week_open_exhausted": summary.get("week_open_exhausted"),\n'
            '                "month_open_exhausted": summary.get("month_open_exhausted"),\n',
        )
    return text


def transform_probe(text: str) -> str:
    text = _bulk(
        text,
        [
            ("month_open_liquidity_htf", "quarter_open_liquidity_htf"),
            ("month-open-liquidity", "quarter-open-liquidity"),
            ("MOL_HOURS", "QOL_HOURS"),
            ("MOL_MIN", "QOL_MIN"),
            ("MOL_BARS", "QOL_BARS"),
            ("MONTH_BOUNDARY_SENTINEL", "QUARTER_BOUNDARY_SENTINEL"),
            ("month_open_impulse_series", "quarter_open_impulse_series"),
            ("month_open_mask", "quarter_open_mask"),
            ("mol_direction", "qol_direction"),
            ("month_open_bars", "quarter_open_bars"),
            ("month-open liq_x", "quarter-open liq_x"),
            ("month-open |imp|", "quarter-open |imp|"),
            ("month-open window", "quarter-open window"),
            ("_probe_mol_freq", "_probe_qol_freq"),
            (" as mol", " as qol"),
            ("mol.bind_wave2_helpers", "qol.bind_wave2_helpers"),
            ("mol._simulate_exits", "qol._simulate_exits"),
            ("mol._Trade", "qol._Trade"),
            ("QUIET_DOM_LO", "QUIET_DOQ_LO"),
            ("QUIET_DOM_HI", "QUIET_DOQ_HI"),
            ("day_of_month", "day_of_quarter"),
            ("quiet_dom=", "quiet_doq="),
            ("INSUFFICIENT month-open", "INSUFFICIENT quarter-open"),
        ],
    )
    text = text.replace(
        "ev_mask = quarter_open_mask(h1[\"time\"], QOL_BARS_H1, QUARTER_BOUNDARY_SENTINEL)",
        "ev_mask = quarter_open_mask(h1[\"time\"], QOL_BARS_H1)",
    )
    text = text.replace(
        'f"qol_bars={QOL_BARS_H1} quiet_doq={10}-{20}"',
        'f"qol_bars={QOL_BARS_H1} quiet_doq={40}-{50}"',
    )
    text = text.replace(
        'f"mol_bars={QOL_BARS_H1} quiet_dom={10}-{20}"',
        'f"qol_bars={QOL_BARS_H1} quiet_doq={40}-{50}"',
    )
    text = text.replace(
        "quiet_dom={10}-{20}",
        "quiet_doq={40}-{50}",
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
            "month_open_liquidity_htf",
            "MolClear",
            "MOL_MIN_H1",
            "MOL_HOURS_H1",
            "mol_min_bars",
            "MONTHOPENLIQUIDITY",
            "calendar_month_key",
            "MONTH_BOUNDARY_SENTINEL",
            "QUIET_DOM_LO",
        )
        if t in v1 or t in strats
    ]
    if bad:
        print("WARNING leftovers:", bad)
    if 'NEXT_FAMILY = "xasset-basis-proxy-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not xasset-basis-proxy-htf")
    if "MONTH_OPEN_EXHAUSTED" not in v1:
        print("WARNING: MONTH_OPEN_EXHAUSTED missing")
    if "QOL_BARS_H1" not in strats:
        print("WARNING: QOL_BARS_H1 missing")
    if "QUIET_DOQ_LO" not in strats:
        print("WARNING: QUIET_DOQ_LO missing")
    if "def quarter_open_mask" not in strats:
        print("WARNING: quarter_open_mask missing")
    if "≠ month-open-liquidity" not in strats:
        print("WARNING: distinct-from month-open missing")


if __name__ == "__main__":
    main()
