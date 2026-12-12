"""Generate tick-volume-down-run-htf from sealed tick-volume up-run.

Sign(window close displacement) × longest consecutive tick-volume fall
run, divided by look length. Not sealed #1121 up-run, not sealed #1119
up-share, not sealed #1081 quiet-run, and not #1095 rise-fall.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_up_run_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_up_run_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_up_run_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvur_z_level|is_tvur_arm|tvur_.*|TVUR_.*|TVUR|TF_TVUR|_TVUR.*|TVURHTF|THICK_EDGE_TVURHTF.*|Tvur.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Uu][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVUR" in tok or "tvur" in tok or "Tvur" in tok:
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
    "TVURHTF": "@@XXTVURHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvur_z_level", "compute_tvdr_z_level"),
    (
        "assert_tick_volume_up_run_htf_geometry",
        "assert_tick_volume_down_run_htf_geometry",
    ),
    (
        "register_tick_volume_up_run_htf_runners",
        "register_tick_volume_down_run_htf_runners",
    ),
    (
        "strat_tick_volume_up_run_htf",
        "strat_tick_volume_down_run_htf",
    ),
    ("is_tvur_arm", "is_tvdr_arm"),
    (
        "tick_volume_up_run_htf",
        "tick_volume_down_run_htf",
    ),
    (
        "tick-volume-up-run-htf",
        "tick-volume-down-run-htf",
    ),
    (
        "tick-volume-up-run",
        "tick-volume-down-run",
    ),
    (
        "Tick-Volume-Up-Run",
        "Tick-Volume-Down-Run",
    ),
    ("@@XXTVURHTF@@", "TVDRHTF"),
    ("TvurFail", "TvdrFail"),
    ("TvurClear", "TvdrClear"),
    ("Tvur@@XXBTH@@", "Tvdr@@XXBTH@@"),
    ("TvurMin", "TvdrMin"),
    ("Tvur", "Tvdr"),
    ("tvur_z", "tvdr_z"),
    ("tvur_level", "tvdr_level"),
    ("tvur_floor", "tvdr_floor"),
    ("TVUR_FLOOR", "TVDR_FLOOR"),
    ("TVUR_MIN", "TVDR_MIN"),
    ("tvur_min", "tvdr_min"),
    ("TVUR_EPS", "TVDR_EPS"),
    ("tvur_eps", "tvdr_eps"),
    ("TF_TVUR", "TF_TVDR"),
    ("_TVUR", "_TVDR"),
    ("TVUR", "TVDR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVURHTF":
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
    'NEXT_FAMILY = "tick-volume-down-run-htf"',
    'NEXT_FAMILY = "tick-volume-change-rise-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-down-run-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-rise-run-htf"',
)
if "TICK_VOLUME_UP_RUN_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_UP_RUN_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvdr_z_level\(.*?\n    return tvdr_z, tvdr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvdr_z_level(
    bars: np.ndarray,
    look: int,
    tvdr_eps: float = TVDR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume down-run: sign(window close displacement) × longest
    consecutive tick-volume fall run, divided by look length.

    tvdr_z=z(signed down-run); level=mean(down-run).
    Not sealed #1121 up-run. Not sealed #1119 up-share. Not sealed
    #1081 quiet-run. Not #1095 rise-fall. Not tick-volume down-share.
    Not odd share, even share, modulo residue, or flat share. Not a
    wick, body, or shadow coupling.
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
        vmax = 0.0
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if not (np.isfinite(a) and np.isfinite(b)):
                run = 0
                continue
            tot += 1
            if float(b) > float(vmax):
                vmax = float(b)
            if float(b) < float(a):
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        if tot < 3:
            continue
        if vmax <= float(tvdr_eps):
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
    tvdr_z = rolling_zscore(signed, look)
    tvdr_level = rolling_mean(level_raw, look)
    return tvdr_z, tvdr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume down-run: sign(window close displacement) × longest
    consecutive tick-volume fall run, divided by look length.
  - Arm |tvdr_z|≥Z_HI ∧ level≥TVDR_FLOOR → Clear/Fail/Both.
  - Not sealed #1121 up-run. Not sealed #1119 up-share. Not sealed
    #1081 quiet-run. Not #1095 rise-fall. Not tick-volume down-share.
    Not odd share, even share, modulo residue, or flat share. Not a
    wick, body, or shadow coupling.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × longest consecutive tick-volume rise run, divided by look length",
    "Signal: sign(window close displacement) × longest consecutive tick-volume fall run, divided by look length",
)
v = v.replace(
    "Setup: |tvdr_z|≥Z_HI ∧ mean tick-volume up-run≥TVDR_FLOOR ×TvdrMin → Clear/Fail/Both",
    "Setup: |tvdr_z|≥Z_HI ∧ mean tick-volume down-run≥TVDR_FLOOR ×TvdrMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-down-run-htf",
    "Next shortest non-paused mechanism = tick-volume-change-rise-run-htf",
)

s = s.replace(
    "TVDR_FLOOR = 0.16  # mean tick-volume up-run floor; near EURUSD median ~0.156",
    "TVDR_FLOOR = 0.20  # mean tick-volume down-run floor; near EURUSD median ~0.203",
)
s = s.replace(
    "TVDR_FLOOR = 0.16  # mean tick-volume down-run floor; near EURUSD median ~0.156",
    "TVDR_FLOOR = 0.20  # mean tick-volume down-run floor; near EURUSD median ~0.203",
)
s = s.replace(
    'raise RuntimeError("tvdr_floor must stay locked at 0.16")',
    'raise RuntimeError("tvdr_floor must stay locked at 0.20")',
)
s = s.replace(
    "if abs(TVDR_FLOOR - 0.16) > 1e-12:",
    "if abs(TVDR_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    '"""Tick-volume-up-run Clear/Fail."""',
    '"""Tick-volume-down-run Clear/Fail."""',
)
s = s.replace(
    "if not is_tvdr_arm(2.0, 0.16, 1.5, 0.16):",
    "if not is_tvdr_arm(2.0, 0.20, 1.5, 0.20):",
)
s = s.replace(
    "if is_tvdr_arm(2.0, 0.05, 1.5, 0.16):",
    "if is_tvdr_arm(2.0, 0.05, 1.5, 0.20):",
)
s = s.replace(
    "if is_tvdr_arm(0.5, 0.30, 1.5, 0.20):",
    "if is_tvdr_arm(0.5, 0.40, 1.5, 0.25):",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_down_run_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_down_run_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_down_run_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvdr files")
print("preserved", preserve)
