"""Generate tick-volume-abs-change-max-share-htf from sealed abs-change-lag3-memory.

Sign(window close displacement) × largest absolute tick-volume change
divided by the window sum of those absolute changes.
Uses first differences of tick volume, not the volume level.
Not sealed change-size gini or dispersion. Size-skew stays closed.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_lag3_memory_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_lag3_memory_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_lag3_memory_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacl3_z_level|is_tvacl3_arm|tvacl3_.*|TVACL3_.*|TVACL3|TF_TVACL3|_TVACL3.*|TVACL3HTF|THICK_EDGE_TVACL3HTF.*|Tvacl3.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Ll]3[A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACL3" in tok or "tvacl3" in tok or "Tvacl3" in tok:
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
    "TVACL3HTF": "@@XXTVACL3HTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacl3_z_level", "compute_tvacms_z_level"),
    (
        "assert_tick_volume_abs_change_lag3_memory_htf_geometry",
        "assert_tick_volume_abs_change_max_share_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_lag3_memory_htf_runners",
        "register_tick_volume_abs_change_max_share_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_lag3_memory_htf",
        "strat_tick_volume_abs_change_max_share_htf",
    ),
    ("is_tvacl3_arm", "is_tvacms_arm"),
    (
        "tick_volume_abs_change_lag3_memory_htf",
        "tick_volume_abs_change_max_share_htf",
    ),
    (
        "tick-volume-abs-change-lag3-memory-htf",
        "tick-volume-abs-change-max-share-htf",
    ),
    (
        "tick-volume-abs-change-lag3-memory",
        "tick-volume-abs-change-max-share",
    ),
    (
        "Tick-Volume-Abs-Change-Lag3-Memory",
        "Tick-Volume-Abs-Change-Max-Share",
    ),
    ("@@XXTVACL3HTF@@", "TVACMSHTF"),
    ("Tvacl3Fail", "TvacmsFail"),
    ("Tvacl3Clear", "TvacmsClear"),
    ("Tvacl3@@XXBTH@@", "Tvacms@@XXBTH@@"),
    ("Tvacl3Min", "TvacmsMin"),
    ("Tvacl3", "Tvacms"),
    ("tvacl3_z", "tvacms_z"),
    ("tvacl3_level", "tvacms_level"),
    ("tvacl3_floor", "tvacms_floor"),
    ("TVACL3_FLOOR", "TVACMS_FLOOR"),
    ("TVACL3_MIN", "TVACMS_MIN"),
    ("tvacl3_min", "tvacms_min"),
    ("TVACL3_EPS", "TVACMS_EPS"),
    ("tvacl3_eps", "tvacms_eps"),
    ("TF_TVACL3", "TF_TVACMS"),
    ("_TVACL3", "_TVACMS"),
    ("TVACL3", "TVACMS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACL3HTF":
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
    'NEXT_FAMILY = "tick-volume-abs-change-size-skew-htf"',
    'NEXT_FAMILY = "tick-volume-abs-change-median-gap-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-size-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-median-gap-htf"',
)
if "TICK_VOLUME_ABS_CHANGE_LAG3_MEMORY_ZERO_FAMILY_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_LAG3_MEMORY_ZERO_FAMILY_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacms_z_level\(.*?\n    return tvacms_z, tvacms_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacms_z_level(
    bars: np.ndarray,
    look: int,
    tvacms_eps: float = TVACMS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-max-share: sign(window close displacement) ×
    largest look-window absolute tick-volume change divided by the sum
    of those absolute changes.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Max share is max(|Δtv|) / sum(|Δtv|) inside
    the look window. Sealed change-size gini and dispersion use the same
    absolute-change series but are not this ratio. Size-skew stays closed.

    tvacms_z=z(signed abs-change-max-share); level=mean(abs-change-max-share).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share, or
    nonzero-diff run.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    eps = float(tvacms_eps)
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
                continue
            changes.append(abs(float(b) - float(a)))
        if len(changes) < 3:
            continue
        arr = np.asarray(changes, dtype=np.float64)
        total = float(np.sum(arr))
        if total <= eps:
            continue
        share = float(np.max(arr)) / total
        if share < 0.0:
            share = 0.0
        if share > 1.0:
            share = 1.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvacms_z = rolling_zscore(signed, look)
    tvacms_level = rolling_mean(level_raw, look)
    return tvacms_z, tvacms_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-max-share: sign(window close displacement)
    × largest look-window absolute tick-volume change divided by the
    sum of those absolute changes. Change series = first difference
    of tick volume, not the volume level. Sealed change-size gini and
    dispersion use the same absolute-change series and are not this
    ratio. Size-skew stays closed.
  - Arm |tvacms_z|≥Z_HI ∧ level≥TVACMS_FLOOR → Clear/Fail/Both.
  - Not sealed #1137, #1136, #1135, #1133, or #1134. Not held
    stay-share, lag-1 memory, last-rank, size dispersion, size gini,
    above-median share, relative size, expand share, abs-change fall
    share, flat share, flat-run, nonzero-diff share, or nonzero-diff
    run.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × lag-3 Pearson of look-window absolute tick-volume changes, mapped to (corr+1)/2",
    "Signal: sign(window close displacement) × largest look-window absolute tick-volume change divided by the sum of those absolute changes",
)
v = v.replace(
    "Setup: |tvacms_z|≥Z_HI ∧ mean tick-volume abs-change-lag3-memory≥TVACMS_FLOOR ×TvacmsMin → Clear/Fail/Both",
    "Setup: |tvacms_z|≥Z_HI ∧ mean tick-volume abs-change-max-share≥TVACMS_FLOOR ×TvacmsMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-size-skew-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-median-gap-htf",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-max-share-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-median-gap-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-lag3-memory Clear/Fail."""',
    '"""Tick-volume-abs-change-max-share Clear/Fail."""',
)

s = s.replace(
    "TVACMS_FLOOR = 0.49  # mean tick-volume abs-change-lag3-memory floor; near EURUSD median ~0.491",
    "TVACMS_FLOOR = 0.16  # mean tick-volume abs-change-max-share floor; near EURUSD median ~0.161",
)
s = s.replace(
    "TVACMS_FLOOR = 0.49  # mean tick-volume abs-change-max-share floor; near EURUSD median ~0.491",
    "TVACMS_FLOOR = 0.16  # mean tick-volume abs-change-max-share floor; near EURUSD median ~0.161",
)
s = s.replace(
    "if not is_tvacms_arm(2.0, 0.58, 1.5, 0.49):",
    "if not is_tvacms_arm(2.0, 0.20, 1.5, 0.16):",
)
s = s.replace(
    "if is_tvacms_arm(2.0, 0.35, 1.5, 0.49):",
    "if is_tvacms_arm(2.0, 0.10, 1.5, 0.16):",
)
s = s.replace(
    "if abs(TVACMS_FLOOR - 0.49) > 1e-12:",
    "if abs(TVACMS_FLOOR - 0.16) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacms_floor must stay locked at 0.49")',
    'raise RuntimeError("tvacms_floor must stay locked at 0.16")',
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACL3",
        "tvacl3",
        "Tvacl3",
        "lag3",
        "Lag3",
        "LAG3",
        "size-skew",
        "size_skew",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
leftover = [
    item
    for item in leftover
    if item != "family:LAG3"
]
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_LAG3_MEMORY_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("lag3 exhausted flag missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_max_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_max_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_max_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacms files")
print("preserved", preserve)
