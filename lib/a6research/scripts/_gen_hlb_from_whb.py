"""Generate high-low-beta-htf from wick-high-beta-htf.

High-low beta: β((high−c)/ATR ~ (c−low)/ATR).
≠ SHB/WHB/HSB/RHB high betas; ≠ low-span beta.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/wick_high_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/wick_high_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_wick_high_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_whb_z_level|is_whb_arm|whb_.*|WHB_.*|WHBS|TF_WHBS|_WHBS.*|WHBHTF|THICK_EDGE_WHBHTF.*|Whb.*)$"
)
preserve = []
for tok in sorted(set(re.findall(r"[A-Za-z0-9_]*[Ww][Hh][Bb][A-Za-z0-9_]*", blob)), key=len, reverse=True):
    if family_re.match(tok):
        continue
    if "WHB" in tok or "whb" in tok or "Whb" in tok:
        preserve.append(tok)
# Keep parent-corrupted spellings. Family tokens are replaced below.
preserve = [
    t
    for t in preserve
    if t
    not in {
        "WHBHTF",
        "WHBS",
        "TF_WHBS",
        "_WHBS_BUILD",
        "WHB_EPS",
        "WHB_FLOOR",
        "WHB_MIN_H1",
        "WHB_MIN_H4",
        "WhbBoth",
        "WhbClear",
        "WhbFail",
        "WhbMin",
        "Whbure",
        "compute_whb_z_level",
        "is_whb_arm",
        "whb_eps",
        "whb_floor",
        "whb_level",
        "whb_min",
        "whb_min_bars",
        "whb_min_bars_h1",
        "whb_min_bars_h4",
        "whb_min_for",
        "whb_z",
    }
]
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
    "WHBHTF": "@@XXWHBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_whb_z_level", "compute_hlb_z_level"),
    (
        "assert_wick_high_beta_htf_geometry",
        "assert_high_low_beta_htf_geometry",
    ),
    (
        "register_wick_high_beta_htf_runners",
        "register_high_low_beta_htf_runners",
    ),
    (
        "strat_wick_high_beta_htf",
        "strat_high_low_beta_htf",
    ),
    ("is_whb_arm", "is_hlb_arm"),
    ("wick_high_beta_htf", "high_low_beta_htf"),
    ("wick-high-beta-htf", "high-low-beta-htf"),
    ("wick-high-beta", "high-low-beta"),
    ("Wick-High-Beta", "High-Low-Beta"),
    ("@@XXWHBHTF@@", "HLBHTF"),
    ("WhbFail", "HlbFail"),
    ("WhbClear", "HlbClear"),
    ("Whb@@XXBTH@@", "Hlb@@XXBTH@@"),
    ("WhbMin", "HlbMin"),
    ("Whb", "Hlb"),
    ("whb_z", "hlb_z"),
    ("whb_level", "hlb_level"),
    ("whb_floor", "hlb_floor"),
    ("WHB_FLOOR", "HLB_FLOOR"),
    ("WHB_MIN", "HLB_MIN"),
    ("whb_min", "hlb_min"),
    ("WHB_EPS", "HLB_EPS"),
    ("whb_eps", "hlb_eps"),
    ("TF_WHBS", "TF_HLBS"),
    ("_WHBS", "_HLBS"),
    ("WHBS", "HLBS"),
    ("WHB", "HLB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WHBHTF":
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
    'NEXT_FAMILY = "low-open-beta-htf"',
    'NEXT_FAMILY = "low-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-open-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-high-beta-htf"',
)
if "HIGH_SPAN_SKEW_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "HIGH_SPAN_SKEW_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_hlb_z_level\(.*?\n    return hlb_z, hlb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hlb_z_level(
    bars: np.ndarray,
    look: int,
    hlb_eps: float = HLB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-low beta: β((high−c)/ATR ~ (c−low)/ATR).

    hlb_z=z(β); level=mean(|β|).
    ≠ SHB/WHB/HSB high betas; ≠ LSB close−low vs span.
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
            & (a > float(hlb_eps))
            & (hc >= 0.0)
            & (cl >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = hc[m] / a[m]
        xx = cl[m] / a[m]
        if float(np.std(xx)) <= float(hlb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(hlb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    hlb_z = rolling_zscore(beta_raw, look)
    hlb_level = rolling_mean(abs_level, look)
    return hlb_z, hlb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-low beta: β((high−c)/ATR ~ (c−low)/ATR).
  - Arm |hlb_z|≥Z_HI ∧ level≥HLB_FLOOR → Clear/Fail/Both.
  - ≠ SHB/WHB/HSB high betas; ≠ LSB close−low vs span.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HLB_FLOOR = 0.15  # mean |β(upper/ATR~(high−c)/ATR)| floor",
    "HLB_FLOOR = 0.15  # mean |β((high−c)/ATR~(c−low)/ATR)| floor; lock after probe",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_low_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_low_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_low_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hlb files")
print("preserved", len(preserve))
