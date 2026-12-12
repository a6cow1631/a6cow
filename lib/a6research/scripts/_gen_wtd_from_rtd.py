"""Generate wick-turn-density-htf from range-turn-density-htf.

Wick-turn density: sign(sum Δc) × fraction of wick-sum step sign flips.
Not a span/wick/body/close beta. Distinct from range-turn density.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/range_turn_density_htf_strats_v1.py",
    ROOT / "lib/a6research/range_turn_density_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_range_turn_density_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_rtd_z_level|is_rtd_arm|rtd_.*|RTD_.*|RTDS|TF_RTDS|_RTDS.*|RTDHTF|THICK_EDGE_RTDHTF.*|Rtd.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Rr][Tt][Dd][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "RTD" in tok or "rtd" in tok or "Rtd" in tok:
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
    "RTDHTF": "@@XXRTDHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rtd_z_level", "compute_wtd_z_level"),
    (
        "assert_range_turn_density_htf_geometry",
        "assert_wick_turn_density_htf_geometry",
    ),
    (
        "register_range_turn_density_htf_runners",
        "register_wick_turn_density_htf_runners",
    ),
    (
        "strat_range_turn_density_htf",
        "strat_wick_turn_density_htf",
    ),
    ("is_rtd_arm", "is_wtd_arm"),
    ("range_turn_density_htf", "wick_turn_density_htf"),
    ("range-turn-density-htf", "wick-turn-density-htf"),
    ("range-turn-density", "wick-turn-density"),
    ("Range-Turn-Density", "Wick-Turn-Density"),
    ("@@XXRTDHTF@@", "WTDHTF"),
    ("RtdFail", "WtdFail"),
    ("RtdClear", "WtdClear"),
    ("Rtd@@XXBTH@@", "Wtd@@XXBTH@@"),
    ("RtdMin", "WtdMin"),
    ("Rtd", "Wtd"),
    ("rtd_z", "wtd_z"),
    ("rtd_level", "wtd_level"),
    ("rtd_floor", "wtd_floor"),
    ("RTD_FLOOR", "WTD_FLOOR"),
    ("RTD_MIN", "WTD_MIN"),
    ("rtd_min", "wtd_min"),
    ("RTD_EPS", "WTD_EPS"),
    ("rtd_eps", "wtd_eps"),
    ("TF_RTDS", "TF_WTDS"),
    ("_RTDS", "_WTDS"),
    ("RTDS", "WTDS"),
    ("RTD", "WTD"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RTDHTF":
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
    'NEXT_FAMILY = "wick-turn-density-htf"',
    'NEXT_FAMILY = "body-turn-density-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-turn-density-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-turn-density-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = wick-turn-density-htf",
    "  - Next shortest non-paused mechanism = body-turn-density-htf",
)
if "RANGE_TURN_DENSITY_PASS_BELOW = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_TURN_DENSITY_PASS_BELOW = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_wtd_z_level\(.*?\n    return wtd_z, wtd_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wtd_z_level(
    bars: np.ndarray,
    look: int,
    wtd_eps: float = WTD_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-turn density: sign(sum Δc) × fraction of wick-sum step flips.

    wick-sum = upper wick + lower wick, with upper = high-max(open,close)
    and lower = min(open,close)-low.
    wtd_z=z(signed density); level=mean(turn density).
    Not a beta. Distinct from range-turn density.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick = upper + lower
    n = len(close)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    dw = np.full(n, np.nan, dtype=np.float64)
    dw[1:] = wick[1:] - wick[:-1]
    sign = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        d = dw[i]
        if not np.isfinite(d) or abs(d) <= float(wtd_eps):
            sign[i] = 0.0
        else:
            sign[i] = 1.0 if d > 0 else -1.0
    turn = np.zeros(n, dtype=np.float64)
    for i in range(2, n):
        if sign[i] != 0.0 and sign[i - 1] != 0.0 and sign[i] != sign[i - 1]:
            turn[i] = 1.0
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        sl = slice(j0, i + 1)
        dens = float(np.mean(turn[sl]))
        net = float(np.nansum(ret[sl]))
        if not np.isfinite(dens) or not np.isfinite(net):
            continue
        signed[i] = (1.0 if net >= 0.0 else -1.0) * dens
        level_raw[i] = dens
    wtd_z = rolling_zscore(signed, look)
    wtd_level = rolling_mean(level_raw, look)
    return wtd_z, wtd_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-turn density: sign(sum Δc) × fraction of wick-sum step sign flips.
  - Arm |wtd_z|≥Z_HI ∧ level≥WTD_FLOOR → Clear/Fail/Both.
  - Not a span/wick/body/close beta. Distinct from range-turn density.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WTD_FLOOR = 0.60  # mean range-turn density floor",
    "WTD_FLOOR = 0.60  # mean wick-turn density floor; lock after probe",
)
s = s.replace(
    '"""Range-turn-density Clear/Fail."""',
    '"""Wick-turn-density Clear/Fail."""',
)
if '("open", "f8")' not in s:
    s = s.replace(
        '            ("high", "f8"),\n            ("low", "f8"),\n            ("close", "f8"),',
        '            ("open", "f8"),\n            ("high", "f8"),\n            ("low", "f8"),\n            ("close", "f8"),',
        1,
    )
if 'bars["open"]' not in s:
    s = s.replace(
        '    bars["close"] = close\n',
        '    bars["open"] = close - 0.01\n    bars["close"] = close\n',
        1,
    )

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_turn_density_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_turn_density_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_turn_density_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wtd files")
print("preserved", preserve)
