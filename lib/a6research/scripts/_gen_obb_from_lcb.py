"""Generate open-body-beta-htf from low-close-beta-htf.

Open-body beta: β(|o−mid|/ATR ~ |c−o|/ATR).
Beta reverse of sealed body-open β(|c−o|/ATR ~ |o−mid|/ATR).
Reverse regression is not isomorphic.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/low_close_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/low_close_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_low_close_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_lcb_z_level|is_lcb_arm|lcb_.*|LCB_.*|LCBS|TF_LCBS|_LCBS.*|LCBHTF|THICK_EDGE_LCBHTF.*|Lcb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ll][Cc][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "LCB" in tok or "lcb" in tok or "Lcb" in tok:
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
    "LCBHTF": "@@XXLCBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lcb_z_level", "compute_obb_z_level"),
    (
        "assert_low_close_beta_htf_geometry",
        "assert_open_body_beta_htf_geometry",
    ),
    (
        "register_low_close_beta_htf_runners",
        "register_open_body_beta_htf_runners",
    ),
    (
        "strat_low_close_beta_htf",
        "strat_open_body_beta_htf",
    ),
    ("is_lcb_arm", "is_obb_arm"),
    ("low_close_beta_htf", "open_body_beta_htf"),
    ("low-close-beta-htf", "open-body-beta-htf"),
    ("low-close-beta", "open-body-beta"),
    ("Low-Close-Beta", "Open-Body-Beta"),
    ("@@XXLCBHTF@@", "OBBHTF"),
    ("LcbFail", "ObbFail"),
    ("LcbClear", "ObbClear"),
    ("Lcb@@XXBTH@@", "Obb@@XXBTH@@"),
    ("LcbMin", "ObbMin"),
    ("Lcb", "Obb"),
    ("lcb_z", "obb_z"),
    ("lcb_level", "obb_level"),
    ("lcb_floor", "obb_floor"),
    ("LCB_FLOOR", "OBB_FLOOR"),
    ("LCB_MIN", "OBB_MIN"),
    ("lcb_min", "obb_min"),
    ("LCB_EPS", "OBB_EPS"),
    ("lcb_eps", "obb_eps"),
    ("TF_LCBS", "TF_OBBS"),
    ("_LCBS", "_OBBS"),
    ("LCBS", "OBBS"),
    ("LCB", "OBB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LCBHTF":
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
    'NEXT_FAMILY = "open-body-beta-htf"',
    'NEXT_FAMILY = "mid-body-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-body-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-body-beta-htf"',
)
if "LOW_CLOSE_BETA_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "LOW_CLOSE_BETA_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_obb_z_level\(.*?\n    return obb_z, obb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_obb_z_level(
    bars: np.ndarray,
    look: int,
    obb_eps: float = OBB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-body beta: β(|o−mid|/ATR ~ |c−o|/ATR).

    obb_z=z(β); level=mean(|β|).
    Beta reverse of sealed body-open; reverse is not isomorphic.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    open_mid = np.abs(op - mid)
    body = np.abs(close - op)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        om = open_mid[j0 : i + 1]
        bd = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(om)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(obb_eps))
            & (om >= 0.0)
            & (bd >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = om[m] / a[m]
        xx = bd[m] / a[m]
        if float(np.std(xx)) <= float(obb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(obb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    obb_z = rolling_zscore(beta_raw, look)
    obb_level = rolling_mean(abs_level, look)
    return obb_z, obb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-body beta: β(|o−mid|/ATR ~ |c−o|/ATR).
  - Arm |obb_z|≥Z_HI ∧ level≥OBB_FLOOR → Clear/Fail/Both.
  - Beta reverse of sealed body-open; reverse is not isomorphic.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OBB_FLOOR = 0.45  # mean |β(body/ATR ~ (c−low)/ATR)| floor",
    "OBB_FLOOR = 0.45  # mean |β(|o−mid|/ATR ~ body/ATR)| floor; lock after probe",
)
s = s.replace(
    '"""Low-close-beta Clear/Fail."""',
    '"""Open-body-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_body_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_body_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_body_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote obb files")
print("preserved", preserve)
