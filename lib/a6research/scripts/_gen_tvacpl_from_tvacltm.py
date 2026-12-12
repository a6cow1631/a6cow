"""Generate tick-volume-abs-change-peak-lag-htf from sealed last-to-mean.

Sign(window close displacement) × position of the largest look-window
absolute tick-volume change, divided by window length minus one.
Uses first differences of tick volume, not the volume level.
Not sealed #1141 last-to-mean. Turn-density stays closed.
Volume-level flat share stays closed as the held flat-share family.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_last_to_mean_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_last_to_mean_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_last_to_mean_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacltm_z_level|is_tvacltm_arm|tvacltm_.*|TVACLTM_.*|TVACLTM|TF_TVACLTM|_TVACLTM.*|TVACLTMHTF|THICK_EDGE_TVACLTMHTF.*|Tvacltm.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Ll][Tt][Mm][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACLTM" in tok or "tvacltm" in tok or "Tvacltm" in tok:
        preserve.append(tok)
s, v, r = texts

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(tok, mark)
    v = v.replace(tok, mark)
    r = r.replace(tok, mark)

protected = {
    "PRESCREEN": "@@XXPSN@@",
    "DISPLACEMENT": "@@XXDISP@@",
    "INDUCEMENT": "@@XXIND@@",
    "FAMILY": "@@XXFAM@@",
    "RESEARCH": "@@XXRES@@",
    "MEANREV": "@@XXMRV@@",
    "TVACLTMHTF": "@@XXTVACLTMHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacltm_z_level", "compute_tvacpl_z_level"),
    (
        "assert_tick_volume_abs_change_last_to_mean_htf_geometry",
        "assert_tick_volume_abs_change_peak_lag_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_last_to_mean_htf_runners",
        "register_tick_volume_abs_change_peak_lag_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_last_to_mean_htf",
        "strat_tick_volume_abs_change_peak_lag_htf",
    ),
    ("is_tvacltm_arm", "is_tvacpl_arm"),
    (
        "tick_volume_abs_change_last_to_mean_htf",
        "tick_volume_abs_change_peak_lag_htf",
    ),
    (
        "tick-volume-abs-change-last-to-mean-htf",
        "tick-volume-abs-change-peak-lag-htf",
    ),
    (
        "tick-volume-abs-change-last-to-mean",
        "tick-volume-abs-change-peak-lag",
    ),
    (
        "Tick-Volume-Abs-Change-Last-To-Mean",
        "Tick-Volume-Abs-Change-Peak-Lag",
    ),
    ("@@XXTVACLTMHTF@@", "TVACPLHTF"),
    ("TvacltmFail", "TvacplFail"),
    ("TvacltmClear", "TvacplClear"),
    ("Tvacltm@@XXBTH@@", "Tvacpl@@XXBTH@@"),
    ("TvacltmMin", "TvacplMin"),
    ("Tvacltm", "Tvacpl"),
    ("tvacltm_z", "tvacpl_z"),
    ("tvacltm_level", "tvacpl_level"),
    ("tvacltm_floor", "tvacpl_floor"),
    ("TVACLTM_FLOOR", "TVACPL_FLOOR"),
    ("TVACLTM_MIN", "TVACPL_MIN"),
    ("tvacltm_min", "tvacpl_min"),
    ("TVACLTM_EPS", "TVACPL_EPS"),
    ("tvacltm_eps", "tvacpl_eps"),
    ("TF_TVACLTM", "TF_TVACPL"),
    ("_TVACLTM", "_TVACPL"),
    ("TVACLTM", "TVACPL"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACLTMHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-peak-lag-htf"',
    'NEXT_FAMILY = "tick-volume-abs-change-dir-sign-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-peak-lag-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-dir-sign-run-htf"',
)
if "TICK_VOLUME_ABS_CHANGE_LAST_TO_MEAN_ZERO_FAMILY_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_LAST_TO_MEAN_ZERO_FAMILY_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacpl_z_level\(.*?\n    return tvacpl_z, tvacpl_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacpl_z_level(
    bars: np.ndarray,
    look: int,
    tvacpl_eps: float = TVACPL_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-peak-lag: sign(window close displacement) ×
    position of the largest look-window absolute tick-volume change,
    divided by window length minus one.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. The lag is argmax(|Δtv|) / (len−1)
    inside the look window. Sealed #1141 is the last absolute change
    divided by the window mean. Sealed #1138 is the largest absolute
    change divided by the window sum.

    tvacpl_z=z(signed abs-change-peak-lag); level=mean(abs-change-peak-lag).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share, or
    nonzero-diff run. Not sealed #1141. Turn-density stays closed.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    eps = float(tvacpl_eps)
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
        if float(np.max(vals)) <= eps and float(np.min(vals)) <= eps:
            pass
        peak = int(np.argmax(vals))
        lag = float(peak) / float(len(vals) - 1)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * lag
        level_raw[i] = lag
    tvacpl_z = rolling_zscore(signed, look)
    tvacpl_level = rolling_mean(level_raw, look)
    return tvacpl_z, tvacpl_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-peak-lag: sign(window close displacement)
    × position of the largest look-window absolute tick-volume
    change, divided by window length minus one. Change series =
    first difference of tick volume, not the volume level. Sealed
    #1141 is the last absolute change divided by the window mean.
    Sealed #1138 is the largest absolute change divided by the sum.
  - Arm |tvacpl_z|≥Z_HI ∧ level≥TVACPL_FLOOR → Clear/Fail/Both.
  - Not sealed #1141, #1140, #1139, #1138, #1137, #1136, #1135,
    #1133, or #1134. Turn-density stays closed. Volume-level flat
    share stays closed. Not held stay-share, lag-1 memory, last-rank,
    size dispersion, size gini, above-median share, relative size,
    expand share, abs-change fall share, flat share, flat-run,
    nonzero-diff share, or nonzero-diff run.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × last look-window absolute tick-volume change divided by the window mean of those absolute changes",
    "Signal: sign(window close displacement) × position of the largest look-window absolute tick-volume change, divided by window length minus one",
)
v = v.replace(
    "Setup: |tvacpl_z|≥Z_HI ∧ mean tick-volume abs-change-peak-lag≥TVACPL_FLOOR ×TvacplMin → Clear/Fail/Both",
    "Setup: |tvacpl_z|≥Z_HI ∧ mean tick-volume abs-change-peak-lag≥TVACPL_FLOOR ×TvacplMin → Clear/Fail/Both",
)
v = v.replace(
    "Setup: |tvacpl_z|≥Z_HI ∧ mean tick-volume abs-change-last-to-mean≥TVACPL_FLOOR ×TvacplMin → Clear/Fail/Both",
    "Setup: |tvacpl_z|≥Z_HI ∧ mean tick-volume abs-change-peak-lag≥TVACPL_FLOOR ×TvacplMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-lag-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-dir-sign-run-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-last-to-mean Clear/Fail."""',
    '"""Tick-volume-abs-change-peak-lag Clear/Fail."""',
)

