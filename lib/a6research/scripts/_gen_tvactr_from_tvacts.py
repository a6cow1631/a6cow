"""Generate tick-volume-abs-change-turn-run-htf from sealed abs-change-turn-share.

Sign(window close displacement) × longest consecutive reversal of
absolute tick-volume change direction, divided by look length.
Uses first differences of tick volume, not the volume level.
Not sealed #1133 turn share. Not sealed #1130, #1131, or #1132.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_turn_share_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_turn_share_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_turn_share_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacts_z_level|is_tvacts_arm|tvacts_.*|TVACTS_.*|TVACTS|TF_TVACTS|_TVACTS.*|TVACTSHTF|THICK_EDGE_TVACTSHTF.*|Tvacts.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Tt][Ss][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACTS" in tok or "tvacts" in tok or "Tvacts" in tok:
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
    "TVACTSHTF": "@@XXTVACTSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacts_z_level", "compute_tvactr_z_level"),
    (
        "assert_tick_volume_abs_change_turn_share_htf_geometry",
        "assert_tick_volume_abs_change_turn_run_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_turn_share_htf_runners",
        "register_tick_volume_abs_change_turn_run_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_turn_share_htf",
        "strat_tick_volume_abs_change_turn_run_htf",
    ),
    ("is_tvacts_arm", "is_tvactr_arm"),
    (
        "tick_volume_abs_change_turn_share_htf",
        "tick_volume_abs_change_turn_run_htf",
    ),
    (
        "tick-volume-abs-change-turn-share-htf",
        "tick-volume-abs-change-turn-run-htf",
    ),
    (
        "tick-volume-abs-change-turn-share",
        "tick-volume-abs-change-turn-run",
    ),
    (
        "Tick-Volume-Abs-Change-Turn-Share",
        "Tick-Volume-Abs-Change-Turn-Run",
    ),
    ("@@XXTVACTSHTF@@", "TVACTRHTF"),
    ("TvactsFail", "TvactrFail"),
    ("TvactsClear", "TvactrClear"),
    ("Tvacts@@XXBTH@@", "Tvactr@@XXBTH@@"),
    ("TvactsMin", "TvactrMin"),
    ("Tvacts", "Tvactr"),
    ("tvacts_z", "tvactr_z"),
    ("tvacts_level", "tvactr_level"),
    ("tvacts_floor", "tvactr_floor"),
    ("TVACTS_FLOOR", "TVACTR_FLOOR"),
    ("TVACTS_MIN", "TVACTR_MIN"),
    ("tvacts_min", "tvactr_min"),
    ("TVACTS_EPS", "TVACTR_EPS"),
    ("tvacts_eps", "tvactr_eps"),
    ("TF_TVACTS", "TF_TVACTR"),
    ("_TVACTS", "_TVACTR"),
    ("TVACTS", "TVACTR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACTSHTF":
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
    'NEXT_FAMILY = "tick-volume-abs-change-turn-run-htf"',
    'NEXT_FAMILY = "tick-volume-abs-change-stay-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-turn-run-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-stay-run-htf"',
)
if "TICK_VOLUME_ABS_CHANGE_TURN_SHARE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_TURN_SHARE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvactr_z_level\(.*?\n    return tvactr_z, tvactr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvactr_z_level(
    bars: np.ndarray,
    look: int,
    tvactr_eps: float = TVACTR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-turn-run: sign(window close displacement) ×
    longest consecutive reversal of absolute tick-volume change
    direction, divided by look length.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. An absolute-change rise is
    |Δtv[j]| > |Δtv[j−1]|. An absolute-change fall is the opposite.
    A turn is a rise followed by a fall, or a fall followed by a rise.
    Unchanged absolute changes are skipped and break the run.
    This is not sealed #1133 turn share. This is not sealed #1130,
    #1131, or #1132. This is not a volume-level turn run.

    tvactr_z=z(signed abs-change-turn-run); level=mean(abs-change-turn-run).
    Not sealed #1125. Not sealed #1127. Not held abs-change fall share,
    abs-change flat share, abs-change flat-run, nonzero-diff share,
    nonzero-diff run, change-nonzero-run, change-series flat-share,
    change-nonzero-share, zero-share, change-flip-share, change-zero-run,
    change-flat-run, change-fall-share, down-share, odd share, even
    share, modulo residue, or flat share.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    eps = float(tvactr_eps)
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
        prev_dir = 0
        dmax = 0.0
        for j in range(j0 + 2, i + 1):
            a = tv[j - 2]
            b = tv[j - 1]
            c = tv[j]
            if not (
                np.isfinite(a) and np.isfinite(b) and np.isfinite(c)
            ):
                prev_dir = 0
                run = 0
                continue
            prev = abs(float(b) - float(a))
            cur = abs(float(c) - float(b))
            if cur > float(dmax):
                dmax = cur
            if cur > prev + eps:
                direction = 1
            elif cur + eps < prev:
                direction = -1
            else:
                prev_dir = 0
                run = 0
                continue
            if prev_dir != 0:
                tot += 1
                if direction != prev_dir:
                    run += 1
                    if run > best:
                        best = run
                else:
                    run = 0
            prev_dir = direction
        if tot < 3:
            continue
        if dmax <= eps:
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
    tvactr_z = rolling_zscore(signed, look)
    tvactr_level = rolling_mean(level_raw, look)
    return tvactr_z, tvactr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-turn-run: sign(window close displacement) ×
    longest consecutive reversal of absolute tick-volume change
    direction, divided by look length. Change series = first
    difference of tick volume, not the volume level. A turn is a rise
    of |Δtv| followed by a fall, or a fall followed by a rise.
  - Arm |tvactr_z|≥Z_HI ∧ level≥TVACTR_FLOOR → Clear/Fail/Both.
  - Not sealed #1133. Not sealed #1130, #1131, or #1132. Not held
    abs-change fall share, flat share, flat-run, nonzero-diff share,
    or nonzero-diff run. Not a volume-level turn run. Not
    change-nonzero-run, change-series flat-share, change-nonzero-share,
    zero-share, change-flip-share, change-zero-run, change-flat-run,
    change-fall-share, down-share, odd share, even share, modulo
    residue, or flat share.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × fraction of comparable direction pairs where the absolute tick-volume change reverses rise or fall",
    "Signal: sign(window close displacement) × longest consecutive reversal of absolute tick-volume change direction, divided by look length",
)
v = v.replace(
    "Setup: |tvactr_z|≥Z_HI ∧ mean tick-volume abs-change-turn-share≥TVACTR_FLOOR ×TvactrMin → Clear/Fail/Both",
    "Setup: |tvactr_z|≥Z_HI ∧ mean tick-volume abs-change-turn-run≥TVACTR_FLOOR ×TvactrMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-turn-run-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-stay-run-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-turn-share Clear/Fail."""',
    '"""Tick-volume-abs-change-turn-run Clear/Fail."""',
)

s = s.replace(
    "TVACTR_FLOOR = 0.64  # mean tick-volume abs-change-turn-share floor; near EURUSD median ~0.645",
    "TVACTR_FLOOR = 0.20  # mean tick-volume abs-change-turn-run floor; near EURUSD median ~0.203",
)
s = s.replace(
    "if not is_tvactr_arm(2.0, 0.75, 1.5, 0.64):",
    "if not is_tvactr_arm(2.0, 0.28, 1.5, 0.20):",
)
s = s.replace(
    "if is_tvactr_arm(2.0, 0.40, 1.5, 0.64):",
    "if is_tvactr_arm(2.0, 0.12, 1.5, 0.20):",
)
s = s.replace(
    "if abs(TVACTR_FLOOR - 0.64) > 1e-12:",
    "if abs(TVACTR_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvactr_floor must stay locked at 0.64")',
    'raise RuntimeError("tvactr_floor must stay locked at 0.20")',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_turn_run_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_turn_run_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_turn_run_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvactr files")
print("preserved", preserve)
