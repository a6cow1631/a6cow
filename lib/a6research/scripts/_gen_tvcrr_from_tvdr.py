"""Generate tick-volume-change-rise-run-htf from sealed tick-volume down-run.

Sign(window close displacement) × longest consecutive rise run of the
tick-volume change series, divided by look length. Uses first differences
of tick volume, not the volume level. Not sealed #1121 up-run, not sealed
#1122 down-run, not sealed #1119 up-share, and not sealed sign-persist.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_down_run_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_down_run_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_down_run_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvdr_z_level|is_tvdr_arm|tvdr_.*|TVDR_.*|TVDR|TF_TVDR|_TVDR.*|TVDRHTF|THICK_EDGE_TVDRHTF.*|Tvdr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Dd][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVDR" in tok or "tvdr" in tok or "Tvdr" in tok:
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
    "TVDRHTF": "@@XXTVDRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvdr_z_level", "compute_tvcrr_z_level"),
    (
        "assert_tick_volume_down_run_htf_geometry",
        "assert_tick_volume_change_rise_run_htf_geometry",
    ),
    (
        "register_tick_volume_down_run_htf_runners",
        "register_tick_volume_change_rise_run_htf_runners",
    ),
    (
        "strat_tick_volume_down_run_htf",
        "strat_tick_volume_change_rise_run_htf",
    ),
    ("is_tvdr_arm", "is_tvcrr_arm"),
    (
        "tick_volume_down_run_htf",
        "tick_volume_change_rise_run_htf",
    ),
    (
        "tick-volume-down-run-htf",
        "tick-volume-change-rise-run-htf",
    ),
    (
        "tick-volume-down-run",
        "tick-volume-change-rise-run",
    ),
    (
        "Tick-Volume-Down-Run",
        "Tick-Volume-Change-Rise-Run",
    ),
    ("@@XXTVDRHTF@@", "TVCRRHTF"),
    ("TvdrFail", "TvcrrFail"),
    ("TvdrClear", "TvcrrClear"),
    ("Tvdr@@XXBTH@@", "Tvcrr@@XXBTH@@"),
    ("TvdrMin", "TvcrrMin"),
    ("Tvdr", "Tvcrr"),
    ("tvdr_z", "tvcrr_z"),
    ("tvdr_level", "tvcrr_level"),
    ("tvdr_floor", "tvcrr_floor"),
    ("TVDR_FLOOR", "TVCRR_FLOOR"),
    ("TVDR_MIN", "TVCRR_MIN"),
    ("tvdr_min", "tvcrr_min"),
    ("TVDR_EPS", "TVCRR_EPS"),
    ("tvdr_eps", "tvcrr_eps"),
    ("TF_TVDR", "TF_TVCRR"),
    ("_TVDR", "_TVCRR"),
    ("TVDR", "TVCRR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVDRHTF":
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
    'NEXT_FAMILY = "tick-volume-change-rise-run-htf"',
    'NEXT_FAMILY = "tick-volume-change-fall-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-rise-run-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-fall-run-htf"',
)
if "TICK_VOLUME_DOWN_RUN_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_DOWN_RUN_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvcrr_z_level\(.*?\n    return tvcrr_z, tvcrr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvcrr_z_level(
    bars: np.ndarray,
    look: int,
    tvcrr_eps: float = TVCRR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change-rise-run: sign(window close displacement) ×
    longest consecutive rise run of the tick-volume change series,
    divided by look length.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. A rise is Δtv[j] > Δtv[j−1].
    This is not a rise of the volume level itself.

    tvcrr_z=z(signed change-rise-run); level=mean(change-rise-run).
    Not sealed #1121 volume-level up-run. Not sealed #1122 down-run.
    Not sealed #1119 up-share. Not sealed sign-persist. Not down-share,
    odd share, even share, modulo residue, or flat share. Not a wick,
    body, or shadow coupling.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    span = max(int(look), 1)
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        best = 0
        run = 0
        tot = 0
        dmax = 0.0
        for j in range(j0 + 2, i + 1):
            a = tv[j - 2]
            b = tv[j - 1]
            c = tv[j]
            if not (
                np.isfinite(a) and np.isfinite(b) and np.isfinite(c)
            ):
                run = 0
                continue
            prev = float(b) - float(a)
            cur = float(c) - float(b)
            tot += 1
            if abs(cur) > float(dmax):
                dmax = abs(cur)
            if float(cur) > float(prev):
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        if tot < 3:
            continue
        if dmax <= float(tvcrr_eps):
            continue
        share = float(best) / float(span)
        if not np.isfinite(share):
            continue
        if share < 0.0:
            share = 0.0
        if share > 1.0:
            share = 1.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvcrr_z = rolling_zscore(signed, look)
    tvcrr_level = rolling_mean(level_raw, look)
    return tvcrr_z, tvcrr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change-rise-run: sign(window close displacement) ×
    longest consecutive rise run of the tick-volume change series,
    divided by look length. Change series = first difference of tick
    volume, not the volume level.
  - Arm |tvcrr_z|≥Z_HI ∧ level≥TVCRR_FLOOR → Clear/Fail/Both.
  - Not sealed #1121 volume-level up-run. Not sealed #1122 down-run.
    Not sealed #1119 up-share. Not sealed sign-persist. Not down-share,
    odd share, even share, modulo residue, or flat share. Not a wick,
    body, or shadow coupling.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × longest consecutive tick-volume fall run, divided by look length",
    "Signal: sign(window close displacement) × longest consecutive rise run of the tick-volume change series, divided by look length",
)
v = v.replace(
    "Setup: |tvcrr_z|≥Z_HI ∧ mean tick-volume down-run≥TVCRR_FLOOR ×TvcrrMin → Clear/Fail/Both",
    "Setup: |tvcrr_z|≥Z_HI ∧ mean tick-volume change-rise-run≥TVCRR_FLOOR ×TvcrrMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-rise-run-htf",
    "Next shortest non-paused mechanism = tick-volume-change-fall-run-htf",
)

s = s.replace(
    '"""Tick-volume-down-run Clear/Fail."""',
    '"""Tick-volume-change-rise-run Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_rise_run_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_rise_run_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_change_rise_run_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvcrr files")
print("preserved", preserve)
