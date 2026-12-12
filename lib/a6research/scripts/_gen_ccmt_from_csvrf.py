"""Generate close-median-time-htf from close-step-volume-rise-fall-htf.

Close-median time: sign(window close displacement) × normalized index of the
first look-window close nearest the window median close. Not path-extreme
timing and not a median split of close-step share.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_step_volume_rise_fall_htf_strats_v1.py",
    ROOT / "lib/a6research/close_step_volume_rise_fall_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_step_volume_rise_fall_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_csvrf_z_level|is_csvrf_arm|csvrf_.*|CSVRF_.*|CSVRF|TF_CSVRF|_CSVRF.*|CSVRFHTF|THICK_EDGE_CSVRFHTF.*|Csvrf.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Ss][Vv][Rr][Ff][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CSVRF" in tok or "csvrf" in tok or "Csvrf" in tok:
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
    "CSVRFHTF": "@@XXCSVRFHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_csvrf_z_level", "compute_ccmt_z_level"),
    (
        "assert_close_step_volume_rise_fall_htf_geometry",
        "assert_close_median_time_htf_geometry",
    ),
    (
        "register_close_step_volume_rise_fall_htf_runners",
        "register_close_median_time_htf_runners",
    ),
    ("strat_close_step_volume_rise_fall_htf", "strat_close_median_time_htf"),
    ("is_csvrf_arm", "is_ccmt_arm"),
    ("close_step_volume_rise_fall_htf", "close_median_time_htf"),
    ("close-step-volume-rise-fall-htf", "close-median-time-htf"),
    ("close-step-volume-rise-fall", "close-median-time"),
    ("Close-Step-Volume-Rise-Fall", "Close-Median-Time"),
    ("@@XXCSVRFHTF@@", "CCMTHTF"),
    ("CsvrfFail", "CcmtFail"),
    ("CsvrfClear", "CcmtClear"),
    ("Csvrf@@XXBTH@@", "Ccmt@@XXBTH@@"),
    ("CsvrfMin", "CcmtMin"),
    ("Csvrf", "Ccmt"),
    ("csvrf_z", "ccmt_z"),
    ("csvrf_level", "ccmt_level"),
    ("csvrf_floor", "ccmt_floor"),
    ("CSVRF_FLOOR", "CCMT_FLOOR"),
    ("CSVRF_MIN", "CCMT_MIN"),
    ("csvrf_min", "ccmt_min"),
    ("CSVRF_EPS", "CCMT_EPS"),
    ("csvrf_eps", "ccmt_eps"),
    ("TF_CSVRF", "TF_CCMT"),
    ("_CSVRF", "_CCMT"),
    ("CSVRF", "CCMT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CSVRFHTF":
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
    'NEXT_FAMILY = "close-step-volume-median-disagree-htf"',
    'NEXT_FAMILY = "close-median-cross-count-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-volume-median-disagree-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-median-cross-count-htf"',
)
if "CLOSE_STEP_VOLUME_RISE_FALL_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_STEP_VOLUME_RISE_FALL_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_ccmt_z_level\(.*?\n    return ccmt_z, ccmt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ccmt_z_level(
    bars: np.ndarray,
    look: int,
    ccmt_eps: float = CCMT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-median time: sign(window close displacement) × normalized
    index of the first look-window close nearest the window median close.

    ccmt_z=z(signed time); level=mean(time).
    Not path-extreme timing. Not a median split of close-step share.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        window = close[j0 : i + 1]
        if window.size < 3 or not np.all(np.isfinite(window)):
            continue
        if float(np.max(window) - np.min(window)) <= float(ccmt_eps):
            continue
        med = float(np.median(window))
        idx = int(np.argmin(np.abs(window - med)))
        share = float(idx) / float(look - 1)
        if not np.isfinite(share):
            continue
        if share < 0.0:
            share = 0.0
        if share > 1.0:
            share = 1.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    ccmt_z = rolling_zscore(signed, look)
    ccmt_level = rolling_mean(level_raw, look)
    return ccmt_z, ccmt_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-median time: sign(window close displacement) × normalized index of
    the first look-window close nearest the window median close.
  - Arm |ccmt_z|≥Z_HI ∧ level≥CCMT_FLOOR → Clear/Fail/Both.
  - Time of the window median close. Not path-extreme timing. Not a median
    or high-volume split of close-step share. Not volume-change versus
    absolute-step-change sign agreement. Not return autocorrelation.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CCMT_FLOOR = 0.18  # mean close-median-time floor; near median ~0.18",
    "CCMT_FLOOR = 0.42  # mean close-median-time floor; near median ~0.42",
)
s = s.replace(
    '"""Close-step-volume-rise-fall Clear/Fail."""',
    '"""Close-median-time Clear/Fail."""',
)
s = s.replace("is_ccmt_arm(2.0, 0.95, 1.5, 0.18)", "is_ccmt_arm(2.0, 0.95, 1.5, 0.42)")
s = s.replace("is_ccmt_arm(2.0, 0.01, 1.5, 0.18)", "is_ccmt_arm(2.0, 0.10, 1.5, 0.42)")
s = s.replace("if abs(CCMT_FLOOR - 0.18) > 1e-12:", "if abs(CCMT_FLOOR - 0.42) > 1e-12:")
s = s.replace(
    'raise RuntimeError("csvrf_floor must stay locked at 0.18")',
    'raise RuntimeError("ccmt_floor must stay locked at 0.42")',
)
s = s.replace(
    'raise RuntimeError("ccmt_floor must stay locked at 0.18")',
    'raise RuntimeError("ccmt_floor must stay locked at 0.42")',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_median_time_htf_strats_v1.py").write_text(s, encoding="utf-8")
(ROOT / "lib/a6research/close_median_time_htf_v1.py").write_text(v, encoding="utf-8")
(ROOT / "lib/a6research/scripts/run_close_median_time_htf_v1.py").write_text(r, encoding="utf-8")
print("wrote ccmt files")
print("preserved", preserve)
