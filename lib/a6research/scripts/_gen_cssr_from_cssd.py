"""Generate close-step-size-rank-htf from close-step-size-dispersion-htf.

Close-step size rank: sign(window close displacement) × percentile rank of
the latest absolute close step among the look-window absolute close steps.
Not coefficient of variation, not return autocorrelation, and not a shrink share.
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
    ("compute_cssd_z_level", "compute_cssr_z_level"),
    (
        "assert_close_step_size_dispersion_htf_geometry",
        "assert_close_step_size_rank_htf_geometry",
    ),
    (
        "register_close_step_size_dispersion_htf_runners",
        "register_close_step_size_rank_htf_runners",
    ),
    ("strat_close_step_size_dispersion_htf", "strat_close_step_size_rank_htf"),
    ("is_cssd_arm", "is_cssr_arm"),
    ("close_step_size_dispersion_htf", "close_step_size_rank_htf"),
    ("close-step-size-dispersion-htf", "close-step-size-rank-htf"),
    ("close-step-size-dispersion", "close-step-size-rank"),
    ("Close-Step-Size-Dispersion", "Close-Step-Size-Rank"),
    ("@@XXCSSDHTF@@", "CSSRHTF"),
    ("CssdFail", "CssrFail"),
    ("CssdClear", "CssrClear"),
    ("Cssd@@XXBTH@@", "Cssr@@XXBTH@@"),
    ("CssdMin", "CssrMin"),
    ("Cssd", "Cssr"),
    ("cssd_z", "cssr_z"),
    ("cssd_level", "cssr_level"),
    ("cssd_floor", "cssr_floor"),
    ("CSSD_FLOOR", "CSSR_FLOOR"),
    ("CSSD_MIN", "CSSR_MIN"),
    ("cssd_min", "cssr_min"),
    ("CSSD_EPS", "CSSR_EPS"),
    ("cssd_eps", "cssr_eps"),
    ("TF_CSSDS", "TF_CSSRS"),
    ("_CSSDS", "_CSSRS"),
    ("CSSDS", "CSSRS"),
    ("CSSD", "CSSR"),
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
    'NEXT_FAMILY = "close-step-range-rank-spread-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-lag2-memory-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-range-rank-spread-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-step-lag2-memory-htf",
    "  - Next shortest non-paused mechanism = close-step-range-rank-spread-htf",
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
    r"def compute_cssr_z_level\(.*?\n    return cssr_z, cssr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cssr_z_level(
    bars: np.ndarray,
    look: int,
    cssr_eps: float = CSSR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-step size rank: sign(window close displacement) × percentile
    rank of the latest absolute close step among the look-window steps.

    cssr_z=z(signed rank); level=mean(rank).
    Not coefficient of variation. Not return autocorrelation at any lag.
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
        latest = float(arr[-1])
        if latest < 0.0 or not np.isfinite(latest):
            continue
        if float(np.max(arr)) <= float(cssr_eps):
            continue
        rank = float(np.mean(arr <= latest))
        if not np.isfinite(rank):
            continue
        if rank < 0.0:
            rank = 0.0
        if rank > 1.0:
            rank = 1.0
        signed[i] = side * rank
        level_raw[i] = rank
    cssr_z = rolling_zscore(signed, look)
    cssr_level = rolling_mean(level_raw, look)
    return cssr_z, cssr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-step size rank: sign(window close displacement) × percentile rank of
    the latest absolute close-to-close step among the look-window steps.
  - Arm |cssr_z|≥Z_HI ∧ level≥CSSR_FLOOR → Clear/Fail/Both.
  - Latest-step rank. Not close-step size coefficient of variation. Not return
    autocorrelation at any lag. Not a shrink share of consecutive steps.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CSSR_FLOOR = 0.90  # mean close-step-size-dispersion floor; near median ~0.91",
    "CSSR_FLOOR = 0.54  # mean close-step-size-rank floor; lock after probe",
)
s = s.replace(
    '"""Close-step-size-dispersion Clear/Fail."""',
    '"""Close-step-size-rank Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_step_size_rank_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_step_size_rank_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_step_size_rank_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cssr files")
print("preserved", preserve)
