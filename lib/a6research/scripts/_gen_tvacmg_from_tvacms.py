"""Generate tick-volume-abs-change-median-gap-htf from sealed abs-change-max-share.

Sign(window close displacement) × last absolute tick-volume change minus
the look-window median, divided by abs(median)+1.
Uses first differences of tick volume, not the volume level.
Not sealed change-size rank or relative size. Size-skew stays closed.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_max_share_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_max_share_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_max_share_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacms_z_level|is_tvacms_arm|tvacms_.*|TVACMS_.*|TVACMS|TF_TVACMS|_TVACMS.*|TVACMSHTF|THICK_EDGE_TVACMSHTF.*|Tvacms.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Mm][Ss][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACMS" in tok or "tvacms" in tok or "Tvacms" in tok:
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
    "TVACMSHTF": "@@XXTVACMSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacms_z_level", "compute_tvacmg_z_level"),
    (
        "assert_tick_volume_abs_change_max_share_htf_geometry",
        "assert_tick_volume_abs_change_median_gap_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_max_share_htf_runners",
        "register_tick_volume_abs_change_median_gap_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_max_share_htf",
        "strat_tick_volume_abs_change_median_gap_htf",
    ),
    ("is_tvacms_arm", "is_tvacmg_arm"),
    (
        "tick_volume_abs_change_max_share_htf",
        "tick_volume_abs_change_median_gap_htf",
    ),
    (
        "tick-volume-abs-change-max-share-htf",
        "tick-volume-abs-change-median-gap-htf",
    ),
    (
        "tick-volume-abs-change-max-share",
        "tick-volume-abs-change-median-gap",
    ),
    (
        "Tick-Volume-Abs-Change-Max-Share",
        "Tick-Volume-Abs-Change-Median-Gap",
    ),
    ("@@XXTVACMSHTF@@", "TVACMGHTF"),
    ("TvacmsFail", "TvacmgFail"),
    ("TvacmsClear", "TvacmgClear"),
    ("Tvacms@@XXBTH@@", "Tvacmg@@XXBTH@@"),
    ("TvacmsMin", "TvacmgMin"),
    ("Tvacms", "Tvacmg"),
    ("tvacms_z", "tvacmg_z"),
    ("tvacms_level", "tvacmg_level"),
    ("tvacms_floor", "tvacmg_floor"),
    ("TVACMS_FLOOR", "TVACMG_FLOOR"),
    ("TVACMS_MIN", "TVACMG_MIN"),
    ("tvacms_min", "tvacmg_min"),
    ("TVACMS_EPS", "TVACMG_EPS"),
    ("tvacms_eps", "tvacmg_eps"),
    ("TF_TVACMS", "TF_TVACMG"),
    ("_TVACMS", "_TVACMG"),
    ("TVACMS", "TVACMG"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACMSHTF":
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
    'NEXT_FAMILY = "tick-volume-abs-change-median-gap-htf"',
    'NEXT_FAMILY = "tick-volume-abs-change-turn-density-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-median-gap-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-turn-density-htf"',
)
if "TICK_VOLUME_ABS_CHANGE_MAX_SHARE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_MAX_SHARE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacmg_z_level\(.*?\n    return tvacmg_z, tvacmg_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacmg_z_level(
    bars: np.ndarray,
    look: int,
    tvacmg_eps: float = TVACMG_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-median-gap: sign(window close displacement) ×
    last look-window absolute tick-volume change minus the window median,
    divided by abs(median)+1.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. Median gap is
    (|Δtv[last]| − median(|Δtv|)) / (|median(|Δtv|)| + 1) inside the look
    window. Sealed change-size rank and relative size use the same
    absolute-change series and are not this gap. Size-skew stays closed.

    tvacmg_z=z(signed abs-change-median-gap); level=mean(abs-change-median-gap).
    Not held stay-share, lag-1 memory, last-rank, size dispersion, size
    gini, above-median share, relative size, expand share, abs-change
    fall share, flat share, flat-run, nonzero-diff share, or
    nonzero-diff run. Not sealed #1138 max share.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    eps = float(tvacmg_eps)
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
        med = float(np.median(arr))
        denom = abs(med) + 1.0
        if denom <= eps:
            continue
        gap = (float(arr[-1]) - med) / denom
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * gap
        level_raw[i] = gap
    tvacmg_z = rolling_zscore(signed, look)
    tvacmg_level = rolling_mean(level_raw, look)
    return tvacmg_z, tvacmg_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-median-gap: sign(window close displacement)
    × last look-window absolute tick-volume change minus the window
    median, divided by abs(median)+1. Change series = first difference
    of tick volume, not the volume level. Sealed change-size rank and
    relative size use the same absolute-change series and are not this
    gap. Size-skew stays closed.
  - Arm |tvacmg_z|≥Z_HI ∧ level≥TVACMG_FLOOR → Clear/Fail/Both.
  - Not sealed #1138, #1137, #1136, #1135, #1133, or #1134. Not held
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
    "Signal: sign(window close displacement) × largest look-window absolute tick-volume change divided by the sum of those absolute changes",
    "Signal: sign(window close displacement) × last look-window absolute tick-volume change minus the window median, divided by abs(median)+1",
)
v = v.replace(
    "Setup: |tvacmg_z|≥Z_HI ∧ mean tick-volume abs-change-max-share≥TVACMG_FLOOR ×TvacmgMin → Clear/Fail/Both",
    "Setup: |tvacmg_z|≥Z_HI ∧ mean tick-volume abs-change-median-gap≥TVACMG_FLOOR ×TvacmgMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-median-gap-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-turn-density-htf",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-turn-density-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-turn-density-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-max-share Clear/Fail."""',
    '"""Tick-volume-abs-change-median-gap Clear/Fail."""',
)