s = s.replace(
    "TVACPL_FLOOR = 1.00  # mean tick-volume abs-change-last-to-mean floor; near EURUSD median ~0.999",
    "TVACPL_FLOOR = 0.49  # mean tick-volume abs-change-peak-lag floor; near EURUSD median ~0.489",
)
s = s.replace(
    "TVACPL_FLOOR = 1.00  # mean tick-volume abs-change-peak-lag floor; near EURUSD median ~0.999",
    "TVACPL_FLOOR = 0.49  # mean tick-volume abs-change-peak-lag floor; near EURUSD median ~0.489",
)
s = s.replace(
    "if not is_tvacpl_arm(2.0, 1.20, 1.5, 1.00):",
    "if not is_tvacpl_arm(2.0, 0.58, 1.5, 0.49):",
)
s = s.replace(
    "if is_tvacpl_arm(2.0, 0.70, 1.5, 1.00):",
    "if is_tvacpl_arm(2.0, 0.35, 1.5, 0.49):",
)
s = s.replace(
    "if abs(TVACPL_FLOOR - 1.00) > 1e-12:",
    "if abs(TVACPL_FLOOR - 0.49) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacltm_floor must stay locked at 1.00")',
    'raise RuntimeError("tvacpl_floor must stay locked at 0.49")',
)
s = s.replace(
    'raise RuntimeError("tvacpl_floor must stay locked at 1.00")',
    'raise RuntimeError("tvacpl_floor must stay locked at 0.49")',
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACLTM",
        "tvacltm",
        "Tvacltm",
        "last-to-mean",
        "Last-To-Mean",
        "turn-density",
        "size-skew",
        "size_skew",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_LAST_TO_MEAN_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("last-to-mean exhausted flag missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_peak_lag_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_peak_lag_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_peak_lag_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacpl files")
print("preserved", preserve)
