"""Generate tick-volume-abs-change-crackle-htf from sealed snap.

Sign(window close displacement) × share of look-window absolute
tick-volume changes whose fifth difference is positive.
Uses first differences of tick volume, not the volume level.
Not sealed #1149. Not sealed #1148. Not sealed #1147. Not held expand
share. Not sealed price jerk. Dir-sign-run stays a held rename of
stay-run.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_snap_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_snap_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_snap_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacsn_z_level|is_tvacsn_arm|tvacsn_.*|TVACSN_.*|TVACSN|TF_TVACSN|_TVACSN.*|TVACSNHTF|THICK_EDGE_TVACSNHTF.*|Tvacsn.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Ss][Nn][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACSN" in tok or "tvacsn" in tok or "Tvacsn" in tok:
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
    "TVACSNHTF": "@@XXTVACSNHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacsn_z_level", "compute_tvacck_z_level"),
    (
        "assert_tick_volume_abs_change_snap_htf_geometry",
        "assert_tick_volume_abs_change_crackle_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_snap_htf_runners",
        "register_tick_volume_abs_change_crackle_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_snap_htf",
        "strat_tick_volume_abs_change_crackle_htf",
    ),
    ("is_tvacsn_arm", "is_tvacck_arm"),
    (
        "tick_volume_abs_change_snap_htf",
        "tick_volume_abs_change_crackle_htf",
    ),
    (
        "tick-volume-abs-change-snap-htf",
        "tick-volume-abs-change-crackle-htf",
    ),
    (
        "tick-volume-abs-change-snap",
        "tick-volume-abs-change-crackle",
    ),
    ("abs-change-snap", "abs-change-crackle"),
    ("abs-change snap", "abs-change crackle"),
    (
        "Tick-Volume-Abs-Change-Snap",
        "Tick-Volume-Abs-Change-Crackle",
    ),
    ("@@XXTVACSNHTF@@", "TVACCKHTF"),
    ("TvacsnFail", "TvacckFail"),
    ("TvacsnClear", "TvacckClear"),
    ("Tvacsn@@XXBTH@@", "Tvacck@@XXBTH@@"),
    ("TvacsnMin", "TvacckMin"),
    ("Tvacsn", "Tvacck"),
    ("tvacsn_z", "tvacck_z"),
    ("tvacsn_level", "tvacck_level"),
    ("tvacsn_floor", "tvacck_floor"),
    ("TVACSN_FLOOR", "TVACCK_FLOOR"),
    ("TVACSN_MIN", "TVACCK_MIN"),
    ("tvacsn_min", "tvacck_min"),
    ("TVACSN_EPS", "TVACCK_EPS"),
    ("tvacsn_eps", "tvacck_eps"),
    ("TF_TVACSN", "TF_TVACCK"),
    ("_TVACSN", "_TVACCK"),
    ("TVACSN", "TVACCK"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACSNHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

s = s.replace("Snap is the share", "Crackle is the share")

NEXT = "tick-volume-abs-change-pop-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-crackle-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-crackle-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
if "TICK_VOLUME_ABS_CHANGE_SNAP_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_SNAP_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacck_z_level\(.*?\n    return tvacck_z, tvacck_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacck_z_level(
    bars: np.ndarray,
    look: int,
    tvacck_eps: float = TVACCK_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-crackle: sign(window close displacement) ×
    share of look-window absolute tick-volume changes whose fifth
    difference is positive.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Crackle is the share of those absolute
    changes where the change in the fourth difference is positive.
    Sealed #1149 is the positive fourth-difference share of the same
    absolute changes. Sealed #1148 is the positive third-difference
    share. Sealed #1147 is the positive second-difference share.
    Sealed price jerk is the acceleration of log returns, not this
    volume series.

    tvacck_z=z(signed abs-change-crackle); level=mean(abs-change-crackle).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share,
    nonzero-diff run, or the held dir-sign series. Not sealed #1149.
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
    eps = float(tvacck_eps)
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
        if len(vals) < 7:
            continue
        hits = 0
        tot = 0
        for k in range(5, len(vals)):
            second = vals[k] - 2.0 * vals[k - 1] + vals[k - 2]
            prev = vals[k - 1] - 2.0 * vals[k - 2] + vals[k - 3]
            third = second - prev
            second_prev = vals[k - 1] - 2.0 * vals[k - 2] + vals[k - 3]
            prev_prev = vals[k - 2] - 2.0 * vals[k - 3] + vals[k - 4]
            third_prev = second_prev - prev_prev
            fourth = third - third_prev
            second_pp = vals[k - 2] - 2.0 * vals[k - 3] + vals[k - 4]
            prev_pp = vals[k - 3] - 2.0 * vals[k - 4] + vals[k - 5]
            third_pp = second_pp - prev_pp
            fourth_prev = third_prev - third_pp
            fifth = fourth - fourth_prev
            tot += 1
            if fifth > eps:
                hits += 1
        if tot < 3:
            continue
        share = float(hits) / float(tot)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvacck_z = rolling_zscore(signed, look)
    tvacck_level = rolling_mean(level_raw, look)
    return tvacck_z, tvacck_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-crackle: sign(window close displacement)
    × share of look-window absolute tick-volume changes whose fifth
    difference is positive. Change series = first difference of tick
    volume, not the volume level. Sealed #1149 is the positive
    fourth-difference share of those absolute changes. Sealed #1148 is
    the positive third-difference share. Sealed #1147 is the positive
    second-difference share. Sealed price jerk is the acceleration of
    log returns.
  - Arm |tvacck_z|≥Z_HI ∧ level≥TVACCK_FLOOR → Clear/Fail/Both.
  - Not sealed #1149, #1148, #1147, #1146, #1144, #1143, #1142, #1141,
    #1140, #1139, #1138, #1137, #1136, #1135, #1133, or #1134. The
    closed turn family stays closed. The held dir-sign series stays a
    held rename of stay-run. Volume-level flat share stays closed. Not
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
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume changes whose fourth difference is positive",
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume changes whose fifth difference is positive",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-crackle-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-pop-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-snap Clear/Fail."""',
    '"""Tick-volume-abs-change-crackle Clear/Fail."""',
)

