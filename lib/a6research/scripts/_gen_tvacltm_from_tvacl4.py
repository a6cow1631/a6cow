"""Generate tick-volume-abs-change-last-to-mean-htf from sealed lag-4 memory.

Sign(window close displacement) × last look-window absolute tick-volume
change divided by the window mean of those absolute changes.
Uses first differences of tick volume, not the volume level.
Not sealed #1140 lag-4. Turn-density stays closed. Higher moments stay closed.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_lag4_memory_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_lag4_memory_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_lag4_memory_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacl4_z_level|is_tvacl4_arm|tvacl4_.*|TVACL4_.*|TVACL4|TF_TVACL4|_TVACL4.*|TVACL4HTF|THICK_EDGE_TVACL4HTF.*|Tvacl4.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Ll]4[A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACL4" in tok or "tvacl4" in tok or "Tvacl4" in tok:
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
    "TVACL4HTF": "@@XXTVACL4HTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacl4_z_level", "compute_tvacltm_z_level"),
    (
        "assert_tick_volume_abs_change_lag4_memory_htf_geometry",
        "assert_tick_volume_abs_change_last_to_mean_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_lag4_memory_htf_runners",
        "register_tick_volume_abs_change_last_to_mean_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_lag4_memory_htf",
        "strat_tick_volume_abs_change_last_to_mean_htf",
    ),
    ("is_tvacl4_arm", "is_tvacltm_arm"),
    (
        "tick_volume_abs_change_lag4_memory_htf",
        "tick_volume_abs_change_last_to_mean_htf",
    ),
    (
        "tick-volume-abs-change-lag4-memory-htf",
        "tick-volume-abs-change-last-to-mean-htf",
    ),
    (
        "tick-volume-abs-change-lag4-memory",
        "tick-volume-abs-change-last-to-mean",
    ),
    (
        "Tick-Volume-Abs-Change-Lag4-Memory",
        "Tick-Volume-Abs-Change-Last-To-Mean",
    ),
    ("@@XXTVACL4HTF@@", "TVACLTMHTF"),
    ("Tvacl4Fail", "TvacltmFail"),
    ("Tvacl4Clear", "TvacltmClear"),
    ("Tvacl4@@XXBTH@@", "Tvacltm@@XXBTH@@"),
    ("Tvacl4Min", "TvacltmMin"),
    ("Tvacl4", "Tvacltm"),
    ("tvacl4_z", "tvacltm_z"),
    ("tvacl4_level", "tvacltm_level"),
    ("tvacl4_floor", "tvacltm_floor"),
    ("TVACL4_FLOOR", "TVACLTM_FLOOR"),
    ("TVACL4_MIN", "TVACLTM_MIN"),
    ("tvacl4_min", "tvacltm_min"),
    ("TVACL4_EPS", "TVACLTM_EPS"),
    ("tvacl4_eps", "tvacltm_eps"),
    ("TF_TVACL4", "TF_TVACLTM"),
    ("_TVACL4", "_TVACLTM"),
    ("TVACL4", "TVACLTM"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACL4HTF":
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
    'NEXT_FAMILY = "tick-volume-abs-change-last-to-mean-htf"',
    'NEXT_FAMILY = "tick-volume-abs-change-peak-lag-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-last-to-mean-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-peak-lag-htf"',
)
if "TICK_VOLUME_ABS_CHANGE_LAG4_MEMORY_ZERO_FAMILY_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_LAG4_MEMORY_ZERO_FAMILY_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacltm_z_level\(.*?\n    return tvacltm_z, tvacltm_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacltm_z_level(
    bars: np.ndarray,
    look: int,
    tvacltm_eps: float = TVACLTM_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-last-to-mean: sign(window close displacement) ×
    last look-window absolute tick-volume change divided by the window
    mean of those absolute changes.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. The ratio is |Δtv[i]| / mean(|Δtv|) inside
    the look window. Sealed #1139 is the last absolute change minus the
    window median, divided by abs(median)+1. Sealed #1140 is the lag-4
    Pearson of those same absolute changes.

    tvacltm_z=z(signed abs-change-last-to-mean); level=mean(abs-change-last-to-mean).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share, or
    nonzero-diff run. Not sealed #1140. Turn-density stays closed.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    eps = float(tvacltm_eps)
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
        mean = float(np.mean(vals))
        if mean <= eps:
            continue
        ratio = float(vals[-1]) / mean
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * ratio
        level_raw[i] = ratio
    tvacltm_z = rolling_zscore(signed, look)
    tvacltm_level = rolling_mean(level_raw, look)
    return tvacltm_z, tvacltm_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-last-to-mean: sign(window close displacement)
    × last look-window absolute tick-volume change divided by the
    window mean of those absolute changes. Change series = first
    difference of tick volume, not the volume level. Sealed #1139 is
    the last absolute change minus the window median, divided by
    abs(median)+1. Sealed #1140 is the lag-4 Pearson.
  - Arm |tvacltm_z|≥Z_HI ∧ level≥TVACLTM_FLOOR → Clear/Fail/Both.
  - Not sealed #1140, #1139, #1138, #1137, #1136, #1135, #1133, or #1134.
    Turn-density stays closed. Not held stay-share, lag-1 memory,
    last-rank, size dispersion, size gini, above-median share,
    relative size, expand share, abs-change fall share, flat share,
    flat-run, nonzero-diff share, or nonzero-diff run.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × lag-4 Pearson of look-window absolute tick-volume changes, mapped to (corr+1)/2",
    "Signal: sign(window close displacement) × last look-window absolute tick-volume change divided by the window mean of those absolute changes",
)
v = v.replace(
    "Setup: |tvacltm_z|≥Z_HI ∧ mean tick-volume abs-change-last-to-mean≥TVACLTM_FLOOR ×TvacltmMin → Clear/Fail/Both",
    "Setup: |tvacltm_z|≥Z_HI ∧ mean tick-volume abs-change-last-to-mean≥TVACLTM_FLOOR ×TvacltmMin → Clear/Fail/Both",
)
v = v.replace(
    "Setup: |tvacltm_z|≥Z_HI ∧ mean tick-volume abs-change-lag4-memory≥TVACLTM_FLOOR ×TvacltmMin → Clear/Fail/Both",
    "Setup: |tvacltm_z|≥Z_HI ∧ mean tick-volume abs-change-last-to-mean≥TVACLTM_FLOOR ×TvacltmMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-last-to-mean-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-peak-lag-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-lag4-memory Clear/Fail."""',
    '"""Tick-volume-abs-change-last-to-mean Clear/Fail."""',
)

