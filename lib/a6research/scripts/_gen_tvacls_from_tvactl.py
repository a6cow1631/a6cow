"""Generate tick-volume-abs-change-late-share-htf from sealed trough-lag.

Sign(window close displacement) × share of look-window absolute
tick-volume change mass in the later half of the window.
Uses first differences of tick volume, not the volume level.
Not sealed #1143 trough-lag. Not held #1082 volume-level late share.
Dir-sign-run stays a held rename of stay-run.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_trough_lag_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_trough_lag_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_trough_lag_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvactl_z_level|is_tvactl_arm|tvactl_.*|TVACTL_.*|TVACTL|TF_TVACTL|_TVACTL.*|TVACTLHTF|THICK_EDGE_TVACTLHTF.*|Tvactl.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Tt][Ll][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACTL" in tok or "tvactl" in tok or "Tvactl" in tok:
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
    "TVACTLHTF": "@@XXTVACTLHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvactl_z_level", "compute_tvacls_z_level"),
    (
        "assert_tick_volume_abs_change_trough_lag_htf_geometry",
        "assert_tick_volume_abs_change_late_share_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_trough_lag_htf_runners",
        "register_tick_volume_abs_change_late_share_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_trough_lag_htf",
        "strat_tick_volume_abs_change_late_share_htf",
    ),
    ("is_tvactl_arm", "is_tvacls_arm"),
    (
        "tick_volume_abs_change_trough_lag_htf",
        "tick_volume_abs_change_late_share_htf",
    ),
    (
        "tick-volume-abs-change-trough-lag-htf",
        "tick-volume-abs-change-late-share-htf",
    ),
    (
        "tick-volume-abs-change-trough-lag",
        "tick-volume-abs-change-late-share",
    ),
    ("abs-change-trough-lag", "abs-change-late-share"),
    ("abs-change trough-lag", "abs-change late-share"),
    (
        "Tick-Volume-Abs-Change-Trough-Lag",
        "Tick-Volume-Abs-Change-Late-Share",
    ),
    ("@@XXTVACTLHTF@@", "TVACLSHTF"),
    ("TvactlFail", "TvaclsFail"),
    ("TvactlClear", "TvaclsClear"),
    ("Tvactl@@XXBTH@@", "Tvacls@@XXBTH@@"),
    ("TvactlMin", "TvaclsMin"),
    ("Tvactl", "Tvacls"),
    ("tvactl_z", "tvacls_z"),
    ("tvactl_level", "tvacls_level"),
    ("tvactl_floor", "tvacls_floor"),
    ("TVACTL_FLOOR", "TVACLS_FLOOR"),
    ("TVACTL_MIN", "TVACLS_MIN"),
    ("tvactl_min", "tvacls_min"),
    ("TVACTL_EPS", "TVACLS_EPS"),
    ("tvactl_eps", "tvacls_eps"),
    ("TF_TVACTL", "TF_TVACLS"),
    ("_TVACTL", "_TVACLS"),
    ("TVACTL", "TVACLS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACTLHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

NEXT = "tick-volume-abs-change-median-time-htf"
v = v.replace(
    'NEXT_FAMILY = "tick-volume-abs-change-late-share-htf"',
    f'NEXT_FAMILY = "{NEXT}"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-late-share-htf"',
    f'NEXT_FAMILY_IF_PASS_BELOW = "{NEXT}"',
)
if "TICK_VOLUME_ABS_CHANGE_TROUGH_LAG_ZERO_FAMILY_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_TROUGH_LAG_ZERO_FAMILY_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacls_z_level\(.*?\n    return tvacls_z, tvacls_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacls_z_level(
    bars: np.ndarray,
    look: int,
    tvacls_eps: float = TVACLS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-late-share: sign(window close displacement) ×
    share of look-window absolute tick-volume change mass in the later
    half of the window.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Late share is the sum of the later half
    of those absolute changes, divided by the window sum. Sealed #1143
    is the position of the smallest absolute change. Held #1082 is the
    later-half share of the volume level, not of the absolute change.

    tvacls_z=z(signed abs-change-late-share); level=mean(abs-change-late-share).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share,
    nonzero-diff run, or the held dir-sign series. Not sealed #1143.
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
    eps = float(tvacls_eps)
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
        mid = len(vals) // 2
        share = float(np.sum(vals[mid:])) / total
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvacls_z = rolling_zscore(signed, look)
    tvacls_level = rolling_mean(level_raw, look)
    return tvacls_z, tvacls_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-late-share: sign(window close displacement)
    × share of look-window absolute tick-volume change mass in the
    later half of the window. Change series = first difference of
    tick volume, not the volume level. Sealed #1143 is the position
    of the smallest absolute change. Held #1082 is the later-half
    share of the volume level.
  - Arm |tvacls_z|≥Z_HI ∧ level≥TVACLS_FLOOR → Clear/Fail/Both.
  - Not sealed #1143, #1142, #1141, #1140, #1139, #1138, #1137,
    #1136, #1135, #1133, or #1134. The closed turn family stays
    closed. The held dir-sign series stays a held rename of stay-run.
    Volume-level flat share stays closed. Not held stay-share, lag-1
    memory, last-rank, size dispersion, size gini, above-median share,
    relative size, expand share, abs-change fall share, flat share,
    flat-run, nonzero-diff share, or nonzero-diff run. Held #1082
    volume-level late share stays unsealed.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × position of the smallest look-window absolute tick-volume change, divided by window length minus one",
    "Signal: sign(window close displacement) × share of look-window absolute tick-volume change mass in the later half of the window",
)
v = v.replace(
    "Setup: |tvacls_z|≥Z_HI ∧ mean tick-volume abs-change-late-share≥TVACLS_FLOOR ×TvaclsMin → Clear/Fail/Both",
    "Setup: |tvacls_z|≥Z_HI ∧ mean tick-volume abs-change-late-share≥TVACLS_FLOOR ×TvaclsMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-late-share-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-median-time-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-trough-lag Clear/Fail."""',
    '"""Tick-volume-abs-change-late-share Clear/Fail."""',
)

