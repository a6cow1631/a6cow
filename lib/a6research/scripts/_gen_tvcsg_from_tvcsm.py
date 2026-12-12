"""Generate tick-volume-change-size-gini-htf from change-size memory.

Tick-volume change-size Gini: sign(window close displacement) × Gini
concentration of look-window absolute tick-volume changes. Not volume-level
Gini, not max-share, not size dispersion, and not lag-1 size memory.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_size_memory_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_size_memory_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_size_memory_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvcsm_z_level|is_tvcsm_arm|tvcsm_.*|TVCSM_.*|TVCSM|TF_TVCSM|_TVCSM.*|TVCSMHTF|THICK_EDGE_TVCSMHTF.*|Tvcsm.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Ss][Mm][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCSM" in tok or "tvcsm" in tok or "Tvcsm" in tok:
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
    "TVCSMHTF": "@@XXTVCSMHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvcsm_z_level", "compute_tvcsg_z_level"),
    (
        "assert_tick_volume_change_size_memory_htf_geometry",
        "assert_tick_volume_change_size_gini_htf_geometry",
    ),
    (
        "register_tick_volume_change_size_memory_htf_runners",
        "register_tick_volume_change_size_gini_htf_runners",
    ),
    (
        "strat_tick_volume_change_size_memory_htf",
        "strat_tick_volume_change_size_gini_htf",
    ),
    ("is_tvcsm_arm", "is_tvcsg_arm"),
    ("tick_volume_change_size_memory_htf", "tick_volume_change_size_gini_htf"),
    ("tick-volume-change-size-memory-htf", "tick-volume-change-size-gini-htf"),
    ("tick-volume-change-size-memory", "tick-volume-change-size-gini"),
    ("Tick-Volume-Change-Size-Memory", "Tick-Volume-Change-Size-Gini"),
    ("@@XXTVCSMHTF@@", "TVCSGHTF"),
    ("TvcsmFail", "TvcsgFail"),
    ("TvcsmClear", "TvcsgClear"),
    ("Tvcsm@@XXBTH@@", "Tvcsg@@XXBTH@@"),
    ("TvcsmMin", "TvcsgMin"),
    ("Tvcsm", "Tvcsg"),
    ("tvcsm_z", "tvcsg_z"),
    ("tvcsm_level", "tvcsg_level"),
    ("tvcsm_floor", "tvcsg_floor"),
    ("TVCSM_FLOOR", "TVCSG_FLOOR"),
    ("TVCSM_MIN", "TVCSG_MIN"),
    ("tvcsm_min", "tvcsg_min"),
    ("TVCSM_EPS", "TVCSG_EPS"),
    ("tvcsm_eps", "tvcsg_eps"),
    ("TF_TVCSM", "TF_TVCSG"),
    ("_TVCSM", "_TVCSG"),
    ("TVCSM", "TVCSG"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCSMHTF":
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
    'NEXT_FAMILY = "tick-volume-change-max-share-htf"',
    'NEXT_FAMILY = "tick-volume-change-turn-density-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-max-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-turn-density-htf"',
)
if "TICK_VOLUME_CHANGE_SIZE_MEMORY_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_SIZE_MEMORY_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvcsg_z_level\(.*?\n    return tvcsg_z, tvcsg_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def _change_gini(vals: np.ndarray) -> float:
    x = np.asarray(vals, dtype=np.float64)
    x = x[np.isfinite(x)]
    n = int(x.size)
    if n <= 1:
        return float("nan")
    x = np.sort(np.maximum(x, 0.0))
    total = float(np.sum(x))
    if total <= 0.0:
        return 0.0
    idx = np.arange(1, n + 1, dtype=np.float64)
    return float((2.0 * np.sum(idx * x) / (n * total)) - (n + 1.0) / n)


def compute_tvcsg_z_level(
    bars: np.ndarray,
    look: int,
    tvcsg_eps: float = TVCSG_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change-size Gini: sign(window close displacement) ×
    Gini concentration of look-window absolute tick-volume changes.

    tvcsg_z=z(signed gini); level=mean(gini).
    Not volume-level Gini. Not max-share of the largest change.
    Not size dispersion. Not lag-1 size memory. Not size rank.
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
        if float(np.sum(arr)) <= float(tvcsg_eps):
            continue
        gini = _change_gini(arr)
        if not np.isfinite(gini):
            continue
        if gini < 0.0:
            gini = 0.0
        if gini > 1.0:
            gini = 1.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * gini
        level_raw[i] = gini
    tvcsg_z = rolling_zscore(signed, look)
    tvcsg_level = rolling_mean(level_raw, look)
    return tvcsg_z, tvcsg_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change-size Gini: sign(window close displacement) ×
    Gini concentration of look-window absolute tick-volume changes.
  - Arm |tvcsg_z|≥Z_HI ∧ level≥TVCSG_FLOOR → Clear/Fail/Both.
  - Concentration of volume-change sizes. Not volume-level Gini.
    Not max-share of the largest change. Not size dispersion.
    Not lag-1 size memory. Not a rank of the latest change.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × lag-1 Pearson correlation of look-window absolute tick-volume changes",
    "Signal: sign(window close displacement) × Gini concentration of look-window absolute tick-volume changes",
)
v = v.replace(
    "Setup: |tvcsg_z|≥Z_HI ∧ mean volume-change size memory≥TVCSG_FLOOR ×TvcsgMin → Clear/Fail/Both",
    "Setup: |tvcsg_z|≥Z_HI ∧ mean volume-change size Gini≥TVCSG_FLOOR ×TvcsgMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-max-share-htf",
    "Next shortest non-paused mechanism = tick-volume-change-turn-density-htf",
)

s = s.replace(
    "TVCSG_FLOOR = 0.55  # mean tick-volume change-size memory floor; near EURUSD median ~0.55",
    "TVCSG_FLOOR = 0.40  # mean tick-volume change-size Gini floor; placeholder until probe",
)
s = s.replace(
    '"""Tick-volume-change-size-memory Clear/Fail."""',
    '"""Tick-volume-change-size-gini Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_size_gini_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_size_gini_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_tick_volume_change_size_gini_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote tvcsg files")
print("preserved", preserve)
