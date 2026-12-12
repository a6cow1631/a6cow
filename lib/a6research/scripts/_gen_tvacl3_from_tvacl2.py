"""Generate tick-volume-abs-change-lag3-memory-htf from sealed abs-change-lag2-memory.

Sign(window close displacement) × lag-3 Pearson of look-window absolute
tick-volume changes, mapped to (corr+1)/2.
Uses first differences of tick volume, not the volume level.
Not sealed #1136 lag-2 memory. Not sealed lag-1 change-size memory.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_lag2_memory_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_lag2_memory_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_lag2_memory_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacl2_z_level|is_tvacl2_arm|tvacl2_.*|TVACL2_.*|TVACL2|TF_TVACL2|_TVACL2.*|TVACL2HTF|THICK_EDGE_TVACL2HTF.*|Tvacl2.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Ll]2[A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACL2" in tok or "tvacl2" in tok or "Tvacl2" in tok:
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
    "TVACL2HTF": "@@XXTVACL2HTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacl2_z_level", "compute_tvacl3_z_level"),
    (
        "assert_tick_volume_abs_change_lag2_memory_htf_geometry",
        "assert_tick_volume_abs_change_lag3_memory_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_lag2_memory_htf_runners",
        "register_tick_volume_abs_change_lag3_memory_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_lag2_memory_htf",
        "strat_tick_volume_abs_change_lag3_memory_htf",
    ),
    ("is_tvacl2_arm", "is_tvacl3_arm"),
    (
        "tick_volume_abs_change_lag2_memory_htf",
        "tick_volume_abs_change_lag3_memory_htf",
    ),
    (
        "tick-volume-abs-change-lag2-memory-htf",
        "tick-volume-abs-change-lag3-memory-htf",
    ),
    (
        "tick-volume-abs-change-lag2-memory",
        "tick-volume-abs-change-lag3-memory",
    ),
    (
        "Tick-Volume-Abs-Change-Lag2-Memory",
        "Tick-Volume-Abs-Change-Lag3-Memory",
    ),
    ("@@XXTVACL2HTF@@", "TVACL3HTF"),
    ("Tvacl2Fail", "Tvacl3Fail"),
    ("Tvacl2Clear", "Tvacl3Clear"),
    ("Tvacl2@@XXBTH@@", "Tvacl3@@XXBTH@@"),
    ("Tvacl2Min", "Tvacl3Min"),
    ("Tvacl2", "Tvacl3"),
    ("tvacl2_z", "tvacl3_z"),
    ("tvacl2_level", "tvacl3_level"),
    ("tvacl2_floor", "tvacl3_floor"),
    ("TVACL2_FLOOR", "TVACL3_FLOOR"),
    ("TVACL2_MIN", "TVACL3_MIN"),
    ("tvacl2_min", "tvacl3_min"),
    ("TVACL2_EPS", "TVACL3_EPS"),
    ("tvacl2_eps", "tvacl3_eps"),
    ("TF_TVACL2", "TF_TVACL3"),
    ("_TVACL2", "_TVACL3"),
    ("TVACL2", "TVACL3"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACL2HTF":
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
    'NEXT_FAMILY = "tick-volume-abs-change-lag1-memory-htf"',
    'NEXT_FAMILY = "tick-volume-abs-change-size-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-lag1-memory-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-size-skew-htf"',
)
if "TICK_VOLUME_ABS_CHANGE_LAG2_MEMORY_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_LAG2_MEMORY_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacl3_z_level\(.*?\n    return tvacl3_z, tvacl3_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacl3_z_level(
    bars: np.ndarray,
    look: int,
    tvacl3_eps: float = TVACL3_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-lag3-memory: sign(window close displacement) ×
    lag-3 Pearson of look-window absolute tick-volume changes, mapped
    to (corr+1)/2.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. The memory is the Pearson correlation of
    |Δtv[j]| with |Δtv[j−3]| inside the look window. Sealed #1136 is the
    lag-2 Pearson of those same absolute changes. Sealed change-size
    memory is the lag-1 Pearson. Held lag-1 memory is that same sealed
    lag-1 series.

    tvacl3_z=z(signed abs-change-lag3-memory); level=mean(abs-change-lag3-memory).
    Not held stay-share, abs-change fall share, flat share, flat-run,
    nonzero-diff share, nonzero-diff run, change-nonzero-run,
    change-series flat-share, change-nonzero-share, zero-share,
    change-flip-share, change-zero-run, change-flat-run,
    change-fall-share, down-share, odd share, even share, modulo
    residue, or flat share.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    eps = float(tvacl3_eps)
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
        if arr.size < 5:
            continue
        left = arr[:-3]
        right = arr[3:]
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
        share = (corr + 1.0) / 2.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvacl3_z = rolling_zscore(signed, look)
    tvacl3_level = rolling_mean(level_raw, look)
    return tvacl3_z, tvacl3_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-lag3-memory: sign(window close displacement)
    × lag-3 Pearson of look-window absolute tick-volume changes,
    mapped to (corr+1)/2. Change series = first difference of tick
    volume, not the volume level. Sealed #1136 is the lag-2 Pearson
    of those same absolute changes. Sealed change-size memory is the
    lag-1 Pearson.
  - Arm |tvacl3_z|≥Z_HI ∧ level≥TVACL3_FLOOR → Clear/Fail/Both.
  - Not sealed #1136, #1135, #1133, or #1134. Held lag-1 memory is
    the sealed lag-1 change-size memory. Not held stay-share,
    abs-change fall share, flat share, flat-run, nonzero-diff share,
    or nonzero-diff run. Not change-nonzero-run, change-series
    flat-share, change-nonzero-share, zero-share, change-flip-share,
    change-zero-run, change-flat-run, change-fall-share, down-share,
    odd share, even share, modulo residue, or flat share.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × lag-2 Pearson of look-window absolute tick-volume changes, mapped to (corr+1)/2",
    "Signal: sign(window close displacement) × lag-3 Pearson of look-window absolute tick-volume changes, mapped to (corr+1)/2",
)
v = v.replace(
    "Setup: |tvacl3_z|≥Z_HI ∧ mean tick-volume abs-change-lag2-memory≥TVACL3_FLOOR ×Tvacl3Min → Clear/Fail/Both",
    "Setup: |tvacl3_z|≥Z_HI ∧ mean tick-volume abs-change-lag3-memory≥TVACL3_FLOOR ×Tvacl3Min → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-lag1-memory-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-size-skew-htf",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-lag3-memory-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-size-skew-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-lag2-memory Clear/Fail."""',
    '"""Tick-volume-abs-change-lag3-memory Clear/Fail."""',
)

