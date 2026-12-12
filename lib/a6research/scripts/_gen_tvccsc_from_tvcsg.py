"""Generate tick-volume-change-close-step-coupling-htf from change-size Gini.

Sign(window close displacement) × Pearson correlation of contemporaneous
look-window absolute tick-volume changes and absolute close steps.
Not a concentration or spread of the volume-change sizes alone.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_size_gini_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_size_gini_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_size_gini_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvcsg_z_level|is_tvcsg_arm|tvcsg_.*|TVCSG_.*|TVCSG|TF_TVCSG|_TVCSG.*|TVCSGHTF|THICK_EDGE_TVCSGHTF.*|Tvcsg.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Ss][Gg][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCSG" in tok or "tvcsg" in tok or "Tvcsg" in tok:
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
    "TVCSGHTF": "@@XXTVCSGHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvcsg_z_level", "compute_tvccsc_z_level"),
    (
        "assert_tick_volume_change_size_gini_htf_geometry",
        "assert_tick_volume_change_close_step_coupling_htf_geometry",
    ),
    (
        "register_tick_volume_change_size_gini_htf_runners",
        "register_tick_volume_change_close_step_coupling_htf_runners",
    ),
    (
        "strat_tick_volume_change_size_gini_htf",
        "strat_tick_volume_change_close_step_coupling_htf",
    ),
    ("is_tvcsg_arm", "is_tvccsc_arm"),
    ("tick_volume_change_size_gini_htf", "tick_volume_change_close_step_coupling_htf"),
    ("tick-volume-change-size-gini-htf", "tick-volume-change-close-step-coupling-htf"),
    ("tick-volume-change-size-gini", "tick-volume-change-close-step-coupling"),
    ("Tick-Volume-Change-Size-Gini", "Tick-Volume-Change-Close-Step-Coupling"),
    ("@@XXTVCSGHTF@@", "TVCCSCHTF"),
    ("TvcsgFail", "TvccscFail"),
    ("TvcsgClear", "TvccscClear"),
    ("Tvcsg@@XXBTH@@", "Tvccsc@@XXBTH@@"),
    ("TvcsgMin", "TvccscMin"),
    ("Tvcsg", "Tvccsc"),
    ("tvcsg_z", "tvccsc_z"),
    ("tvcsg_level", "tvccsc_level"),
    ("tvcsg_floor", "tvccsc_floor"),
    ("TVCSG_FLOOR", "TVCCSC_FLOOR"),
    ("TVCSG_MIN", "TVCCSC_MIN"),
    ("tvcsg_min", "tvccsc_min"),
    ("TVCSG_EPS", "TVCCSC_EPS"),
    ("tvcsg_eps", "tvccsc_eps"),
    ("TF_TVCSG", "TF_TVCCSC"),
    ("_TVCSG", "_TVCCSC"),
    ("TVCSG", "TVCCSC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCSGHTF":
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
    'NEXT_FAMILY = "tick-volume-change-turn-density-htf"',
    'NEXT_FAMILY = "volume-level-turn-share-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-turn-density-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "volume-level-turn-share-htf"',
)
if "TICK_VOLUME_CHANGE_SIZE_GINI_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_SIZE_GINI_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def _change_gini\(.*?\n    return tvccsc_z, tvccsc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    if a.size < 4 or a.size != b.size:
        return float("nan")
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
        return float("nan")
    da = a - float(np.mean(a))
    db = b - float(np.mean(b))
    va = float(np.dot(da, da))
    vb = float(np.dot(db, db))
    if va <= 0.0 or vb <= 0.0:
        return float("nan")
    return float(np.dot(da, db) / np.sqrt(va * vb))


def compute_tvccsc_z_level(
    bars: np.ndarray,
    look: int,
    tvccsc_eps: float = TVCCSC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume-change close-step coupling: sign(window close displacement) ×
    Pearson correlation of contemporaneous look-window absolute tick-volume
    changes and absolute close steps. Level maps (corr+1)/2.

    Not a concentration or spread of volume-change sizes alone.
    Not volume-level versus body coherence. Not return versus volume coupling.
    Not close-volume step sign agreement. Not lag-1 size memory.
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
        vol_chg = []
        px_chg = []
        for j in range(j0 + 1, i + 1):
            c0 = close[j - 1]
            c1 = close[j]
            a = tv[j - 1]
            b = tv[j]
            if not (
                np.isfinite(c0)
                and np.isfinite(c1)
                and np.isfinite(a)
                and np.isfinite(b)
            ):
                continue
            vol_chg.append(abs(float(b) - float(a)))
            px_chg.append(abs(float(c1) - float(c0)))
        if len(vol_chg) < 5:
            continue
        vol_arr = np.asarray(vol_chg, dtype=np.float64)
        px_arr = np.asarray(px_chg, dtype=np.float64)
        if float(np.sum(vol_arr)) <= float(tvccsc_eps):
            continue
        if float(np.sum(px_arr)) <= float(tvccsc_eps):
            continue
        corr = _pearson(vol_arr, px_arr)
        if not np.isfinite(corr):
            continue
        if corr < -1.0:
            corr = -1.0
        if corr > 1.0:
            corr = 1.0
        level = (corr + 1.0) / 2.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * level
        level_raw[i] = level
    tvccsc_z = rolling_zscore(signed, look)
    tvccsc_level = rolling_mean(level_raw, look)
    return tvccsc_z, tvccsc_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume-change close-step coupling: sign(window close displacement) ×
    Pearson correlation of contemporaneous look-window absolute tick-volume
    changes and absolute close steps. Level maps (corr+1)/2.
  - Arm |tvccsc_z|≥Z_HI ∧ level≥TVCCSC_FLOOR → Clear/Fail/Both.
  - Cross-series size coupling. Not a concentration or spread of
    volume-change sizes alone. Not volume-level versus body coherence.
    Not return versus volume coupling. Not step-sign agreement.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × Gini concentration of look-window absolute tick-volume changes",
    "Signal: sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute tick-volume changes and absolute close steps",
)
v = v.replace(
    "Setup: |tvccsc_z|≥Z_HI ∧ mean volume-change size Gini≥TVCCSC_FLOOR ×TvccscMin → Clear/Fail/Both",
    "Setup: |tvccsc_z|≥Z_HI ∧ mean change-size close-step coupling≥TVCCSC_FLOOR ×TvccscMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-turn-density-htf",
    "Next shortest non-paused mechanism = volume-level-turn-share-htf",
)

s = s.replace(
    "TVCCSC_FLOOR = 0.47  # mean tick-volume change-size Gini floor; near EURUSD median ~0.47",
    "TVCCSC_FLOOR = 0.50  # mean change-size close-step coupling floor; placeholder until probe",
)
s = s.replace(
    '"""Tick-volume-change-size-gini Clear/Fail."""',
    '"""Tick-volume-change-close-step-coupling Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_close_step_coupling_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_close_step_coupling_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_change_close_step_coupling_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvccsc files")
print("preserved", preserve)
