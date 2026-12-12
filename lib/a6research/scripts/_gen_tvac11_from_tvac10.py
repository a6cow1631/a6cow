"""Generate tick-volume-abs-change-eleventh-diff-htf from sealed tenth-diff.

Sign(window close displacement) × share of look-window absolute
tick-volume changes whose eleventh difference is positive.
Uses first differences of tick volume, not the volume level.
Not sealed #1157. Not sealed #1155. Not sealed #1154. Not sealed #1151.
Not sealed #1150. Not sealed #1149. Not sealed #1148. Not sealed #1147.
Held pop stays held: its size form Spearman versus sealed crackle size
is at or above 0.995.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_tenth_diff_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_tenth_diff_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_tenth_diff_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvac10_z_level|is_tvac10_arm|tvac10_.*|TVAC10_.*|TVAC10|TF_TVAC10|_TVAC10.*|TVAC10HTF|THICK_EDGE_TVAC10HTF.*|Tvac10.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc]10[A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVAC10" in tok or "tvac10" in tok or "Tvac10" in tok:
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
    "TVAC10HTF": "@@XXTVAC10HTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvac10_z_level", "compute_tvac11_z_level"),
    (
        "assert_tick_volume_abs_change_tenth_diff_htf_geometry",
        "assert_tick_volume_abs_change_eleventh_diff_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_tenth_diff_htf_runners",
        "register_tick_volume_abs_change_eleventh_diff_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_tenth_diff_htf",
        "strat_tick_volume_abs_change_eleventh_diff_htf",
    ),
    ("is_tvac10_arm", "is_tvac11_arm"),
    (
        "tick_volume_abs_change_tenth_diff_htf",
        "tick_volume_abs_change_eleventh_diff_htf",
    ),
    (
        "tick-volume-abs-change-tenth-diff-htf",
        "tick-volume-abs-change-eleventh-diff-htf",
    ),
    (
        "tick-volume-abs-change-tenth-diff",
        "tick-volume-abs-change-eleventh-diff",
    ),
    ("abs-change-tenth-diff", "abs-change-eleventh-diff"),
    ("abs-change tenth-diff", "abs-change eleventh-diff"),
    (
        "Tick-Volume-Abs-Change-Tenth-Diff",
        "Tick-Volume-Abs-Change-Eleventh-Diff",
    ),
    ("@@XXTVAC10HTF@@", "TVAC11HTF"),
    ("Tvac10Fail", "Tvac11Fail"),
    ("Tvac10Clear", "Tvac11Clear"),
    ("Tvac10@@XXBTH@@", "Tvac11@@XXBTH@@"),
    ("Tvac10Min", "Tvac11Min"),
    ("Tvac10", "Tvac11"),
    ("tvac10_z", "tvac11_z"),
    ("tvac10_level", "tvac11_level"),
    ("tvac10_floor", "tvac11_floor"),
    ("TVAC10_FLOOR", "TVAC11_FLOOR"),
    ("TVAC10_MIN", "TVAC11_MIN"),
    ("tvac10_min", "tvac11_min"),
    ("TVAC10_EPS", "TVAC11_EPS"),
    ("tvac10_eps", "tvac11_eps"),
    ("TF_TVAC10", "TF_TVAC11"),
    ("_TVAC10", "_TVAC11"),
    ("TVAC10", "TVAC11"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVAC10HTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

s = s.replace("Tenth-diff is the share", "Eleventh-diff is the share")

NEXT = "tick-volume-abs-change-twelfth-diff-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-eleventh-diff-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-eleventh-diff-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
if "TICK_VOLUME_ABS_CHANGE_TENTH_DIFF_ZERO_FAMILY_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_TENTH_DIFF_ZERO_FAMILY_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def _tvac10_third\(vals, k\):.*?return tvac11_z, tvac11_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute block missing")

new = '''def _tvac11_third(vals, k):
    second = vals[k] - 2.0 * vals[k - 1] + vals[k - 2]
    prev = vals[k - 1] - 2.0 * vals[k - 2] + vals[k - 3]
    return second - prev


def _tvac11_fourth(vals, k):
    return _tvac11_third(vals, k) - _tvac11_third(vals, k - 1)


def _tvac11_fifth(vals, k):
    return _tvac11_fourth(vals, k) - _tvac11_fourth(vals, k - 1)


def _tvac11_sixth(vals, k):
    return _tvac11_fifth(vals, k) - _tvac11_fifth(vals, k - 1)


def _tvac11_seventh(vals, k):
    return _tvac11_sixth(vals, k) - _tvac11_sixth(vals, k - 1)


def _tvac11_eighth(vals, k):
    return _tvac11_seventh(vals, k) - _tvac11_seventh(vals, k - 1)


def _tvac11_ninth(vals, k):
    return _tvac11_eighth(vals, k) - _tvac11_eighth(vals, k - 1)


def _tvac11_tenth(vals, k):
    return _tvac11_ninth(vals, k) - _tvac11_ninth(vals, k - 1)


def compute_tvac11_z_level(
    bars: np.ndarray,
    look: int,
    tvac11_eps: float = TVAC11_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-eleventh-diff: sign(window close displacement) ×
    share of look-window absolute tick-volume changes whose eleventh
    difference is positive.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Eleventh-diff is the share of those absolute
    changes where the change in the tenth difference is positive.
    Sealed #1157 is the positive tenth-difference share of the same
    absolute changes. Sealed #1155 is the positive ninth-difference
    share. Sealed #1154 is the positive eighth-difference share.
    Sealed #1151 is the positive seventh-difference share.
    Sealed #1150 is the positive fifth-difference share.
    Sealed #1149 is the positive fourth-difference share.
    Sealed #1148 is the positive third-difference share.
    Sealed #1147 is the positive second-difference share.
    Sealed price jerk is the acceleration of log returns, not this
    volume series. Held pop is the positive sixth-difference share and
    stays held because its size form is a rescale of sealed crackle size.

    tvac11_z=z(signed abs-change-eleventh-diff); level=mean(abs-change-eleventh-diff).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share,
    nonzero-diff run, or the held dir-sign series. Not sealed #1157.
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
    eps = float(tvac11_eps)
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
        if len(vals) < 13:
            continue
        hits = 0
        tot = 0
        for k in range(11, len(vals)):
            eleventh = _tvac11_tenth(vals, k) - _tvac11_tenth(vals, k - 1)
            tot += 1
            if eleventh > eps:
                hits += 1
        if tot < 3:
            continue
        share = float(hits) / float(tot)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvac11_z = rolling_zscore(signed, look)
    tvac11_level = rolling_mean(level_raw, look)
    return tvac11_z, tvac11_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-eleventh-diff: sign(window close displacement)
    × share of look-window absolute tick-volume changes whose eleventh
    difference is positive. Change series = first difference of tick
    volume, not the volume level. Sealed #1157 is the positive
    tenth-difference share of those absolute changes. Sealed #1155 is
    the positive ninth-difference share. Sealed #1154 is the positive
    eighth-difference share. Sealed #1151 is the positive
    seventh-difference share. Sealed #1150 is the positive
    fifth-difference share. Sealed #1149 is the positive
    fourth-difference share. Sealed #1148 is the positive
    third-difference share. Sealed #1147 is the positive
    second-difference share. Sealed price jerk is the acceleration of
    log returns. Held pop is the positive sixth-difference share and
    stays held.
  - Arm |tvac11_z|≥Z_HI ∧ level≥TVAC11_FLOOR → Clear/Fail/Both.
  - Not sealed #1157, #1155, #1154, #1151, #1150, #1149, #1148, #1147,
    #1146, #1144, #1143, #1142, #1141, #1140, #1139, #1138, #1137,
    #1136, #1135, #1133, or #1134. The closed turn family stays closed.
    The held dir-sign series stays a held rename of stay-run.
    Volume-level flat share stays closed. Not held stay-share, lag-1
    memory, last-rank, size dispersion, size gini, above-median share,
    relative size, expand share, abs-change fall share, flat share,
    flat-run, nonzero-diff share, or nonzero-diff run. Held #1082
    volume-level series stays unsealed. Held pop stays held.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume changes whose tenth difference is positive",
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume changes whose eleventh difference is positive",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-eleventh-diff-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-twelfth-diff-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-tenth-diff Clear/Fail."""',
    '"""Tick-volume-abs-change-eleventh-diff Clear/Fail."""',
)

