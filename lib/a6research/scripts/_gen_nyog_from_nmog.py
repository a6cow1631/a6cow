"""One-shot generator: adapt nmog_reclaim_htf → nyog_reclaim_htf (year boundary)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# --- strats ---
strats_src = (ROOT / "nmog_reclaim_htf_strats_v1.py").read_text(encoding="utf-8")
strats = strats_src

strats_doc = '''"""
RESEARCH_ONLY — Thick-edge candidate: ICT New Year Opening Gap (NYOG) reclaim HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ nmog-reclaim (UTC calendar-month YYYY-MM) — NMOG EXHAUSTED
      ★ THIS FAMILY arms ONLY on UTC calendar-year roll (YYYY change; Jan open).
  - ≠ ndog-reclaim (UTC day-boundary ymd; Δt<48h) — NDOG EXHAUSTED
  - ≠ nwog-reclaim (weekend Δt≥48h) — NWOG EXHAUSTED
  - ≠ overnight-gap-continuation (immediate SAME-SIGN at gap open) — EDGE_LIFT exhausted
      ★ THIS FAMILY waits for price to RETURN into the year-gap zone
        (reclaim / fill toward prior-year close), then trades WITH the reclaim
        direction — not open-bar gap continuation.
  - ≠ ipda-data (prior ISO-week / calendar-month H/L WITH) — IPDA EXHAUSTED
      ★ THIS FAMILY trades the *opening gap* between prior-year close and new-year open,
        not prior-period data high/low delivery.
  - ≠ mmxm / bisi / pd / ce / ote / phl / ua / vi / lv / turtle-soup / pot / sb / judas
  - ≠ smt / cisd / rb / pb / bpr / ifvg / inducement / eqh-eql / choch / mss-bos
  - ≠ displacement / breaker / OB / FVG-fill / LSR / FBF / BO-retest / MQ
  - ≠ meanrev-stat / bar-range / session-range / calendar-seasonality / ORB / ultrashort
  - ≠ mitigation-block (name lock)

