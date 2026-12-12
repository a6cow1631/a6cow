"""Generate tick-volume-abs-change-ninth-diff-htf from sealed eighth-diff.

Sign(window close displacement) × share of look-window absolute
tick-volume changes whose ninth difference is positive.
Uses first differences of tick volume, not the volume level.
Not sealed #1154. Not sealed #1151. Not sealed #1150. Not sealed #1149.
Not sealed #1148. Not sealed #1147. Held pop stays held: its size form
Spearman versus sealed crackle size is at or above 0.995.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_eighth_diff_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_eighth_diff_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_eighth_diff_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvac8_z_level|is_tvac8_arm|tvac8_.*|TVAC8_.*|TVAC8|TF_TVAC8|_TVAC8.*|TVAC8HTF|THICK_EDGE_TVAC8HTF.*|Tvac8.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc]8[A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVAC8" in tok or "tvac8" in tok or "Tvac8" in tok:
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
    "TVAC8HTF": "@@XXTVAC8HTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvac8_z_level", "compute_tvac9_z_level"),
    (
        "assert_tick_volume_abs_change_eighth_diff_htf_geometry",
        "assert_tick_volume_abs_change_ninth_diff_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_eighth_diff_htf_runners",
        "register_tick_volume_abs_change_ninth_diff_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_eighth_diff_htf",
        "strat_tick_volume_abs_change_ninth_diff_htf",
    ),
    ("is_tvac8_arm", "is_tvac9_arm"),
    (
        "tick_volume_abs_change_eighth_diff_htf",
        "tick_volume_abs_change_ninth_diff_htf",
    ),
    (
        "tick-volume-abs-change-eighth-diff-htf",
        "tick-volume-abs-change-ninth-diff-htf",
    ),
    (
        "tick-volume-abs-change-eighth-diff",
        "tick-volume-abs-change-ninth-diff",
    ),
    ("abs-change-eighth-diff", "abs-change-ninth-diff"),
    ("abs-change eighth-diff", "abs-change ninth-diff"),
    (
        "Tick-Volume-Abs-Change-Eighth-Diff",
        "Tick-Volume-Abs-Change-Ninth-Diff",
    ),
    ("@@XXTVAC8HTF@@", "TVAC9HTF"),
    ("Tvac8Fail", "Tvac9Fail"),
    ("Tvac8Clear", "Tvac9Clear"),
    ("Tvac8@@XXBTH@@", "Tvac9@@XXBTH@@"),
    ("Tvac8Min", "Tvac9Min"),
    ("Tvac8", "Tvac9"),
    ("tvac8_z", "tvac9_z"),
    ("tvac8_level", "tvac9_level"),
    ("tvac8_floor", "tvac9_floor"),
    ("TVAC8_FLOOR", "TVAC9_FLOOR"),
    ("TVAC8_MIN", "TVAC9_MIN"),
    ("tvac8_min", "tvac9_min"),
    ("TVAC8_EPS", "TVAC9_EPS"),
    ("tvac8_eps", "tvac9_eps"),
    ("TF_TVAC8", "TF_TVAC9"),
    ("_TVAC8", "_TVAC9"),
    ("TVAC8", "TVAC9"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVAC8HTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

s = s.replace("Eighth-diff is the share", "Ninth-diff is the share")

NEXT = "tick-volume-abs-change-tenth-diff-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-ninth-diff-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-ninth-diff-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
if "TICK_VOLUME_ABS_CHANGE_EIGHTH_DIFF_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_EIGHTH_DIFF_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def _tvac8_third\(vals, k\):.*?return tvac9_z, tvac9_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute block missing")

new = '''def _tvac9_third(vals, k):
    second = vals[k] - 2.0 * vals[k - 1] + vals[k - 2]
    prev = vals[k - 1] - 2.0 * vals[k - 2] + vals[k - 3]
    return second - prev


def _tvac9_fourth(vals, k):
    return _tvac9_third(vals, k) - _tvac9_third(vals, k - 1)


def _tvac9_fifth(vals, k):
    return _tvac9_fourth(vals, k) - _tvac9_fourth(vals, k - 1)


def _tvac9_sixth(vals, k):
    return _tvac9_fifth(vals, k) - _tvac9_fifth(vals, k - 1)


def _tvac9_seventh(vals, k):
    return _tvac9_sixth(vals, k) - _tvac9_sixth(vals, k - 1)


def _tvac9_eighth(vals, k):
    return _tvac9_seventh(vals, k) - _tvac9_seventh(vals, k - 1)


def compute_tvac9_z_level(
    bars: np.ndarray,
    look: int,
    tvac9_eps: float = TVAC9_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-ninth-diff: sign(window close displacement) ×
    share of look-window absolute tick-volume changes whose ninth
    difference is positive.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Ninth-diff is the share of those absolute
    changes where the change in the eighth difference is positive.
    Sealed #1154 is the positive eighth-difference share of the same
    absolute changes. Sealed #1151 is the positive seventh-difference
    share. Sealed #1150 is the positive fifth-difference share.
    Sealed #1149 is the positive fourth-difference share.
    Sealed #1148 is the positive third-difference share.
    Sealed #1147 is the positive second-difference share.
    Sealed price jerk is the acceleration of log returns, not this
    volume series. Held pop is the positive sixth-difference share and
    stays held because its size form is a rescale of sealed crackle size.

    tvac9_z=z(signed abs-change-ninth-diff); level=mean(abs-change-ninth-diff).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share,
    nonzero-diff run, or the held dir-sign series. Not sealed #1154.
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
    eps = float(tvac9_eps)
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
        if len(vals) < 11:
            continue
        hits = 0
        tot = 0
        for k in range(9, len(vals)):
            ninth = _tvac9_eighth(vals, k) - _tvac9_eighth(vals, k - 1)
            tot += 1
            if ninth > eps:
                hits += 1
        if tot < 3:
            continue
        share = float(hits) / float(tot)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvac9_z = rolling_zscore(signed, look)
    tvac9_level = rolling_mean(level_raw, look)
    return tvac9_z, tvac9_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-ninth-diff: sign(window close displacement)
    × share of look-window absolute tick-volume changes whose ninth
    difference is positive. Change series = first difference of tick
    volume, not the volume level. Sealed #1154 is the positive
    eighth-difference share of those absolute changes. Sealed #1151 is
    the positive seventh-difference share. Sealed #1150 is the positive
    fifth-difference share. Sealed #1149 is the positive
    fourth-difference share. Sealed #1148 is the positive
    third-difference share. Sealed #1147 is the positive
    second-difference share. Sealed price jerk is the acceleration of
    log returns. Held pop is the positive sixth-difference share and
    stays held.
  - Arm |tvac9_z|≥Z_HI ∧ level≥TVAC9_FLOOR → Clear/Fail/Both.
  - Not sealed #1154, #1151, #1150, #1149, #1148, #1147, #1146, #1144,
    #1143, #1142, #1141, #1140, #1139, #1138, #1137, #1136, #1135,
    #1133, or #1134. The closed turn family stays closed. The held
    dir-sign series stays a held rename of stay-run. Volume-level flat
    share stays closed. Not held stay-share, lag-1 memory, last-rank,
    size dispersion, size gini, above-median share, relative size,
    expand share, abs-change fall share, flat share, flat-run,
    nonzero-diff share, or nonzero-diff run. Held #1082 volume-level
    series stays unsealed. Held pop stays held.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume changes whose eighth difference is positive",
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume changes whose ninth difference is positive",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-ninth-diff-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-tenth-diff-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-eighth-diff Clear/Fail."""',
    '"""Tick-volume-abs-change-ninth-diff Clear/Fail."""',
)

