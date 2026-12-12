"""Generate close-volume-step-agree-htf from tick-volume-quiet-run-htf.

Close-volume step agree: sign(window close displacement) × fraction of bars
where the close step and the tick-volume step have the same nonzero sign.
Not a volume-time centroid, not a late volume share, and not a quiet-volume
run length.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_quiet_run_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_quiet_run_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_quiet_run_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvqr_z_level|is_tvqr_arm|tvqr_.*|TVQR_.*|TVQRS|TF_TVQRS|_TVQRS.*|TVQRHTF|THICK_EDGE_TVQRHTF.*|Tvqr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Qq][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVQR" in tok or "tvqr" in tok or "Tvqr" in tok:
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
    "TVQRHTF": "@@XXTVQRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvqr_z_level", "compute_cvsa_z_level"),
    (
        "assert_tick_volume_quiet_run_htf_geometry",
        "assert_close_volume_step_agree_htf_geometry",
    ),
    (
        "register_tick_volume_quiet_run_htf_runners",
        "register_close_volume_step_agree_htf_runners",
    ),
    ("strat_tick_volume_quiet_run_htf", "strat_close_volume_step_agree_htf"),
    ("is_tvqr_arm", "is_cvsa_arm"),
    ("tick_volume_quiet_run_htf", "close_volume_step_agree_htf"),
    ("tick-volume-quiet-run-htf", "close-volume-step-agree-htf"),
    ("tick-volume-quiet-run", "close-volume-step-agree"),
    ("Tick-Volume-Quiet-Run", "Close-Volume-Step-Agree"),
    ("@@XXTVQRHTF@@", "CVSAHTF"),
    ("TvqrFail", "CvsaFail"),
    ("TvqrClear", "CvsaClear"),
    ("Tvqr@@XXBTH@@", "Cvsa@@XXBTH@@"),
    ("TvqrMin", "CvsaMin"),
    ("Tvqr", "Cvsa"),
    ("tvqr_z", "cvsa_z"),
    ("tvqr_level", "cvsa_level"),
    ("tvqr_floor", "cvsa_floor"),
    ("TVQR_FLOOR", "CVSA_FLOOR"),
    ("TVQR_MIN", "CVSA_MIN"),
    ("tvqr_min", "cvsa_min"),
    ("TVQR_EPS", "CVSA_EPS"),
    ("tvqr_eps", "cvsa_eps"),
    ("TF_TVQRS", "TF_CVSAS"),
    ("_TVQRS", "_CVSAS"),
    ("TVQRS", "CVSAS"),
    ("TVQR", "CVSA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVQRHTF":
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
    'NEXT_FAMILY = "close-median-revisit-count-htf"',
    'NEXT_FAMILY = "close-volume-step-disagree-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-median-revisit-count-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-volume-step-disagree-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-median-revisit-count-htf",
    "  - Next shortest non-paused mechanism = close-volume-step-disagree-htf",
)

old = re.search(
    r"def compute_cvsa_z_level\(.*?\n    return cvsa_z, cvsa_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cvsa_z_level(
    bars: np.ndarray,
    look: int,
    cvsa_eps: float = CVSA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-volume step agree: sign(window close displacement) × fraction of
    bars where sign(Δclose) equals sign(Δtick_volume), both nonzero.

    cvsa_z=z(signed agree share); level=mean(agree share).
    Not a volume-time centroid. Not a quiet-volume run length.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        agree = 0
        counted = 0
        for j in range(j0 + 1, i + 1):
            c0 = close[j - 1]
            c1 = close[j]
            v0 = tv[j - 1]
            v1 = tv[j]
            if not (
                np.isfinite(c0)
                and np.isfinite(c1)
                and np.isfinite(v0)
                and np.isfinite(v1)
            ):
                continue
            dc = float(c1 - c0)
            dv = float(v1 - v0)
            if abs(dc) <= float(cvsa_eps) or abs(dv) <= float(cvsa_eps):
                continue
            counted += 1
            if (dc > 0.0 and dv > 0.0) or (dc < 0.0 and dv < 0.0):
                agree += 1
        if counted <= 0:
            continue
        frac = float(agree) / float(counted)
        if frac < 0.0:
            frac = 0.0
        if frac > 1.0:
            frac = 1.0
        signed[i] = side * frac
        level_raw[i] = frac
    cvsa_z = rolling_zscore(signed, look)
    cvsa_level = rolling_mean(level_raw, look)
    return cvsa_z, cvsa_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-volume step agree: sign(window close displacement) × fraction of bars
    where the close step and the tick-volume step share the same nonzero sign.
  - Arm |cvsa_z|≥Z_HI ∧ level≥CVSA_FLOOR → Clear/Fail/Both.
  - Step-sign agreement. Not a volume-time centroid. Not an early or late volume
    share. Not quiet-volume run length. Not a close-step volume share.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CVSA_FLOOR = 0.22  # mean tick-volume-quiet-run floor; near XAUUSD median ~0.23",
    "CVSA_FLOOR = 0.50  # mean close-volume-step-agree floor; lock after probe",
)
s = s.replace(
    '"""Tick-volume-quiet-run Clear/Fail."""',
    '"""Close-volume-step-agree Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_volume_step_agree_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_volume_step_agree_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_volume_step_agree_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cvsa files")
print("preserved", preserve)
