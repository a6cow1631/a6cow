"""Generate open-span-beta-htf from span-wick-beta-htf.

Open-span beta: unsigned β(rng/mean(rng) ~ |open−mid|/mean(rng)).
Reverse of the unsigned beta inside signed span-open; reverse is not isomorphic.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/span_wick_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/span_wick_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_span_wick_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_swb_z_level|is_swb_arm|swb_.*|SWB_.*|SWBS|TF_SWBS|_SWBS.*|SWBHTF|THICK_EDGE_SWBHTF.*|Swb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ss][Ww][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "SWB" in tok or "swb" in tok or "Swb" in tok:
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
    "SWBHTF": "@@XXSWBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_swb_z_level", "compute_osb_z_level"),
    (
        "assert_span_wick_beta_htf_geometry",
        "assert_open_span_beta_htf_geometry",
    ),
    (
        "register_span_wick_beta_htf_runners",
        "register_open_span_beta_htf_runners",
    ),
    (
        "strat_span_wick_beta_htf",
        "strat_open_span_beta_htf",
    ),
    ("is_swb_arm", "is_osb_arm"),
    ("span_wick_beta_htf", "open_span_beta_htf"),
    ("span-wick-beta-htf", "open-span-beta-htf"),
    ("span-wick-beta", "open-span-beta"),
    ("Span-Wick-Beta", "Open-Span-Beta"),
    ("@@XXSWBHTF@@", "OSBHTF"),
    ("SwbFail", "OsbFail"),
    ("SwbClear", "OsbClear"),
    ("Swb@@XXBTH@@", "Osb@@XXBTH@@"),
    ("SwbMin", "OsbMin"),
    ("Swb", "Osb"),
    ("swb_z", "osb_z"),
    ("swb_level", "osb_level"),
    ("swb_floor", "osb_floor"),
    ("SWB_FLOOR", "OSB_FLOOR"),
    ("SWB_MIN", "OSB_MIN"),
    ("swb_min", "osb_min"),
    ("SWB_EPS", "OSB_EPS"),
    ("swb_eps", "osb_eps"),
    ("TF_SWBS", "TF_OSBS"),
    ("_SWBS", "_OSBS"),
    ("SWBS", "OSBS"),
    ("SWB", "OSB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SWBHTF":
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
    'NEXT_FAMILY = "open-span-beta-htf"',
    'NEXT_FAMILY = "span-tick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-span-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-tick-beta-htf"',
)
if "SPAN_WICK_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "SPAN_WICK_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_osb_z_level\(.*?\n    return osb_z, osb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_osb_z_level(
    bars: np.ndarray,
    look: int,
    osb_eps: float = OSB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-span beta: unsigned β(rng/mean(rng) ~ |open−mid|/mean(rng)).

    osb_z=z(β); level=mean(|β|).
    Reverse of signed span-open unsigned core; reverse is not isomorphic.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    open_mid = np.abs(op - mid)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = open_mid[j0 : i + 1]
        y = rng[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & (y > float(osb_eps))
            & (x >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_r = float(np.mean(y[m]))
        if mean_r <= float(osb_eps):
            continue
        xx = x[m] / mean_r
        yy = y[m] / mean_r
        if float(np.std(xx)) <= float(osb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(osb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    osb_z = rolling_zscore(beta_raw, look)
    osb_level = rolling_mean(abs_level, look)
    return osb_z, osb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-span beta: unsigned β(rng/mean(rng) ~ |open−mid|/mean(rng)).
  - Arm |osb_z|≥Z_HI ∧ level≥OSB_FLOOR → Clear/Fail/Both.
  - Reverse of signed span-open unsigned core; reverse is not isomorphic.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OSB_FLOOR = 0.87  # mean |β(rng ~ wick)| floor",
    "OSB_FLOOR = 0.87  # mean |β(rng ~ |open−mid|)| floor; lock after probe",
)
s = s.replace(
    '"""Span-wick-beta Clear/Fail."""',
    '"""Open-span-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_span_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_span_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_span_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote osb files")
print("preserved", preserve)
