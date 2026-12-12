"""Generate tick-volume-abs-change-peak-trough-order-htf from sealed separation.

Sign(window close displacement) × signed index gap between the largest
and the smallest look-window absolute tick-volume change, divided by
length minus one. Positive when the largest absolute change occurs after
the smallest. Uses first differences of tick volume, not the volume
level. Not separation, not peak-lag, not trough-lag, and not
early-share. Higher differences stay closed.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_separation_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_separation_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_peak_trough_separation_htf_v1.py",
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
    "TVACPTSHTF": "@@XXTVACPTSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacpts_z_level", "compute_tvacpto_z_level"),
    (
        "assert_tick_volume_abs_change_peak_trough_separation_htf_geometry",
        "assert_tick_volume_abs_change_peak_trough_order_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_peak_trough_separation_htf_runners",
        "register_tick_volume_abs_change_peak_trough_order_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_peak_trough_separation_htf",
        "strat_tick_volume_abs_change_peak_trough_order_htf",
    ),
    ("is_tvacpts_arm", "is_tvacpto_arm"),
    (
        "tick_volume_abs_change_peak_trough_separation_htf",
        "tick_volume_abs_change_peak_trough_order_htf",
    ),
    (
        "tick-volume-abs-change-peak-trough-separation-htf",
        "tick-volume-abs-change-peak-trough-order-htf",
    ),
    (
        "tick-volume-abs-change-peak-trough-separation",
        "tick-volume-abs-change-peak-trough-order",
    ),
    ("abs-change-peak-trough-separation", "abs-change-peak-trough-order"),
    ("abs-change peak-trough-separation", "abs-change peak-trough-order"),
    (
        "Tick-Volume-Abs-Change-Peak-Trough-Separation",
        "Tick-Volume-Abs-Change-Peak-Trough-Order",
    ),
    ("@@XXTVACPTSHTF@@", "TVACPTOHTF"),
    ("TvacptsFail", "TvacptoFail"),
    ("TvacptsClear", "TvacptoClear"),
    ("Tvacpts@@XXBTH@@", "Tvacpto@@XXBTH@@"),
    ("TvacptsMin", "TvacptoMin"),
    ("Tvacpts", "Tvacpto"),
    ("tvacpts_z", "tvacpto_z"),
    ("tvacpts_level", "tvacpto_level"),
    ("tvacpts_floor", "tvacpto_floor"),
    ("TVACPTS_FLOOR", "TVACPTO_FLOOR"),
    ("TVACPTS_MIN", "TVACPTO_MIN"),
    ("tvacpts_min", "tvacpto_min"),
    ("TVACPTS_EPS", "TVACPTO_EPS"),
    ("tvacpts_eps", "tvacpto_eps"),
    ("TF_TVACPTS", "TF_TVACPTO"),
    ("_TVACPTS", "_TVACPTO"),
    ("TVACPTS", "TVACPTO"),
    ("peak-trough-separation", "peak-trough-order"),
    ("Peak-Trough-Separation", "Peak-Trough-Order"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACPTSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

NEXT = "tick-volume-abs-change-peak-trough-sign-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-peak-trough-order-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-peak-trough-order-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-trough-order-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-trough-sign-htf",
)
if "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_SEPARATION_ZERO_FAMILY_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_SEPARATION_ZERO_FAMILY_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacpto_z_level\(.*?\n    return tvacpto_z, tvacpto_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacpto_z_level(
    bars: np.ndarray,
    look: int,
    tvacpto_eps: float = TVACPTO_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-peak-trough-order: sign(window close
    displacement) × signed index gap between the largest and the
    smallest look-window absolute tick-volume change, divided by
    length minus one.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. The order is
    (argmax(|Δtv|) − argmin(|Δtv|)) / (len−1). Positive when the
    largest absolute change occurs after the smallest.
    Sealed separation is the absolute value of this same gap.
    Peak-lag is the peak index alone. Trough-lag is the trough
    index alone.

    tvacpto_z=z(signed abs-change-peak-trough-order);
    level=mean(abs-change-peak-trough-order).
    Not separation, not peak-lag, not trough-lag, not the sealed
    mass-weighted mean index, and not the held earlier-half share.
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
    _ = float(tvacpto_eps)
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
        share = float(peak - trough) / float(len(vals) - 1)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvacpto_z = rolling_zscore(signed, look)
    tvacpto_level = rolling_mean(level_raw, look)
    return tvacpto_z, tvacpto_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-peak-trough-order: sign(window close
    displacement) × signed index gap between the largest and the
    smallest look-window absolute tick-volume change, divided by
    length minus one. Change series = first difference of tick
    volume, not the volume level. Positive when the largest
    absolute change occurs after the smallest. Sealed separation
    is the absolute value of this same gap. Sealed #1142 is the
    peak index. Sealed #1143 is the trough index.
  - Arm |tvacpto_z|≥Z_HI ∧ level≥TVACPTO_FLOOR → Clear/Fail/Both.
  - Not separation, not peak-lag, not trough-lag, not the sealed
    mass-weighted mean index, and not the held earlier-half share.
    Not a higher difference of this absolute-change series. Higher
    differences stay closed under the locked H1 look. Not a run or
    sign-run. Size-skew, kurtosis, and other higher moments stay
    closed.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × absolute index gap between the largest and the smallest look-window absolute tick-volume change, divided by length minus one",
    "Signal: sign(window close displacement) × signed index gap between the largest and the smallest look-window absolute tick-volume change, divided by length minus one",
)

s = s.replace(
    "TVACPTO_FLOOR = 0.39  # mean tick-volume abs-change-peak-trough-order floor; near EURUSD median ~0.394",
    "TVACPTO_FLOOR = -0.01  # mean tick-volume abs-change-peak-trough-order floor; near EURUSD median ~-0.006",
)
s = s.replace(
    "if abs(TVACPTO_FLOOR - 0.39) > 1e-12:",
    "if abs(TVACPTO_FLOOR - (-0.01)) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacpto_floor must stay locked at 0.39")',
    'raise RuntimeError("tvacpto_floor must stay locked at -0.01")',
)
s = s.replace(
    "if not is_tvacpto_arm(2.0, 0.58, 1.5, 0.39):",
    "if not is_tvacpto_arm(2.0, 0.58, 1.5, -0.01):",
)
s = s.replace(
    "if is_tvacpto_arm(2.0, 0.35, 1.5, 0.39):",
    "if is_tvacpto_arm(2.0, -0.05, 1.5, -0.01):",
)
s = s.replace(
    'raise RuntimeError("tiny tvacpto_level must not arm (floor gate)")',
    'raise RuntimeError("tvacpto_level below the floor must not arm")',
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACPTS",
        "tvacpts",
        "Tvacpts",
        "peak-trough-separation",
        "Peak-Trough-Separation",
        "early-share",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_SEPARATION_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("separation flag missing")
if "TICK_VOLUME_ABS_CHANGE_TIME_CENTROID_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("time-centroid flag missing")
if "TVACPTO_FLOOR = -0.01" not in s:
    raise SystemExit("floor comment missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_order_htf_strats_v1.py"
).write_text(s, encoding="utf-8")
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_order_htf_v1.py"
).write_text(v, encoding="utf-8")
(
    ROOT
    / "lib/a6research/scripts/run_tick_volume_abs_change_peak_trough_order_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacpto files")