s = s.replace(
    "TVACLS_FLOOR = 0.50  # mean tick-volume abs-change-late-share floor; near EURUSD median ~0.496",
    "TVACLS_FLOOR = 0.52  # mean tick-volume abs-change-late-share floor; near EURUSD median ~0.520",
)
s = s.replace(
    "if abs(TVACLS_FLOOR - 0.50) > 1e-12:",
    "if abs(TVACLS_FLOOR - 0.52) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacls_floor must stay locked at 0.50")',
    'raise RuntimeError("tvacls_floor must stay locked at 0.52")',
)
s = s.replace(
    "if not is_tvacls_arm(2.0, 0.58, 1.5, 0.50):",
    "if not is_tvacls_arm(2.0, 0.58, 1.5, 0.52):",
)
s = s.replace(
    "if is_tvacls_arm(2.0, 0.35, 1.5, 0.50):",
    "if is_tvacls_arm(2.0, 0.35, 1.5, 0.52):",
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACTL",
        "tvactl",
        "Tvactl",
        "trough-lag",
        "Trough-Lag",
        "dir-sign-run",
        "turn-density",
        "size-skew",
        "size_skew",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_TROUGH_LAG_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("trough-lag exhausted flag missing")
if "TICK_VOLUME_ABS_CHANGE_PEAK_LAG_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("peak-lag prescreen flag missing")
if "TICK_VOLUME_ABS_CHANGE_LAST_TO_MEAN_ZERO_FAMILY_EXHAUSTED = True" not in v:
    raise SystemExit("last-to-mean exhausted flag missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_late_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_late_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_late_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacls files")
print("preserved", preserve)
