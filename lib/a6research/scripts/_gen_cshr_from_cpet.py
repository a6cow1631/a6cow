"""Generate close-step-shrink-share-htf from close-path-extreme-timing-htf.

Close-step shrink share: sign(window close displacement) × fraction of
consecutive close steps whose absolute size is smaller than the previous
close step. Not a volume split of the path, not extreme timing, and not
a location inside a bar.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_path_extreme_timing_htf_strats_v1.py",
    ROOT / "lib/a6research/close_path_extreme_timing_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_path_extreme_timing_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_cpet_z_level|is_cpet_arm|cpet_.*|CPET_.*|CPETS|TF_CPETS|_CPETS.*|CPETHTF|THICK_EDGE_CPETHTF.*|Cpet.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Pp][Ee][Tt][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CPET" in tok or "cpet" in tok or "Cpet" in tok:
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
    "CPETHTF": "@@XXCPETHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cpet_z_level", "compute_cshr_z_level"),
    (
        "assert_close_path_extreme_timing_htf_geometry",
        "assert_close_step_shrink_share_htf_geometry",
    ),
    (
        "register_close_path_extreme_timing_htf_runners",
        "register_close_step_shrink_share_htf_runners",
    ),
    ("strat_close_path_extreme_timing_htf", "strat_close_step_shrink_share_htf"),
    ("is_cpet_arm", "is_cshr_arm"),
    ("close_path_extreme_timing_htf", "close_step_shrink_share_htf"),
    ("close-path-extreme-timing-htf", "close-step-shrink-share-htf"),
    ("close-path-extreme-timing", "close-step-shrink-share"),
    ("Close-Path-Extreme-Timing", "Close-Step-Shrink-Share"),
    ("@@XXCPETHTF@@", "CSHRHTF"),
    ("CpetFail", "CshrFail"),
    ("CpetClear", "CshrClear"),
    ("Cpet@@XXBTH@@", "Cshr@@XXBTH@@"),
    ("CpetMin", "CshrMin"),
    ("Cpet", "Cshr"),
    ("cpet_z", "cshr_z"),
    ("cpet_level", "cshr_level"),
    ("cpet_floor", "cshr_floor"),
    ("CPET_FLOOR", "CSHR_FLOOR"),
    ("CPET_MIN", "CSHR_MIN"),
    ("cpet_min", "cshr_min"),
    ("CPET_EPS", "CSHR_EPS"),
    ("cpet_eps", "cshr_eps"),
    ("TF_CPETS", "TF_CSHRS"),
    ("_CPETS", "_CSHRS"),
    ("CPETS", "CSHRS"),
    ("CPET", "CSHR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CPETHTF":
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
    'NEXT_FAMILY = "close-path-giveback-htf"',
    'NEXT_FAMILY = "close-step-expand-share-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-path-giveback-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-expand-share-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-path-giveback-htf",
    "  - Next shortest non-paused mechanism = close-step-expand-share-htf",
)
if "CLOSE_PATH_EXTREME_TIMING_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_PATH_EXTREME_TIMING_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_cshr_z_level\(.*?\n    return cshr_z, cshr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cshr_z_level(
    bars: np.ndarray,
    look: int,
    cshr_eps: float = CSHR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-step shrink share: sign(window close displacement) × fraction of
    consecutive close steps whose absolute size is smaller than the previous step.

    cshr_z=z(signed share); level=mean(share).
    Not a volume split. Not extreme timing. Not a location inside a bar.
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
        prev = None
        shrink = 0
        pairs = 0
        for j in range(j0 + 1, i + 1):
            a = close[j - 1]
            b = close[j]
            if not (np.isfinite(a) and np.isfinite(b)):
                prev = None
                continue
            step = abs(float(b - a))
            if prev is not None:
                pairs += 1
                if step + float(cshr_eps) < prev:
                    shrink += 1
            prev = step
        if pairs <= 0:
            continue
        frac = float(shrink) / float(pairs)
        signed[i] = side * frac
        level_raw[i] = frac
    cshr_z = rolling_zscore(signed, look)
    cshr_level = rolling_mean(level_raw, look)
    return cshr_z, cshr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-step shrink share: sign(window close displacement) × fraction of
    consecutive close steps whose absolute size is smaller than the previous step.
  - Arm |cshr_z|≥Z_HI ∧ level≥CSHR_FLOOR → Clear/Fail/Both.
  - Step-size decay share. Not a volume split of the path. Not extreme timing.
    Not a location inside a bar.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CSHR_FLOOR = 0.75  # mean close-path-extreme-timing floor; near median ~0.74",
    "CSHR_FLOOR = 0.50  # mean close-step-shrink-share floor; lock after probe",
)
s = s.replace(
    '"""Close-path-extreme-timing Clear/Fail."""',
    '"""Close-step-shrink-share Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_step_shrink_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_step_shrink_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_step_shrink_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cshr files")
print("preserved", preserve)
