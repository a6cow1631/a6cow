"""Generate tick-volume-abs-change-lag4-memory-htf from sealed abs-change-median-gap.

Sign(window close displacement) × lag-4 Pearson of look-window absolute
tick-volume changes, mapped to (corr+1)/2.
Uses first differences of tick volume, not the volume level.
Not sealed #1139 median gap. Not sealed #1137 lag-3 or #1136 lag-2.
Turn-density stays closed. Higher moments stay closed.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_median_gap_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_median_gap_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_median_gap_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacmg_z_level|is_tvacmg_arm|tvacmg_.*|TVACMG_.*|TVACMG|TF_TVACMG|_TVACMG.*|TVACMGHTF|THICK_EDGE_TVACMGHTF.*|Tvacmg.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Mm][Gg][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACMG" in tok or "tvacmg" in tok or "Tvacmg" in tok:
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
    "TVACMGHTF": "@@XXTVACMGHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacmg_z_level", "compute_tvacl4_z_level"),
    (
        "assert_tick_volume_abs_change_median_gap_htf_geometry",
        "assert_tick_volume_abs_change_lag4_memory_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_median_gap_htf_runners",
        "register_tick_volume_abs_change_lag4_memory_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_median_gap_htf",
        "strat_tick_volume_abs_change_lag4_memory_htf",
    ),
    ("is_tvacmg_arm", "is_tvacl4_arm"),
    (
        "tick_volume_abs_change_median_gap_htf",
        "tick_volume_abs_change_lag4_memory_htf",
    ),
    (
        "tick-volume-abs-change-median-gap-htf",
        "tick-volume-abs-change-lag4-memory-htf",
    ),
    (
        "tick-volume-abs-change-median-gap",
        "tick-volume-abs-change-lag4-memory",
    ),
    (
        "Tick-Volume-Abs-Change-Median-Gap",
        "Tick-Volume-Abs-Change-Lag4-Memory",
    ),
    ("@@XXTVACMGHTF@@", "TVACL4HTF"),
    ("TvacmgFail", "Tvacl4Fail"),
    ("TvacmgClear", "Tvacl4Clear"),
    ("Tvacmg@@XXBTH@@", "Tvacl4@@XXBTH@@"),
    ("TvacmgMin", "Tvacl4Min"),
    ("Tvacmg", "Tvacl4"),
    ("tvacmg_z", "tvacl4_z"),
    ("tvacmg_level", "tvacl4_level"),
    ("tvacmg_floor", "tvacl4_floor"),
    ("TVACMG_FLOOR", "TVACL4_FLOOR"),
    ("TVACMG_MIN", "TVACL4_MIN"),
    ("tvacmg_min", "tvacl4_min"),
    ("TVACMG_EPS", "TVACL4_EPS"),
    ("tvacmg_eps", "tvacl4_eps"),
    ("TF_TVACMG", "TF_TVACL4"),
    ("_TVACMG", "_TVACL4"),
    ("TVACMG", "TVACL4"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACMGHTF":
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
    'NEXT_FAMILY = "tick-volume-abs-change-turn-density-htf"',
    'NEXT_FAMILY = "tick-volume-abs-change-last-to-mean-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-turn-density-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-last-to-mean-htf"',
)
if "TICK_VOLUME_ABS_CHANGE_MEDIAN_GAP_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_MEDIAN_GAP_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacl4_z_level\(.*?\n    return tvacl4_z, tvacl4_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacl4_z_level(
    bars: np.ndarray,
    look: int,
    tvacl4_eps: float = TVACL4_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-lag4-memory: sign(window close displacement) ×
    lag-4 Pearson of look-window absolute tick-volume changes, mapped
    to (corr+1)/2.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. The memory is the Pearson correlation of
    |Δtv[j]| with |Δtv[j−4]| inside the look window. Sealed #1137 is the
    lag-3 Pearson of those same absolute changes. Sealed #1136 is the
    lag-2 Pearson. Sealed change-size memory is the lag-1 Pearson.
    Held lag-1 memory is that same sealed lag-1 series.

    tvacl4_z=z(signed abs-change-lag4-memory); level=mean(abs-change-lag4-memory).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share, or
    nonzero-diff run. Not sealed #1139 median gap. Turn-density stays
    closed.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    eps = float(tvacl4_eps)
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        changes = []
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if not (np.isfinite(a) and np.isfinite(b)):
                changes.append(np.nan)
            else:
                changes.append(abs(float(b) - float(a)))
        arr = np.asarray(changes, dtype=np.float64)
        if arr.size < 6:
            continue
        left = arr[:-4]
        right = arr[4:]
        mask = np.isfinite(left) & np.isfinite(right)
        if int(np.sum(mask)) < 4:
            continue
        left = left[mask]
        right = right[mask]
        if float(np.std(left)) <= eps or float(np.std(right)) <= eps:
            continue
        corr = float(np.corrcoef(left, right)[0, 1])
        if not np.isfinite(corr):
            continue
        if corr < -1.0:
            corr = -1.0
        if corr > 1.0:
            corr = 1.0
        mem = 0.5 * (corr + 1.0)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * mem
        level_raw[i] = mem
    tvacl4_z = rolling_zscore(signed, look)
    tvacl4_level = rolling_mean(level_raw, look)
    return tvacl4_z, tvacl4_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-lag4-memory: sign(window close displacement)
    × lag-4 Pearson of look-window absolute tick-volume changes,
    mapped to (corr+1)/2. Change series = first difference of tick
    volume, not the volume level. Sealed #1137 is the lag-3 Pearson of
    those same absolute changes. Sealed #1136 is lag-2. Sealed
    change-size memory is lag-1.
  - Arm |tvacl4_z|≥Z_HI ∧ level≥TVACL4_FLOOR → Clear/Fail/Both.
  - Not sealed #1139, #1138, #1137, #1136, #1135, #1133, or #1134.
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
    "Signal: sign(window close displacement) × last look-window absolute tick-volume change minus the window median, divided by abs(median)+1",
    "Signal: sign(window close displacement) × lag-4 Pearson of look-window absolute tick-volume changes, mapped to (corr+1)/2",
)
v = v.replace(
    "Setup: |tvacl4_z|≥Z_HI ∧ mean tick-volume abs-change-lag4-memory≥TVACL4_FLOOR ×Tvacl4Min → Clear/Fail/Both",
    "Setup: |tvacl4_z|≥Z_HI ∧ mean tick-volume abs-change-lag4-memory≥TVACL4_FLOOR ×Tvacl4Min → Clear/Fail/Both",
)
v = v.replace(
    "Setup: |tvacl4_z|≥Z_HI ∧ mean tick-volume abs-change-median-gap≥TVACL4_FLOOR ×Tvacl4Min → Clear/Fail/Both",
    "Setup: |tvacl4_z|≥Z_HI ∧ mean tick-volume abs-change-lag4-memory≥TVACL4_FLOOR ×Tvacl4Min → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-turn-density-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-last-to-mean-htf",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-last-to-mean-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-last-to-mean-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-median-gap Clear/Fail."""',
    '"""Tick-volume-abs-change-lag4-memory Clear/Fail."""',
)
s = s.replace(
    '"""Tick-volume-abs-change-lag4-memory Clear/Fail."""',
    '"""Tick-volume-abs-change-lag4-memory Clear/Fail."""',
)

