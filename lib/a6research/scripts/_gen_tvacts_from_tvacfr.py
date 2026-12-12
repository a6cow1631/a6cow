"""Generate tick-volume-abs-change-turn-share-htf from sealed abs-change-fall-run.

Sign(window close displacement) × fraction of comparable direction pairs
where the absolute tick-volume change reverses rise or fall.
Uses first differences of tick volume, not the volume level.
Not sealed #1130 rise share. Not sealed #1131 rise run. Not sealed
#1132 fall run. Not held abs-change fall share or flat share.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_fall_run_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_fall_run_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_fall_run_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacfr_z_level|is_tvacfr_arm|tvacfr_.*|TVACFR_.*|TVACFR|TF_TVACFR|_TVACFR.*|TVACFRHTF|THICK_EDGE_TVACFRHTF.*|Tvacfr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Ff][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACFR" in tok or "tvacfr" in tok or "Tvacfr" in tok:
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
    "TVACFRHTF": "@@XXTVACFRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacfr_z_level", "compute_tvacts_z_level"),
    (
        "assert_tick_volume_abs_change_fall_run_htf_geometry",
        "assert_tick_volume_abs_change_turn_share_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_fall_run_htf_runners",
        "register_tick_volume_abs_change_turn_share_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_fall_run_htf",
        "strat_tick_volume_abs_change_turn_share_htf",
    ),
    ("is_tvacfr_arm", "is_tvacts_arm"),
    (
        "tick_volume_abs_change_fall_run_htf",
        "tick_volume_abs_change_turn_share_htf",
    ),
    (
        "tick-volume-abs-change-fall-run-htf",
        "tick-volume-abs-change-turn-share-htf",
    ),
    (
        "tick-volume-abs-change-fall-run",
        "tick-volume-abs-change-turn-share",
    ),
    (
        "Tick-Volume-Abs-Change-Fall-Run",
        "Tick-Volume-Abs-Change-Turn-Share",
    ),
    ("@@XXTVACFRHTF@@", "TVACTSHTF"),
    ("TvacfrFail", "TvactsFail"),
    ("TvacfrClear", "TvactsClear"),
    ("Tvacfr@@XXBTH@@", "Tvacts@@XXBTH@@"),
    ("TvacfrMin", "TvactsMin"),
    ("Tvacfr", "Tvacts"),
    ("tvacfr_z", "tvacts_z"),
    ("tvacfr_level", "tvacts_level"),
    ("tvacfr_floor", "tvacts_floor"),
    ("TVACFR_FLOOR", "TVACTS_FLOOR"),
    ("TVACFR_MIN", "TVACTS_MIN"),
    ("tvacfr_min", "tvacts_min"),
    ("TVACFR_EPS", "TVACTS_EPS"),
    ("tvacfr_eps", "tvacts_eps"),
    ("TF_TVACFR", "TF_TVACTS"),
    ("_TVACFR", "_TVACTS"),
    ("TVACFR", "TVACTS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACFRHTF":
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
    'NEXT_FAMILY = "tick-volume-abs-change-flat-share-htf"',
    'NEXT_FAMILY = "tick-volume-abs-change-turn-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-flat-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-turn-run-htf"',
)
if "TICK_VOLUME_ABS_CHANGE_FALL_RUN_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_FALL_RUN_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacts_z_level\(.*?\n    return tvacts_z, tvacts_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacts_z_level(
    bars: np.ndarray,
    look: int,
    tvacts_eps: float = TVACTS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-turn-share: sign(window close displacement) ×
    fraction of comparable direction pairs where the absolute tick-volume
    change reverses rise or fall.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. An absolute-change rise is
    |Δtv[j]| > |Δtv[j−1]|. An absolute-change fall is the opposite.
    A turn is a rise followed by a fall, or a fall followed by a rise.
    Unchanged absolute changes are skipped and break the pair.
    This is not sealed #1130 rise share, #1131 rise run, or #1132 fall
    run. This is not a volume-level turn share.

    tvacts_z=z(signed abs-change-turn-share); level=mean(abs-change-turn-share).
    Not sealed #1125. Not sealed #1127. Not held abs-change fall share,
    abs-change flat share, change-nonzero-run, change-series flat-share,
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
    eps = float(tvacts_eps)
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        hits = 0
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
                continue
            if prev_dir != 0:
                tot += 1
                if direction != prev_dir:
                    hits += 1
            prev_dir = direction
        if tot < 3:
            continue
        if dmax <= eps:
            continue
        share = float(hits) / float(tot)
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
    tvacts_z = rolling_zscore(signed, look)
    tvacts_level = rolling_mean(level_raw, look)
    return tvacts_z, tvacts_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-turn-share: sign(window close displacement) ×
    fraction of comparable direction pairs where the absolute
    tick-volume change reverses rise or fall. Change series = first
    difference of tick volume, not the volume level. A turn is a rise
    of |Δtv| followed by a fall, or a fall followed by a rise.
  - Arm |tvacts_z|≥Z_HI ∧ level≥TVACTS_FLOOR → Clear/Fail/Both.
  - Not sealed #1130, #1131, or #1132. Not held abs-change fall share
    or flat share. Not a volume-level turn share. Not change-nonzero-run,
    change-series flat-share, change-nonzero-share, zero-share,
    change-flip-share, change-zero-run, change-flat-run,
    change-fall-share, down-share, odd share, even share, modulo
    residue, or flat share.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × longest consecutive fall of the absolute tick-volume change, divided by look length",
    "Signal: sign(window close displacement) × fraction of comparable direction pairs where the absolute tick-volume change reverses rise or fall",
)
v = v.replace(
    "Setup: |tvacts_z|≥Z_HI ∧ mean tick-volume abs-change-fall-run≥TVACTS_FLOOR ×TvactsMin → Clear/Fail/Both",
    "Setup: |tvacts_z|≥Z_HI ∧ mean tick-volume abs-change-turn-share≥TVACTS_FLOOR ×TvactsMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-flat-share-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-turn-run-htf",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-turn-share-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-turn-run-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-fall-run Clear/Fail."""',
    '"""Tick-volume-abs-change-turn-share Clear/Fail."""',
)

s = s.replace(
    "TVACTS_FLOOR = 0.12  # mean tick-volume abs-change-fall-run floor; near EURUSD median ~0.118",
    "TVACTS_FLOOR = 0.64  # mean tick-volume abs-change-turn-share floor; near EURUSD median ~0.645",
)
s = s.replace(
    "if not is_tvacts_arm(2.0, 0.18, 1.5, 0.12):",
    "if not is_tvacts_arm(2.0, 0.75, 1.5, 0.64):",
)
s = s.replace(
    "if is_tvacts_arm(2.0, 0.06, 1.5, 0.12):",
    "if is_tvacts_arm(2.0, 0.40, 1.5, 0.64):",
)
s = s.replace(
    "if abs(TVACTS_FLOOR - 0.12) > 1e-12:",
    "if abs(TVACTS_FLOOR - 0.64) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacts_floor must stay locked at 0.12")',
    'raise RuntimeError("tvacts_floor must stay locked at 0.64")',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_turn_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_turn_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_turn_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacts files")
print("preserved", preserve)
