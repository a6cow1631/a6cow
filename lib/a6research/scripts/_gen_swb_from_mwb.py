"""Generate span-wick-beta-htf from mid-wick-beta-htf.

Span-wick beta: unsigned β(rng/mean(rng) ~ wick_sum/mean(rng)).
Reverse of the unsigned beta inside signed wick-span; reverse is not isomorphic.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/mid_wick_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/mid_wick_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_mid_wick_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_mwb_z_level|is_mwb_arm|mwb_.*|MWB_.*|MWBS|TF_MWBS|_MWBS.*|MWBHTF|THICK_EDGE_MWBHTF.*|Mwb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Mm][Ww][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "MWB" in tok or "mwb" in tok or "Mwb" in tok:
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
    "MWBHTF": "@@XXMWBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mwb_z_level", "compute_swb_z_level"),
    (
        "assert_mid_wick_beta_htf_geometry",
        "assert_span_wick_beta_htf_geometry",
    ),
    (
        "register_mid_wick_beta_htf_runners",
        "register_span_wick_beta_htf_runners",
    ),
    (
        "strat_mid_wick_beta_htf",
        "strat_span_wick_beta_htf",
    ),
    ("is_mwb_arm", "is_swb_arm"),
    ("mid_wick_beta_htf", "span_wick_beta_htf"),
    ("mid-wick-beta-htf", "span-wick-beta-htf"),
    ("mid-wick-beta", "span-wick-beta"),
    ("Mid-Wick-Beta", "Span-Wick-Beta"),
    ("@@XXMWBHTF@@", "SWBHTF"),
    ("MwbFail", "SwbFail"),
    ("MwbClear", "SwbClear"),
    ("Mwb@@XXBTH@@", "Swb@@XXBTH@@"),
    ("MwbMin", "SwbMin"),
    ("Mwb", "Swb"),
    ("mwb_z", "swb_z"),
    ("mwb_level", "swb_level"),
    ("mwb_floor", "swb_floor"),
    ("MWB_FLOOR", "SWB_FLOOR"),
    ("MWB_MIN", "SWB_MIN"),
    ("mwb_min", "swb_min"),
    ("MWB_EPS", "SWB_EPS"),
    ("mwb_eps", "swb_eps"),
    ("TF_MWBS", "TF_SWBS"),
    ("_MWBS", "_SWBS"),
    ("MWBS", "SWBS"),
    ("MWB", "SWB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MWBHTF":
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
    'NEXT_FAMILY = "span-wick-beta-htf"',
    'NEXT_FAMILY = "open-span-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-wick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-span-beta-htf"',
)
if "MID_WICK_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "MID_WICK_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_swb_z_level\(.*?\n    return swb_z, swb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_swb_z_level(
    bars: np.ndarray,
    look: int,
    swb_eps: float = SWB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-wick beta: unsigned β(rng/mean(rng) ~ wick_sum/mean(rng)).

    swb_z=z(β); level=mean(|β|).
    Reverse of signed wick-span unsigned core; reverse is not isomorphic.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick_sum = upper + lower
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = wick_sum[j0 : i + 1]
        y = rng[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & (y > float(swb_eps))
            & (x >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_r = float(np.mean(y[m]))
        if mean_r <= float(swb_eps):
            continue
        xx = x[m] / mean_r
        yy = y[m] / mean_r
        if float(np.std(xx)) <= float(swb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(swb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    swb_z = rolling_zscore(beta_raw, look)
    swb_level = rolling_mean(abs_level, look)
    return swb_z, swb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-wick beta: unsigned β(rng/mean(rng) ~ wick_sum/mean(rng)).
  - Arm |swb_z|≥Z_HI ∧ level≥SWB_FLOOR → Clear/Fail/Both.
  - Reverse of signed wick-span unsigned core; reverse is not isomorphic.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SWB_FLOOR = 0.125  # mean |β(|close−mid| ~ wick)| floor",
    "SWB_FLOOR = 0.125  # mean |β(rng ~ wick)| floor; lock after probe",
)
s = s.replace(
    '"""Mid-wick-beta Clear/Fail."""',
    '"""Span-wick-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_wick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_wick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_wick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote swb files")
print("preserved", preserve)
