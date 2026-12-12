"""Generate low-high-beta-htf from high-low-beta-htf.

Low-high beta: β((c−low)/ATR ~ (high−c)/ATR).
Beta reverse of sealed high-low-beta; reverse is not isomorphic.
≠ LSB / CLB / HSB / body-low / range-lower betas.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/high_low_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/high_low_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_high_low_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_hlb_z_level|is_hlb_arm|hlb_.*|HLB_.*|HLBS|TF_HLBS|_HLBS.*|HLBHTF|THICK_EDGE_HLBHTF.*|Hlb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Hh][Ll][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "HLB" in tok or "hlb" in tok or "Hlb" in tok:
        preserve.append(tok)
# Ancestor corrupted LSR spelling stays. Family tokens are replaced below.
preserve = [t for t in preserve if t != "HLB_EXHAUSTED" or True]
if "HLB_EXHAUSTED" not in preserve and "HLB_EXHAUSTED" in blob:
    preserve.append("HLB_EXHAUSTED")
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
    "HLBHTF": "@@XXHLBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hlb_z_level", "compute_lhb_z_level"),
    (
        "assert_high_low_beta_htf_geometry",
        "assert_low_high_beta_htf_geometry",
    ),
    (
        "register_high_low_beta_htf_runners",
        "register_low_high_beta_htf_runners",
    ),
    (
        "strat_high_low_beta_htf",
        "strat_low_high_beta_htf",
    ),
    ("is_hlb_arm", "is_lhb_arm"),
    ("high_low_beta_htf", "low_high_beta_htf"),
    ("high-low-beta-htf", "low-high-beta-htf"),
    ("high-low-beta", "low-high-beta"),
    ("High-Low-Beta", "Low-High-Beta"),
    ("@@XXHLBHTF@@", "LHBHTF"),
    ("HlbFail", "LhbFail"),
    ("HlbClear", "LhbClear"),
    ("Hlb@@XXBTH@@", "Lhb@@XXBTH@@"),
    ("HlbMin", "LhbMin"),
    ("Hlb", "Lhb"),
    ("hlb_z", "lhb_z"),
    ("hlb_level", "lhb_level"),
    ("hlb_floor", "lhb_floor"),
    ("HLB_FLOOR", "LHB_FLOOR"),
    ("HLB_MIN", "LHB_MIN"),
    ("hlb_min", "lhb_min"),
    ("HLB_EPS", "LHB_EPS"),
    ("hlb_eps", "lhb_eps"),
    ("TF_HLBS", "TF_LHBS"),
    ("_HLBS", "_LHBS"),
    ("HLBS", "LHBS"),
    ("HLB", "LHB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HLBHTF":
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
    'NEXT_FAMILY = "low-high-beta-htf"',
    'NEXT_FAMILY = "high-body-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-high-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-beta-htf"',
)
if "HIGH_LOW_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "HIGH_LOW_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_lhb_z_level\(.*?\n    return lhb_z, lhb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lhb_z_level(
    bars: np.ndarray,
    look: int,
    lhb_eps: float = LHB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-high beta: β((c−low)/ATR ~ (high−c)/ATR).

    lhb_z=z(β); level=mean(|β|).
    Beta reverse of sealed high-low-beta; ≠ LSB/CLB/HSB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    high_close = high - close
    close_low = close - low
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
        cl = close_low[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(hc)
            & np.isfinite(cl)
            & np.isfinite(a)
            & (a > float(lhb_eps))
            & (hc >= 0.0)
            & (cl >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = cl[m] / a[m]
        xx = hc[m] / a[m]
        if float(np.std(xx)) <= float(lhb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(lhb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    lhb_z = rolling_zscore(beta_raw, look)
    lhb_level = rolling_mean(abs_level, look)
    return lhb_z, lhb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-high beta: β((c−low)/ATR ~ (high−c)/ATR).
  - Arm |lhb_z|≥Z_HI ∧ level≥LHB_FLOOR → Clear/Fail/Both.
  - Beta reverse of sealed high-low-beta; ≠ LSB/CLB/HSB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LHB_FLOOR = 0.32  # mean |β((high−c)/ATR~(c−low)/ATR)| floor",
    "LHB_FLOOR = 0.32  # mean |β((c−low)/ATR~(high−c)/ATR)| floor; lock after probe",
)
s = s.replace(
    '"""High-low-beta Clear/Fail."""',
    '"""Low-high-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_high_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_high_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_high_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lhb files")
print("preserved", preserve)
