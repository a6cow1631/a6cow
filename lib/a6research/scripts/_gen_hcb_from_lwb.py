"""Generate high-close-beta-htf from low-wick-beta-htf.

High-close beta: unsigned β((rng/mean(rng)) ~ ((high−c)/mean(rng))).
Reverse of the unsigned beta inside signed close-high; reverse is not isomorphic.
≠ range-high β(((high−c)/rng) ~ (rng/mean(rng))).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/low_wick_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/low_wick_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_low_wick_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_lwb_z_level|is_lwb_arm|lwb_.*|LWB_.*|LWBS|TF_LWBS|_LWBS.*|LWBHTF|THICK_EDGE_LWBHTF.*|Lwb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ll][Ww][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "LWB" in tok or "lwb" in tok or "Lwb" in tok:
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
    "LWBHTF": "@@XXLWBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lwb_z_level", "compute_hcb_z_level"),
    (
        "assert_low_wick_beta_htf_geometry",
        "assert_high_close_beta_htf_geometry",
    ),
    (
        "register_low_wick_beta_htf_runners",
        "register_high_close_beta_htf_runners",
    ),
    (
        "strat_low_wick_beta_htf",
        "strat_high_close_beta_htf",
    ),
    ("is_lwb_arm", "is_hcb_arm"),
    ("low_wick_beta_htf", "high_close_beta_htf"),
    ("low-wick-beta-htf", "high-close-beta-htf"),
    ("low-wick-beta", "high-close-beta"),
    ("Low-Wick-Beta", "High-Close-Beta"),
    ("@@XXLWBHTF@@", "HCBHTF"),
    ("LwbFail", "HcbFail"),
    ("LwbClear", "HcbClear"),
    ("Lwb@@XXBTH@@", "Hcb@@XXBTH@@"),
    ("LwbMin", "HcbMin"),
    ("Lwb", "Hcb"),
    ("lwb_z", "hcb_z"),
    ("lwb_level", "hcb_level"),
    ("lwb_floor", "hcb_floor"),
    ("LWB_FLOOR", "HCB_FLOOR"),
    ("LWB_MIN", "HCB_MIN"),
    ("lwb_min", "hcb_min"),
    ("LWB_EPS", "HCB_EPS"),
    ("lwb_eps", "hcb_eps"),
    ("TF_LWBS", "TF_HCBS"),
    ("_LWBS", "_HCBS"),
    ("LWBS", "HCBS"),
    ("LWB", "HCB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LWBHTF":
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
    'NEXT_FAMILY = "high-close-beta-htf"',
    'NEXT_FAMILY = "low-close-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-close-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-close-beta-htf"',
)
if "LOW_WICK_BETA_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "LOW_WICK_BETA_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_hcb_z_level\(.*?\n    return hcb_z, hcb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hcb_z_level(
    bars: np.ndarray,
    look: int,
    hcb_eps: float = HCB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-close beta: unsigned β((rng/mean(rng)) ~ ((high−c)/mean(rng))).

    hcb_z=z(β); level=mean(|β|).
    Reverse of signed close-high unsigned core; ≠ range-high bar-share beta.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    high_close = np.abs(high - close)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = high_close[j0 : i + 1]
        y = rng[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & (y > float(hcb_eps))
            & (x >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(hcb_eps):
            continue
        xx = x[m] / mean_x
        yy = y[m] / mean_x
        if float(np.std(xx)) <= float(hcb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(hcb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    hcb_z = rolling_zscore(beta_raw, look)
    hcb_level = rolling_mean(abs_level, look)
    return hcb_z, hcb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-close beta: unsigned β((rng/mean(rng)) ~ ((high−c)/mean(rng))).
  - Arm |hcb_z|≥Z_HI ∧ level≥HCB_FLOOR → Clear/Fail/Both.
  - Reverse of signed close-high unsigned core; ≠ range-high bar-share beta.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HCB_FLOOR = 0.82  # mean |β((c−low)/ATR~lower/ATR)| floor",
    "HCB_FLOOR = 0.82  # mean |β(rng share ~ high-close share)| floor; lock after probe",
)
s = s.replace(
    '"""Low-wick-beta Clear/Fail."""',
    '"""High-close-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_close_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_close_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_close_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hcb files")
print("preserved", preserve)