s = s.replace(
    "TVAC11_FLOOR = 0.50  # mean tick-volume abs-change-tenth-diff floor; near EURUSD median ~0.500",
    "TVAC11_FLOOR = 0.50  # mean tick-volume abs-change-eleventh-diff floor; near EURUSD median ~0.500",
)
s = s.replace(
    "TVAC11_FLOOR = 0.50  # mean tick-volume abs-change-eleventh-diff floor; near EURUSD median ~0.497",
    "TVAC11_FLOOR = 0.50  # mean tick-volume abs-change-eleventh-diff floor; near EURUSD median ~0.500",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVAC10",
        "tvac10",
        "Tvac10",
        "abs-change-tenth-diff",
        "abs-change tenth-diff",
        "Abs-Change-Tenth-Diff",
        "tick-volume-abs-change-tenth-diff",
        "dir-sign-run",
        "turn-density",
        "size-skew",
        "size_skew",
        "_tvac10_",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_TENTH_DIFF_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("tenth-diff zero-family flag missing")
if "TICK_VOLUME_ABS_CHANGE_NINTH_DIFF_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("ninth-diff prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_EIGHTH_DIFF_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("eighth-diff prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_SEVENTH_DIFF_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("seventh-diff prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_CRACKLE_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("crackle zero-family flag missing")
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
if "CLAIMABLE = 0.002782" not in v:
    raise SystemExit("CLAIMABLE must stay 0.002782")
if 'NEXT_FAMILY = "tick-volume-abs-change-twelfth-diff-htf"' not in v:
    raise SystemExit("next family must be twelfth-diff")
if s.count("def _tvac11_third") != 1 or s.count("def compute_tvac11_z_level") != 1:
    raise SystemExit("duplicate eleventh-diff helpers")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_eleventh_diff_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_eleventh_diff_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_eleventh_diff_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvac11 files")
print("preserved", preserve)
