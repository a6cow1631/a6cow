"""Generate low-wick-beta-htf from high-wick-beta-htf.

Low-wick beta: β((c−low)/ATR ~ lower/ATR).
≠ sealed wick-low β(lower/rng ~ tv share).
≠ LHB/LBB close−low betas.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/high_wick_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/high_wick_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_high_wick_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_hwb_z_level|is_hwb_arm|hwb_.*|HWB_.*|HWBS|TF_HWBS|_HWBS.*|HWBHTF|THICK_EDGE_HWBHTF.*|Hwb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Hh][Ww][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "HWB" in tok or "hwb" in tok or "Hwb" in tok:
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
    "HWBHTF": "@@XXHWBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hwb_z_level", "compute_lwb_z_level"),
    (
        "assert_high_wick_beta_htf_geometry",
        "assert_low_wick_beta_htf_geometry",
    ),
    (
        "register_high_wick_beta_htf_runners",
        "register_low_wick_beta_htf_runners",
    ),
    (
        "strat_high_wick_beta_htf",
        "strat_low_wick_beta_htf",
    ),
    ("is_hwb_arm", "is_lwb_arm"),
    ("high_wick_beta_htf", "low_wick_beta_htf"),
    ("high-wick-beta-htf", "low-wick-beta-htf"),
    ("high-wick-beta", "low-wick-beta"),
    ("High-Wick-Beta", "Low-Wick-Beta"),
    ("@@XXHWBHTF@@", "LWBHTF"),
    ("HwbFail", "LwbFail"),
    ("HwbClear", "LwbClear"),
    ("Hwb@@XXBTH@@", "Lwb@@XXBTH@@"),
    ("HwbMin", "LwbMin"),
    ("Hwb", "Lwb"),
    ("hwb_z", "lwb_z"),
    ("hwb_level", "lwb_level"),
    ("hwb_floor", "lwb_floor"),
    ("HWB_FLOOR", "LWB_FLOOR"),
    ("HWB_MIN", "LWB_MIN"),
    ("hwb_min", "lwb_min"),
    ("HWB_EPS", "LWB_EPS"),
    ("hwb_eps", "lwb_eps"),
    ("TF_HWBS", "TF_LWBS"),
    ("_HWBS", "_LWBS"),
    ("HWBS", "LWBS"),
    ("HWB", "LWB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HWBHTF":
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
    'NEXT_FAMILY = "low-wick-beta-htf"',
    'NEXT_FAMILY = "high-close-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-wick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-close-beta-htf"',
)
if "HIGH_WICK_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "HIGH_WICK_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_lwb_z_level\(.*?\n    return lwb_z, lwb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lwb_z_level(
    bars: np.ndarray,
    look: int,
    lwb_eps: float = LWB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-wick beta: β((c−low)/ATR ~ lower/ATR).

    lwb_z=z(β); level=mean(|β|).
    ≠ wick-low β(lower/rng ~ tv); ≠ LHB/LBB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    close_low = close - low
    lower = np.minimum(op, close) - low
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
        lw = lower[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cl)
            & np.isfinite(lw)
            & np.isfinite(a)
            & (a > float(lwb_eps))
            & (cl >= 0.0)
            & (lw >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = cl[m] / a[m]
        xx = lw[m] / a[m]
        if float(np.std(xx)) <= float(lwb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(lwb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    lwb_z = rolling_zscore(beta_raw, look)
    lwb_level = rolling_mean(abs_level, look)
    return lwb_z, lwb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-wick beta: β((c−low)/ATR ~ lower/ATR).
  - Arm |lwb_z|≥Z_HI ∧ level≥LWB_FLOOR → Clear/Fail/Both.
  - ≠ wick-low β(lower/rng ~ tv); ≠ LHB/LBB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LWB_FLOOR = 0.81  # mean |β((high−c)/ATR~upper/ATR)| floor",
    "LWB_FLOOR = 0.81  # mean |β((c−low)/ATR~lower/ATR)| floor; lock after probe",
)
s = s.replace(
    '"""High-wick-beta Clear/Fail."""',
    '"""Low-wick-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_wick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_wick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_wick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lwb files")
print("preserved", preserve)