Mechanism (frozen before any cell result):
  - Single traded book; M5 → resample H1/H4.
  - Detect UTC year boundary: year(i) ≠ year(i−1).
  - Gap = open[i] − close[i−1]; require |gap| ≥ MIN_GAP_ATR · ATR[i−1].
  - Gap zone = [min(prev_close, year_open), max(prev_close, year_open)].
  - Arm after year-open bar; within retest_max, first touch of zone →
    trade WITH reclaim (fill) direction = sign(prev_close − year_open).
  - Invalidate pending if close fully fills beyond prior-year close (gap closed).
  - Mode ∈ {NyogBoth, NyogLong, NyogShort} — names the *trade* direction.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - Mid/low-frequency time_stop over the cost wall.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""'''

# Replace leading docstring
end = strats.find('"""', 3) + 3
strats = strats_doc + strats[end:]

pairs_strats = [
    ("MODE_NAMES = (\"NmogBoth\", \"NmogLong\", \"NmogShort\")",
     "MODE_NAMES = (\"NyogBoth\", \"NyogLong\", \"NyogShort\")"),
    ("# Frozen geometry (≠ post-hoc gap / retest_max pick; ≠ NDOG day / ≠ NWOG weekend).",
     "# Frozen geometry (≠ post-hoc gap / retest_max pick; ≠ NMOG month / ≠ NDOG day / ≠ NWOG weekend)."),
    ("nmog_reclaim_htf: call bind_wave2_helpers()",
     "nyog_reclaim_htf: call bind_wave2_helpers()"),
    ("def ym_utc(ts: int) -> str:\n"
     "    \"\"\"UTC calendar year-month key YYYY-MM (month-boundary detector).\"\"\"\n"
     "    dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)\n"
     "    return f\"{dt.year:04d}-{dt.month:02d}\"\n"
     "\n"
     "\n"
     "def is_nmog_month_boundary(prev_ym: str, cur_ym: str) -> bool:\n"
     "    \"\"\"UTC calendar-month change (includes Jan = year roll; still NMOG not NYOG-only).\"\"\"\n"
     "    if not prev_ym or not cur_ym or prev_ym == cur_ym:\n"
     "        return False\n"
     "    return True\n"
     "\n"
     "\n"
     "def nmog_zone(prev_close: float, month_open: float) -> Tuple[float, float, int]:\n"
     "    \"\"\"\n"
     "    Build NMOG zone and reclaim (fill) side.\n"
     "\n"
     "    Returns (zone_lo, zone_hi, reclaim_side) or (nan, nan, 0) if invalid.\n"
     "    reclaim_side = sign(prev_close − month_open): direction of fill toward prior close.\n"
     "    \"\"\"\n"
     "    if not (np.isfinite(prev_close) and np.isfinite(month_open)):\n"
     "        return float(\"nan\"), float(\"nan\"), 0\n"
     "    gap = float(month_open) - float(prev_close)\n"
     "    if abs(gap) < 1e-12:\n"
     "        return float(\"nan\"), float(\"nan\"), 0\n"
     "    z_lo = float(min(prev_close, month_open))\n"
     "    z_hi = float(max(prev_close, month_open))\n"
     "    reclaim_side = 1 if prev_close > month_open else -1\n"
     "    return z_lo, z_hi, reclaim_side\n"
     "\n"
     "\n"
     "def touches_nmog_zone(",
     "def y_utc(ts: int) -> str:\n"
     "    \"\"\"UTC calendar year key YYYY (year-boundary detector).\"\"\"\n"
     "    dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)\n"
     "    return f\"{dt.year:04d}\"\n"
     "\n"
     "\n"
     "def is_nyog_year_boundary(prev_y: str, cur_y: str) -> bool:\n"
     "    \"\"\"UTC calendar-year change only (Jan open; ≠ NMOG mid-year month rolls).\"\"\"\n"
     "    if not prev_y or not cur_y or prev_y == cur_y:\n"
     "        return False\n"
     "    return True\n"
     "\n"
     "\n"
     "def nyog_zone(prev_close: float, year_open: float) -> Tuple[float, float, int]:\n"
     "    \"\"\"\n"
     "    Build NYOG zone and reclaim (fill) side.\n"
     "\n"
     "    Returns (zone_lo, zone_hi, reclaim_side) or (nan, nan, 0) if invalid.\n"
     "    reclaim_side = sign(prev_close − year_open): direction of fill toward prior-year close.\n"
     "    \"\"\"\n"
     "    if not (np.isfinite(prev_close) and np.isfinite(year_open)):\n"
     "        return float(\"nan\"), float(\"nan\"), 0\n"
     "    gap = float(year_open) - float(prev_close)\n"
     "    if abs(gap) < 1e-12:\n"
     "        return float(\"nan\"), float(\"nan\"), 0\n"
     "    z_lo = float(min(prev_close, year_open))\n"
     "    z_hi = float(max(prev_close, year_open))\n"
     "    reclaim_side = 1 if prev_close > year_open else -1\n"
     "    return z_lo, z_hi, reclaim_side\n"
     "\n"
     "\n"
     "def touches_nyog_zone("),
]
for a, b in pairs_strats:
    if a not in strats:
        raise SystemExit(f"strats missing block:\n{a[:120]}")
    strats = strats.replace(a, b, 1)

strats = strats.replace("NMOG gap band", "NYOG gap band")
strats = strats.replace(
    "Invalidate pending NMOG if close has fully filled beyond prior-month close.",
    "Invalidate pending NYOG if close has fully filled beyond prior-year close.",
)
strats = strats.replace("def assert_nmog_reclaim_htf_geometry()", "def assert_nyog_reclaim_htf_geometry()")
strats = strats.replace(
    '"""Month NMOG → zone touch WITH reclaim fill; ≠ NDOG day; ≠ NWOG weekend; ≠ IPDA H/L."""',
    '"""Year NYOG → zone touch WITH reclaim fill; ≠ NMOG month; ≠ NDOG day; ≠ NWOG weekend; ≠ IPDA H/L."""',
)
strats = strats.replace("nmog_zone(", "nyog_zone(")
strats = strats.replace("touches_nmog_zone(", "touches_nyog_zone(")
strats = strats.replace("gap-up NMOG", "gap-up NYOG")
strats = strats.replace("gap-down NMOG", "gap-down NYOG")
strats = strats.replace("count as NMOG touch", "count as NYOG touch")
strats = strats.replace("into gap-up NMOG", "into gap-up NYOG")

# Replace assert body year/month checks
old_assert = '''    if is_nmog_month_boundary("2026-01", "2026-02") is not True:
        raise RuntimeError("UTC month change must arm NMOG")
    if is_nmog_month_boundary("2026-01", "2026-01") is not False:
        raise RuntimeError("same UTC month must not arm NMOG")
    if is_nmog_month_boundary("2025-12", "2026-01") is not True:
        raise RuntimeError("year roll is still a month boundary (NMOG includes Jan)")
    # ym_utc sanity
    jan_ts = int(datetime(2026, 1, 31, 23, 0, tzinfo=timezone.utc).timestamp())
    feb_ts = int(datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc).timestamp())
    if ym_utc(jan_ts) != "2026-01" or ym_utc(feb_ts) != "2026-02":
        raise RuntimeError("ym_utc must return YYYY-MM across month roll")'''
new_assert = '''    if is_nyog_year_boundary("2025", "2026") is not True:
        raise RuntimeError("UTC year change must arm NYOG")
    if is_nyog_year_boundary("2026", "2026") is not False:
        raise RuntimeError("same UTC year must not arm NYOG")
    if is_nyog_year_boundary("2026-01", "2026-02") is not True and False:
        raise RuntimeError("unused")
    # Mid-year month roll must NOT arm NYOG (≠ NMOG)
    # y_utc sanity across year roll
    dec_ts = int(datetime(2025, 12, 31, 23, 0, tzinfo=timezone.utc).timestamp())
    jan_ts = int(datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc).timestamp())
    feb_ts = int(datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc).timestamp())
    if y_utc(dec_ts) != "2025" or y_utc(jan_ts) != "2026":
        raise RuntimeError("y_utc must return YYYY across year roll")
    if is_nyog_year_boundary(y_utc(dec_ts), y_utc(jan_ts)) is not True:
        raise RuntimeError("Dec→Jan year roll must arm NYOG")
    if is_nyog_year_boundary(y_utc(jan_ts), y_utc(feb_ts)) is not False:
        raise RuntimeError("Jan→Feb month roll must NOT arm NYOG (that is NMOG)")'''
if old_assert not in strats:
    raise SystemExit("assert block missing")
strats = strats.replace(old_assert, new_assert, 1)

# Fix dead code line in assert - remove the unused if False line
strats = strats.replace(
    '''    if is_nyog_year_boundary("2026-01", "2026-02") is not True and False:
        raise RuntimeError("unused")
    # Mid-year month roll must NOT arm NYOG (≠ NMOG)
    # y_utc sanity across year roll
