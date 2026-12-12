"""Generate low-body-beta-htf from high-body-beta-htf.

Low-body beta: β((c−low)/ATR ~ |c−o|/ATR).
≠ body-low beta β(body/ATR ~ lower/ATR).
≠ LSB/LHB close−low betas.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/high_body_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/high_body_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_high_body_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_hbb_z_level|is_hbb_arm|hbb_.*|HBB_.*|HBBS|TF_HBBS|_HBBS.*|HBBHTF|THICK_EDGE_HBBHTF.*|Hbb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Hh][Bb][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "HBB" in tok or "hbb" in tok or "Hbb" in tok:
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
    "HBBHTF": "@@XXHBBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hbb_z_level", "compute_lbb_z_level"),
    (
        "assert_high_body_beta_htf_geometry",
        "assert_low_body_beta_htf_geometry",
    ),
    (
        "register_high_body_beta_htf_runners",
        "register_low_body_beta_htf_runners",
    ),
    (
        "strat_high_body_beta_htf",
        "strat_low_body_beta_htf",
    ),
    ("is_hbb_arm", "is_lbb_arm"),
    ("high_body_beta_htf", "low_body_beta_htf"),
    ("high-body-beta-htf", "low-body-beta-htf"),
    ("high-body-beta", "low-body-beta"),
    ("High-Body-Beta", "Low-Body-Beta"),
    ("@@XXHBBHTF@@", "LBBHTF"),
    ("HbbFail", "LbbFail"),
    ("HbbClear", "LbbClear"),
    ("Hbb@@XXBTH@@", "Lbb@@XXBTH@@"),
    ("HbbMin", "LbbMin"),
    ("Hbb", "Lbb"),
    ("hbb_z", "lbb_z"),
    ("hbb_level", "lbb_level"),
    ("hbb_floor", "lbb_floor"),
    ("HBB_FLOOR", "LBB_FLOOR"),
    ("HBB_MIN", "LBB_MIN"),
    ("hbb_min", "lbb_min"),
    ("HBB_EPS", "LBB_EPS"),
    ("hbb_eps", "lbb_eps"),
    ("TF_HBBS", "TF_LBBS"),
    ("_HBBS", "_LBBS"),
    ("HBBS", "LBBS"),
    ("HBB", "LBB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HBBHTF":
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
    'NEXT_FAMILY = "low-body-beta-htf"',
    'NEXT_FAMILY = "high-wick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-body-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-wick-beta-htf"',
)
if "HIGH_BODY_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "HIGH_BODY_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_lbb_z_level\(.*?\n    return lbb_z, lbb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lbb_z_level(
    bars: np.ndarray,
    look: int,
    lbb_eps: float = LBB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-body beta: β((c−low)/ATR ~ |c−o|/ATR).

    lbb_z=z(β); level=mean(|β|).
    ≠ body-low beta β(body/ATR ~ lower/ATR); ≠ LSB/LHB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    close_low = close - low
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
        cl = close_low[j0 : i + 1]
        bd = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cl)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(lbb_eps))
            & (cl >= 0.0)
            & (bd >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = cl[m] / a[m]
        xx = bd[m] / a[m]
        if float(np.std(xx)) <= float(lbb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(lbb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    lbb_z = rolling_zscore(beta_raw, look)
    lbb_level = rolling_mean(abs_level, look)
    return lbb_z, lbb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-body beta: β((c−low)/ATR ~ |c−o|/ATR).
  - Arm |lbb_z|≥Z_HI ∧ level≥LBB_FLOOR → Clear/Fail/Both.
  - ≠ body-low beta β(body ~ lower wick); ≠ LSB/LHB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LBB_FLOOR = 0.45  # mean |β((high−c)/ATR~body/ATR)| floor",
    "LBB_FLOOR = 0.45  # mean |β((c−low)/ATR~body/ATR)| floor; lock after probe",
)
s = s.replace(
    '"""High-body-beta Clear/Fail."""',
    '"""Low-body-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_body_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_body_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_body_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lbb files")
print("preserved", preserve)
