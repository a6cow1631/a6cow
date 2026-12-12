"""Generate tick-volume-abs-change-median-time-htf from sealed late-share.

Sign(window close displacement) × first index where cumulative
look-window absolute tick-volume change mass reaches half the window
sum, divided by length minus one.
Uses first differences of tick volume, not the volume level.
Not sealed #1144. Dir-sign-run stays a held rename of stay-run.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_late_share_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_late_share_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_late_share_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacls_z_level|is_tvacls_arm|tvacls_.*|TVACLS_.*|TVACLS|TF_TVACLS|_TVACLS.*|TVACLSHTF|THICK_EDGE_TVACLSHTF.*|Tvacls.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Ll][Ss][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACLS" in tok or "tvacls" in tok or "Tvacls" in tok:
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
    "TVACLSHTF": "@@XXTVACLSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacls_z_level", "compute_tvacmt_z_level"),
    (
        "assert_tick_volume_abs_change_late_share_htf_geometry",
        "assert_tick_volume_abs_change_median_time_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_late_share_htf_runners",
        "register_tick_volume_abs_change_median_time_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_late_share_htf",
        "strat_tick_volume_abs_change_median_time_htf",
    ),
    ("is_tvacls_arm", "is_tvacmt_arm"),
    (
        "tick_volume_abs_change_late_share_htf",
        "tick_volume_abs_change_median_time_htf",
    ),
    (
        "tick-volume-abs-change-late-share-htf",
        "tick-volume-abs-change-median-time-htf",
    ),
    (
        "tick-volume-abs-change-late-share",
        "tick-volume-abs-change-median-time",
    ),
    ("abs-change-late-share", "abs-change-median-time"),
    ("abs-change late-share", "abs-change median-time"),
    (
        "Tick-Volume-Abs-Change-Late-Share",
        "Tick-Volume-Abs-Change-Median-Time",
    ),
    ("@@XXTVACLSHTF@@", "TVACMTHTF"),
    ("TvaclsFail", "TvacmtFail"),
    ("TvaclsClear", "TvacmtClear"),
    ("Tvacls@@XXBTH@@", "Tvacmt@@XXBTH@@"),
    ("TvaclsMin", "TvacmtMin"),
    ("Tvacls", "Tvacmt"),
    ("tvacls_z", "tvacmt_z"),
    ("tvacls_level", "tvacmt_level"),
    ("tvacls_floor", "tvacmt_floor"),
    ("TVACLS_FLOOR", "TVACMT_FLOOR"),
    ("TVACLS_MIN", "TVACMT_MIN"),
    ("tvacls_min", "tvacmt_min"),
    ("TVACLS_EPS", "TVACMT_EPS"),
    ("tvacls_eps", "tvacmt_eps"),
    ("TF_TVACLS", "TF_TVACMT"),
    ("_TVACLS", "_TVACMT"),
    ("TVACLS", "TVACMT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACLSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

NEXT = "tick-volume-abs-change-accel-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-median-time-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-median-time-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
if "TICK_VOLUME_ABS_CHANGE_LATE_SHARE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_LATE_SHARE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacmt_z_level\(.*?\n    return tvacmt_z, tvacmt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacmt_z_level(
    bars: np.ndarray,
    look: int,
    tvacmt_eps: float = TVACMT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-median-time: sign(window close displacement) ×
    first index where cumulative look-window absolute tick-volume change
    mass reaches half the window sum, divided by length minus one.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Median time is that half-mass index.
    Sealed #1144 is the later-half share of the same absolute changes.

    tvacmt_z=z(signed abs-change-median-time); level=mean(abs-change-median-time).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share,
    nonzero-diff run, or the held dir-sign series. Not sealed #1144.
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
    eps = float(tvacmt_eps)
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
        total = float(np.sum(vals))
        if total <= eps:
            continue
        half = 0.5 * total
        acc = 0.0
        idx = len(vals) - 1
        for k, value in enumerate(vals):
            acc += value
            if acc >= half:
                idx = k
                break
        share = float(idx) / float(len(vals) - 1)
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvacmt_z = rolling_zscore(signed, look)
    tvacmt_level = rolling_mean(level_raw, look)
    return tvacmt_z, tvacmt_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-median-time: sign(window close displacement)
    × first index where cumulative look-window absolute tick-volume
    change mass reaches half the window sum, divided by length minus
    one. Change series = first difference of tick volume, not the
    volume level. Sealed #1144 is the later-half share of those
    absolute changes.
  - Arm |tvacmt_z|≥Z_HI ∧ level≥TVACMT_FLOOR → Clear/Fail/Both.
  - Not sealed #1144, #1143, #1142, #1141, #1140, #1139, #1138,
    #1137, #1136, #1135, #1133, or #1134. The closed turn family
    stays closed. The held dir-sign series stays a held rename of
    stay-run. Volume-level flat share stays closed. Not held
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
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume change mass in the later half of the window",
    "Signal: sign(window close displacement) × first index where cumulative look-window absolute tick-volume change mass reaches half the window sum, divided by length minus one",
)
v = v.replace(
    "Setup: |tvacmt_z|≥Z_HI ∧ mean tick-volume abs-change-median-time≥TVACMT_FLOOR ×TvacmtMin → Clear/Fail/Both",
    "Setup: |tvacmt_z|≥Z_HI ∧ mean tick-volume abs-change-median-time≥TVACMT_FLOOR ×TvacmtMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-median-time-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-accel-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-late-share Clear/Fail."""',
    '"""Tick-volume-abs-change-median-time Clear/Fail."""',
)

s = s.replace(
    "TVACMT_FLOOR = 0.52  # mean tick-volume abs-change-median-time floor; near EURUSD median ~0.520",
    "TVACMT_FLOOR = 0.50  # mean tick-volume abs-change-median-time floor; near EURUSD median ~0.498",
)
s = s.replace(
    "if abs(TVACMT_FLOOR - 0.52) > 1e-12:",
    "if abs(TVACMT_FLOOR - 0.50) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacmt_floor must stay locked at 0.52")',
    'raise RuntimeError("tvacmt_floor must stay locked at 0.50")',
)
s = s.replace(
    "if not is_tvacmt_arm(2.0, 0.58, 1.5, 0.52):",
    "if not is_tvacmt_arm(2.0, 0.58, 1.5, 0.50):",
)
s = s.replace(
    "if is_tvacmt_arm(2.0, 0.35, 1.5, 0.52):",
    "if is_tvacmt_arm(2.0, 0.35, 1.5, 0.50):",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACLS",
        "tvacls",
        "Tvacls",
        "late-share",
        "Late-Share",
        "dir-sign-run",
        "turn-density",
        "size-skew",
        "size_skew",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_LATE_SHARE_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("late-share prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_TROUGH_LAG_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("trough-lag exhausted flag missing")
if "TICK_VOLUME_ABS_CHANGE_PEAK_LAG_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("peak-lag prescreen flag missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_median_time_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_median_time_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_median_time_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacmt files")
print("preserved", preserve)
