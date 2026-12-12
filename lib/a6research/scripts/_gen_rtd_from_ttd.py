"""Generate range-turn-density-htf from tick-turn-density-htf.

Range-turn density: sign(sum Δc) × fraction of range-step sign flips.
Not a span/wick/body/close beta. Distinct from tick-turn density, which
counts tick-volume step flips, and from close-turn density.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_turn_density_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_turn_density_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_turn_density_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_ttd_z_level|is_ttd_arm|ttd_.*|TTD_.*|TTDS|TF_TTDS|_TTDS.*|TTDHTF|THICK_EDGE_TTDHTF.*|Ttd.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Tt][Dd][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TTD" in tok or "ttd" in tok or "Ttd" in tok:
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
    "TTDHTF": "@@XXTTDHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ttd_z_level", "compute_rtd_z_level"),
    (
        "assert_tick_turn_density_htf_geometry",
        "assert_range_turn_density_htf_geometry",
    ),
    (
        "register_tick_turn_density_htf_runners",
        "register_range_turn_density_htf_runners",
    ),
    (
        "strat_tick_turn_density_htf",
        "strat_range_turn_density_htf",
    ),
    ("is_ttd_arm", "is_rtd_arm"),
    ("tick_turn_density_htf", "range_turn_density_htf"),
    ("tick-turn-density-htf", "range-turn-density-htf"),
    ("tick-turn-density", "range-turn-density"),
    ("Tick-Turn-Density", "Range-Turn-Density"),
    ("@@XXTTDHTF@@", "RTDHTF"),
    ("TtdFail", "RtdFail"),
    ("TtdClear", "RtdClear"),
    ("Ttd@@XXBTH@@", "Rtd@@XXBTH@@"),
    ("TtdMin", "RtdMin"),
    ("Ttd", "Rtd"),
    ("ttd_z", "rtd_z"),
    ("ttd_level", "rtd_level"),
    ("ttd_floor", "rtd_floor"),
    ("TTD_FLOOR", "RTD_FLOOR"),
    ("TTD_MIN", "RTD_MIN"),
    ("ttd_min", "rtd_min"),
    ("TTD_EPS", "RTD_EPS"),
    ("ttd_eps", "rtd_eps"),
    ("TF_TTDS", "TF_RTDS"),
    ("_TTDS", "_RTDS"),
    ("TTDS", "RTDS"),
    ("TTD", "RTD"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TTDHTF":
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
    'NEXT_FAMILY = "range-turn-density-htf"',
    'NEXT_FAMILY = "wick-turn-density-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-turn-density-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-turn-density-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = range-turn-density-htf",
    "  - Next shortest non-paused mechanism = wick-turn-density-htf",
)
if "TICK_TURN_DENSITY_PASS_BELOW = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_TURN_DENSITY_PASS_BELOW = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_rtd_z_level\(.*?\n    return rtd_z, rtd_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rtd_z_level(
    bars: np.ndarray,
    look: int,
    rtd_eps: float = RTD_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-turn density: sign(sum Δc) × fraction of range-step flips.

    rtd_z=z(signed density); level=mean(turn density).
    Not a beta. Distinct from tick-turn and close-turn density.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    rng = high - low
    n = len(close)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    dr = np.full(n, np.nan, dtype=np.float64)
    dr[1:] = rng[1:] - rng[:-1]
    sign = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        d = dr[i]
        if not np.isfinite(d) or abs(d) <= float(rtd_eps):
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
    rtd_z = rolling_zscore(signed, look)
    rtd_level = rolling_mean(level_raw, look)
    return rtd_z, rtd_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-turn density: sign(sum Δc) × fraction of range-step sign flips.
  - Arm |rtd_z|≥Z_HI ∧ level≥RTD_FLOOR → Clear/Fail/Both.
  - Not a span/wick/body/close beta. Distinct from tick-turn and close-turn density.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RTD_FLOOR = 0.42  # mean tick-turn density floor",
    "RTD_FLOOR = 0.42  # mean range-turn density floor; lock after probe",
)
s = s.replace(
    '"""Tick-turn-density Clear/Fail."""',
    '"""Range-turn-density Clear/Fail."""',
)
s = s.replace(
    'bars["tick_volume"] = 100.0 + 8.0 * np.sin(np.arange(n) * 0.35)',
    'bars["high"] = close + 0.05 + 0.03 * np.sin(np.arange(n) * 0.35)\n'
    '    bars["low"] = close - 0.05 - 0.03 * np.sin(np.arange(n) * 0.35)',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_turn_density_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_turn_density_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_turn_density_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rtd files")
print("preserved", preserve)
