"""Generate tick-volume-abs-change-jerk-htf from sealed accel.

Sign(window close displacement) × share of look-window absolute
tick-volume changes whose third difference is positive.
Uses first differences of tick volume, not the volume level.
Not sealed #1147. Not held expand share. Not sealed price jerk.
Dir-sign-run stays a held rename of stay-run.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_accel_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_accel_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_accel_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvaca_z_level|is_tvaca_arm|tvaca_.*|TVACA_.*|TVACA|TF_TVACA|_TVACA.*|TVACAHTF|THICK_EDGE_TVACAHTF.*|Tvaca.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Aa][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACA" in tok or "tvaca" in tok or "Tvaca" in tok:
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
    "TVACAHTF": "@@XXTVACAHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvaca_z_level", "compute_tvacj_z_level"),
    (
        "assert_tick_volume_abs_change_accel_htf_geometry",
        "assert_tick_volume_abs_change_jerk_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_accel_htf_runners",
        "register_tick_volume_abs_change_jerk_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_accel_htf",
        "strat_tick_volume_abs_change_jerk_htf",
    ),
    ("is_tvaca_arm", "is_tvacj_arm"),
    (
        "tick_volume_abs_change_accel_htf",
        "tick_volume_abs_change_jerk_htf",
    ),
    (
        "tick-volume-abs-change-accel-htf",
        "tick-volume-abs-change-jerk-htf",
    ),
    (
        "tick-volume-abs-change-accel",
        "tick-volume-abs-change-jerk",
    ),
    ("abs-change-accel", "abs-change-jerk"),
    ("abs-change accel", "abs-change jerk"),
    (
        "Tick-Volume-Abs-Change-Accel",
        "Tick-Volume-Abs-Change-Jerk",
    ),
    ("@@XXTVACAHTF@@", "TVACJHTF"),
    ("TvacaFail", "TvacjFail"),
    ("TvacaClear", "TvacjClear"),
    ("Tvaca@@XXBTH@@", "Tvacj@@XXBTH@@"),
    ("TvacaMin", "TvacjMin"),
    ("Tvaca", "Tvacj"),
    ("tvaca_z", "tvacj_z"),
    ("tvaca_level", "tvacj_level"),
    ("tvaca_floor", "tvacj_floor"),
    ("TVACA_FLOOR", "TVACJ_FLOOR"),
    ("TVACA_MIN", "TVACJ_MIN"),
    ("tvaca_min", "tvacj_min"),
    ("TVACA_EPS", "TVACJ_EPS"),
    ("tvaca_eps", "tvacj_eps"),
    ("TF_TVACA", "TF_TVACJ"),
    ("_TVACA", "_TVACJ"),
    ("TVACA", "TVACJ"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACAHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

NEXT = "tick-volume-abs-change-snap-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-jerk-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-jerk-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
if "TICK_VOLUME_ABS_CHANGE_ACCEL_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_ACCEL_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacj_z_level\(.*?\n    return tvacj_z, tvacj_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacj_z_level(
    bars: np.ndarray,
    look: int,
    tvacj_eps: float = TVACJ_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-jerk: sign(window close displacement) ×
    share of look-window absolute tick-volume changes whose third
    difference is positive.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Jerk is the share of those absolute
    changes where the change in the second difference is positive.
    Sealed #1147 is the positive second-difference share of the same
    absolute changes. Sealed price jerk is the acceleration of log
    returns, not this volume series.

    tvacj_z=z(signed abs-change-jerk); level=mean(abs-change-jerk).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share,
    nonzero-diff run, or the held dir-sign series. Not sealed #1147.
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
    eps = float(tvacj_eps)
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
        if len(vals) < 5:
            continue
        hits = 0
        tot = 0
        for k in range(3, len(vals)):
            second = vals[k] - 2.0 * vals[k - 1] + vals[k - 2]
            prev = vals[k - 1] - 2.0 * vals[k - 2] + vals[k - 3]
            third = second - prev
            tot += 1
            if third > eps:
                hits += 1
        if tot < 3:
            continue
        share = float(hits) / float(tot)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvacj_z = rolling_zscore(signed, look)
    tvacj_level = rolling_mean(level_raw, look)
    return tvacj_z, tvacj_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-jerk: sign(window close displacement)
    × share of look-window absolute tick-volume changes whose third
    difference is positive. Change series = first difference of tick
    volume, not the volume level. Sealed #1147 is the positive
    second-difference share of those absolute changes. Sealed price
    jerk is the acceleration of log returns.
  - Arm |tvacj_z|≥Z_HI ∧ level≥TVACJ_FLOOR → Clear/Fail/Both.
  - Not sealed #1147, #1146, #1144, #1143, #1142, #1141, #1140,
    #1139, #1138, #1137, #1136, #1135, #1133, or #1134. The closed
    turn family stays closed. The held dir-sign series stays a held
    rename of stay-run. Volume-level flat share stays closed. Not
    held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share, or
    nonzero-diff run. Held #1082 volume-level series stays unsealed.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume changes whose second difference is positive",
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume changes whose third difference is positive",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-jerk-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-snap-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-accel Clear/Fail."""',
    '"""Tick-volume-abs-change-jerk Clear/Fail."""',
)

s = s.replace(
    "TVACJ_FLOOR = 0.55  # mean tick-volume abs-change-jerk floor; near EURUSD median ~0.552",
    "TVACJ_FLOOR = 0.50  # mean tick-volume abs-change-jerk floor; near EURUSD median ~0.504",
)
s = s.replace(
    "if abs(TVACJ_FLOOR - 0.55) > 1e-12:",
    "if abs(TVACJ_FLOOR - 0.50) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacj_floor must stay locked at 0.55")',
    'raise RuntimeError("tvacj_floor must stay locked at 0.50")',
)
s = s.replace(
    "if not is_tvacj_arm(2.0, 0.62, 1.5, 0.55):",
    "if not is_tvacj_arm(2.0, 0.58, 1.5, 0.50):",
)
s = s.replace(
    "if is_tvacj_arm(2.0, 0.40, 1.5, 0.55):",
    "if is_tvacj_arm(2.0, 0.35, 1.5, 0.50):",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACA",
        "tvaca",
        "Tvaca",
        "abs-change-accel",
        "abs-change accel",
        "Abs-Change-Accel",
        "dir-sign-run",
        "turn-density",
        "size-skew",
        "size_skew",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_ACCEL_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("accel prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_MEDIAN_TIME_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("median-time prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_LATE_SHARE_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("late-share prescreen flag missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_jerk_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_jerk_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_jerk_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacj files")
print("preserved", preserve)
