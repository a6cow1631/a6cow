"""Generate high-body-beta-htf from low-high-beta-htf.

High-body beta: β((high−c)/ATR ~ |c−o|/ATR).
≠ body-high beta β(body/ATR ~ upper/ATR).
≠ HSB/HLB/HSK high-close betas.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/low_high_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/low_high_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_low_high_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_lhb_z_level|is_lhb_arm|lhb_.*|LHB_.*|LHBS|TF_LHBS|_LHBS.*|LHBHTF|THICK_EDGE_LHBHTF.*|Lhb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ll][Hh][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "LHB" in tok or "lhb" in tok or "Lhb" in tok:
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
    "LHBHTF": "@@XXLHBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lhb_z_level", "compute_hbb_z_level"),
    (
        "assert_low_high_beta_htf_geometry",
        "assert_high_body_beta_htf_geometry",
    ),
    (
        "register_low_high_beta_htf_runners",
        "register_high_body_beta_htf_runners",
    ),
    (
        "strat_low_high_beta_htf",
        "strat_high_body_beta_htf",
    ),
    ("is_lhb_arm", "is_hbb_arm"),
    ("low_high_beta_htf", "high_body_beta_htf"),
    ("low-high-beta-htf", "high-body-beta-htf"),
    ("low-high-beta", "high-body-beta"),
    ("Low-High-Beta", "High-Body-Beta"),
    ("@@XXLHBHTF@@", "HBBHTF"),
    ("LhbFail", "HbbFail"),
    ("LhbClear", "HbbClear"),
    ("Lhb@@XXBTH@@", "Hbb@@XXBTH@@"),
    ("LhbMin", "HbbMin"),
    ("Lhb", "Hbb"),
    ("lhb_z", "hbb_z"),
    ("lhb_level", "hbb_level"),
    ("lhb_floor", "hbb_floor"),
    ("LHB_FLOOR", "HBB_FLOOR"),
    ("LHB_MIN", "HBB_MIN"),
    ("lhb_min", "hbb_min"),
    ("LHB_EPS", "HBB_EPS"),
    ("lhb_eps", "hbb_eps"),
    ("TF_LHBS", "TF_HBBS"),
    ("_LHBS", "_HBBS"),
    ("LHBS", "HBBS"),
    ("LHB", "HBB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LHBHTF":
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
    'NEXT_FAMILY = "high-body-beta-htf"',
    'NEXT_FAMILY = "low-body-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-body-beta-htf"',
)
if "LOW_HIGH_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "LOW_HIGH_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_hbb_z_level\(.*?\n    return hbb_z, hbb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hbb_z_level(
    bars: np.ndarray,
    look: int,
    hbb_eps: float = HBB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-body beta: β((high−c)/ATR ~ |c−o|/ATR).

    hbb_z=z(β); level=mean(|β|).
    ≠ body-high beta β(body/ATR ~ upper/ATR); ≠ HSB/HLB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    high_close = high - close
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
        hc = high_close[j0 : i + 1]
        bd = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(hc)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(hbb_eps))
            & (hc >= 0.0)
            & (bd >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = hc[m] / a[m]
        xx = bd[m] / a[m]
        if float(np.std(xx)) <= float(hbb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(hbb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    hbb_z = rolling_zscore(beta_raw, look)
    hbb_level = rolling_mean(abs_level, look)
    return hbb_z, hbb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-body beta: β((high−c)/ATR ~ |c−o|/ATR).
  - Arm |hbb_z|≥Z_HI ∧ level≥HBB_FLOOR → Clear/Fail/Both.
  - ≠ body-high beta β(body ~ upper wick); ≠ HSB/HLB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HBB_FLOOR = 0.35  # mean |β((c−low)/ATR~(high−c)/ATR)| floor",
    "HBB_FLOOR = 0.35  # mean |β((high−c)/ATR~body/ATR)| floor; lock after probe",
)
s = s.replace(
    '"""Low-high-beta Clear/Fail."""',
    '"""High-body-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_body_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_body_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_body_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hbb files")
print("preserved", preserve)
