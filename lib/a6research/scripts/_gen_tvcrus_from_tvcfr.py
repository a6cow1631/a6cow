"""Generate tick-volume-change-rise-share-htf from sealed change-fall-run.

Sign(window close displacement) × fraction of pairs where the tick-volume
change series rises, Δtv[j] > Δtv[j−1]. Uses first differences of tick
volume, not the volume level. Not sealed #1123 change-rise-run, not sealed
#1124 change-fall-run, and not sealed #1119 volume-level up-share.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_fall_run_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_fall_run_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_fall_run_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvcfr_z_level|is_tvcfr_arm|tvcfr_.*|TVCFR_.*|TVCFR|TF_TVCFR|_TVCFR.*|TVCFRHTF|THICK_EDGE_TVCFRHTF.*|Tvcfr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Ff][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCFR" in tok or "tvcfr" in tok or "Tvcfr" in tok:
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
    "TVCFRHTF": "@@XXTVCFRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvcfr_z_level", "compute_tvcrus_z_level"),
    (
        "assert_tick_volume_change_fall_run_htf_geometry",
        "assert_tick_volume_change_rise_share_htf_geometry",
    ),
    (
        "register_tick_volume_change_fall_run_htf_runners",
        "register_tick_volume_change_rise_share_htf_runners",
    ),
    (
        "strat_tick_volume_change_fall_run_htf",
        "strat_tick_volume_change_rise_share_htf",
    ),
    ("is_tvcfr_arm", "is_tvcrus_arm"),
    (
        "tick_volume_change_fall_run_htf",
        "tick_volume_change_rise_share_htf",
    ),
    (
        "tick-volume-change-fall-run-htf",
        "tick-volume-change-rise-share-htf",
    ),
    (
        "tick-volume-change-fall-run",
        "tick-volume-change-rise-share",
    ),
    (
        "Tick-Volume-Change-Fall-Run",
        "Tick-Volume-Change-Rise-Share",
    ),
    ("@@XXTVCFRHTF@@", "TVCRUSHTF"),
    ("TvcfrFail", "TvcrusFail"),
    ("TvcfrClear", "TvcrusClear"),
    ("Tvcfr@@XXBTH@@", "Tvcrus@@XXBTH@@"),
    ("TvcfrMin", "TvcrusMin"),
    ("Tvcfr", "Tvcrus"),
    ("tvcfr_z", "tvcrus_z"),
    ("tvcfr_level", "tvcrus_level"),
    ("tvcfr_floor", "tvcrus_floor"),
    ("TVCFR_FLOOR", "TVCRUS_FLOOR"),
    ("TVCFR_MIN", "TVCRUS_MIN"),
    ("tvcfr_min", "tvcrus_min"),
    ("TVCFR_EPS", "TVCRUS_EPS"),
    ("tvcfr_eps", "tvcrus_eps"),
    ("TF_TVCFR", "TF_TVCRUS"),
    ("_TVCFR", "_TVCRUS"),
    ("TVCFR", "TVCRUS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCFRHTF":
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
    'NEXT_FAMILY = "tick-volume-change-flat-run-htf"',
    'NEXT_FAMILY = "tick-volume-change-sign-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-flat-run-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-sign-run-htf"',
)
if "TICK_VOLUME_CHANGE_FALL_RUN_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_FALL_RUN_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvcrus_z_level\(.*?\n    return tvcrus_z, tvcrus_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvcrus_z_level(
    bars: np.ndarray,
    look: int,
    tvcrus_eps: float = TVCRUS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change-rise-share: sign(window close displacement) ×
    fraction of pairs where the tick-volume change series rises.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. A rise is Δtv[j] > Δtv[j−1].
    This is not a rise of the volume level itself.

    tvcrus_z=z(signed change-rise-share); level=mean(change-rise-share).
    Not sealed #1123 change-rise-run. Not sealed #1124 change-fall-run.
    Not sealed #1119 volume-level up-share. Not sealed #1121 volume-level
    up-run. Not down-share, odd share, even share, modulo residue, flat
    share, or change-flat-run. Not a wick, body, or shadow coupling.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        ups = 0
        tot = 0
        dmax = 0.0
        for j in range(j0 + 2, i + 1):
            a = tv[j - 2]
            b = tv[j - 1]
            c = tv[j]
            if not (
                np.isfinite(a) and np.isfinite(b) and np.isfinite(c)
            ):
                continue
            prev = float(b) - float(a)
            cur = float(c) - float(b)
            tot += 1
            if abs(cur) > float(dmax):
                dmax = abs(cur)
            if float(cur) > float(prev):
                ups += 1
        if tot < 3:
            continue
        if dmax <= float(tvcrus_eps):
            continue
        share = float(ups) / float(tot)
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
    tvcrus_z = rolling_zscore(signed, look)
    tvcrus_level = rolling_mean(level_raw, look)
    return tvcrus_z, tvcrus_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change-rise-share: sign(window close displacement) ×
    fraction of pairs where the tick-volume change series rises.
    Change series = first difference of tick volume, not the volume level.
    A rise is Δtv[j] > Δtv[j−1].
  - Arm |tvcrus_z|≥Z_HI ∧ level≥TVCRUS_FLOOR → Clear/Fail/Both.
  - Not sealed #1123 change-rise-run. Not sealed #1124 change-fall-run.
    Not sealed #1119 volume-level up-share. Not down-share, odd share,
    even share, modulo residue, flat share, or change-flat-run. Not a
    wick, body, or shadow coupling.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × longest consecutive fall run of the tick-volume change series, divided by look length",
    "Signal: sign(window close displacement) × fraction of pairs where the tick-volume change series rises",
)
v = v.replace(
    "Setup: |tvcrus_z|≥Z_HI ∧ mean tick-volume change-fall-run≥TVCRUS_FLOOR ×TvcrusMin → Clear/Fail/Both",
    "Setup: |tvcrus_z|≥Z_HI ∧ mean tick-volume change-rise-share≥TVCRUS_FLOOR ×TvcrusMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-flat-run-htf",
    "Next shortest non-paused mechanism = tick-volume-change-sign-run-htf",
)

s = s.replace(
    '"""Tick-volume-change-fall-run Clear/Fail."""',
    '"""Tick-volume-change-rise-share Clear/Fail."""',
)

s = s.replace(
    "TVCRUS_FLOOR = 0.11  # mean tick-volume change-fall-run floor; near EURUSD median ~0.111",
    "TVCRUS_FLOOR = 0.56  # mean tick-volume change-rise-share floor; near EURUSD median ~0.557",
)
s = s.replace(
    "if not is_tvcrus_arm(2.0, 0.15, 1.5, 0.15):",
    "if not is_tvcrus_arm(2.0, 0.70, 1.5, 0.56):",
)
s = s.replace(
    "if is_tvcrus_arm(2.0, 0.05, 1.5, 0.15):",
    "if is_tvcrus_arm(2.0, 0.20, 1.5, 0.56):",
)
s = s.replace(
    'raise RuntimeError("tvcfr_floor must stay locked at 0.11")',
    'raise RuntimeError("tvcrus_floor must stay locked at 0.56")',
)
s = s.replace(
    "if abs(TVCRUS_FLOOR - 0.11) > 1e-12:",
    "if abs(TVCRUS_FLOOR - 0.56) > 1e-12:",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_rise_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_rise_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_change_rise_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvcrus files")
print("preserved", preserve)
