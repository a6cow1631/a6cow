"""Generate tick-volume-abs-change-peak-trough-contrast-htf from sealed margin.

The accepted margin runner names this class. Michelson contrast of the
same two extrema is the sealed margin. Peak-trough contrast is where
the look-window median sits between the peak and the trough. Contrast
is (peak + trough − 2 × median) / (peak − trough) when peak exceeds
trough, else 0. Level is the rolling mean. The strategy signs the
contrast by the window close displacement.

Not sealed margin, not sealed switch, not sealed sign, not sealed
separation, and not held order.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_margin_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_margin_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_peak_trough_margin_htf_v1.py",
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
    ("Tvacptm", "Tvacptc"),
    ("tvacptm", "tvacptc"),
    ("TVACPTM", "TVACPTC"),
    ("peak_trough_margin", "peak_trough_contrast"),
    ("peak-trough-margin", "peak-trough-contrast"),
    ("Peak-Trough-Margin", "Peak-Trough-Contrast"),
    ("Peak-trough-margin", "Peak-trough-contrast"),
):
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

NEXT = "tick-volume-abs-change-peak-trough-isolation-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-peak-trough-contrast-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-peak-trough-contrast-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-trough-contrast-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-trough-isolation-htf",
)
if "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_MARGIN_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_MARGIN_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacptc_z_level\(.*?\n    return tvacptc_z, tvacptc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacptc_z_level(
    bars: np.ndarray,
    look: int,
    tvacptc_eps: float = TVACPTC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-peak-trough-contrast: sign(window close
    displacement) × (peak + trough − 2 × median) / (peak − trough).

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Peak is the largest absolute change in
    the look window. Trough is the smallest. Median is the median of
    those finite changes. Contrast is where that median sits between
    the peak and the trough. When peak equals trough the contrast is
    0. Sealed #1184 keeps the rolling mean of the Michelson margin.
    Sealed #1181 keeps the rolling mean of the sign switch. Sealed
    #1179 keeps the rolling mean of the sign. Sealed #1177 keeps the
    absolute time gap. Held order keeps the signed time gap.

    tvacptc_z=z(signed abs-change-peak-trough-contrast);
    level=mean(abs-change-peak-trough-contrast).
    Not sealed margin, not sealed switch, not sealed sign, not
    separation, not held order, not peak-lag, not trough-lag, not the
    sealed mass-weighted mean index, and not the held earlier-half
    share. Not a higher difference of the absolute-change series.
    Not a run.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    _ = float(tvacptc_eps)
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
        arr = np.asarray(vals, dtype=np.float64)
        peak = float(np.max(arr))
        trough = float(np.min(arr))
        span = peak - trough
        if span <= 0.0:
            contrast = 0.0
        else:
            med = float(np.median(arr))
            contrast = (peak + trough - 2.0 * med) / span
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * contrast
        level_raw[i] = contrast
    tvacptc_z = rolling_zscore(signed, look)
    tvacptc_level = rolling_mean(level_raw, look)
    return tvacptc_z, tvacptc_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-peak-trough-contrast: sign(window close
    displacement) × (peak + trough − 2 × median) / (peak − trough).
    Peak is the largest look-window absolute tick-volume change.
    Trough is the smallest. Median is the median of those finite
    changes. When peak equals trough the contrast is 0. Change
    series = first difference of tick volume, not the volume level.
    Sealed #1184 keeps the rolling mean of the Michelson margin.
    Sealed #1181 keeps the rolling mean of the sign switch. Sealed
    #1179 keeps the rolling mean of the sign. Sealed #1177 keeps the
    absolute time gap. Held order keeps the signed time gap.
  - Arm |tvacptc_z|≥Z_HI ∧ level≥TVACPTC_FLOOR → Clear/Fail/Both.
  - Not sealed margin, not sealed switch, not sealed sign, not
    separation, not held order, not peak-lag, not trough-lag, not the
    sealed mass-weighted mean index, and not the held earlier-half
    share. Not a higher difference of this absolute-change series.
    Higher differences stay closed under the locked H1 look. Not a
    run or sign-run. Size-skew, kurtosis, and other higher moments
    stay closed.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × (peak − trough) / (peak + trough), where peak and trough are the largest and smallest look-window absolute tick-volume changes",
    "Signal: sign(window close displacement) × (peak + trough − 2 × median) / (peak − trough), where peak, trough, and median are taken from the look-window absolute tick-volume changes",
)

s = s.replace(
    "TVACPTC_FLOOR = 0.96  # mean tick-volume abs-change-peak-trough-contrast floor; near EURUSD median ~0.976",
    "TVACPTC_FLOOR = 0.60  # mean tick-volume abs-change-peak-trough-contrast floor; near EURUSD median ~0.617",
)
s = s.replace(
    "if abs(TVACPTC_FLOOR - 0.96) > 1e-12:",
    "if abs(TVACPTC_FLOOR - 0.60) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacptc_floor must stay locked at 0.96")',
    'raise RuntimeError("tvacptc_floor must stay locked at 0.60")',
)
s = s.replace(
    "if not is_tvacptc_arm(2.0, 0.98, 1.5, 0.96):",
    "if not is_tvacptc_arm(2.0, 0.70, 1.5, 0.60):",
)
s = s.replace(
    "if is_tvacptc_arm(2.0, 0.05, 1.5, 0.96):",
    "if is_tvacptc_arm(2.0, 0.05, 1.5, 0.60):",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACPTM",
        "tvacptm",
        "Tvacptm",
        "peak-trough-margin",
        "peak_trough_margin",
        "Peak-Trough-Margin",
        "peak-trough-order",
        "TVACPTCC",
        "Tvacptcc",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_MARGIN_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("margin flag missing")
if "TVACPTC_FLOOR = 0.60" not in s:
    raise SystemExit("floor comment missing")
if "ENABLE = False" not in v:
    raise SystemExit("enable missing")
if "CLAIMABLE = 0.002782" not in v:
    raise SystemExit("claimable missing")
if 'NEXT_FAMILY = "tick-volume-abs-change-peak-trough-isolation-htf"' not in v:
    raise SystemExit("next family missing")
if "peak + trough − 2 × median" not in s and "peak + trough - 2.0 * med" not in s:
    raise SystemExit("contrast formula missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_contrast_htf_strats_v1.py"
).write_text(s, encoding="utf-8")
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_contrast_htf_v1.py"
).write_text(v, encoding="utf-8")
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_peak_trough_contrast_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacptc files")
