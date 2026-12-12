"""Generate tick-volume-abs-change-nineteenth-diff-htf from sealed eighteenth-diff.

Sign(window close displacement) × share of look-window absolute
tick-volume changes whose nineteenth difference is positive.
Uses first differences of tick volume, not the volume level.
Not sealed #1170. Not sealed #1168. Not sealed #1167. Not sealed #1165. Not sealed #1164.
Not sealed #1163. Not sealed #1161. Not sealed #1159. Not sealed #1157.
Not sealed #1155. Not sealed #1154. Not sealed #1151. Not sealed #1150.
Not sealed #1149. Not sealed #1148. Not sealed #1147. Held pop stays held:
its size form Spearman versus sealed crackle size is at or above 0.995.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_eighteenth_diff_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_eighteenth_diff_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_eighteenth_diff_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvac18_z_level|is_tvac18_arm|tvac18_.*|TVAC18_.*|TVAC18|TF_TVAC18|_TVAC18.*|TVAC18HTF|THICK_EDGE_TVAC18HTF.*|Tvac18.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc]17[A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVAC18" in tok or "tvac18" in tok or "Tvac18" in tok:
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
    "TVAC18HTF": "@@XXTVAC18HTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvac18_z_level", "compute_tvac19_z_level"),
    (
        "assert_tick_volume_abs_change_eighteenth_diff_htf_geometry",
        "assert_tick_volume_abs_change_nineteenth_diff_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_eighteenth_diff_htf_runners",
        "register_tick_volume_abs_change_nineteenth_diff_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_eighteenth_diff_htf",
        "strat_tick_volume_abs_change_nineteenth_diff_htf",
    ),
    ("is_tvac18_arm", "is_tvac19_arm"),
    (
        "tick_volume_abs_change_eighteenth_diff_htf",
        "tick_volume_abs_change_nineteenth_diff_htf",
    ),
    (
        "tick-volume-abs-change-eighteenth-diff-htf",
        "tick-volume-abs-change-nineteenth-diff-htf",
    ),
    (
        "tick-volume-abs-change-eighteenth-diff",
        "tick-volume-abs-change-nineteenth-diff",
    ),
    ("abs-change-eighteenth-diff", "abs-change-nineteenth-diff"),
    ("abs-change eighteenth-diff", "abs-change nineteenth-diff"),
    (
        "Tick-Volume-Abs-Change-Eighteenth-Diff",
        "Tick-Volume-Abs-Change-Nineteenth-Diff",
    ),
    ("@@XXTVAC18HTF@@", "TVAC19HTF"),
    ("Tvac18Fail", "Tvac19Fail"),
    ("Tvac18Clear", "Tvac19Clear"),
    ("Tvac18@@XXBTH@@", "Tvac19@@XXBTH@@"),
    ("Tvac18Min", "Tvac19Min"),
    ("Tvac18", "Tvac19"),
    ("tvac18_z", "tvac19_z"),
    ("tvac18_level", "tvac19_level"),
    ("tvac18_floor", "tvac19_floor"),
    ("TVAC18_FLOOR", "TVAC19_FLOOR"),
    ("TVAC18_MIN", "TVAC19_MIN"),
    ("tvac18_min", "tvac19_min"),
    ("TVAC18_EPS", "TVAC19_EPS"),
    ("tvac18_eps", "tvac19_eps"),
    ("TF_TVAC18", "TF_TVAC19"),
    ("_TVAC18", "_TVAC19"),
    ("TVAC18", "TVAC19"),
    ("_tvac18_eighteenth", "_tvac19_eighteenth"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVAC18HTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

s = s.replace("Eighteenth-diff is the share", "Nineteenth-diff is the share")

NEXT = "tick-volume-abs-change-twentieth-diff-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-nineteenth-diff-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-nineteenth-diff-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
if "TICK_VOLUME_ABS_CHANGE_EIGHTEENTH_DIFF_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_EIGHTEENTH_DIFF_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def _tvac1[89]_eighteenth\(vals, k\):.*?return tvac19_z, tvac19_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute block missing")

new = '''def _tvac19_nineteenth(vals, k):
    """Nineteenth finite difference as the binomial expansion of Δ^19."""
    return (
        vals[k]
        - 19.0 * vals[k - 1]
        + 171.0 * vals[k - 2]
        - 969.0 * vals[k - 3]
        + 3876.0 * vals[k - 4]
        - 11628.0 * vals[k - 5]
        + 27132.0 * vals[k - 6]
        - 50388.0 * vals[k - 7]
        + 75582.0 * vals[k - 8]
        - 92378.0 * vals[k - 9]
        + 92378.0 * vals[k - 10]
        - 75582.0 * vals[k - 11]
        + 50388.0 * vals[k - 12]
        - 27132.0 * vals[k - 13]
        + 11628.0 * vals[k - 14]
        - 3876.0 * vals[k - 15]
        + 969.0 * vals[k - 16]
        - 171.0 * vals[k - 17]
        + 19.0 * vals[k - 18]
        - vals[k - 19]
    )


def compute_tvac19_z_level(
    bars: np.ndarray,
    look: int,
    tvac19_eps: float = TVAC19_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-nineteenth-diff: sign(window close displacement) ×
    share of look-window absolute tick-volume changes whose nineteenth
    difference is positive.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Nineteenth-diff is the share of those absolute
    changes where the change in the eighteenth difference is positive.
    Sealed #1170 is the positive eighteenth-difference share of the same
    absolute changes. Sealed #1168 is the positive seventeenth-difference
    share. Sealed #1167 is the positive sixteenth-difference
    share. Sealed #1165 is the positive fifteenth-difference share.
    Sealed #1164 is the positive fourteenth-difference share.
    Sealed #1163 is the positive thirteenth-difference share.
    Sealed #1161 is the positive twelfth-difference share.
    Sealed #1159 is the positive eleventh-difference share.
    Sealed #1157 is the positive tenth-difference share.
    Sealed #1155 is the positive ninth-difference share.
    Sealed #1154 is the positive eighth-difference share.
    Sealed #1151 is the positive seventh-difference share.
    Sealed #1150 is the positive fifth-difference share.
    Sealed #1149 is the positive fourth-difference share.
    Sealed #1148 is the positive third-difference share.
    Sealed #1147 is the positive second-difference share.
    Sealed price jerk is the acceleration of log returns, not this
    volume series. Held pop is the positive sixth-difference share and
    stays held because its size form is a rescale of sealed crackle size.

    tvac19_z=z(signed abs-change-nineteenth-diff); level=mean(abs-change-nineteenth-diff).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share,
    nonzero-diff run, or the held dir-sign series. Not sealed #1170.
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
    eps = float(tvac19_eps)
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
        if len(vals) < 21:
            continue
        hits = 0
        tot = 0
        for k in range(19, len(vals)):
            nineteenth = _tvac19_nineteenth(vals, k)
            tot += 1
            if nineteenth > eps:
                hits += 1
        if tot < 3:
            continue
        share = float(hits) / float(tot)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvac19_z = rolling_zscore(signed, look)
    tvac19_level = rolling_mean(level_raw, look)
    return tvac19_z, tvac19_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-nineteenth-diff: sign(window close displacement)
    × share of look-window absolute tick-volume changes whose nineteenth
    difference is positive. Change series = first difference of tick
    volume, not the volume level. Sealed #1170 is the positive
    eighteenth-difference share of those absolute changes. Sealed #1168
    is the positive seventeenth-difference share. Sealed #1167
    is the positive sixteenth-difference share. Sealed #1165
    is the positive fifteenth-difference share. Sealed #1164
    is the positive fourteenth-difference share. Sealed #1163 is the
    positive thirteenth-difference share. Sealed #1161 is the positive
    twelfth-difference share. Sealed #1159 is the positive
    eleventh-difference share. Sealed #1157 is the positive
    tenth-difference share. Sealed #1155 is the positive
    ninth-difference share. Sealed #1154 is the positive
    eighth-difference share. Sealed #1151 is the positive
    seventh-difference share. Sealed #1150 is the positive
    fifth-difference share. Sealed #1149 is the positive
    fourth-difference share. Sealed #1148 is the positive
    third-difference share. Sealed #1147 is the positive
    second-difference share. Sealed price jerk is the acceleration of
    log returns. Held pop is the positive sixth-difference share and
    stays held.
  - Arm |tvac19_z|≥Z_HI ∧ level≥TVAC19_FLOOR → Clear/Fail/Both.
  - Not sealed #1170, #1168, #1167, #1165, #1164, #1163, #1161, #1159, #1157,
    #1155, #1154, #1151, #1150, #1149, #1148, #1147, #1146, #1144,
    #1143, #1142, #1141, #1140, #1139, #1138, #1137, #1136, #1135,
    #1133, or #1134. The closed turn family stays closed. The held dir-sign
    series stays a held rename of stay-run. Volume-level flat share
    stays closed. Not held stay-share, lag-1 memory, last-rank, size
    dispersion, size gini, above-median share, relative size, expand
    share, abs-change fall share, flat share, flat-run, nonzero-diff
    share, or nonzero-diff run. Held #1082 volume-level series stays
    unsealed. Held pop stays held.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume changes whose eighteenth difference is positive",
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume changes whose nineteenth difference is positive",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-nineteenth-diff-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-twentieth-diff-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-eighteenth-diff Clear/Fail."""',
    '"""Tick-volume-abs-change-nineteenth-diff Clear/Fail."""',
)

