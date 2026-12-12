"""Generate open-wick-beta-htf from wick-body-beta-htf.

Open-wick beta: unsigned β(|open−mid|/mean(rng) ~ wick/mean(rng)).
Reverse of the unsigned beta inside signed wick-open; reverse is not isomorphic.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/wick_body_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/wick_body_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_wick_body_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_wbb_z_level|is_wbb_arm|wbb_.*|WBB_.*|WBBS|TF_WBBS|_WBBS.*|WBBHTF|THICK_EDGE_WBBHTF.*|Wbb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ww][Bb][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "WBB" in tok or "wbb" in tok or "Wbb" in tok:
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
    "WBBHTF": "@@XXWBBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wbb_z_level", "compute_owb_z_level"),
    (
        "assert_wick_body_beta_htf_geometry",
        "assert_open_wick_beta_htf_geometry",
    ),
    (
        "register_wick_body_beta_htf_runners",
        "register_open_wick_beta_htf_runners",
    ),
    (
        "strat_wick_body_beta_htf",
        "strat_open_wick_beta_htf",
    ),
    ("is_wbb_arm", "is_owb_arm"),
    ("wick_body_beta_htf", "open_wick_beta_htf"),
    ("wick-body-beta-htf", "open-wick-beta-htf"),
    ("wick-body-beta", "open-wick-beta"),
    ("Wick-Body-Beta", "Open-Wick-Beta"),
    ("@@XXWBBHTF@@", "OWBHTF"),
    ("WbbFail", "OwbFail"),
    ("WbbClear", "OwbClear"),
    ("Wbb@@XXBTH@@", "Owb@@XXBTH@@"),
    ("WbbMin", "OwbMin"),
    ("Wbb", "Owb"),
    ("wbb_z", "owb_z"),
    ("wbb_level", "owb_level"),
    ("wbb_floor", "owb_floor"),
    ("WBB_FLOOR", "OWB_FLOOR"),
    ("WBB_MIN", "OWB_MIN"),
    ("wbb_min", "owb_min"),
    ("WBB_EPS", "OWB_EPS"),
    ("wbb_eps", "owb_eps"),
    ("TF_WBBS", "TF_OWBS"),
    ("_WBBS", "_OWBS"),
    ("WBBS", "OWBS"),
    ("WBB", "OWB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WBBHTF":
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
    'NEXT_FAMILY = "open-wick-beta-htf"',
    'NEXT_FAMILY = "mid-wick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-wick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-wick-beta-htf"',
)
if "WICK_BODY_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "WICK_BODY_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_owb_z_level\(.*?\n    return owb_z, owb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_owb_z_level(
    bars: np.ndarray,
    look: int,
    owb_eps: float = OWB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-wick beta: unsigned β(|open−mid|/mean(rng) ~ wick/mean(rng)).

    owb_z=z(β); level=mean(|β|).
    Reverse of signed wick-open unsigned core; reverse is not isomorphic.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    body = np.abs(close - op)
    wick = np.maximum(rng - body, 0.0)
    open_mid = np.abs(op - mid)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = wick[j0 : i + 1]
        y = open_mid[j0 : i + 1]
        r = rng[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & (r > float(owb_eps))
            & (x >= 0.0)
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_r = float(np.mean(r[m]))
        if mean_r <= float(owb_eps):
            continue
        xx = x[m] / mean_r
        yy = y[m] / mean_r
        if float(np.std(xx)) <= float(owb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(owb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    owb_z = rolling_zscore(beta_raw, look)
    owb_level = rolling_mean(abs_level, look)
    return owb_z, owb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-wick beta: unsigned β(|open−mid|/mean(rng) ~ wick/mean(rng)).
  - Arm |owb_z|≥Z_HI ∧ level≥OWB_FLOOR → Clear/Fail/Both.
  - Reverse of signed wick-open unsigned core; reverse is not isomorphic.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OWB_FLOOR = 0.15  # mean |β(wick ~ body)| floor",
    "OWB_FLOOR = 0.15  # mean |β(|open−mid| ~ wick)| floor; lock after probe",
)
s = s.replace(
    '"""Wick-body-beta Clear/Fail."""',
    '"""Open-wick-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_wick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_wick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_wick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote owb files")
print("preserved", preserve)
