"""Generate tick-volume-abs-change-time-centroid-htf from sealed median-time.

Sign(window close displacement) × mass-weighted mean index of look-window
absolute tick-volume changes, divided by length minus one.
Uses first differences of tick volume, not the volume level.
Not sealed median-time or late-share. Higher differences stay closed.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_median_time_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_median_time_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_median_time_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
s, v, r = texts

protected = {
    "PRESCREEN": "@@XXPSN@@",
    "DISPLACEMENT": "@@XXDISP@@",
    "INDUCEMENT": "@@XXIND@@",
    "FAMILY": "@@XXFAM@@",
    "RESEARCH": "@@XXRES@@",
    "MEANREV": "@@XXMRV@@",
    "TVACMTHTF": "@@XXTVACMTHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacmt_z_level", "compute_tvactc_z_level"),
    (
        "assert_tick_volume_abs_change_median_time_htf_geometry",
        "assert_tick_volume_abs_change_time_centroid_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_median_time_htf_runners",
        "register_tick_volume_abs_change_time_centroid_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_median_time_htf",
        "strat_tick_volume_abs_change_time_centroid_htf",
    ),
    ("is_tvacmt_arm", "is_tvactc_arm"),
    (
        "tick_volume_abs_change_median_time_htf",
        "tick_volume_abs_change_time_centroid_htf",
    ),
    (
        "tick-volume-abs-change-median-time-htf",
        "tick-volume-abs-change-time-centroid-htf",
    ),
    (
        "tick-volume-abs-change-median-time",
        "tick-volume-abs-change-time-centroid",
    ),
    ("abs-change-median-time", "abs-change-time-centroid"),
    ("abs-change median-time", "abs-change time-centroid"),
    (
        "Tick-Volume-Abs-Change-Median-Time",
        "Tick-Volume-Abs-Change-Time-Centroid",
    ),
    ("@@XXTVACMTHTF@@", "TVACTCHTF"),
    ("TvacmtFail", "TvactcFail"),
    ("TvacmtClear", "TvactcClear"),
    ("Tvacmt@@XXBTH@@", "Tvactc@@XXBTH@@"),
    ("TvacmtMin", "TvactcMin"),
    ("Tvacmt", "Tvactc"),
    ("tvacmt_z", "tvactc_z"),
    ("tvacmt_level", "tvactc_level"),
    ("tvacmt_floor", "tvactc_floor"),
    ("TVACMT_FLOOR", "TVACTC_FLOOR"),
    ("TVACMT_MIN", "TVACTC_MIN"),
    ("tvacmt_min", "tvactc_min"),
    ("TVACMT_EPS", "TVACTC_EPS"),
    ("tvacmt_eps", "tvactc_eps"),
    ("TF_TVACMT", "TF_TVACTC"),
    ("_TVACMT", "_TVACTC"),
    ("TVACMT", "TVACTC"),
    ("median-time", "time-centroid"),
    ("Median-Time", "Time-Centroid"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACMTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

NEXT = "tick-volume-abs-change-early-share-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-accel-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-accel-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-accel-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-early-share-htf",
)
if "TICK_VOLUME_ABS_CHANGE_TWENTIETH_DIFF_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_TWENTIETH_DIFF_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvactc_z_level\(.*?\n    return tvactc_z, tvactc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvactc_z_level(
    bars: np.ndarray,
    look: int,
    tvactc_eps: float = TVACTC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-time-centroid: sign(window close displacement) ×
    mass-weighted mean index of look-window absolute tick-volume changes,
    divided by length minus one.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Time centroid is that mass-weighted mean index.
    Sealed #1146 is the half-mass index of the same absolute changes.
    Sealed #1144 is the later-half share of the same absolute changes.

    tvactc_z=z(signed abs-change-time-centroid); level=mean(abs-change-time-centroid).
    Not a higher difference of the absolute-change series. Not a run.
    Not sealed #1146 or #1144.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    eps = float(tvactc_eps)
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        vals = []
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if np.isfinite(a) and np.isfinite(b):
                vals.append(abs(float(b) - float(a)))
        if len(vals) < 4:
            continue
        total = float(np.sum(vals))
        if total <= eps:
            continue
        idx = np.arange(len(vals), dtype=np.float64)
        share = float(np.dot(idx, np.asarray(vals, dtype=np.float64))) / total / float(len(vals) - 1)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvactc_z = rolling_zscore(signed, look)
    tvactc_level = rolling_mean(level_raw, look)
    return tvactc_z, tvactc_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-time-centroid: sign(window close displacement)
    × mass-weighted mean index of look-window absolute tick-volume
    changes, divided by length minus one. Change series = first
    difference of tick volume, not the volume level. Sealed #1146 is
    the half-mass index. Sealed #1144 is the later-half share.
  - Arm |tvactc_z|≥Z_HI ∧ level≥TVACTC_FLOOR → Clear/Fail/Both.
  - Not a higher difference of this absolute-change series. Higher
    differences stay closed under the locked H1 look. Not a run or
    sign-run. Not sealed #1146, #1144, #1143, #1142, or #1141.
    Size-skew, kurtosis, and other higher moments stay closed.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × first index where cumulative look-window absolute tick-volume change mass reaches half the window sum, divided by length minus one",
    "Signal: sign(window close displacement) × mass-weighted mean index of look-window absolute tick-volume changes, divided by length minus one",
)
v = v.replace(
    "Setup: |tvactc_z|≥Z_HI ∧ mean tick-volume abs-change-time-centroid≥TVACTC_FLOOR ×TvactcMin → Clear/Fail/Both",
    "Setup: |tvactc_z|≥Z_HI ∧ mean tick-volume abs-change-time-centroid≥TVACTC_FLOOR ×TvactcMin → Clear/Fail/Both",
)

s = s.replace(
    '"""Tick-volume-abs-change-time-centroid Clear/Fail."""',
    '"""Tick-volume-abs-change-time-centroid Clear/Fail."""',
)
s = s.replace(
    "TVACTC_FLOOR = 0.50  # mean tick-volume abs-change-time-centroid floor; near EURUSD median ~0.498",
    "TVACTC_FLOOR = 0.50  # mean tick-volume abs-change-time-centroid floor; near EURUSD median ~0.499",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACMT",
        "tvacmt",
        "Tvacmt",
        "median-time",
        "Median-Time",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_TWENTIETH_DIFF_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("twentieth-diff prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_LATE_SHARE_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("late-share prescreen flag missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_time_centroid_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_time_centroid_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_time_centroid_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvactc files")
