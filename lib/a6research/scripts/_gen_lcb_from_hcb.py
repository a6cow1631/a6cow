"""Generate low-close-beta-htf from high-close-beta-htf.

Low-close beta: β(|c−o|/ATR ~ (c−low)/ATR).
Beta reverse of sealed close-low β((c−low)/ATR ~ |c−o|/ATR).
Reverse regression is not isomorphic.
≠ body-close if that family uses a different pair.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/high_close_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/high_close_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_high_close_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_hcb_z_level|is_hcb_arm|hcb_.*|HCB_.*|HCBS|TF_HCBS|_HCBS.*|HCBHTF|THICK_EDGE_HCBHTF.*|Hcb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Hh][Cc][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "HCB" in tok or "hcb" in tok or "Hcb" in tok:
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
    "HCBHTF": "@@XXHCBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hcb_z_level", "compute_lcb_z_level"),
    (
        "assert_high_close_beta_htf_geometry",
        "assert_low_close_beta_htf_geometry",
    ),
    (
        "register_high_close_beta_htf_runners",
        "register_low_close_beta_htf_runners",
    ),
    (
        "strat_high_close_beta_htf",
        "strat_low_close_beta_htf",
    ),
    ("is_hcb_arm", "is_lcb_arm"),
    ("high_close_beta_htf", "low_close_beta_htf"),
    ("high-close-beta-htf", "low-close-beta-htf"),
    ("high-close-beta", "low-close-beta"),
    ("High-Close-Beta", "Low-Close-Beta"),
    ("@@XXHCBHTF@@", "LCBHTF"),
    ("HcbFail", "LcbFail"),
    ("HcbClear", "LcbClear"),
    ("Hcb@@XXBTH@@", "Lcb@@XXBTH@@"),
    ("HcbMin", "LcbMin"),
    ("Hcb", "Lcb"),
    ("hcb_z", "lcb_z"),
    ("hcb_level", "lcb_level"),
    ("hcb_floor", "lcb_floor"),
    ("HCB_FLOOR", "LCB_FLOOR"),
    ("HCB_MIN", "LCB_MIN"),
    ("hcb_min", "lcb_min"),
    ("HCB_EPS", "LCB_EPS"),
    ("hcb_eps", "lcb_eps"),
    ("TF_HCBS", "TF_LCBS"),
    ("_HCBS", "_LCBS"),
    ("HCBS", "LCBS"),
    ("HCB", "LCB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HCBHTF":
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
    'NEXT_FAMILY = "low-close-beta-htf"',
    'NEXT_FAMILY = "high-open-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-close-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-race-htf"',
)
# Do not point next at a historically sealed family. Placeholder replaced after scan
# if low-close itself fails the 0.61 gate. high-open-race is sealed; replace below.
v = v.replace('NEXT_FAMILY = "high-open-race-htf"', 'NEXT_FAMILY = "body-high-race-htf"')
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-high-race-htf"',
)
if "HIGH_CLOSE_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "HIGH_CLOSE_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_lcb_z_level\(.*?\n    return lcb_z, lcb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lcb_z_level(
    bars: np.ndarray,
    look: int,
    lcb_eps: float = LCB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-close beta: β(|c−o|/ATR ~ (c−low)/ATR).

    lcb_z=z(β); level=mean(|β|).
    Beta reverse of sealed close-low; reverse is not isomorphic.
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
            & (a > float(lcb_eps))
            & (cl >= 0.0)
            & (bd >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = bd[m] / a[m]
        xx = cl[m] / a[m]
        if float(np.std(xx)) <= float(lcb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(lcb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    lcb_z = rolling_zscore(beta_raw, look)
    lcb_level = rolling_mean(abs_level, look)
    return lcb_z, lcb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-close beta: β(|c−o|/ATR ~ (c−low)/ATR).
  - Arm |lcb_z|≥Z_HI ∧ level≥LCB_FLOOR → Clear/Fail/Both.
  - Beta reverse of sealed close-low; reverse is not isomorphic.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LCB_FLOOR = 0.68  # mean |β(rng share ~ high-close share)| floor",
    "LCB_FLOOR = 0.68  # mean |β(body/ATR ~ (c−low)/ATR)| floor; lock after probe",
)
s = s.replace(
    '"""High-close-beta Clear/Fail."""',
    '"""Low-close-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_close_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_close_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_close_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lcb files")
print("preserved", preserve)
