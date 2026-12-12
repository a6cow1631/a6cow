"""Generate tick-volume-abs-change-peak-trough-separation-htf from sealed time-centroid.

Sign(window close displacement) × absolute index gap between the largest
and the smallest look-window absolute tick-volume change, divided by
length minus one. Uses first differences of tick volume, not the volume
level. Not peak-lag, not trough-lag, not time-centroid, and not
early-share. Higher differences stay closed.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_time_centroid_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_time_centroid_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_time_centroid_htf_v1.py",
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
    "TVACTCHTF": "@@XXTVACTCHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvactc_z_level", "compute_tvacpts_z_level"),
    (
        "assert_tick_volume_abs_change_time_centroid_htf_geometry",
        "assert_tick_volume_abs_change_peak_trough_separation_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_time_centroid_htf_runners",
        "register_tick_volume_abs_change_peak_trough_separation_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_time_centroid_htf",
        "strat_tick_volume_abs_change_peak_trough_separation_htf",
    ),
    ("is_tvactc_arm", "is_tvacpts_arm"),
    (
        "tick_volume_abs_change_time_centroid_htf",
        "tick_volume_abs_change_peak_trough_separation_htf",
    ),
    (
        "tick-volume-abs-change-time-centroid-htf",
        "tick-volume-abs-change-peak-trough-separation-htf",
    ),
    (
        "tick-volume-abs-change-time-centroid",
        "tick-volume-abs-change-peak-trough-separation",
    ),
    ("abs-change-time-centroid", "abs-change-peak-trough-separation"),
    ("abs-change time-centroid", "abs-change peak-trough-separation"),
    (
        "Tick-Volume-Abs-Change-Time-Centroid",
        "Tick-Volume-Abs-Change-Peak-Trough-Separation",
    ),
    ("@@XXTVACTCHTF@@", "TVACPTSHTF"),
    ("TvactcFail", "TvacptsFail"),
    ("TvactcClear", "TvacptsClear"),
    ("Tvactc@@XXBTH@@", "Tvacpts@@XXBTH@@"),
    ("TvactcMin", "TvacptsMin"),
    ("Tvactc", "Tvacpts"),
    ("tvactc_z", "tvacpts_z"),
    ("tvactc_level", "tvacpts_level"),
    ("tvactc_floor", "tvacpts_floor"),
    ("TVACTC_FLOOR", "TVACPTS_FLOOR"),
    ("TVACTC_MIN", "TVACPTS_MIN"),
    ("tvactc_min", "tvacpts_min"),
    ("TVACTC_EPS", "TVACPTS_EPS"),
    ("tvactc_eps", "tvacpts_eps"),
    ("TF_TVACTC", "TF_TVACPTS"),
    ("_TVACTC", "_TVACPTS"),
    ("TVACTC", "TVACPTS"),
    ("time-centroid", "peak-trough-separation"),
    ("Time-Centroid", "Peak-Trough-Separation"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACTCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

NEXT = "tick-volume-abs-change-peak-trough-order-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-early-share-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-early-share-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-early-share-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-trough-order-htf",
)
if "TICK_VOLUME_ABS_CHANGE_TIME_CENTROID_ZERO_FAMILY_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_TIME_CENTROID_ZERO_FAMILY_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacpts_z_level\(.*?\n    return tvacpts_z, tvacpts_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacpts_z_level(
    bars: np.ndarray,
    look: int,
    tvacpts_eps: float = TVACPTS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-peak-trough-separation: sign(window close
    displacement) × absolute index gap between the largest and the
    smallest look-window absolute tick-volume change, divided by
    length minus one.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Peak-lag is the peak index alone.
    Trough-lag is the trough index alone. This gap is neither lag.

    tvacpts_z=z(signed abs-change-peak-trough-separation);
    level=mean(abs-change-peak-trough-separation).
    Not peak-lag, not trough-lag, not the sealed mass-weighted mean index,
    and not the held earlier-half share.
    Not a higher difference of the absolute-change series. Not a run.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    _ = float(tvacpts_eps)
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
        if len(vals) < 3:
            continue
        peak = int(np.argmax(vals))
        trough = int(np.argmin(vals))
        share = abs(float(peak - trough)) / float(len(vals) - 1)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvacpts_z = rolling_zscore(signed, look)
    tvacpts_level = rolling_mean(level_raw, look)
    return tvacpts_z, tvacpts_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-peak-trough-separation: sign(window close
    displacement) × absolute index gap between the largest and the
    smallest look-window absolute tick-volume change, divided by
    length minus one. Change series = first difference of tick
    volume, not the volume level. Sealed #1142 is the peak index.
    Sealed #1143 is the trough index.
  - Arm |tvacpts_z|≥Z_HI ∧ level≥TVACPTS_FLOOR → Clear/Fail/Both.
  - Not peak-lag, not trough-lag, not the sealed mass-weighted mean
    index, and not the held earlier-half share. Not a higher difference of this absolute-change
    series. Higher differences stay closed under the locked H1 look.
    Not a run or sign-run. Size-skew, kurtosis, and other higher
    moments stay closed.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × mass-weighted mean index of look-window absolute tick-volume changes, divided by length minus one",
    "Signal: sign(window close displacement) × absolute index gap between the largest and the smallest look-window absolute tick-volume change, divided by length minus one",
)

s = s.replace(
    "TVACPTS_FLOOR = 0.50  # mean tick-volume abs-change-peak-trough-separation floor; near EURUSD median ~0.499",
    "TVACPTS_FLOOR = 0.39  # mean tick-volume abs-change-peak-trough-separation floor; near EURUSD median ~0.394",
)
s = s.replace(
    "if abs(TVACPTS_FLOOR - 0.50) > 1e-12:",
    "if abs(TVACPTS_FLOOR - 0.39) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacpts_floor must stay locked at 0.50")',
    'raise RuntimeError("tvacpts_floor must stay locked at 0.39")',
)
s = s.replace(
    "if not is_tvacpts_arm(2.0, 0.58, 1.5, 0.50):",
    "if not is_tvacpts_arm(2.0, 0.58, 1.5, 0.39):",
)
s = s.replace(
    "if is_tvacpts_arm(2.0, 0.35, 1.5, 0.50):",
    "if is_tvacpts_arm(2.0, 0.35, 1.5, 0.39):",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACTC",
        "tvactc",
        "Tvactc",
        "time-centroid",
        "Time-Centroid",
        "early-share",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_TIME_CENTROID_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("time-centroid flag missing")
if "TICK_VOLUME_ABS_CHANGE_TWENTIETH_DIFF_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("twentieth-diff prescreen flag missing")
if abs(0.39 - 0.39) > 0:
    raise SystemExit("floor")
if "TVACPTS_FLOOR = 0.39" not in s:
    raise SystemExit("floor comment missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_separation_htf_strats_v1.py"
).write_text(s, encoding="utf-8")
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_separation_htf_v1.py"
).write_text(v, encoding="utf-8")
(
    ROOT
    / "lib/a6research/scripts/run_tick_volume_abs_change_peak_trough_separation_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacpts files")
