"""Generate tick-volume-abs-change-peak-trough-sign-htf from sealed separation.

Sign(window close displacement) × sign of the index gap between the
largest and the smallest look-window absolute tick-volume change.
Positive when the largest absolute change occurs after the smallest.
Level is the rolling mean of that sign. Uses first differences of tick
volume. Not the held order level, not separation, not peak-lag, and
not trough-lag. Higher differences stay closed.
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
    ("compute_tvacpts_z_level", "compute_tvacptsng_z_level"),
    (
        "assert_tick_volume_abs_change_peak_trough_separation_htf_geometry",
        "assert_tick_volume_abs_change_peak_trough_sign_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_peak_trough_separation_htf_runners",
        "register_tick_volume_abs_change_peak_trough_sign_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_peak_trough_separation_htf",
        "strat_tick_volume_abs_change_peak_trough_sign_htf",
    ),
    ("is_tvacpts_arm", "is_tvacptsng_arm"),
    (
        "tick_volume_abs_change_peak_trough_separation_htf",
        "tick_volume_abs_change_peak_trough_sign_htf",
    ),
    (
        "tick-volume-abs-change-peak-trough-separation-htf",
        "tick-volume-abs-change-peak-trough-sign-htf",
    ),
    (
        "tick-volume-abs-change-peak-trough-separation",
        "tick-volume-abs-change-peak-trough-sign",
    ),
    ("abs-change-peak-trough-separation", "abs-change-peak-trough-sign"),
    ("abs-change peak-trough-separation", "abs-change peak-trough-sign"),
    (
        "Tick-Volume-Abs-Change-Peak-Trough-Separation",
        "Tick-Volume-Abs-Change-Peak-Trough-Sign",
    ),
    ("@@XXTVACPTSHTF@@", "TVACPTSHTF"),
    ("Tvacpts", "Tvacptsng"),
    ("tvacpts_z", "tvacptsng_z"),
    ("tvacpts_level", "tvacptsng_level"),
    ("tvacpts_eps", "tvacptsng_eps"),
    ("tvacpts_floor", "tvacptsng_floor"),
    ("tvacpts_min", "tvacptsng_min"),
    ("TVACPTS", "TVACPTSNG"),
    ("peak-trough-separation", "peak-trough-sign"),
    ("Peak-Trough-Separation", "Peak-Trough-Sign"),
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

NEXT = "tick-volume-abs-change-peak-trough-switch-htf"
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
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-trough-switch-htf",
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
    r"def compute_tvacptsng_z_level\(.*?\n    return tvacptsng_z, tvacptsng_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacptsng_z_level(
    bars: np.ndarray,
    look: int,
    tvacptsng_eps: float = TVACPTSNG_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-peak-trough-sign: sign(window close
    displacement) × sign of the index gap between the largest and the
    smallest look-window absolute tick-volume change.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. The sign is +1 when the largest absolute
    change occurs after the smallest, −1 when it occurs before, and 0
    when the two indices are the same. Held order keeps the gap length.
    Sealed separation keeps the absolute gap. Peak-lag is the peak
    index alone. Trough-lag is the trough index alone.

    tvacptsng_z=z(signed abs-change-peak-trough-sign);
    level=mean(abs-change-peak-trough-sign).
    Not the held order level, not separation, not peak-lag, not
    trough-lag, not the sealed mass-weighted mean index, and not the
    held earlier-half share. Not a higher difference of the
    absolute-change series. Not a run.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    _ = float(tvacptsng_eps)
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
        gap = float(peak - trough)
        if gap > 0.0:
            share = 1.0
        elif gap < 0.0:
            share = -1.0
        else:
            share = 0.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvacptsng_z = rolling_zscore(signed, look)
    tvacptsng_level = rolling_mean(level_raw, look)
    return tvacptsng_z, tvacptsng_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-peak-trough-sign: sign(window close
    displacement) × sign of the index gap between the largest and the
    smallest look-window absolute tick-volume change. Change series =
    first difference of tick volume, not the volume level. Held order
    keeps the signed gap length. Sealed #1177 keeps the absolute gap.
  - Arm |tvacptsng_z|≥Z_HI ∧ level≥TVACPTSNG_FLOOR → Clear/Fail/Both.
  - Not the held order level, not separation, not peak-lag, not
    trough-lag, not the sealed mass-weighted mean index, and not the
    held earlier-half share. Not a higher difference of this
    absolute-change series. Higher differences stay closed under the
    locked H1 look. Not a run or sign-run. Size-skew, kurtosis, and
    other higher moments stay closed.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × absolute index gap between the largest and the smallest look-window absolute tick-volume change, divided by length minus one",
    "Signal: sign(window close displacement) × sign of the index gap between the largest and the smallest look-window absolute tick-volume change",
)

s = s.replace(
    "TVACPTSNG_FLOOR = 0.39  # mean tick-volume abs-change-peak-trough-sign floor; near EURUSD median ~0.394",
    "TVACPTSNG_FLOOR = -0.01  # mean tick-volume abs-change-peak-trough-sign floor; near EURUSD median ~0.000",
)
s = s.replace(
    "if abs(TVACPTSNG_FLOOR - 0.39) > 1e-12:",
    "if abs(TVACPTSNG_FLOOR - (-0.01)) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacptsng_floor must stay locked at 0.39")',
    'raise RuntimeError("tvacptsng_floor must stay locked at -0.01")',
)
s = s.replace(
    "if not is_tvacptsng_arm(2.0, 0.58, 1.5, 0.39):",
    "if not is_tvacptsng_arm(2.0, 0.20, 1.5, -0.01):",
)
s = s.replace(
    "if is_tvacptsng_arm(2.0, 0.35, 1.5, 0.39):",
    "if is_tvacptsng_arm(2.0, -0.05, 1.5, -0.01):",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACPTS_FLOOR",
        "tvacpts_z",
        "TvacptsFail",
        "peak-trough-separation",
        "Peak-Trough-Separation",
        "peak-trough-order",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_SEPARATION_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("separation flag missing")
if "TVACPTSNG_FLOOR = -0.01" not in s:
    raise SystemExit("floor comment missing")
if "ENABLE = False" not in v:
    raise SystemExit("enable missing")
if "CLAIMABLE = 0.002782" not in v:
    raise SystemExit("claimable missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_sign_htf_strats_v1.py"
).write_text(s, encoding="utf-8")
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_sign_htf_v1.py"
).write_text(v, encoding="utf-8")
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_peak_trough_sign_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacptsng files")
