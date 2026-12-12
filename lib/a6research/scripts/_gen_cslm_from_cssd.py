"""Generate close-step-lag2-memory-htf from close-step-size-dispersion-htf.

Close-step lag-2 memory: Pearson correlation of signed close-to-close steps
with their lag-2 values inside the look window. Not lag-1 return autocorr,
not step-size CV, and not trade-sign autocorr.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_step_size_dispersion_htf_strats_v1.py",
    ROOT / "lib/a6research/close_step_size_dispersion_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_step_size_dispersion_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_cssd_z_level|is_cssd_arm|cssd_.*|CSSD_.*|CSSDS|TF_CSSDS|_CSSDS.*|CSSDHTF|THICK_EDGE_CSSDHTF.*|Cssd.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Ss][Ss][Dd][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CSSD" in tok or "cssd" in tok or "Cssd" in tok:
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
    "CSSDHTF": "@@XXCSSDHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cssd_z_level", "compute_cslm_z_level"),
    (
        "assert_close_step_size_dispersion_htf_geometry",
        "assert_close_step_lag2_memory_htf_geometry",
    ),
    (
        "register_close_step_size_dispersion_htf_runners",
        "register_close_step_lag2_memory_htf_runners",
    ),
    ("strat_close_step_size_dispersion_htf", "strat_close_step_lag2_memory_htf"),
    ("is_cssd_arm", "is_cslm_arm"),
    ("close_step_size_dispersion_htf", "close_step_lag2_memory_htf"),
    ("close-step-size-dispersion-htf", "close-step-lag2-memory-htf"),
    ("close-step-size-dispersion", "close-step-lag2-memory"),
    ("Close-Step-Size-Dispersion", "Close-Step-Lag2-Memory"),
    ("@@XXCSSDHTF@@", "CSLMHTF"),
    ("CssdFail", "CslmFail"),
    ("CssdClear", "CslmClear"),
    ("Cssd@@XXBTH@@", "Cslm@@XXBTH@@"),
    ("CssdMin", "CslmMin"),
    ("Cssd", "Cslm"),
    ("cssd_z", "cslm_z"),
    ("cssd_level", "cslm_level"),
    ("cssd_floor", "cslm_floor"),
    ("CSSD_FLOOR", "CSLM_FLOOR"),
    ("CSSD_MIN", "CSLM_MIN"),
    ("cssd_min", "cslm_min"),
    ("CSSD_EPS", "CSLM_EPS"),
    ("cssd_eps", "cslm_eps"),
    ("TF_CSSDS", "TF_CSLMS"),
    ("_CSSDS", "_CSLMS"),
    ("CSSDS", "CSLMS"),
    ("CSSD", "CSLM"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CSSDHTF":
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
    'NEXT_FAMILY = "close-step-lag2-memory-htf"',
    'NEXT_FAMILY = "close-step-abs-lag1-memory-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-lag2-memory-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-abs-lag1-memory-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-step-lag2-memory-htf",
    "  - Next shortest non-paused mechanism = close-step-abs-lag1-memory-htf",
)
if "CLOSE_STEP_SIZE_DISPERSION_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_STEP_SIZE_DISPERSION_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_cslm_z_level\(.*?\n    return cslm_z, cslm_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cslm_z_level(
    bars: np.ndarray,
    look: int,
    cslm_eps: float = CSLM_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-step lag-2 memory: Pearson corr of signed close steps with
    their lag-2 values inside the look window.

    cslm_z=z(rho2); level=mean(|rho2|).
    Not lag-1 return autocorr. Not step-size coefficient of variation.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    steps = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        c0 = close[i - 1]
        c1 = close[i]
        if np.isfinite(c0) and np.isfinite(c1):
            steps[i] = float(c1 - c0)
    rho = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        w = steps[i - look + 1 : i + 1]
        if not np.all(np.isfinite(w)):
            continue
        x = w[2:]
        y = w[:-2]
        if len(x) < 3:
            continue
        mx = float(np.mean(x))
        my = float(np.mean(y))
        vx = float(np.mean((x - mx) ** 2))
        vy = float(np.mean((y - my) ** 2))
        if vx <= float(cslm_eps) or vy <= float(cslm_eps):
            continue
        cov = float(np.mean((x - mx) * (y - my)))
        val = cov / np.sqrt(vx * vy)
        if not np.isfinite(val):
            continue
        rho[i] = val
    cslm_z = rolling_zscore(rho, look)
    cslm_level = rolling_mean(np.abs(rho), look)
    return cslm_z, cslm_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-step lag-2 memory: Pearson correlation of signed close-to-close
    steps with their lag-2 values inside the look window.
  - Arm |cslm_z|≥Z_HI ∧ level≥CSLM_FLOOR → Clear/Fail/Both.
  - Two-step serial memory of the close path. Not lag-1 return autocorr.
    Not the coefficient of variation of absolute close steps. Not trade-sign
    lag-1 autocorr.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CSLM_FLOOR = 0.90  # mean close-step-size-dispersion floor; near median ~0.91",
    "CSLM_FLOOR = 0.20  # mean |lag-2 close-step corr| floor; lock after probe",
)
s = s.replace(
    '"""Close-step-size-dispersion Clear/Fail."""',
    '"""Close-step-lag2-memory Clear/Fail."""',
)
s = s.replace(
    "if abs(CSLM_FLOOR - 0.90) > 1e-12:\n        raise RuntimeError(\"cssd_floor must stay locked at 0.90\")",
    "if abs(CSLM_FLOOR - 0.20) > 1e-12:\n        raise RuntimeError(\"cslm_floor must stay locked at 0.20\")",
)
s = s.replace(
    "if not is_cslm_arm(2.0, 0.95, 1.5, 0.90):",
    "if not is_cslm_arm(2.0, 0.25, 1.5, 0.20):",
)
s = s.replace(
    'raise RuntimeError("arm must fire at |cssd_z|>=Z_HI and level>=CSSD_FLOOR")',
    'raise RuntimeError("arm must fire at |cslm_z|>=Z_HI and level>=CSLM_FLOOR")',
)
s = s.replace(
    'raise RuntimeError("tiny cssd_level must not arm (floor gate)")',
    'raise RuntimeError("tiny cslm_level must not arm (floor gate)")',
)
s = s.replace(
    'raise RuntimeError("low |cssd_z| must not arm")',
    'raise RuntimeError("low |cslm_z| must not arm")',
)
s = s.replace(
    'raise RuntimeError("trade dir must follow sign(cssd_z)")',
    'raise RuntimeError("trade dir must follow sign(cslm_z)")',
)
s = s.replace(
    'raise RuntimeError("bull clear must extend cssd_z")',
    'raise RuntimeError("bull clear must extend cslm_z")',
)
s = s.replace(
    'raise RuntimeError("bear clear must extend cssd_z down")',
    'raise RuntimeError("bear clear must extend cslm_z down")',
)
s = s.replace(
    'raise RuntimeError("small |cssd_z| must count as collapse")',
    'raise RuntimeError("small |cslm_z| must count as collapse")',
)
s = s.replace(
    'raise RuntimeError("cslm_floor must stay locked at 0.90")',
    'raise RuntimeError("cslm_floor must stay locked at 0.20")',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_step_lag2_memory_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_step_lag2_memory_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_step_lag2_memory_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cslm files")
print("preserved", preserve)
