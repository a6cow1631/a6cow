"""Generate span-body-beta-htf from span-mid-beta-htf.

Span-body beta: unsigned β(rng/mean(rng) ~ |body|/mean(rng)).
Reverse of the unsigned beta inside signed close-body; reverse is not isomorphic.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/span_mid_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/span_mid_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_span_mid_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_smb_z_level|is_smb_arm|smb_.*|SMB_.*|SMBS|TF_SMBS|_SMBS.*|SMBHTF|THICK_EDGE_SMBHTF.*|Smb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ss][Mm][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "SMB" in tok or "smb" in tok or "Smb" in tok:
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
    "SMBHTF": "@@XXSMBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_smb_z_level", "compute_sbb_z_level"),
    (
        "assert_span_mid_beta_htf_geometry",
        "assert_span_body_beta_htf_geometry",
    ),
    (
        "register_span_mid_beta_htf_runners",
        "register_span_body_beta_htf_runners",
    ),
    (
        "strat_span_mid_beta_htf",
        "strat_span_body_beta_htf",
    ),
    ("is_smb_arm", "is_sbb_arm"),
    ("span_mid_beta_htf", "span_body_beta_htf"),
    ("span-mid-beta-htf", "span-body-beta-htf"),
    ("span-mid-beta", "span-body-beta"),
    ("Span-Mid-Beta", "Span-Body-Beta"),
    ("@@XXSMBHTF@@", "SBBHTF"),
    ("SmbFail", "SbbFail"),
    ("SmbClear", "SbbClear"),
    ("Smb@@XXBTH@@", "Sbb@@XXBTH@@"),
    ("SmbMin", "SbbMin"),
    ("Smb", "Sbb"),
    ("smb_z", "sbb_z"),
    ("smb_level", "sbb_level"),
    ("smb_floor", "sbb_floor"),
    ("SMB_FLOOR", "SBB_FLOOR"),
    ("SMB_MIN", "SBB_MIN"),
    ("smb_min", "sbb_min"),
    ("SMB_EPS", "SBB_EPS"),
    ("smb_eps", "sbb_eps"),
    ("TF_SMBS", "TF_SBBS"),
    ("_SMBS", "_SBBS"),
    ("SMBS", "SBBS"),
    ("SMB", "SBB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SMBHTF":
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
    'NEXT_FAMILY = "span-body-beta-htf"',
    'NEXT_FAMILY = "wick-range-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-body-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-range-beta-htf"',
)
if "SPAN_MID_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "SPAN_MID_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_sbb_z_level\(.*?\n    return sbb_z, sbb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sbb_z_level(
    bars: np.ndarray,
    look: int,
    sbb_eps: float = SBB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-body beta: unsigned β(rng/mean(rng) ~ |body|/mean(rng)).

    sbb_z=z(β); level=mean(|β|).
    Reverse of signed close-body unsigned core; reverse is not isomorphic.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - open_)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = body[j0 : i + 1]
        y = rng[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & (x >= 0.0)
            & (y > float(sbb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        yy_raw = y[m]
        mean_x = float(np.mean(xx_raw))
        mean_y = float(np.mean(yy_raw))
        if mean_x <= float(sbb_eps) or mean_y <= float(sbb_eps):
            continue
        xx = xx_raw / mean_x
        yy = yy_raw / mean_y
        if float(np.std(xx)) <= float(sbb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(sbb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    sbb_z = rolling_zscore(beta_raw, look)
    sbb_level = rolling_mean(abs_level, look)
    return sbb_z, sbb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-body beta: unsigned β(rng/mean(rng) ~ |body|/mean(rng)).
  - Arm |sbb_z|≥Z_HI ∧ level≥SBB_FLOOR → Clear/Fail/Both.
  - Reverse of signed close-body unsigned core; reverse is not isomorphic.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SBB_FLOOR = 0.44  # mean |β(rng ~ |close−mid|)| floor",
    "SBB_FLOOR = 0.44  # mean |β(rng ~ |body|)| floor; lock after probe",
)
s = s.replace(
    '"""Span-mid-beta Clear/Fail."""',
    '"""Span-body-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_body_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_body_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_body_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sbb files")
print("preserved", preserve)
