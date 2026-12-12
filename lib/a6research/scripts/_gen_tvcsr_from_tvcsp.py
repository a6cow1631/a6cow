"""Generate tick-volume-change-size-rank-htf from tick-volume-change-sign-persist-htf.

Tick-volume change-size rank: sign(window close displacement) × percentile rank
of the latest absolute tick-volume change among the look-window absolute
tick-volume changes. Not a sign-persist of volume change and not a rank of the
volume level.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_sign_persist_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_sign_persist_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_sign_persist_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvcsp_z_level|is_tvcsp_arm|tvcsp_.*|TVCSP_.*|TVCSP|TF_TVCSP|_TVCSP.*|TVCSPHTF|THICK_EDGE_TVCSPHTF.*|Tvcsp.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Ss][Pp][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCSP" in tok or "tvcsp" in tok or "Tvcsp" in tok:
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
    "TVCSPHTF": "@@XXTVCSPHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvcsp_z_level", "compute_tvcsr_z_level"),
    (
        "assert_tick_volume_change_sign_persist_htf_geometry",
        "assert_tick_volume_change_size_rank_htf_geometry",
    ),
    (
        "register_tick_volume_change_sign_persist_htf_runners",
        "register_tick_volume_change_size_rank_htf_runners",
    ),
    ("strat_tick_volume_change_sign_persist_htf", "strat_tick_volume_change_size_rank_htf"),
    ("is_tvcsp_arm", "is_tvcsr_arm"),
    ("tick_volume_change_sign_persist_htf", "tick_volume_change_size_rank_htf"),
    ("tick-volume-change-sign-persist-htf", "tick-volume-change-size-rank-htf"),
    ("tick-volume-change-sign-persist", "tick-volume-change-size-rank"),
    ("Tick-Volume-Change-Sign-Persist", "Tick-Volume-Change-Size-Rank"),
    ("@@XXTVCSPHTF@@", "TVCSRHTF"),
    ("TvcspFail", "TvcsrFail"),
    ("TvcspClear", "TvcsrClear"),
    ("Tvcsp@@XXBTH@@", "Tvcsr@@XXBTH@@"),
    ("TvcspMin", "TvcsrMin"),
    ("Tvcsp", "Tvcsr"),
    ("tvcsp_z", "tvcsr_z"),
    ("tvcsp_level", "tvcsr_level"),
    ("tvcsp_floor", "tvcsr_floor"),
    ("TVCSP_FLOOR", "TVCSR_FLOOR"),
    ("TVCSP_MIN", "TVCSR_MIN"),
    ("tvcsp_min", "tvcsr_min"),
    ("TVCSP_EPS", "TVCSR_EPS"),
    ("tvcsp_eps", "tvcsr_eps"),
    ("TF_TVCSP", "TF_TVCSR"),
    ("_TVCSP", "_TVCSR"),
    ("TVCSP", "TVCSR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCSPHTF":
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
    'NEXT_FAMILY = "close-step-zero-share-htf"',
    'NEXT_FAMILY = "tick-volume-change-size-dispersion-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-zero-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-size-dispersion-htf"',
)
if "TICK_VOLUME_CHANGE_SIGN_PERSIST_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_SIGN_PERSIST_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvcsr_z_level\(.*?\n    return tvcsr_z, tvcsr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvcsr_z_level(
    bars: np.ndarray,
    look: int,
    tvcsr_eps: float = TVCSR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change-size rank: sign(window close displacement) ×
    percentile rank of the latest absolute tick-volume change among the
    look-window absolute tick-volume changes.

    tvcsr_z=z(signed rank); level=mean(rank).
    Not a sign-persist of volume change. Not a rank of the volume level.
    Not a rank gap between volume change and absolute close-step change.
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
        latest = float(arr[-1])
        if not np.isfinite(latest):
            continue
        if float(np.max(arr)) <= float(tvcsr_eps):
            continue
        rank = float(np.mean(arr <= latest))
        if not np.isfinite(rank):
            continue
        if rank < 0.0:
            rank = 0.0
        if rank > 1.0:
            rank = 1.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * rank
        level_raw[i] = rank
    tvcsr_z = rolling_zscore(signed, look)
    tvcsr_level = rolling_mean(level_raw, look)
    return tvcsr_z, tvcsr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change-size rank: sign(window close displacement) × percentile
    rank of the latest absolute tick-volume change among the look-window
    absolute tick-volume changes.
  - Arm |tvcsr_z|≥Z_HI ∧ level≥TVCSR_FLOOR → Clear/Fail/Both.
  - Latest volume-change size rank. Not a sign-persist of volume change.
    Not a rank of the volume level. Not close-step size rank. Not a rank gap
    between volume change and absolute close-step change.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × fraction of comparable look-window triples where the later tick-volume change keeps the same nonzero sign as the prior tick-volume change",
    "Signal: sign(window close displacement) × percentile rank of the latest absolute tick-volume change among the look-window absolute tick-volume changes",
)
v = v.replace(
    "Setup: |tvcsr_z|≥Z_HI ∧ mean volume-change sign persist≥TVCSR_FLOOR ×TvcsrMin → Clear/Fail/Both",
    "Setup: |tvcsr_z|≥Z_HI ∧ mean volume-change size rank≥TVCSR_FLOOR ×TvcsrMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = close-step-zero-share-htf",
    "Next shortest non-paused mechanism = tick-volume-change-size-dispersion-htf",
)

s = s.replace(
    "TVCSR_FLOOR = 0.54  # mean tick-volume change-sign persist floor; near XAUUSD median ~0.55",
    "TVCSR_FLOOR = 0.50  # mean tick-volume change-size rank floor; placeholder until probe",
)
s = s.replace(
    '"""Tick-volume-change-sign-persist Clear/Fail."""',
    '"""Tick-volume-change-size-rank Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_size_rank_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_size_rank_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_tick_volume_change_size_rank_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote tvcsr files")
print("preserved", preserve)