s = s.replace(
    "TVACL3_FLOOR = 0.49  # mean tick-volume abs-change-lag2-memory floor; near EURUSD median ~0.493",
    "TVACL3_FLOOR = 0.49  # mean tick-volume abs-change-lag3-memory floor; near EURUSD median ~0.491",
)
s = s.replace(
    "TVACL3_FLOOR = 0.49  # mean tick-volume abs-change-lag3-memory floor; near EURUSD median ~0.493",
    "TVACL3_FLOOR = 0.49  # mean tick-volume abs-change-lag3-memory floor; near EURUSD median ~0.491",
)
s = s.replace(
    "if not is_tvacl3_arm(2.0, 0.58, 1.5, 0.49):",
    "if not is_tvacl3_arm(2.0, 0.58, 1.5, 0.49):",
)
s = s.replace(
    "if is_tvacl3_arm(2.0, 0.35, 1.5, 0.49):",
    "if is_tvacl3_arm(2.0, 0.35, 1.5, 0.49):",
)
s = s.replace(
    "if abs(TVACL3_FLOOR - 0.49) > 1e-12:",
    "if abs(TVACL3_FLOOR - 0.49) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacl3_floor must stay locked at 0.49")',
    'raise RuntimeError("tvacl3_floor must stay locked at 0.49")',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_lag3_memory_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_lag3_memory_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_lag3_memory_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacl3 files")
print("preserved", preserve)