s = s.replace(
    "TVAC19_FLOOR = 0.50  # mean tick-volume abs-change-eighteenth-diff floor; near EURUSD median ~0.500",
    "TVAC19_FLOOR = 0.50  # mean tick-volume abs-change-nineteenth-diff floor; near EURUSD median ~0.500",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVAC18",
        "tvac18",
        "Tvac18",
        "abs-change-eighteenth-diff",
        "abs-change eighteenth-diff",
        "Abs-Change-Eighteenth-Diff",
        "tick-volume-abs-change-eighteenth-diff",
        "dir-sign-run",
        "turn-density",
        "size-skew",
        "size_skew",
        "_tvac18_",
        "_tvac19_eighteenth",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_EIGHTEENTH_DIFF_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("eighteenth-diff prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_SIXTEENTH_DIFF_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("sixteenth-diff prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_FIFTEENTH_DIFF_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("fifteenth-diff zero-family flag missing")
if "TICK_VOLUME_ABS_CHANGE_FOURTEENTH_DIFF_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("fourteenth-diff zero-family flag missing")
if "TICK_VOLUME_ABS_CHANGE_THIRTEENTH_DIFF_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("thirteenth-diff prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_TWELFTH_DIFF_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("twelfth-diff zero-family flag missing")
if "TICK_VOLUME_ABS_CHANGE_ELEVENTH_DIFF_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("eleventh-diff prescreen flag missing")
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
if 'NEXT_FAMILY = "tick-volume-abs-change-twentieth-diff-htf"' not in v:
    raise SystemExit("next family must be twentieth-diff")
if s.count("def _tvac19_nineteenth") != 1 or s.count("def compute_tvac19_z_level") != 1:
    raise SystemExit("duplicate nineteenth-diff helpers")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_nineteenth_diff_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_nineteenth_diff_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_nineteenth_diff_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvac19 files")
print("preserved", preserve)