s = s.replace(
    "TVACL4_FLOOR = 0.39  # mean tick-volume abs-change-median-gap floor; near EURUSD median ~0.390",
    "TVACL4_FLOOR = 0.49  # mean tick-volume abs-change-lag4-memory floor; near EURUSD median ~0.489",
)
s = s.replace(
    "TVACL4_FLOOR = 0.39  # mean tick-volume abs-change-lag4-memory floor; near EURUSD median ~0.390",
    "TVACL4_FLOOR = 0.49  # mean tick-volume abs-change-lag4-memory floor; near EURUSD median ~0.489",
)
s = s.replace(
    "if not is_tvacl4_arm(2.0, 0.50, 1.5, 0.39):",
    "if not is_tvacl4_arm(2.0, 0.58, 1.5, 0.49):",
)
s = s.replace(
    "if is_tvacl4_arm(2.0, 0.20, 1.5, 0.39):",
    "if is_tvacl4_arm(2.0, 0.35, 1.5, 0.49):",
)
s = s.replace(
    "if abs(TVACL4_FLOOR - 0.39) > 1e-12:",
    "if abs(TVACL4_FLOOR - 0.49) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacmg_floor must stay locked at 0.39")',
    'raise RuntimeError("tvacl4_floor must stay locked at 0.49")',
)
s = s.replace(
    'raise RuntimeError("tvacl4_floor must stay locked at 0.39")',
    'raise RuntimeError("tvacl4_floor must stay locked at 0.49")',
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACMG",
        "tvacmg",
        "Tvacmg",
        "median-gap",
        "Median-Gap",
        "turn-density",
        "size-skew",
        "size_skew",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_MEDIAN_GAP_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("median-gap prescreen flag missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_lag4_memory_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_lag4_memory_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_lag4_memory_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacl4 files")
print("preserved", preserve)
