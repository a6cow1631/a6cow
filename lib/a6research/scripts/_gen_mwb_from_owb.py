"""Generate mid-wick-beta-htf from open-wick-beta-htf.

Mid-wick beta: unsigned β(|close−mid|/mean(rng) ~ wick/mean(rng)).
Reverse of the unsigned beta inside signed wick-mid; reverse is not isomorphic.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/open_wick_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/open_wick_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_open_wick_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_owb_z_level|is_owb_arm|owb_.*|OWB_.*|OWBS|TF_OWBS|_OWBS.*|OWBHTF|THICK_EDGE_OWBHTF.*|Owb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Oo][Ww][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "OWB" in tok or "owb" in tok or "Owb" in tok:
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
    "OWBHTF": "@@XXOWBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_owb_z_level", "compute_mwb_z_level"),
    (
        "assert_open_wick_beta_htf_geometry",
        "assert_mid_wick_beta_htf_geometry",
    ),
    (
        "register_open_wick_beta_htf_runners",
        "register_mid_wick_beta_htf_runners",
    ),
    (
        "strat_open_wick_beta_htf",
        "strat_mid_wick_beta_htf",
    ),
    ("is_owb_arm", "is_mwb_arm"),
    ("open_wick_beta_htf", "mid_wick_beta_htf"),
    ("open-wick-beta-htf", "mid-wick-beta-htf"),
    ("open-wick-beta", "mid-wick-beta"),
    ("Open-Wick-Beta", "Mid-Wick-Beta"),
    ("@@XXOWBHTF@@", "MWBHTF"),
    ("OwbFail", "MwbFail"),
    ("OwbClear", "MwbClear"),
    ("Owb@@XXBTH@@", "Mwb@@XXBTH@@"),
    ("OwbMin", "MwbMin"),
    ("Owb", "Mwb"),
    ("owb_z", "mwb_z"),
    ("owb_level", "mwb_level"),
    ("owb_floor", "mwb_floor"),
    ("OWB_FLOOR", "MWB_FLOOR"),
    ("OWB_MIN", "MWB_MIN"),
    ("owb_min", "mwb_min"),
    ("OWB_EPS", "MWB_EPS"),
    ("owb_eps", "mwb_eps"),
    ("TF_OWBS", "TF_MWBS"),
    ("_OWBS", "_MWBS"),
    ("OWBS", "MWBS"),
    ("OWB", "MWB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OWBHTF":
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
    'NEXT_FAMILY = "mid-wick-beta-htf"',
    'NEXT_FAMILY = "span-wick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-wick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-wick-beta-htf"',
)
if "OPEN_WICK_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "OPEN_WICK_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_mwb_z_level\(.*?\n    return mwb_z, mwb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mwb_z_level(
    bars: np.ndarray,
    look: int,
    mwb_eps: float = MWB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-wick beta: unsigned β(|close−mid|/mean(rng) ~ wick/mean(rng)).

    mwb_z=z(β); level=mean(|β|).
    Reverse of signed wick-mid unsigned core; reverse is not isomorphic.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick = upper + lower
    mid_dev = np.abs(close - mid)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = wick[j0 : i + 1]
        y = mid_dev[j0 : i + 1]
        r = rng[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & (r > float(mwb_eps))
            & (x >= 0.0)
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_r = float(np.mean(r[m]))
        if mean_r <= float(mwb_eps):
            continue
        xx = x[m] / mean_r
        yy = y[m] / mean_r
        if float(np.std(xx)) <= float(mwb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(mwb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    mwb_z = rolling_zscore(beta_raw, look)
    mwb_level = rolling_mean(abs_level, look)
    return mwb_z, mwb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-wick beta: unsigned β(|close−mid|/mean(rng) ~ wick/mean(rng)).
  - Arm |mwb_z|≥Z_HI ∧ level≥MWB_FLOOR → Clear/Fail/Both.
  - Reverse of signed wick-mid unsigned core; reverse is not isomorphic.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MWB_FLOOR = 0.17  # mean |β(|open−mid| ~ wick)| floor",
    "MWB_FLOOR = 0.17  # mean |β(|close−mid| ~ wick)| floor; lock after probe",
)
s = s.replace(
    '"""Open-wick-beta Clear/Fail."""',
    '"""Mid-wick-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_wick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_wick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_wick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mwb files")
print("preserved", preserve)