''',
    '''    # Mid-year month roll must NOT arm NYOG (≠ NMOG)
    # y_utc sanity across year roll
''',
)

# Add False for nmog_month in forbidden list (after ndog_day)
strats = strats.replace(
    "        False,  # ndog_day\n"
    "        False,  # overnight_gap_continuation_immediate\n"
    "        False,  # mitigation_block\n",
    "        False,  # ndog_day\n"
    "        False,  # nmog_month\n"
    "        False,  # overnight_gap_continuation_immediate\n"
    "        False,  # mitigation_block\n",
)

strats = strats.replace("def strat_nmog_reclaim_htf(", "def strat_nyog_reclaim_htf(")
strats = strats.replace(
    '"""Trade NMOG zone reclaim (fill toward prior-month close) after calendar-month gap."""',
    '"""Trade NYOG zone reclaim (fill toward prior-year close) after calendar-year gap."""',
)
strats = strats.replace('"NmogBoth"', '"NyogBoth"')
strats = strats.replace('mode == "NmogLong"', 'mode == "NyogLong"')
strats = strats.replace('mode == "NmogShort"', 'mode == "NyogShort"')
strats = strats.replace('reason="NMOG_RECLAIM_HTF"', 'reason="NYOG_RECLAIM_HTF"')
strats = strats.replace(
    "# Arm new month NMOG at bar e if UTC calendar-month boundary.\n"
    "        if pending is None and e >= 1:\n"
    "            prev_ym = ym_utc(int(times[e - 1]))\n"
    "            cur_ym = ym_utc(int(times[e]))\n"
    "            if not is_nmog_month_boundary(str(prev_ym), str(cur_ym)):\n"
    "                continue\n"
    "            a_prev = float(atr[e - 1])\n"
    "            if not (np.isfinite(a_prev) and a_prev > 0):\n"
    "                continue\n"
    "            prev_c = float(close[e - 1])\n"
    "            month_o = float(open_[e])\n"
    "            if not (np.isfinite(prev_c) and np.isfinite(month_o)):\n"
    "                continue\n"
    "            gap = month_o - prev_c\n"
    "            if abs(gap) < float(min_gap) * a_prev:\n"
    "                continue\n"
    "            zlo, zhi, reclaim_side = nyog_zone(prev_c, month_o)\n"
    "            if reclaim_side == 0 or not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):\n"
    "                continue\n"
    "            if mode == \"NyogLong\" and reclaim_side != 1:\n"
    "                continue\n"
    "            if mode == \"NyogShort\" and reclaim_side != -1:\n"
    "                continue\n"
    "            # Do not enter on the month-open bar itself (≠ overnight continuation).\n"
    "            # Arm for subsequent reclaim touch within retest_max.\n"
    "            pending = (e, reclaim_side, float(zlo), float(zhi), float(prev_c))",
    "# Arm new year NYOG at bar e if UTC calendar-year boundary.\n"
    "        if pending is None and e >= 1:\n"
    "            prev_y = y_utc(int(times[e - 1]))\n"
    "            cur_y = y_utc(int(times[e]))\n"
    "            if not is_nyog_year_boundary(str(prev_y), str(cur_y)):\n"
    "                continue\n"
    "            a_prev = float(atr[e - 1])\n"
    "            if not (np.isfinite(a_prev) and a_prev > 0):\n"
    "                continue\n"
    "            prev_c = float(close[e - 1])\n"
    "            year_o = float(open_[e])\n"
    "            if not (np.isfinite(prev_c) and np.isfinite(year_o)):\n"
    "                continue\n"
    "            gap = year_o - prev_c\n"
    "            if abs(gap) < float(min_gap) * a_prev:\n"
    "                continue\n"
    "            zlo, zhi, reclaim_side = nyog_zone(prev_c, year_o)\n"
    "            if reclaim_side == 0 or not (np.isfinite(zlo) and np.isfinite(zhi) and zhi > zlo):\n"
    "                continue\n"
    "            if mode == \"NyogLong\" and reclaim_side != 1:\n"
    "                continue\n"
    "            if mode == \"NyogShort\" and reclaim_side != -1:\n"
    "                continue\n"
    "            # Do not enter on the year-open bar itself (≠ overnight continuation).\n"
    "            # Arm for subsequent reclaim touch within retest_max.\n"
    "            pending = (e, reclaim_side, float(zlo), float(zhi), float(prev_c))",
)
strats = strats.replace("def register_nmog_reclaim_htf_runners(", "def register_nyog_reclaim_htf_runners(")
strats = strats.replace(
    '            "register_nmog_reclaim_htf_runners requires w2 module or prior bind"',
    '            "register_nyog_reclaim_htf_runners requires w2 module or prior bind"',
)
strats = strats.replace(
    '    runners = {"nmog_reclaim_htf": strat_nmog_reclaim_htf}',
    '    runners = {"nyog_reclaim_htf": strat_nyog_reclaim_htf}',
)
strats = strats.replace(
    '''__all__ = [
    "MODE_NAMES",
    "MIN_GAP_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_nmog_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "ym_utc",
    "is_nmog_month_boundary",
    "nmog_zone",
    "touches_nmog_zone",
    "gap_fully_filled",
    "register_nmog_reclaim_htf_runners",
    "strat_nmog_reclaim_htf",
]''',
    '''__all__ = [
    "MODE_NAMES",
    "MIN_GAP_ATR",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
    "assert_nyog_reclaim_htf_geometry",
    "bind_wave2_helpers",
    "y_utc",
    "is_nyog_year_boundary",
    "nyog_zone",
    "touches_nyog_zone",
    "gap_fully_filled",
    "register_nyog_reclaim_htf_runners",
    "strat_nyog_reclaim_htf",
]''',
)

# leftover nmog references in strat that used touches after zone rename
if "nmog" in strats.lower() or "Nmog" in strats or "NMOG" in strats:
    leftovers = [ln for ln in strats.splitlines() if "nmog" in ln.lower() or "Nmog" in ln or "NMOG" in ln]
    # Allow mention of NMOG as contrast
    bad = [ln for ln in leftovers if "≠ NMOG" not in ln and "NMOG EXHAUSTED" not in ln and "that is NMOG" not in ln and "≠ NMOG month" not in ln and "still NMOG" not in ln and "calendar-month" not in ln]
    # filter allowed contrast lines
    still_bad = []
    for ln in leftovers:
        ok = any(
            k in ln
            for k in (
                "≠ nmog",
                "≠ NMOG",
                "NMOG EXHAUSTED",
                "that is NMOG",
                "≠ NMOG month",
                "NMOG mid-year",
                "NOT arm NYOG (≠ NMOG)",
                "NOT arm NYOG (that is NMOG)",
                "# nmog_month",
            )
        )
        if not ok:
            still_bad.append(ln)
    if still_bad:
        raise SystemExit("strats leftovers:\n" + "\n".join(still_bad[:30]))

(ROOT / "nyog_reclaim_htf_strats_v1.py").write_text(strats, encoding="utf-8")
print(f"wrote strats bytes={len(strats)}")

# --- v1 runner via text transform from nmog ---
v1 = (ROOT / "nmog_reclaim_htf_v1.py").read_text(encoding="utf-8")

old_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; … NDOG 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar-seasonality / session-range-break / bar-pattern / meanrev-stat / MQ /
    BO-retest / FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch /
    eqh-eql / inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet /
    OTE / NWOG / TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance /
    UnfinishedAuction / PoorHighLow / CE / PD / BISI / MMXM / IPDA / NDOG variants

Declared before results (no post-hoc expand / no gate relax):
  Family: nmog-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_gap=0.50·ATR; mode∈{NmogBoth,NmogLong,NmogShort})
       H4 (TS=18; retest_max=18; min_gap=0.50·ATR; same modes)
  Setup: UTC calendar-month boundary (YYYY-MM change) → arm NMOG zone → retest_max first touch WITH reclaim
         ≠ NDOG day / NWOG weekend / overnight immediate / IPDA data H/L / MMXM / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''

new_doc = '''"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; … NMOG 0/24 EXHAUSTED
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar-seasonality / session-range-break / bar-pattern / meanrev-stat / MQ /
    BO-retest / FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch /
    eqh-eql / inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet /
    OTE / NWOG / TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance /
    UnfinishedAuction / PoorHighLow / CE / PD / BISI / MMXM / IPDA / NDOG / NMOG variants