s = s.replace(
    "TVAC9_FLOOR = 0.50  # mean tick-volume abs-change-eighth-diff floor; near EURUSD median ~0.497",
    "TVAC9_FLOOR = 0.50  # mean tick-volume abs-change-ninth-diff floor; near EURUSD median ~0.500",
)
s = s.replace(
    "TVAC9_FLOOR = 0.50  # mean tick-volume abs-change-ninth-diff floor; near EURUSD median ~0.497",
    "TVAC9_FLOOR = 0.50  # mean tick-volume abs-change-ninth-diff floor; near EURUSD median ~0.500",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVAC8",
        "tvac8",
        "Tvac8",
        "abs-change-eighth-diff",
        "abs-change eighth-diff",
        "Abs-Change-Eighth-Diff",
        "tick-volume-abs-change-eighth-diff",
        "dir-sign-run",
        "turn-density",
        "size-skew",
        "size_skew",
        "_tvac8_",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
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
if 'NEXT_FAMILY = "tick-volume-abs-change-tenth-diff-htf"' not in v:
    raise SystemExit("next family must be tenth-diff")
if s.count("def _tvac9_third") != 1 or s.count("def compute_tvac9_z_level") != 1:
    raise SystemExit("duplicate ninth-diff helpers")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_ninth_diff_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_ninth_diff_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_ninth_diff_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvac9 files")
print("preserved", preserve)