s = s.replace(
    "TVACCK_FLOOR = 0.49  # mean tick-volume abs-change-crackle floor; near EURUSD median ~0.489",
    "TVACCK_FLOOR = 0.50  # mean tick-volume abs-change-crackle floor; near EURUSD median ~0.500",
)
s = s.replace(
    "if abs(TVACCK_FLOOR - 0.49) > 1e-12:",
    "if abs(TVACCK_FLOOR - 0.50) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacck_floor must stay locked at 0.49")',
    'raise RuntimeError("tvacck_floor must stay locked at 0.50")',
)
s = s.replace(
    "if not is_tvacck_arm(2.0, 0.57, 1.5, 0.49):",
    "if not is_tvacck_arm(2.0, 0.58, 1.5, 0.50):",
)
s = s.replace(
    "if is_tvacck_arm(2.0, 0.34, 1.5, 0.49):",
    "if is_tvacck_arm(2.0, 0.35, 1.5, 0.50):",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACSN",
        "tvacsn",
        "Tvacsn",
        "abs-change-snap",
        "abs-change snap",
        "Abs-Change-Snap",
        "dir-sign-run",
        "turn-density",
        "size-skew",
        "size_skew",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_SNAP_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("snap prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_JERK_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("jerk prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_ACCEL_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("accel prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_MEDIAN_TIME_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("median-time prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_LATE_SHARE_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("late-share prescreen flag missing")
if "ENABLE = False" not in v:
    raise SystemExit("ENABLE must stay false")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_crackle_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_crackle_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_crackle_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacck files")
print("preserved", preserve)
