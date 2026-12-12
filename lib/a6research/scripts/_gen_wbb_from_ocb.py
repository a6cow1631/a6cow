"""Generate wick-body-beta-htf from open-close-beta-htf.

Wick-body beta: β(wick_tot/ATR ~ |body|/ATR).
Reverse of body-wick; reverse is not isomorphic.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/open_close_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/open_close_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_open_close_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_ocb_z_level|is_ocb_arm|ocb_.*|OCB_.*|OCBS|TF_OCBS|_OCBS.*|OCBHTF|THICK_EDGE_OCBHTF.*|Ocb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Oo][Cc][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "OCB" in tok or "ocb" in tok or "Ocb" in tok:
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
    "OCBHTF": "@@XXOCBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ocb_z_level", "compute_wbb_z_level"),
    (
        "assert_open_close_beta_htf_geometry",
        "assert_wick_body_beta_htf_geometry",
    ),
    (
        "register_open_close_beta_htf_runners",
        "register_wick_body_beta_htf_runners",
    ),
    (
        "strat_open_close_beta_htf",
        "strat_wick_body_beta_htf",
    ),
    ("is_ocb_arm", "is_wbb_arm"),
    ("open_close_beta_htf", "wick_body_beta_htf"),
    ("open-close-beta-htf", "wick-body-beta-htf"),
    ("open-close-beta", "wick-body-beta"),
    ("Open-Close-Beta", "Wick-Body-Beta"),
    ("@@XXOCBHTF@@", "WBBHTF"),
    ("OcbFail", "WbbFail"),
    ("OcbClear", "WbbClear"),
    ("Ocb@@XXBTH@@", "Wbb@@XXBTH@@"),
    ("OcbMin", "WbbMin"),
    ("Ocb", "Wbb"),
    ("ocb_z", "wbb_z"),
    ("ocb_level", "wbb_level"),
    ("ocb_floor", "wbb_floor"),
    ("OCB_FLOOR", "WBB_FLOOR"),
    ("OCB_MIN", "WBB_MIN"),
    ("ocb_min", "wbb_min"),
    ("OCB_EPS", "WBB_EPS"),
    ("ocb_eps", "wbb_eps"),
    ("TF_OCBS", "TF_WBBS"),
    ("_OCBS", "_WBBS"),
    ("OCBS", "WBBS"),
    ("OCB", "WBB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OCBHTF":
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
    'NEXT_FAMILY = "wick-body-beta-htf"',
    'NEXT_FAMILY = "open-wick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-body-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-wick-beta-htf"',
)
if "OPEN_CLOSE_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "OPEN_CLOSE_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_wbb_z_level\(.*?\n    return wbb_z, wbb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wbb_z_level(
    bars: np.ndarray,
    look: int,
    wbb_eps: float = WBB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-body beta: β(wick_tot/ATR ~ |body|/ATR).

    wbb_z=z(β); level=mean(|β|).
    Reverse of body-wick; reverse is not isomorphic.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    body_abs = np.abs(close - op)
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick_tot = upper + lower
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
        bd = body_abs[j0 : i + 1]
        wt = wick_tot[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(bd)
            & np.isfinite(wt)
            & np.isfinite(a)
            & (a > float(wbb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = bd[m] / a[m]
        yy = wt[m] / a[m]
        if float(np.std(xx)) <= float(wbb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(wbb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    wbb_z = rolling_zscore(beta_raw, look)
    wbb_level = rolling_mean(abs_level, look)
    return wbb_z, wbb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-body beta: β(wick_tot/ATR ~ |body|/ATR).
  - Arm |wbb_z|≥Z_HI ∧ level≥WBB_FLOOR → Clear/Fail/Both.
  - Reverse of body-wick; reverse is not isomorphic.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WBB_FLOOR = 0.009  # mean |β(gap share ~ body share)| floor",
    "WBB_FLOOR = 0.009  # mean |β(wick ~ body)| floor; lock after probe",
)
s = s.replace(
    '"""Open-close-beta Clear/Fail."""',
    '"""Wick-body-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_body_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_body_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_body_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wbb files")
print("preserved", preserve)
