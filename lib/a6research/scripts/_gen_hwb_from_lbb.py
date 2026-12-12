"""Generate high-wick-beta-htf from low-body-beta-htf.

High-wick beta: β((high−c)/ATR ~ upper/ATR).
Beta reverse of sealed wick-high β(upper/ATR ~ (high−c)/ATR).
Reverse regression is not isomorphic.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/low_body_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/low_body_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_low_body_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_lbb_z_level|is_lbb_arm|lbb_.*|LBB_.*|LBBS|TF_LBBS|_LBBS.*|LBBHTF|THICK_EDGE_LBBHTF.*|Lbb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ll][Bb][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "LBB" in tok or "lbb" in tok or "Lbb" in tok:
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
    "LBBHTF": "@@XXLBBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lbb_z_level", "compute_hwb_z_level"),
    (
        "assert_low_body_beta_htf_geometry",
        "assert_high_wick_beta_htf_geometry",
    ),
    (
        "register_low_body_beta_htf_runners",
        "register_high_wick_beta_htf_runners",
    ),
    (
        "strat_low_body_beta_htf",
        "strat_high_wick_beta_htf",
    ),
    ("is_lbb_arm", "is_hwb_arm"),
    ("low_body_beta_htf", "high_wick_beta_htf"),
    ("low-body-beta-htf", "high-wick-beta-htf"),
    ("low-body-beta", "high-wick-beta"),
    ("Low-Body-Beta", "High-Wick-Beta"),
    ("@@XXLBBHTF@@", "HWBHTF"),
    ("LbbFail", "HwbFail"),
    ("LbbClear", "HwbClear"),
    ("Lbb@@XXBTH@@", "Hwb@@XXBTH@@"),
    ("LbbMin", "HwbMin"),
    ("Lbb", "Hwb"),
    ("lbb_z", "hwb_z"),
    ("lbb_level", "hwb_level"),
    ("lbb_floor", "hwb_floor"),
    ("LBB_FLOOR", "HWB_FLOOR"),
    ("LBB_MIN", "HWB_MIN"),
    ("lbb_min", "hwb_min"),
    ("LBB_EPS", "HWB_EPS"),
    ("lbb_eps", "hwb_eps"),
    ("TF_LBBS", "TF_HWBS"),
    ("_LBBS", "_HWBS"),
    ("LBBS", "HWBS"),
    ("LBB", "HWB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LBBHTF":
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
    'NEXT_FAMILY = "high-wick-beta-htf"',
    'NEXT_FAMILY = "low-wick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-wick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-wick-beta-htf"',
)
if "LOW_BODY_BETA_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "LOW_BODY_BETA_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_hwb_z_level\(.*?\n    return hwb_z, hwb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hwb_z_level(
    bars: np.ndarray,
    look: int,
    hwb_eps: float = HWB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-wick beta: β((high−c)/ATR ~ upper/ATR).

    hwb_z=z(β); level=mean(|β|).
    Beta reverse of sealed wick-high; reverse is not isomorphic.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    high_close = high - close
    upper = high - np.maximum(op, close)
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
        up = upper[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(hc)
            & np.isfinite(up)
            & np.isfinite(a)
            & (a > float(hwb_eps))
            & (hc >= 0.0)
            & (up >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = hc[m] / a[m]
        xx = up[m] / a[m]
        if float(np.std(xx)) <= float(hwb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(hwb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    hwb_z = rolling_zscore(beta_raw, look)
    hwb_level = rolling_mean(abs_level, look)
    return hwb_z, hwb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-wick beta: β((high−c)/ATR ~ upper/ATR).
  - Arm |hwb_z|≥Z_HI ∧ level≥HWB_FLOOR → Clear/Fail/Both.
  - Beta reverse of sealed wick-high; reverse is not isomorphic.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HWB_FLOOR = 0.48  # mean |β((c−low)/ATR~body/ATR)| floor",
    "HWB_FLOOR = 0.48  # mean |β((high−c)/ATR~upper/ATR)| floor; lock after probe",
)
s = s.replace(
    '"""Low-body-beta Clear/Fail."""',
    '"""High-wick-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_wick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_wick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_wick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hwb files")
print("preserved", preserve)
