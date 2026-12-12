"""Generate open-close-beta-htf from open-body-beta-htf.

Open-close beta: unsigned β(|open_gap|/mean(rng) ~ |body|/mean(rng)).
Reverse of the unsigned beta inside signed close-open; reverse is not isomorphic.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/open_body_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/open_body_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_open_body_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_obb_z_level|is_obb_arm|obb_.*|OBB_.*|OBBS|TF_OBBS|_OBBS.*|OBBHTF|THICK_EDGE_OBBHTF.*|Obb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Oo][Bb][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "OBB" in tok or "obb" in tok or "Obb" in tok:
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
    "OBBHTF": "@@XXOBBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_obb_z_level", "compute_ocb_z_level"),
    (
        "assert_open_body_beta_htf_geometry",
        "assert_open_close_beta_htf_geometry",
    ),
    (
        "register_open_body_beta_htf_runners",
        "register_open_close_beta_htf_runners",
    ),
    (
        "strat_open_body_beta_htf",
        "strat_open_close_beta_htf",
    ),
    ("is_obb_arm", "is_ocb_arm"),
    ("open_body_beta_htf", "open_close_beta_htf"),
    ("open-body-beta-htf", "open-close-beta-htf"),
    ("open-body-beta", "open-close-beta"),
    ("Open-Body-Beta", "Open-Close-Beta"),
    ("@@XXOBBHTF@@", "OCBHTF"),
    ("ObbFail", "OcbFail"),
    ("ObbClear", "OcbClear"),
    ("Obb@@XXBTH@@", "Ocb@@XXBTH@@"),
    ("ObbMin", "OcbMin"),
    ("Obb", "Ocb"),
    ("obb_z", "ocb_z"),
    ("obb_level", "ocb_level"),
    ("obb_floor", "ocb_floor"),
    ("OBB_FLOOR", "OCB_FLOOR"),
    ("OBB_MIN", "OCB_MIN"),
    ("obb_min", "ocb_min"),
    ("OBB_EPS", "OCB_EPS"),
    ("obb_eps", "ocb_eps"),
    ("TF_OBBS", "TF_OCBS"),
    ("_OBBS", "_OCBS"),
    ("OBBS", "OCBS"),
    ("OBB", "OCB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OBBHTF":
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
    'NEXT_FAMILY = "open-close-beta-htf"',
    'NEXT_FAMILY = "wick-body-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-close-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-body-beta-htf"',
)
if "OPEN_BODY_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "OPEN_BODY_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_ocb_z_level\(.*?\n    return ocb_z, ocb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ocb_z_level(
    bars: np.ndarray,
    look: int,
    ocb_eps: float = OCB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-close beta: unsigned β(|open_gap|/mean(rng) ~ |body|/mean(rng)).

    ocb_z=z(β); level=mean(|β|).
    Reverse of signed close-open unsigned core; reverse is not isomorphic.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - op)
    open_gap = np.full(n, np.nan, dtype=np.float64)
    open_gap[1:] = op[1:] - close[:-1]
    abs_gap = np.abs(open_gap)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = body[j0 : i + 1]
        y = abs_gap[j0 : i + 1]
        r = rng[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & (r > float(ocb_eps))
            & (x >= 0.0)
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_r = float(np.mean(r[m]))
        if mean_r <= float(ocb_eps):
            continue
        xx = x[m] / mean_r
        yy = y[m] / mean_r
        if float(np.std(xx)) <= float(ocb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(ocb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    ocb_z = rolling_zscore(beta_raw, look)
    ocb_level = rolling_mean(abs_level, look)
    return ocb_z, ocb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-close beta: unsigned β(|open_gap|/mean(rng) ~ |body|/mean(rng)).
  - Arm |ocb_z|≥Z_HI ∧ level≥OCB_FLOOR → Clear/Fail/Both.
  - Reverse of signed close-open unsigned core; reverse is not isomorphic.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OCB_FLOOR = 0.465  # mean |β(|o−mid|/ATR ~ body/ATR)| floor",
    "OCB_FLOOR = 0.465  # mean |β(gap share ~ body share)| floor; lock after probe",
)
s = s.replace(
    '"""Open-body-beta Clear/Fail."""',
    '"""Open-close-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_close_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_close_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_close_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ocb files")
print("preserved", preserve)
