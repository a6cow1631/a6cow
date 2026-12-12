"""Generate tick-volume-abs-change-peak-trough-switch-htf from sealed sign.

The accepted sign runner names this class. Switch is 1 when the current
look-window peak-trough sign differs from the previous bar's sign, and 0
when the two signs are the same. Level is the rolling mean. The strategy
signs the switch by the window close displacement.

Not sealed sign, not sealed separation, and not held order.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_sign_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_sign_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_peak_trough_sign_htf_v1.py",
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
    ("Tvacptsng", "Tvacptsw"),
    ("tvacptsng", "tvacptsw"),
    ("TVACPTSNG", "TVACPTSW"),
    ("peak_trough_sign", "peak_trough_switch"),
    ("peak-trough-sign", "peak-trough-switch"),
    ("Peak-Trough-Sign", "Peak-Trough-Switch"),
    ("Peak-trough-sign", "Peak-trough-switch"),
):
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

NEXT = "tick-volume-abs-change-peak-trough-margin-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-peak-trough-switch-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-peak-trough-switch-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-trough-switch-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-trough-margin-htf",
)
if "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_SIGN_ZERO_FAMILY_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_SIGN_ZERO_FAMILY_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacptsw_z_level\(.*?\n    return tvacptsw_z, tvacptsw_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacptsw_z_level(
    bars: np.ndarray,
    look: int,
    tvacptsw_eps: float = TVACPTSW_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-peak-trough-switch: sign(window close
    displacement) × 1 when the current peak-trough sign differs from
    the previous bar's peak-trough sign, else 0.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Peak-trough sign is +1 when the largest
    absolute change occurs after the smallest, −1 when it occurs
    before, and 0 when the two indices are the same. Sealed #1179 keeps
    the rolling mean of that sign. Sealed #1177 keeps the absolute gap.
    Held order keeps the signed gap.

    tvacptsw_z=z(signed abs-change-peak-trough-switch);
    level=mean(abs-change-peak-trough-switch).
    Not sealed sign, not separation, not held order, not peak-lag, not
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
    _ = float(tvacptsw_eps)
    prev_share = float("nan")
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            prev_share = float("nan")
            continue
        vals = []
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if np.isfinite(a) and np.isfinite(b):
                vals.append(abs(float(b) - float(a)))
        if len(vals) < 3:
            prev_share = float("nan")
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
        if np.isfinite(prev_share):
            switch = 1.0 if share != prev_share else 0.0
            net = float(end - start)
            side = 1.0 if net >= 0.0 else -1.0
            signed[i] = side * switch
            level_raw[i] = switch
        prev_share = share
    tvacptsw_z = rolling_zscore(signed, look)
    tvacptsw_level = rolling_mean(level_raw, look)
    return tvacptsw_z, tvacptsw_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-peak-trough-switch: sign(window close
    displacement) × 1 when the current look-window peak-trough sign
    differs from the previous bar's peak-trough sign, else 0. Change
    series = first difference of tick volume, not the volume level.
    Sealed #1179 keeps the rolling mean of the sign. Sealed #1177
    keeps the absolute gap. Held order keeps the signed gap.
  - Arm |tvacptsw_z|≥Z_HI ∧ level≥TVACPTSW_FLOOR → Clear/Fail/Both.
  - Not sealed sign, not separation, not held order, not peak-lag, not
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
    "Signal: sign(window close displacement) × sign of the index gap between the largest and the smallest look-window absolute tick-volume change",
    "Signal: sign(window close displacement) × 1 when the current look-window peak-trough sign differs from the previous bar's peak-trough sign, else 0",
)

s = s.replace(
    "TVACPTSW_FLOOR = -0.01  # mean tick-volume abs-change-peak-trough-switch floor; near EURUSD median ~0.000",
    "TVACPTSW_FLOOR = 0.08  # mean tick-volume abs-change-peak-trough-switch floor; near EURUSD median ~0.083",
)
s = s.replace(
    "if abs(TVACPTSW_FLOOR - (-0.01)) > 1e-12:",
    "if abs(TVACPTSW_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacptsw_floor must stay locked at -0.01")',
    'raise RuntimeError("tvacptsw_floor must stay locked at 0.08")',
)
s = s.replace(
    "if not is_tvacptsw_arm(2.0, 0.20, 1.5, -0.01):",
    "if not is_tvacptsw_arm(2.0, 0.20, 1.5, 0.08):",
)
s = s.replace(
    "if is_tvacptsw_arm(2.0, -0.05, 1.5, -0.01):",
    "if is_tvacptsw_arm(2.0, 0.05, 1.5, 0.08):",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACPTSNG",
        "tvacptsng",
        "Tvacptsng",
        "peak-trough-sign",
        "peak_trough_sign",
        "Peak-Trough-Sign",
        "peak-trough-order",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_PEAK_TROUGH_SIGN_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("sign flag missing")
if "TVACPTSW_FLOOR = 0.08" not in s:
    raise SystemExit("floor comment missing")
if "ENABLE = False" not in v:
    raise SystemExit("enable missing")
if "CLAIMABLE = 0.002782" not in v:
    raise SystemExit("claimable missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_switch_htf_strats_v1.py"
).write_text(s, encoding="utf-8")
(
    ROOT / "lib/a6research/tick_volume_abs_change_peak_trough_switch_htf_v1.py"
).write_text(v, encoding="utf-8")
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_peak_trough_switch_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacptsw files")
