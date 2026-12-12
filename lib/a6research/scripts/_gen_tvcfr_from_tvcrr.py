"""Generate tick-volume-change-fall-run-htf from sealed change-rise-run.

Sign(window close displacement) × longest consecutive fall run of the
tick-volume change series, divided by look length. Uses first differences
of tick volume, not the volume level. Not sealed #1123 change-rise-run,
not sealed #1121 volume-level up-run, and not sealed #1122 down-run.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_rise_run_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_rise_run_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_rise_run_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvcrr_z_level|is_tvcrr_arm|tvcrr_.*|TVCRR_.*|TVCRR|TF_TVCRR|_TVCRR.*|TVCRRHTF|THICK_EDGE_TVCRRHTF.*|Tvcrr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Rr][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCRR" in tok or "tvcrr" in tok or "Tvcrr" in tok:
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
    "TVCRRHTF": "@@XXTVCRRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvcrr_z_level", "compute_tvcfr_z_level"),
    (
        "assert_tick_volume_change_rise_run_htf_geometry",
        "assert_tick_volume_change_fall_run_htf_geometry",
    ),
    (
        "register_tick_volume_change_rise_run_htf_runners",
        "register_tick_volume_change_fall_run_htf_runners",
    ),
    (
        "strat_tick_volume_change_rise_run_htf",
        "strat_tick_volume_change_fall_run_htf",
    ),
    ("is_tvcrr_arm", "is_tvcfr_arm"),
    (
        "tick_volume_change_rise_run_htf",
        "tick_volume_change_fall_run_htf",
    ),
    (
        "tick-volume-change-rise-run-htf",
        "tick-volume-change-fall-run-htf",
    ),
    (
        "tick-volume-change-rise-run",
        "tick-volume-change-fall-run",
    ),
    (
        "Tick-Volume-Change-Rise-Run",
        "Tick-Volume-Change-Fall-Run",
    ),
    ("@@XXTVCRRHTF@@", "TVCFRHTF"),
    ("TvcrrFail", "TvcfrFail"),
    ("TvcrrClear", "TvcfrClear"),
    ("Tvcrr@@XXBTH@@", "Tvcfr@@XXBTH@@"),
    ("TvcrrMin", "TvcfrMin"),
    ("Tvcrr", "Tvcfr"),
    ("tvcrr_z", "tvcfr_z"),
    ("tvcrr_level", "tvcfr_level"),
    ("tvcrr_floor", "tvcfr_floor"),
    ("TVCRR_FLOOR", "TVCFR_FLOOR"),
    ("TVCRR_MIN", "TVCFR_MIN"),
    ("tvcrr_min", "tvcfr_min"),
    ("TVCRR_EPS", "TVCFR_EPS"),
    ("tvcrr_eps", "tvcfr_eps"),
    ("TF_TVCRR", "TF_TVCFR"),
    ("_TVCRR", "_TVCFR"),
    ("TVCRR", "TVCFR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCRRHTF":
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
    'NEXT_FAMILY = "tick-volume-change-fall-run-htf"',
    'NEXT_FAMILY = "tick-volume-change-flat-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-fall-run-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-flat-run-htf"',
)
if "TICK_VOLUME_CHANGE_RISE_RUN_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_RISE_RUN_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvcfr_z_level\(.*?\n    return tvcfr_z, tvcfr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvcfr_z_level(
    bars: np.ndarray,
    look: int,
    tvcfr_eps: float = TVCFR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change-fall-run: sign(window close displacement) ×
    longest consecutive fall run of the tick-volume change series,
    divided by look length.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. A fall is Δtv[j] < Δtv[j−1].
    This is not a fall of the volume level itself.

    tvcfr_z=z(signed change-fall-run); level=mean(change-fall-run).
    Not sealed #1123 change-rise-run. Not sealed #1121 volume-level
    up-run. Not sealed #1122 volume-level down-run. Not sealed #1119
    up-share. Not down-share, odd share, even share, modulo residue,
    or flat share. Not a wick, body, or shadow coupling.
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
            if float(cur) < float(prev):
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        if tot < 3:
            continue
        if dmax <= float(tvcfr_eps):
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
    tvcfr_z = rolling_zscore(signed, look)
    tvcfr_level = rolling_mean(level_raw, look)
    return tvcfr_z, tvcfr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change-fall-run: sign(window close displacement) ×
    longest consecutive fall run of the tick-volume change series,
    divided by look length. Change series = first difference of tick
    volume, not the volume level.
  - Arm |tvcfr_z|≥Z_HI ∧ level≥TVCFR_FLOOR → Clear/Fail/Both.
  - Not sealed #1123 change-rise-run. Not sealed #1121 volume-level
    up-run. Not sealed #1122 volume-level down-run. Not down-share,
    odd share, even share, modulo residue, or flat share. Not a wick,
    body, or shadow coupling.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × longest consecutive rise run of the tick-volume change series, divided by look length",
    "Signal: sign(window close displacement) × longest consecutive fall run of the tick-volume change series, divided by look length",
)
v = v.replace(
    "Setup: |tvcfr_z|≥Z_HI ∧ mean tick-volume change-rise-run≥TVCFR_FLOOR ×TvcfrMin → Clear/Fail/Both",
    "Setup: |tvcfr_z|≥Z_HI ∧ mean tick-volume change-fall-run≥TVCFR_FLOOR ×TvcfrMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-fall-run-htf",
    "Next shortest non-paused mechanism = tick-volume-change-flat-run-htf",
)

s = s.replace(
    '"""Tick-volume-change-rise-run Clear/Fail."""',
    '"""Tick-volume-change-fall-run Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_fall_run_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_fall_run_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_change_fall_run_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvcfr files")
print("preserved", preserve)
