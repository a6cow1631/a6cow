"""Generate tick-volume-change-size-dispersion-htf from tick-volume-change-size-rank-htf.

Tick-volume change-size dispersion: sign(window close displacement) × coefficient
of variation of look-window absolute tick-volume changes. Not a rank of the
latest volume change and not close-step size dispersion.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_size_rank_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_size_rank_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_size_rank_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvcsr_z_level|is_tvcsr_arm|tvcsr_.*|TVCSR_.*|TVCSR|TF_TVCSR|_TVCSR.*|TVCSRHTF|THICK_EDGE_TVCSRHTF.*|Tvcsr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Ss][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCSR" in tok or "tvcsr" in tok or "Tvcsr" in tok:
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
    "TVCSRHTF": "@@XXTVCSRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvcsr_z_level", "compute_tvcsd_z_level"),
    (
        "assert_tick_volume_change_size_rank_htf_geometry",
        "assert_tick_volume_change_size_dispersion_htf_geometry",
    ),
    (
        "register_tick_volume_change_size_rank_htf_runners",
        "register_tick_volume_change_size_dispersion_htf_runners",
    ),
    ("strat_tick_volume_change_size_rank_htf", "strat_tick_volume_change_size_dispersion_htf"),
    ("is_tvcsr_arm", "is_tvcsd_arm"),
    ("tick_volume_change_size_rank_htf", "tick_volume_change_size_dispersion_htf"),
    ("tick-volume-change-size-rank-htf", "tick-volume-change-size-dispersion-htf"),
    ("tick-volume-change-size-rank", "tick-volume-change-size-dispersion"),
    ("Tick-Volume-Change-Size-Rank", "Tick-Volume-Change-Size-Dispersion"),
    ("@@XXTVCSRHTF@@", "TVCSDHTF"),
    ("TvcsrFail", "TvcsdFail"),
    ("TvcsrClear", "TvcsdClear"),
    ("Tvcsr@@XXBTH@@", "Tvcsd@@XXBTH@@"),
    ("TvcsrMin", "TvcsdMin"),
    ("Tvcsr", "Tvcsd"),
    ("tvcsr_z", "tvcsd_z"),
    ("tvcsr_level", "tvcsd_level"),
    ("tvcsr_floor", "tvcsd_floor"),
    ("TVCSR_FLOOR", "TVCSD_FLOOR"),
    ("TVCSR_MIN", "TVCSD_MIN"),
    ("tvcsr_min", "tvcsd_min"),
    ("TVCSR_EPS", "TVCSD_EPS"),
    ("tvcsr_eps", "tvcsd_eps"),
    ("TF_TVCSR", "TF_TVCSD"),
    ("_TVCSR", "_TVCSD"),
    ("TVCSR", "TVCSD"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCSRHTF":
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
    'NEXT_FAMILY = "tick-volume-change-size-dispersion-htf"',
    'NEXT_FAMILY = "tick-volume-change-expand-share-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-size-dispersion-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-expand-share-htf"',
)
if "TICK_VOLUME_CHANGE_SIZE_RANK_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_SIZE_RANK_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvcsd_z_level\(.*?\n    return tvcsd_z, tvcsd_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvcsd_z_level(
    bars: np.ndarray,
    look: int,
    tvcsd_eps: float = TVCSD_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change-size dispersion: sign(window close displacement) ×
    coefficient of variation of look-window absolute tick-volume changes.

    tvcsd_z=z(signed CV); level=mean(CV).
    Not a rank of the latest volume-change size. Not close-step size dispersion.
    Not a rank of the volume level. Not a sign-persist of volume change.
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
        mu = float(np.mean(arr))
        if mu <= float(tvcsd_eps):
            continue
        sd = float(np.std(arr, ddof=1))
        cv = sd / mu
        if not np.isfinite(cv):
            continue
        if cv < 0.0:
            cv = 0.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * cv
        level_raw[i] = cv
    tvcsd_z = rolling_zscore(signed, look)
    tvcsd_level = rolling_mean(level_raw, look)
    return tvcsd_z, tvcsd_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change-size dispersion: sign(window close displacement) ×
    coefficient of variation of look-window absolute tick-volume changes.
  - Arm |tvcsd_z|≥Z_HI ∧ level≥TVCSD_FLOOR → Clear/Fail/Both.
  - Dispersion of volume-change sizes. Not a rank of the latest volume-change
    size. Not close-step size dispersion. Not a rank of the volume level.
    Not a sign-persist of volume change.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × percentile rank of the latest absolute tick-volume change among the look-window absolute tick-volume changes",
    "Signal: sign(window close displacement) × coefficient of variation of look-window absolute tick-volume changes",
)
v = v.replace(
    "Setup: |tvcsd_z|≥Z_HI ∧ mean volume-change size rank≥TVCSD_FLOOR ×TvcsdMin → Clear/Fail/Both",
    "Setup: |tvcsd_z|≥Z_HI ∧ mean volume-change size dispersion≥TVCSD_FLOOR ×TvcsdMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-size-dispersion-htf",
    "Next shortest non-paused mechanism = tick-volume-change-expand-share-htf",
)

s = s.replace(
    "TVCSD_FLOOR = 0.52  # mean tick-volume change-size rank floor; near median ~0.52",
    "TVCSD_FLOOR = 0.90  # mean tick-volume change-size dispersion floor; placeholder until probe",
)
s = s.replace(
    '"""Tick-volume-change-size-rank Clear/Fail."""',
    '"""Tick-volume-change-size-dispersion Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_size_dispersion_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_size_dispersion_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_tick_volume_change_size_dispersion_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote tvcsd files")
print("preserved", preserve)