s = s.replace(
    "TVACLTM_FLOOR = 0.49  # mean tick-volume abs-change-lag4-memory floor; near EURUSD median ~0.489",
    "TVACLTM_FLOOR = 1.00  # mean tick-volume abs-change-last-to-mean floor; near EURUSD median ~0.999",
)
s = s.replace(
    "TVACLTM_FLOOR = 0.49  # mean tick-volume abs-change-last-to-mean floor; near EURUSD median ~0.489",
    "TVACLTM_FLOOR = 1.00  # mean tick-volume abs-change-last-to-mean floor; near EURUSD median ~0.999",
)
s = s.replace(
    "if not is_tvacltm_arm(2.0, 0.58, 1.5, 0.49):",
    "if not is_tvacltm_arm(2.0, 1.20, 1.5, 1.00):",
)
s = s.replace(
    "if is_tvacltm_arm(2.0, 0.35, 1.5, 0.49):",
    "if is_tvacltm_arm(2.0, 0.70, 1.5, 1.00):",
)
s = s.replace(
    "if abs(TVACLTM_FLOOR - 0.49) > 1e-12:",
    "if abs(TVACLTM_FLOOR - 1.00) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacl4_floor must stay locked at 0.49")',
    'raise RuntimeError("tvacltm_floor must stay locked at 1.00")',
)
s = s.replace(
    'raise RuntimeError("tvacltm_floor must stay locked at 0.49")',
    'raise RuntimeError("tvacltm_floor must stay locked at 1.00")',
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACL4",
        "tvacl4",
        "Tvacl4",
        "lag4-memory",
        "Lag4-Memory",
        "turn-density",
        "size-skew",
        "size_skew",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_LAG4_MEMORY_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("lag-4 exhausted flag missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_last_to_mean_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_last_to_mean_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_last_to_mean_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacltm files")
print("preserved", preserve)