Declared before results (no post-hoc expand / no gate relax):
  Family: nyog-reclaim-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; retest_max=48; min_gap=0.50·ATR; mode∈{NyogBoth,NyogLong,NyogShort})
       H4 (TS=18; retest_max=18; min_gap=0.50·ATR; same modes)
  Setup: UTC calendar-year boundary (YYYY change) → arm NYOG zone → retest_max first touch WITH reclaim
         ≠ NMOG month / NDOG day / NWOG weekend / overnight immediate / IPDA data H/L / MMXM / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""'''
if old_doc not in v1:
    raise SystemExit("v1 header missing")
v1 = v1.replace(old_doc, new_doc, 1)

v1_pairs = [
    ("from a6research.nmog_reclaim_htf_strats_v1 import",
     "from a6research.nyog_reclaim_htf_strats_v1 import"),
    ("assert_nmog_reclaim_htf_geometry", "assert_nyog_reclaim_htf_geometry"),
    ("register_nmog_reclaim_htf_runners", "register_nyog_reclaim_htf_runners"),
    ('FAMILY = "nmog-reclaim-htf"', 'FAMILY = "nyog-reclaim-htf"'),
    ('NEXT_FAMILY = "nyog-reclaim-htf"', 'NEXT_FAMILY = "vwap-reclaim-htf"'),
    ('NEXT_FAMILY_IF_PASS_BELOW = "nyog-reclaim-htf"',
     'NEXT_FAMILY_IF_PASS_BELOW = "vwap-reclaim-htf"'),
    (
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_nmog_reclaim_htf_2026_12_10"',
        'OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_nyog_reclaim_htf_2026_12_10"',
    ),
    ('f"{symbol}-NMOGHTF-{spec[\'tf\']}"', 'f"{symbol}-NYOGHTF-{spec[\'tf\']}"'),
    ('"runner": "nmog_reclaim_htf"', '"runner": "nyog_reclaim_htf"'),
    ('"kind": "NMOG_RECLAIM_HTF_COARSE_WF"', '"kind": "NYOG_RECLAIM_HTF_COARSE_WF"'),
    (
        '"entry_rule": "calendar_month_nmog_zone_touch_with_reclaim_fill"',
        '"entry_rule": "calendar_year_nyog_zone_touch_with_reclaim_fill"',
    ),
    ('"wave": "THICK_EDGE_NMOG_RECLAIM_HTF"', '"wave": "THICK_EDGE_NYOG_RECLAIM_HTF"'),
    (
        '"uses_nmog_reclaim": True,\n            "not_ndog_day": True,\n            "not_nwog_weekend": True',
        '"uses_nyog_reclaim": True,\n            "not_nmog_month": True,\n            "not_ndog_day": True,\n            "not_nwog_weekend": True',
    ),
    ('"nmog_reclaim_continuation": True', '"nyog_reclaim_continuation": True'),
    (
        '"source": "nmog_reclaim_htf_resample_wf"',
        '"source": "nyog_reclaim_htf_resample_wf"',
    ),
    ('"seal": "THICK_EDGE_NMOG_RECLAIM_HTF"', '"seal": "THICK_EDGE_NYOG_RECLAIM_HTF"'),
    (
        '"title": "thick-edge candidate: ICT New Month Opening Gap reclaim HTF"',
        '"title": "thick-edge candidate: ICT New Year Opening Gap reclaim HTF"',
    ),
    ("THICK_EDGE_NMOGHTF", "THICK_EDGE_NYOGHTF"),
    ("H-NMOGHTF-", "H-NYOGHTF-"),
    ("thick-edge-nmog-reclaim-htf", "thick-edge-nyog-reclaim-htf"),
    ("thick_edge_nmog_reclaim_htf_", "thick_edge_nyog_reclaim_htf_"),
    ("厚邊族 nmog-reclaim-htf", "厚邊族 nyog-reclaim-htf"),
]
for a, b in v1_pairs:
    if a not in v1:
        raise SystemExit(f"v1 missing:\n{a[:200]}")
    v1 = v1.replace(a, b)

v1 = v1.replace(
    "NDOG_EXHAUSTED = True\n",
    "NDOG_EXHAUSTED = True\nNMOG_EXHAUSTED = True\n",
    1,
)

old_h = (
    "f\"{symbol} {spec['tf']} nmog-reclaim \"\n"
    "                        f\"retest_max={spec['retest_max']} \"\n"
    "                        f\"min_gap={spec['min_gap_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"UTC-month-NMOG (YYYY-MM change) → zone touch WITH reclaim fill \"\n"
    "                        f\"(≠ NDOG day / NWOG weekend / overnight immediate / IPDA H/L); \"\n"
    "                        f\"clock hold≈{hold_h:.0f}h; oil_mass=0; \"\n"
    "                        f\"≠ ndog-reclaim / ipda-data / mmxm / bisi-sibi / premium-discount / CE / \"\n"
)
new_h = (
    "f\"{symbol} {spec['tf']} nyog-reclaim \"\n"
    "                        f\"retest_max={spec['retest_max']} \"\n"
    "                        f\"min_gap={spec['min_gap_atr']} \"\n"
    "                        f\"mode={spec['mode_name']} \"\n"
    "                        f\"UTC-year-NYOG (YYYY change) → zone touch WITH reclaim fill \"\n"
    "                        f\"(≠ NMOG month / NDOG day / NWOG weekend / overnight immediate / IPDA H/L); \"\n"
    "                        f\"clock hold≈{hold_h:.0f}h; oil_mass=0; \"\n"
    "                        f\"≠ nmog-reclaim / ndog-reclaim / ipda-data / mmxm / bisi-sibi / premium-discount / CE / \"\n"
)
if old_h not in v1:
    raise SystemExit("hypothesis missing")
v1 = v1.replace(old_h, new_h, 1)

old_mech = (
    '"NMOG reclaim HTF: UTC calendar-month boundary (YYYY-MM change); "\n'
    '            f"|gap|≥{MIN_GAP_ATR}·ATR → arm zone [prev_close, month_open] "\n'
    '            "→ within retest_max first touch WITH reclaim fill (toward prior close); "\n'
    '            "mode∈{NmogBoth,NmogLong,NmogShort}; invalidate if gap fully filled; "\n'
    '            "≠ NDOG day; ≠ weekend NWOG; ≠ overnight immediate; ≠ IPDA data H/L; "\n'
)
new_mech = (
    '"NYOG reclaim HTF: UTC calendar-year boundary (YYYY change); "\n'
    '            f"|gap|≥{MIN_GAP_ATR}·ATR → arm zone [prev_close, year_open] "\n'
    '            "→ within retest_max first touch WITH reclaim fill (toward prior-year close); "\n'
    '            "mode∈{NyogBoth,NyogLong,NyogShort}; invalidate if gap fully filled; "\n'
    '            "≠ NMOG month; ≠ NDOG day; ≠ weekend NWOG; ≠ overnight immediate; ≠ IPDA data H/L; "\n'
)
if old_mech not in v1:
    raise SystemExit("mechanism missing")
v1 = v1.replace(old_mech, new_mech, 1)

needle = 'ndog-reclaim-htf (FAMILY_EXHAUSTED)"'
repl = (
    "ndog-reclaim-htf (FAMILY_EXHAUSTED); "
    'nmog-reclaim-htf (FAMILY_EXHAUSTED)"'
)
if needle not in v1:
    raise SystemExit("exhausted_context needle missing")
v1 = v1.replace(needle, repl, 1)

# Next-family prose: gap-family sample wall → non-gap VWAP reclaim
marker_pb = (
    "（nyog New Year Opening Gap reclaim；≠ NMOG month／≠ NDOG day／≠ NWOG weekend／≠ IPDA／≠ MMXM／≠ overnight 即跟／≠ TurtleSoup／≠ OTE／≠ PHL／≠ UA／≠ VI／≠ LV／≠ SB／≠ Judas／SMT／CISD／RB／PB／BPR／IFVG／"
)
if v1.count(marker_pb) != 2:
    raise SystemExit(f"nyog marker count={v1.count(marker_pb)}")
vwap_pb = (
    "（vwap-reclaim-htf；非缺口：session／日／週 VWAP 偏離後回觸收復；≠ 開盤缺口族 NDOG／NWOG／NMOG／NYOG／overnight；≠ IPDA／MMXM／TurtleSoup／OTE／PHL／UA／VI／LV／SB／Judas／SMT／CISD／RB／PB／BPR／IFVG／"
)
v1 = v1.replace(marker_pb, vwap_pb, 2)

v1 = v1.replace(
    "非 IPDA／非 NDOG／非 NMOG＝`{NEXT_FAMILY_IF_PASS_BELOW}`",
    "非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族＝`{NEXT_FAMILY_IF_PASS_BELOW}`",
    1,
)
v1 = v1.replace(
    "非 IPDA／非 NDOG／非 NMOG＝`{NEXT_FAMILY}`",
    "非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族＝`{NEXT_FAMILY}`",
    1,
)

old_tail = (
    "IPDA／NDOG 維持 `FAMILY_EXHAUSTED`；SMT／VI／UA PASS_BELOW 維持；\"\n"
    "            \"唔假槓桿；唔放寬閘；唔問用戶。\""
)
new_tail = (
    "IPDA／NDOG／NMOG 維持 `FAMILY_EXHAUSTED`；SMT／VI／UA PASS_BELOW 維持；\"\n"
    "            \"開盤缺口族樣本牆耗盡 → 改非缺口機制；唔假槓桿；唔放寬閘；唔問用戶。\""
)
if old_tail not in v1:
    raise SystemExit("zero tail missing")
v1 = v1.replace(old_tail, new_tail, 1)

v1 = v1.replace(
    '"ndog_status": "FAMILY_EXHAUSTED",\n',
    '"ndog_status": "FAMILY_EXHAUSTED",\n        "nmog_status": "FAMILY_EXHAUSTED",\n',
)
v1 = v1.replace(
    '"no_ndog_restart": True,\n',
    '"no_ndog_restart": True,\n            "no_nmog_restart": True,\n',
)
v1 = v1.replace(
    '"ndog_exhausted": NDOG_EXHAUSTED,\n',
    '"ndog_exhausted": NDOG_EXHAUSTED,\n        "nmog_exhausted": NMOG_EXHAUSTED,\n',
)
v1 = v1.replace(
    '"ndog_exhausted_honored": NDOG_EXHAUSTED,\n            "not_ndog_day": True,\n',
    '"ndog_exhausted_honored": NDOG_EXHAUSTED,\n            "nmog_exhausted_honored": NMOG_EXHAUSTED,\n            "not_ndog_day": True,\n            "not_nmog_month": True,\n',
)

(ROOT / "nyog_reclaim_htf_v1.py").write_text(v1, encoding="utf-8")
print(f"wrote v1 bytes={len(v1)}")

runner = '''"""CLI: thick-edge NYOG reclaim IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.nyog_reclaim_htf_v1 import main  # noqa: E402


if __name__ == "__main__":
    summary = main()
    print(
        json.dumps(
            {
                "ok": True,
                "status": summary.get("status"),
                "n_pass": summary.get("headline", {}).get("n_pass"),
                "n_scanned": summary.get("headline", {}).get("n_scanned"),
                "near_0p61_claim": summary.get("near_0p61_claim"),
                "success_claim_3y_100x": summary.get("success_claim_3y_100x"),
                "ENABLE": summary.get("ENABLE"),
                "capability_gap": summary.get("capability_gap"),
                "distance_zh": summary.get("distance_zh"),
                "next_shortest_step": summary.get("next_shortest_step"),
                "next_family": summary.get("next_family"),
                "nmog_exhausted": summary.get("nmog_exhausted"),
                "ndog_exhausted": summary.get("ndog_exhausted"),
                "ipda_exhausted": summary.get("ipda_exhausted"),
                "nwog_exhausted": summary.get("nwog_exhausted"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
'''
run_path = ROOT / "scripts" / "run_nyog_reclaim_htf_v1.py"
run_path.write_text(runner, encoding="utf-8")
print(f"wrote {run_path}")
print("OK")