s = s.replace(
    "TVACMG_FLOOR = 0.16  # mean tick-volume abs-change-max-share floor; near EURUSD median ~0.161",
    "TVACMG_FLOOR = 0.39  # mean tick-volume abs-change-median-gap floor; near EURUSD median ~0.390",
)
s = s.replace(
    "TVACMG_FLOOR = 0.16  # mean tick-volume abs-change-median-gap floor; near EURUSD median ~0.161",
    "TVACMG_FLOOR = 0.39  # mean tick-volume abs-change-median-gap floor; near EURUSD median ~0.390",
)
s = s.replace(
    "if not is_tvacmg_arm(2.0, 0.20, 1.5, 0.16):",
    "if not is_tvacmg_arm(2.0, 0.50, 1.5, 0.39):",
)
s = s.replace(
    "if is_tvacmg_arm(2.0, 0.10, 1.5, 0.16):",
    "if is_tvacmg_arm(2.0, 0.20, 1.5, 0.39):",
)
s = s.replace(
    "if abs(TVACMG_FLOOR - 0.16) > 1e-12:",
    "if abs(TVACMG_FLOOR - 0.39) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacmg_floor must stay locked at 0.16")',
    'raise RuntimeError("tvacmg_floor must stay locked at 0.39")',
)

leftover = []
for label, text in (("strats", s), ("family", v), ("runner", r)):
    for tok in (
        "TVACMS",
        "tvacms",
        "Tvacms",
        "max-share",
        "Max-Share",
        "size-skew",
        "size_skew",
    ):
        if tok in text:
            leftover.append(f"{label}:{tok}")
if leftover:
    raise SystemExit("leftover source tokens: " + ", ".join(leftover))
if "TICK_VOLUME_ABS_CHANGE_MAX_SHARE_PRESCREEN_FAIL = True" not in v:
    raise SystemExit("max-share prescreen flag missing")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_median_gap_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_median_gap_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_median_gap_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacmg files")
print("preserved", preserve)
