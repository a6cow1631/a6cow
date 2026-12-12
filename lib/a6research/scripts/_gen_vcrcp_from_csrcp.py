"""Generate volume-change-range-coupling-htf from close-step range coupling.

Sign(window close displacement) × Pearson correlation of contemporaneous
look-window absolute tick-volume changes and bar ranges. Not close-step
versus range coupling, and not volume-level versus range coherence.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_step_range_coupling_htf_strats_v1.py",
    ROOT / "lib/a6research/close_step_range_coupling_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_step_range_coupling_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_csrcp_z_level|is_csrcp_arm|csrcp_.*|CSRCP_.*|CSRCP|TF_CSRCP|_CSRCP.*|CSRCPHTF|THICK_EDGE_CSRCPHTF.*|Csrcp.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Ss][Rr][Cc][Pp][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CSRCP" in tok or "csrcp" in tok or "Csrcp" in tok:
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
    "CSRCPHTF": "@@XXCSRCPHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_csrcp_z_level", "compute_vcrcp_z_level"),
    (
        "assert_close_step_range_coupling_htf_geometry",
        "assert_volume_change_range_coupling_htf_geometry",
    ),
    (
        "register_close_step_range_coupling_htf_runners",
        "register_volume_change_range_coupling_htf_runners",
    ),
    (
        "strat_close_step_range_coupling_htf",
        "strat_volume_change_range_coupling_htf",
    ),
    ("is_csrcp_arm", "is_vcrcp_arm"),
    ("close_step_range_coupling_htf", "volume_change_range_coupling_htf"),
    ("close-step-range-coupling-htf", "volume-change-range-coupling-htf"),
    ("close-step-range-coupling", "volume-change-range-coupling"),
    ("Close-Step-Range-Coupling", "Volume-Change-Range-Coupling"),
    ("@@XXCSRCPHTF@@", "VRCPHTF"),
    ("CsrcpFail", "VrcpfFail"),
    ("CsrcpClear", "VrcpfClear"),
    ("Csrcp@@XXBTH@@", "Vrcpf@@XXBTH@@"),
    ("CsrcpMin", "VrcpfMin"),
    ("Csrcp", "Vrcpf"),
    ("csrcp_z", "vcrcp_z"),
    ("csrcp_level", "vcrcp_level"),
    ("csrcp_floor", "vcrcp_floor"),
    ("CSRCP_FLOOR", "VRCP_FLOOR"),
    ("CSRCP_MIN", "VRCP_MIN"),
    ("csrcp_min", "vcrcp_min"),
    ("CSRCP_EPS", "VRCP_EPS"),
    ("csrcp_eps", "vcrcp_eps"),
    ("TF_CSRCP", "TF_VRCP"),
    ("_CSRCP", "_VRCP"),
    ("CSRCP", "VRCP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CSRCPHTF":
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
    'NEXT_FAMILY = "volume-change-range-coupling-htf"',
    'NEXT_FAMILY = "signed-volume-change-range-coupling-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "volume-change-range-coupling-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-volume-change-range-coupling-htf"',
)
if "CLOSE_STEP_RANGE_COUPLING_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_STEP_RANGE_COUPLING_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def _pearson\(.*?\n    return vcrcp_z, vcrcp_level\n",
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


def compute_vcrcp_z_level(
    bars: np.ndarray,
    look: int,
    vcrcp_eps: float = VRCP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Volume-change range coupling: sign(window close displacement) ×
    Pearson correlation of contemporaneous look-window absolute
    tick-volume changes and bar ranges. Level maps (corr+1)/2.

    Not close-step versus range coupling. Not volume-level versus range
    coherence. Not a concentration statistic of volume-change sizes.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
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
        ranges = []
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            hi = high[j]
            lo = low[j]
            if not (
                np.isfinite(a)
                and np.isfinite(b)
                and np.isfinite(hi)
                and np.isfinite(lo)
            ):
                continue
            vol_chg.append(abs(float(b) - float(a)))
            ranges.append(float(hi) - float(lo))
        if len(vol_chg) < 5:
            continue
        vol_arr = np.asarray(vol_chg, dtype=np.float64)
        range_arr = np.asarray(ranges, dtype=np.float64)
        if float(np.sum(vol_arr)) <= float(vcrcp_eps):
            continue
        if float(np.sum(np.maximum(range_arr, 0.0))) <= float(vcrcp_eps):
            continue
        corr = _pearson(vol_arr, range_arr)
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
    vcrcp_z = rolling_zscore(signed, look)
    vcrcp_level = rolling_mean(level_raw, look)
    return vcrcp_z, vcrcp_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Volume-change range coupling: sign(window close displacement) ×
    Pearson correlation of contemporaneous look-window absolute
    tick-volume changes and bar ranges. Level maps (corr+1)/2.
  - Arm |vcrcp_z|≥Z_HI ∧ level≥VRCP_FLOOR → Clear/Fail/Both.
  - Window correlation of volume-change size and bar range.
    Not close-step versus range coupling. Not volume-level versus
    range coherence. Not a concentration statistic of volume changes.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute close steps and bar ranges",
    "Signal: sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute tick-volume changes and bar ranges",
)
v = v.replace(
    "Setup: |vcrcp_z|≥Z_HI ∧ mean close-step range coupling≥VRCP_FLOOR ×VrcpfMin → Clear/Fail/Both",
    "Setup: |vcrcp_z|≥Z_HI ∧ mean volume-change range coupling≥VRCP_FLOOR ×VrcpfMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = volume-change-range-coupling-htf",
    "Next shortest non-paused mechanism = signed-volume-change-range-coupling-htf",
)

s = s.replace(
    "VRCP_FLOOR = 0.89  # mean close-step range coupling floor; near EURUSD median ~0.89",
    "VRCP_FLOOR = 0.70  # mean volume-change range coupling floor; placeholder until probe",
)
s = s.replace(
    '"""Close-step-range-coupling Clear/Fail."""',
    '"""Volume-change-range-coupling Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/volume_change_range_coupling_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/volume_change_range_coupling_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_volume_change_range_coupling_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote vcrcp files")
print("preserved", preserve)
