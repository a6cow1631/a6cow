"""Generate close-step-size-dispersion-htf from close-volume-step-agree-htf.

Close-step size dispersion: sign(window close displacement) × coefficient of
variation of absolute close steps inside the look window. Not step-sign
agreement, not a shrink share, and not trade-size dispersion.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_volume_step_agree_htf_strats_v1.py",
    ROOT / "lib/a6research/close_volume_step_agree_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_volume_step_agree_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_cvsa_z_level|is_cvsa_arm|cvsa_.*|CVSA_.*|CVSAS|TF_CVSAS|_CVSAS.*|CVSAHTF|THICK_EDGE_CVSAHTF.*|Cvsa.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Vv][Ss][Aa][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CVSA" in tok or "cvsa" in tok or "Cvsa" in tok:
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
    "CVSAHTF": "@@XXCVSAHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cvsa_z_level", "compute_cssd_z_level"),
    (
        "assert_close_volume_step_agree_htf_geometry",
        "assert_close_step_size_dispersion_htf_geometry",
    ),
    (
        "register_close_volume_step_agree_htf_runners",
        "register_close_step_size_dispersion_htf_runners",
    ),
    ("strat_close_volume_step_agree_htf", "strat_close_step_size_dispersion_htf"),
    ("is_cvsa_arm", "is_cssd_arm"),
    ("close_volume_step_agree_htf", "close_step_size_dispersion_htf"),
    ("close-volume-step-agree-htf", "close-step-size-dispersion-htf"),
    ("close-volume-step-agree", "close-step-size-dispersion"),
    ("Close-Volume-Step-Agree", "Close-Step-Size-Dispersion"),
    ("@@XXCVSAHTF@@", "CSSDHTF"),
    ("CvsaFail", "CssdFail"),
    ("CvsaClear", "CssdClear"),
    ("Cvsa@@XXBTH@@", "Cssd@@XXBTH@@"),
    ("CvsaMin", "CssdMin"),
    ("Cvsa", "Cssd"),
    ("cvsa_z", "cssd_z"),
    ("cvsa_level", "cssd_level"),
    ("cvsa_floor", "cssd_floor"),
    ("CVSA_FLOOR", "CSSD_FLOOR"),
    ("CVSA_MIN", "CSSD_MIN"),
    ("cvsa_min", "cssd_min"),
    ("CVSA_EPS", "CSSD_EPS"),
    ("cvsa_eps", "cssd_eps"),
    ("TF_CVSAS", "TF_CSSDS"),
    ("_CVSAS", "_CSSDS"),
    ("CVSAS", "CSSDS"),
    ("CVSA", "CSSD"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CVSAHTF":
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
    'NEXT_FAMILY = "close-step-lag2-memory-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-zero-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-lag2-memory-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-step-zero-share-htf",
    "  - Next shortest non-paused mechanism = close-step-lag2-memory-htf",
)
if "CLOSE_VOLUME_STEP_AGREE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_VOLUME_STEP_AGREE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_cssd_z_level\(.*?\n    return cssd_z, cssd_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cssd_z_level(
    bars: np.ndarray,
    look: int,
    cssd_eps: float = CSSD_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-step size dispersion: sign(window close displacement) ×
    coefficient of variation of absolute close steps in the look window.

    cssd_z=z(signed CV); level=mean(CV).
    Not step-sign agreement. Not a shrink share of consecutive steps.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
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
        steps = []
        for j in range(j0 + 1, i + 1):
            c0 = close[j - 1]
            c1 = close[j]
            if not (np.isfinite(c0) and np.isfinite(c1)):
                continue
            steps.append(abs(float(c1 - c0)))
        if len(steps) < 2:
            continue
        arr = np.asarray(steps, dtype=np.float64)
        mu = float(np.mean(arr))
        if mu <= float(cssd_eps):
            continue
        sd = float(np.std(arr, ddof=1))
        cv = sd / mu
        if not np.isfinite(cv):
            continue
        if cv < 0.0:
            cv = 0.0
        signed[i] = side * cv
        level_raw[i] = cv
    cssd_z = rolling_zscore(signed, look)
    cssd_level = rolling_mean(level_raw, look)
    return cssd_z, cssd_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-step size dispersion: sign(window close displacement) × coefficient of
    variation of absolute close-to-close steps inside the look window.
  - Arm |cssd_z|≥Z_HI ∧ level≥CSSD_FLOOR → Clear/Fail/Both.
  - Step-size unevenness. Not close-volume step-sign agreement. Not a shrink
    share of consecutive steps. Not trade-size coefficient of variation.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CSSD_FLOOR = 0.51  # mean close-volume-step-agree floor; near EURUSD median ~0.51",
    "CSSD_FLOOR = 0.70  # mean close-step-size-dispersion floor; lock after probe",
)
s = s.replace(
    '"""Close-volume-step-agree Clear/Fail."""',
    '"""Close-step-size-dispersion Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_step_size_dispersion_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_step_size_dispersion_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_step_size_dispersion_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cssd files")
print("preserved", preserve)
