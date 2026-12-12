"""Generate tick-volume-abs-change-peak-trough-margin-htf from sealed switch.

The accepted switch runner names this class. Peak-trough margin is the
size gap between the largest and the smallest look-window absolute
tick-volume change, divided by their sum. When both extrema are zero
the margin is 0. Level is the rolling mean. The strategy signs the
margin by the window close displacement.

Not sealed switch, not sealed sign, not sealed separation, and not
held order.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_switch_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_switch_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_peak_trough_switch_htf_v1.py",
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
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in (
    ("Tvacptsw", "Tvacptm"),
    ("tvacptsw", "tvacptm"),
    ("TVACPTSW", "TVACPTM"),
    ("peak_trough_switch", "peak_trough_margin"),
    ("peak-trough-switch", "peak-trough-margin"),
    ("Peak-Trough-Switch", "Peak-Trough-Margin"),
    ("Peak-trough-switch", "Peak-trough-margin"),
):
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

NEXT = "tick-volume-abs-change-peak-trough-contrast-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-peak-trough-margin-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-peak-trough-margin-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-trough-margin-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-trough-contrast-htf",
)
if "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_SWITCH_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_SWITCH_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacptm_z_level\(.*?\n    return tvacptm_z, tvacptm_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacptm_z_level(
    bars: np.ndarray,
    look: int,
    tvacptm_eps: float = TVACPTM_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-peak-trough-margin: sign(window close
    displacement) × (peak − trough) / (peak + trough).

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Peak is the largest absolute change in
    the look window. Trough is the smallest. Margin is that size gap
    divided by the sum of the two extrema. When both extrema are zero
    the margin is 0. Sealed #1181 keeps the rolling mean of the
    bar-to-bar sign switch. Sealed #1179 keeps the rolling mean of the
    sign. Sealed #1177 keeps the absolute time gap. Held order keeps
    the signed time gap.

    tvacptm_z=z(signed abs-change-peak-trough-margin);
    level=mean(abs-change-peak-trough-margin).
    Not sealed switch, not sealed sign, not separation, not held order,
    not peak-lag, not trough-lag, not the sealed mass-weighted mean
    index, and not the held earlier-half share. Not a higher difference
    of the absolute-change series. Not a run.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    _ = float(tvacptm_eps)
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
        peak = float(max(vals))
        trough = float(min(vals))
        denom = peak + trough
        margin = (peak - trough) / denom if denom > 0.0 else 0.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * margin
        level_raw[i] = margin
    tvacptm_z = rolling_zscore(signed, look)
    tvacptm_level = rolling_mean(level_raw, look)
    return tvacptm_z, tvacptm_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-peak-trough-margin: sign(window close
    displacement) × (peak − trough) / (peak + trough). Peak is the
    largest look-window absolute tick-volume change. Trough is the
    smallest. When both extrema are zero the margin is 0. Change
    series = first difference of tick volume, not the volume level.
    Sealed #1181 keeps the rolling mean of the sign switch. Sealed
    #1179 keeps the rolling mean of the sign. Sealed #1177 keeps the
    absolute time gap. Held order keeps the signed time gap.
  - Arm |tvacptm_z|≥Z_HI ∧ level≥TVACPTM_FLOOR → Clear/Fail/Both.
  - Not sealed switch, not sealed sign, not separation, not held order,
    not peak-lag, not trough-lag, not the sealed mass-weighted mean
    index, and not the held earlier-half share. Not a higher difference
    of this absolute-change series. Higher differences stay closed under
    the locked H1 look. Not a run or sign-run. Size-skew, kurtosis, and
    other higher moments stay closed.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × 1 when the current look-window peak-trough sign differs from the previous bar's peak-trough sign, else 0",
    "Signal: sign(window close displacement) × (peak − trough) / (peak + trough), where peak and trough are the largest and smallest look-window absolute tick-volume changes",
)

s = s.replace(
    "TVACPTM_FLOOR = 0.08  # mean tick-volume abs-change-peak-trough-margin floor; near EURUSD median ~0.083",
    "TVACPTM_FLOOR = 0.96  # mean tick-volume abs-change-peak-trough-margin floor; near EURUSD median ~0.976",
)
s = s.replace(
    "if abs(TVACPTM_FLOOR - 0.08) > 1e-12:",
    "if abs(TVACPTM_FLOOR - 0.96) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacptm_floor must stay locked at 0.08")',
    'raise RuntimeError("tvacptm_floor must stay locked at 0.96")',
)
s = s.replace(
    "if not is_tvacptm_arm(2.0, 0.20, 1.5, 0.08):",
    "if not is_tvacptm_arm(2.0, 0.98, 1.5, 0.96):",
)
s = s.replace(
    "if is_tvacptm_arm(2.0, 0.05, 1.5, 0.08):",
    "if is_tvacptm_arm(2.0, 0.05, 1.5, 0.96):",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACPTSW",
        "tvacptsw",
        "Tvacptsw",
        "peak-trough-switch",
        "peak_trough_switch",
        "Peak-Trough-Switch",
        "peak-trough-order",
        "TVACPTMM",
        "Tvacptmm",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_SWITCH_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("switch flag missing")
if "TVACPTM_FLOOR = 0.96" not in s:
    raise SystemExit("floor comment missing")
if "ENABLE = False" not in v:
    raise SystemExit("enable missing")
if "CLAIMABLE = 0.002782" not in v:
    raise SystemExit("claimable missing")
if 'NEXT_FAMILY = "tick-volume-abs-change-peak-trough-contrast-htf"' not in v:
    raise SystemExit("next family missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_margin_htf_strats_v1.py"
).write_text(s, encoding="utf-8")
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_margin_htf_v1.py"
).write_text(v, encoding="utf-8")
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_peak_trough_margin_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacptm files")
