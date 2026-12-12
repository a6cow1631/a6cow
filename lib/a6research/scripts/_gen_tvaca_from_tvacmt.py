"""Generate tick-volume-abs-change-accel-htf from sealed median-time.

Sign(window close displacement) × share of look-window absolute
tick-volume changes whose second difference is positive.
Uses first differences of tick volume, not the volume level.
Not sealed #1146. Not held expand share. Not sealed #535 volume accel.
Dir-sign-run stays a held rename of stay-run.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_median_time_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_median_time_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_median_time_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacmt_z_level|is_tvacmt_arm|tvacmt_.*|TVACMT_.*|TVACMT|TF_TVACMT|_TVACMT.*|TVACMTHTF|THICK_EDGE_TVACMTHTF.*|Tvacmt.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Mm][Tt][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACMT" in tok or "tvacmt" in tok or "Tvacmt" in tok:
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
    "TVACMTHTF": "@@XXTVACMTHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacmt_z_level", "compute_tvaca_z_level"),
    (
        "assert_tick_volume_abs_change_median_time_htf_geometry",
        "assert_tick_volume_abs_change_accel_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_median_time_htf_runners",
        "register_tick_volume_abs_change_accel_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_median_time_htf",
        "strat_tick_volume_abs_change_accel_htf",
    ),
    ("is_tvacmt_arm", "is_tvaca_arm"),
    (
        "tick_volume_abs_change_median_time_htf",
        "tick_volume_abs_change_accel_htf",
    ),
    (
        "tick-volume-abs-change-median-time-htf",
        "tick-volume-abs-change-accel-htf",
    ),
    (
        "tick-volume-abs-change-median-time",
        "tick-volume-abs-change-accel",
    ),
    ("abs-change-median-time", "abs-change-accel"),
    ("abs-change median-time", "abs-change accel"),
    (
        "Tick-Volume-Abs-Change-Median-Time",
        "Tick-Volume-Abs-Change-Accel",
    ),
    ("@@XXTVACMTHTF@@", "TVACAHTF"),
    ("TvacmtFail", "TvacaFail"),
    ("TvacmtClear", "TvacaClear"),
    ("Tvacmt@@XXBTH@@", "Tvaca@@XXBTH@@"),
    ("TvacmtMin", "TvacaMin"),
    ("Tvacmt", "Tvaca"),
    ("tvacmt_z", "tvaca_z"),
    ("tvacmt_level", "tvaca_level"),
    ("tvacmt_floor", "tvaca_floor"),
    ("TVACMT_FLOOR", "TVACA_FLOOR"),
    ("TVACMT_MIN", "TVACA_MIN"),
    ("tvacmt_min", "tvaca_min"),
    ("TVACMT_EPS", "TVACA_EPS"),
    ("tvacmt_eps", "tvaca_eps"),
    ("TF_TVACMT", "TF_TVACA"),
    ("_TVACMT", "_TVACA"),
    ("TVACMT", "TVACA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACMTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

NEXT = "tick-volume-abs-change-jerk-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-accel-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-accel-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
if "TICK_VOLUME_ABS_CHANGE_MEDIAN_TIME_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_MEDIAN_TIME_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvaca_z_level\(.*?\n    return tvaca_z, tvaca_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvaca_z_level(
    bars: np.ndarray,
    look: int,
    tvaca_eps: float = TVACA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-accel: sign(window close displacement) ×
    share of look-window absolute tick-volume changes whose second
    difference is positive.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Accel is the share of those absolute
    changes where |Δtv[j]| − 2|Δtv[j−1]| + |Δtv[j−2]| is positive.
    Held expand share only asks whether the absolute change grew.
    Sealed #535 is the second difference of log tick volume, not this
    absolute-change second difference. Sealed #1146 is the half-mass
    index of the same absolute changes.

    tvaca_z=z(signed abs-change-accel); level=mean(abs-change-accel).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share,
    nonzero-diff run, or the held dir-sign series. Not sealed #1146.
    The closed turn family stays closed.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    eps = float(tvaca_eps)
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
        if len(vals) < 4:
            continue
        hits = 0
        tot = 0
        for k in range(2, len(vals)):
            second = vals[k] - 2.0 * vals[k - 1] + vals[k - 2]
            tot += 1
            if second > eps:
                hits += 1
        if tot < 3:
            continue
        share = float(hits) / float(tot)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvaca_z = rolling_zscore(signed, look)
    tvaca_level = rolling_mean(level_raw, look)
    return tvaca_z, tvaca_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-accel: sign(window close displacement)
    × share of look-window absolute tick-volume changes whose second
    difference is positive. Change series = first difference of tick
    volume, not the volume level. Held expand share only asks whether
    the absolute change grew. Sealed #535 is the second difference of
    log tick volume. Sealed #1146 is the half-mass index of those
    absolute changes.
  - Arm |tvaca_z|≥Z_HI ∧ level≥TVACA_FLOOR → Clear/Fail/Both.
  - Not sealed #1146, #1144, #1143, #1142, #1141, #1140, #1139,
    #1138, #1137, #1136, #1135, #1133, or #1134. The closed turn
    family stays closed. The held dir-sign series stays a held rename
    of stay-run. Volume-level flat share stays closed. Not held
    stay-share, lag-1 memory, last-rank, size dispersion, size gini,
    above-median share, relative size, expand share, abs-change fall
    share, flat share, flat-run, nonzero-diff share, or nonzero-diff
    run. Held #1082 volume-level series stays unsealed.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × first index where cumulative look-window absolute tick-volume change mass reaches half the window sum, divided by length minus one",
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume changes whose second difference is positive",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-accel-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-jerk-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-median-time Clear/Fail."""',
    '"""Tick-volume-abs-change-accel Clear/Fail."""',
)

s = s.replace(
    "TVACA_FLOOR = 0.50  # mean tick-volume abs-change-accel floor; near EURUSD median ~0.498",
    "TVACA_FLOOR = 0.55  # mean tick-volume abs-change-accel floor; near EURUSD median ~0.552",
)
s = s.replace(
    "if abs(TVACA_FLOOR - 0.50) > 1e-12:",
    "if abs(TVACA_FLOOR - 0.55) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvaca_floor must stay locked at 0.50")',
    'raise RuntimeError("tvaca_floor must stay locked at 0.55")',
)
s = s.replace(
    "if not is_tvaca_arm(2.0, 0.58, 1.5, 0.50):",
    "if not is_tvaca_arm(2.0, 0.62, 1.5, 0.55):",
)
s = s.replace(
    "if is_tvaca_arm(2.0, 0.35, 1.5, 0.50):",
    "if is_tvaca_arm(2.0, 0.40, 1.5, 0.55):",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACMT",
        "tvacmt",
        "Tvacmt",
        "median-time",
        "Median-Time",
        "dir-sign-run",
        "turn-density",
        "size-skew",
        "size_skew",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_MEDIAN_TIME_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("median-time prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_LATE_SHARE_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("late-share prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_TROUGH_LAG_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("trough-lag exhausted flag missing")
if "TICK_VOLUME_ABS_CHANGE_PEAK_LAG_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("peak-lag prescreen flag missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_accel_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_accel_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_accel_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvaca files")
print("preserved", preserve)
