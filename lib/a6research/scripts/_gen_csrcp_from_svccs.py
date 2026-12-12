"""Generate close-step-range-coupling-htf from signed volume-change coupling.

Sign(window close displacement) × Pearson correlation of contemporaneous
look-window absolute close steps and bar ranges. Not the latest rank gap
of those two series, and not close-range beta.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/signed_volume_change_close_step_htf_strats_v1.py",
    ROOT / "lib/a6research/signed_volume_change_close_step_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_signed_volume_change_close_step_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_svccs_z_level|is_svccs_arm|svccs_.*|SVCCS_.*|SVCCS|TF_SVCCS|_SVCCS.*|SVCCSHTF|THICK_EDGE_SVCCSHTF.*|Svccs.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ss][Vv][Cc][Cc][Ss][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "SVCCS" in tok or "svccs" in tok or "Svccs" in tok:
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
    "SVCCSHTF": "@@XXSVCCSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_svccs_z_level", "compute_csrcp_z_level"),
    (
        "assert_signed_volume_change_close_step_htf_geometry",
        "assert_close_step_range_coupling_htf_geometry",
    ),
    (
        "register_signed_volume_change_close_step_htf_runners",
        "register_close_step_range_coupling_htf_runners",
    ),
    (
        "strat_signed_volume_change_close_step_htf",
        "strat_close_step_range_coupling_htf",
    ),
    ("is_svccs_arm", "is_csrcp_arm"),
    ("signed_volume_change_close_step_htf", "close_step_range_coupling_htf"),
    ("signed-volume-change-close-step-htf", "close-step-range-coupling-htf"),
    ("signed-volume-change-close-step", "close-step-range-coupling"),
    ("Signed-Volume-Change-Close-Step", "Close-Step-Range-Coupling"),
    ("@@XXSVCCSHTF@@", "CSRCPHTF"),
    ("SvccsFail", "CsrcpFail"),
    ("SvccsClear", "CsrcpClear"),
    ("Svccs@@XXBTH@@", "Csrcp@@XXBTH@@"),
    ("SvccsMin", "CsrcpMin"),
    ("Svccs", "Csrcp"),
    ("svccs_z", "csrcp_z"),
    ("svccs_level", "csrcp_level"),
    ("svccs_floor", "csrcp_floor"),
    ("SVCCS_FLOOR", "CSRCP_FLOOR"),
    ("SVCCS_MIN", "CSRCP_MIN"),
    ("svccs_min", "csrcp_min"),
    ("SVCCS_EPS", "CSRCP_EPS"),
    ("svccs_eps", "csrcp_eps"),
    ("TF_SVCCS", "TF_CSRCP"),
    ("_SVCCS", "_CSRCP"),
    ("SVCCS", "CSRCP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SVCCSHTF":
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
    'NEXT_FAMILY = "close-step-range-coupling-htf"',
    'NEXT_FAMILY = "volume-change-range-coupling-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-range-coupling-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "volume-change-range-coupling-htf"',
)
if "SIGNED_VOLUME_CHANGE_CLOSE_STEP_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "SIGNED_VOLUME_CHANGE_CLOSE_STEP_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def _pearson\(.*?\n    return csrcp_z, csrcp_level\n",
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


def compute_csrcp_z_level(
    bars: np.ndarray,
    look: int,
    csrcp_eps: float = CSRCP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-step range coupling: sign(window close displacement) ×
    Pearson correlation of contemporaneous look-window absolute close
    steps and bar ranges. Level maps (corr+1)/2.

    Window correlation of the two size series. Not the latest rank gap.
    Not close-range beta. Not volume-change versus close-step coupling.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        steps = []
        ranges = []
        for j in range(j0 + 1, i + 1):
            c0 = close[j - 1]
            c1 = close[j]
            hi = high[j]
            lo = low[j]
            if not (
                np.isfinite(c0)
                and np.isfinite(c1)
                and np.isfinite(hi)
                and np.isfinite(lo)
            ):
                continue
            steps.append(abs(float(c1) - float(c0)))
            ranges.append(float(hi) - float(lo))
        if len(steps) < 5:
            continue
        step_arr = np.asarray(steps, dtype=np.float64)
        range_arr = np.asarray(ranges, dtype=np.float64)
        if float(np.sum(step_arr)) <= float(csrcp_eps):
            continue
        if float(np.sum(np.maximum(range_arr, 0.0))) <= float(csrcp_eps):
            continue
        corr = _pearson(step_arr, range_arr)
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
    csrcp_z = rolling_zscore(signed, look)
    csrcp_level = rolling_mean(level_raw, look)
    return csrcp_z, csrcp_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-step range coupling: sign(window close displacement) ×
    Pearson correlation of contemporaneous look-window absolute close
    steps and bar ranges. Level maps (corr+1)/2.
  - Arm |csrcp_z|≥Z_HI ∧ level≥CSRCP_FLOOR → Clear/Fail/Both.
  - Window correlation of absolute close-step size and bar range.
    Not the latest rank gap of those two series. Not close-range beta.
    Not volume-change versus close-step coupling.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × Pearson correlation of contemporaneous look-window signed tick-volume changes and signed close steps",
    "Signal: sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute close steps and bar ranges",
)
v = v.replace(
    "Setup: |csrcp_z|≥Z_HI ∧ mean signed volume-change close-step coupling≥CSRCP_FLOOR ×CsrcpMin → Clear/Fail/Both",
    "Setup: |csrcp_z|≥Z_HI ∧ mean close-step range coupling≥CSRCP_FLOOR ×CsrcpMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = close-step-range-coupling-htf",
    "Next shortest non-paused mechanism = volume-change-range-coupling-htf",
)

s = s.replace(
    "CSRCP_FLOOR = 0.51  # mean signed volume-change close-step floor; near EURUSD median ~0.51",
    "CSRCP_FLOOR = 0.70  # mean close-step range coupling floor; placeholder until probe",
)
s = s.replace(
    '"""Signed-volume-change-close-step Clear/Fail."""',
    '"""Close-step-range-coupling Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_step_range_coupling_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_step_range_coupling_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_close_step_range_coupling_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote csrcp files")
print("preserved", preserve)
