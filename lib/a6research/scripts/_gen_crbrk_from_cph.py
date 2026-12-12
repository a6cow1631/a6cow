"""Generate close-range-break-count-htf from close-path-hold-htf.

Close range break count: sign(sum Δc) × fraction of bars where |Δclose|
exceeds the prior bar range. Breach frequency, not a path-hold rename
and not |ret|/range.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_path_hold_htf_strats_v1.py",
    ROOT / "lib/a6research/close_path_hold_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_path_hold_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_cph_z_level|is_cph_arm|cph_.*|CPH_.*|CPHS|TF_CPHS|_CPHS.*|CPHHTF|THICK_EDGE_CPHHTF.*|Cph.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Pp][Hh][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CPH" in tok or "cph" in tok or "Cph" in tok:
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
    "CPHHTF": "@@XXCPHHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cph_z_level", "compute_crbrk_z_level"),
    (
        "assert_close_path_hold_htf_geometry",
        "assert_close_range_break_count_htf_geometry",
    ),
    (
        "register_close_path_hold_htf_runners",
        "register_close_range_break_count_htf_runners",
    ),
    ("strat_close_path_hold_htf", "strat_close_range_break_count_htf"),
    ("is_cph_arm", "is_crbrk_arm"),
    ("close_path_hold_htf", "close_range_break_count_htf"),
    ("close-path-hold-htf", "close-range-break-count-htf"),
    ("close-path-hold", "close-range-break-count"),
    ("Close-Path-Hold", "Close-Range-Break-Count"),
    ("@@XXCPHHTF@@", "CRBRKHTF"),
    ("CphFail", "CrbrkFail"),
    ("CphClear", "CrbrkClear"),
    ("Cph@@XXBTH@@", "Crbrk@@XXBTH@@"),
    ("CphMin", "CrbrkMin"),
    ("Cph", "Crbrk"),
    ("cph_z", "crbrk_z"),
    ("cph_level", "crbrk_level"),
    ("cph_floor", "crbrk_floor"),
    ("CPH_FLOOR", "CRBRK_FLOOR"),
    ("CPH_MIN", "CRBRK_MIN"),
    ("cph_min", "crbrk_min"),
    ("CPH_EPS", "CRBRK_EPS"),
    ("cph_eps", "crbrk_eps"),
    ("TF_CPHS", "TF_CRBRKS"),
    ("_CPHS", "_CRBRKS"),
    ("CPHS", "CRBRKS"),
    ("CPH", "CRBRK"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CPHHTF":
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
    'NEXT_FAMILY = "tick-volume-run-break-htf"',
    'NEXT_FAMILY = "wick-body-cross-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-run-break-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-body-cross-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = tick-volume-run-break-htf",
    "  - Next shortest non-paused mechanism = wick-body-cross-htf",
)
if "CLOSE_PATH_HOLD_PASS_BELOW = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_PATH_HOLD_PASS_BELOW = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_crbrk_z_level\(.*?\n    return crbrk_z, crbrk_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_crbrk_z_level(
    bars: np.ndarray,
    look: int,
    crbrk_eps: float = CRBRK_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close range break count: sign(sum Δc) × fraction of bars where
    |Δclose| exceeds the prior bar range.

    crbrk_z=z(signed fraction); level=mean(fraction).
    Breach frequency. Distinct from |ret|/range and from path hold.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(close)
    rng = high - low
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    brk = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        if not (np.isfinite(ret[i]) and np.isfinite(rng[i - 1])):
            continue
        if abs(float(ret[i])) > float(rng[i - 1]) + float(crbrk_eps):
            brk[i] = 1.0
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        frac = float(np.mean(brk[j0 : i + 1]))
        net = float(np.nansum(ret[j0 : i + 1]))
        if not np.isfinite(frac) or not np.isfinite(net):
            continue
        signed[i] = (1.0 if net >= 0.0 else -1.0) * frac
        level_raw[i] = frac
    crbrk_z = rolling_zscore(signed, look)
    crbrk_level = rolling_mean(level_raw, look)
    return crbrk_z, crbrk_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close range break count: sign(sum Δc) × fraction of bars where |Δclose|
    exceeds the prior bar range.
  - Arm |crbrk_z|≥Z_HI ∧ level≥CRBRK_FLOOR → Clear/Fail/Both.
  - Breach frequency. Distinct from |ret|/range and from path hold.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CRBRK_FLOOR = 0.80  # mean close-path-hold floor",
    "CRBRK_FLOOR = 0.80  # mean close-range-break-count floor; lock after probe",
)
s = s.replace(
    '"""Close-path-hold Clear/Fail."""',
    '"""Close-range-break-count Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_range_break_count_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_range_break_count_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_range_break_count_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote crbrk files")
print("preserved", preserve)
