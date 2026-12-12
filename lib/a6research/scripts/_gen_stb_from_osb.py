"""Generate span-tick-beta-htf from open-span-beta-htf.

Span-tick beta: unsigned β(tv/mean(tv) ~ span/mean(span)).
Reverse of the unsigned beta inside signed tick-span; reverse is not isomorphic.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/open_span_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/open_span_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_open_span_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_osb_z_level|is_osb_arm|osb_.*|OSB_.*|OSBS|TF_OSBS|_OSBS.*|OSBHTF|THICK_EDGE_OSBHTF.*|Osb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Oo][Ss][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "OSB" in tok or "osb" in tok or "Osb" in tok:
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
    "OSBHTF": "@@XXOSBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_osb_z_level", "compute_stb_z_level"),
    (
        "assert_open_span_beta_htf_geometry",
        "assert_span_tick_beta_htf_geometry",
    ),
    (
        "register_open_span_beta_htf_runners",
        "register_span_tick_beta_htf_runners",
    ),
    (
        "strat_open_span_beta_htf",
        "strat_span_tick_beta_htf",
    ),
    ("is_osb_arm", "is_stb_arm"),
    ("open_span_beta_htf", "span_tick_beta_htf"),
    ("open-span-beta-htf", "span-tick-beta-htf"),
    ("open-span-beta", "span-tick-beta"),
    ("Open-Span-Beta", "Span-Tick-Beta"),
    ("@@XXOSBHTF@@", "STBHTF"),
    ("OsbFail", "StbFail"),
    ("OsbClear", "StbClear"),
    ("Osb@@XXBTH@@", "Stb@@XXBTH@@"),
    ("OsbMin", "StbMin"),
    ("Osb", "Stb"),
    ("osb_z", "stb_z"),
    ("osb_level", "stb_level"),
    ("osb_floor", "stb_floor"),
    ("OSB_FLOOR", "STB_FLOOR"),
    ("OSB_MIN", "STB_MIN"),
    ("osb_min", "stb_min"),
    ("OSB_EPS", "STB_EPS"),
    ("osb_eps", "stb_eps"),
    ("TF_OSBS", "TF_STBS"),
    ("_OSBS", "_STBS"),
    ("OSBS", "STBS"),
    ("OSB", "STB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OSBHTF":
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
    'NEXT_FAMILY = "span-tick-beta-htf"',
    'NEXT_FAMILY = "span-mid-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-tick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-mid-beta-htf"',
)
if "OPEN_SPAN_BETA_PASS_BELOW = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "OPEN_SPAN_BETA_PASS_BELOW = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_stb_z_level\(.*?\n    return stb_z, stb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_stb_z_level(
    bars: np.ndarray,
    look: int,
    stb_eps: float = STB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-tick beta: unsigned β(tv/mean(tv) ~ span/mean(span)).

    stb_z=z(β); level=mean(|β|).
    Reverse of signed tick-span unsigned core; reverse is not isomorphic.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    span = high - low
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = span[j0 : i + 1]
        y = tv[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & (x > float(stb_eps))
            & (y > float(stb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        mean_y = float(np.mean(y[m]))
        if mean_x <= float(stb_eps) or mean_y <= float(stb_eps):
            continue
        xx = x[m] / mean_x
        yy = y[m] / mean_y
        if float(np.std(xx)) <= float(stb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(stb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    stb_z = rolling_zscore(beta_raw, look)
    stb_level = rolling_mean(abs_level, look)
    return stb_z, stb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-tick beta: unsigned β(tv/mean(tv) ~ span/mean(span)).
  - Arm |stb_z|≥Z_HI ∧ level≥STB_FLOOR → Clear/Fail/Both.
  - Reverse of signed tick-span unsigned core; reverse is not isomorphic.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "STB_FLOOR = 1.57  # mean |β(rng ~ |open−mid|)| floor",
    "STB_FLOOR = 1.57  # mean |β(tv ~ span)| floor; lock after probe",
)
s = s.replace(
    '"""Open-span-beta Clear/Fail."""',
    '"""Span-tick-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_tick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_tick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_tick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote stb files")
print("preserved", preserve)
