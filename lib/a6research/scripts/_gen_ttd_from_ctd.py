"""Generate tick-turn-density-htf from close-turn-density-htf.

Tick-turn density: sign(sum Δc) × fraction of tick-volume step sign flips.
Not a span/wick/body/close beta. Distinct from close-turn density, which
counts close-step flips rather than tick-volume step flips.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_turn_density_htf_strats_v1.py",
    ROOT / "lib/a6research/close_turn_density_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_turn_density_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_ctd_z_level|is_ctd_arm|ctd_.*|CTD_.*|CTDS|TF_CTDS|_CTDS.*|CTDHTF|THICK_EDGE_CTDHTF.*|Ctd.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Tt][Dd][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CTD" in tok or "ctd" in tok or "Ctd" in tok:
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
    "CTDHTF": "@@XXCTDHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ctd_z_level", "compute_ttd_z_level"),
    (
        "assert_close_turn_density_htf_geometry",
        "assert_tick_turn_density_htf_geometry",
    ),
    (
        "register_close_turn_density_htf_runners",
        "register_tick_turn_density_htf_runners",
    ),
    (
        "strat_close_turn_density_htf",
        "strat_tick_turn_density_htf",
    ),
    ("is_ctd_arm", "is_ttd_arm"),
    ("close_turn_density_htf", "tick_turn_density_htf"),
    ("close-turn-density-htf", "tick-turn-density-htf"),
    ("close-turn-density", "tick-turn-density"),
    ("Close-Turn-Density", "Tick-Turn-Density"),
    ("@@XXCTDHTF@@", "TTDHTF"),
    ("CtdFail", "TtdFail"),
    ("CtdClear", "TtdClear"),
    ("Ctd@@XXBTH@@", "Ttd@@XXBTH@@"),
    ("CtdMin", "TtdMin"),
    ("Ctd", "Ttd"),
    ("ctd_z", "ttd_z"),
    ("ctd_level", "ttd_level"),
    ("ctd_floor", "ttd_floor"),
    ("CTD_FLOOR", "TTD_FLOOR"),
    ("CTD_MIN", "TTD_MIN"),
    ("ctd_min", "ttd_min"),
    ("CTD_EPS", "TTD_EPS"),
    ("ctd_eps", "ttd_eps"),
    ("TF_CTDS", "TF_TTDS"),
    ("_CTDS", "_TTDS"),
    ("CTDS", "TTDS"),
    ("CTD", "TTD"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CTDHTF":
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
    'NEXT_FAMILY = "tick-turn-density-htf"',
    'NEXT_FAMILY = "range-turn-density-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-turn-density-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-turn-density-htf"',
)
if "CLOSE_TURN_DENSITY_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_TURN_DENSITY_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_ttd_z_level\(.*?\n    return ttd_z, ttd_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ttd_z_level(
    bars: np.ndarray,
    look: int,
    ttd_eps: float = TTD_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-turn density: sign(sum Δc) × fraction of tick-volume step flips.

    ttd_z=z(signed density); level=mean(turn density).
    Not a beta. Distinct from close-turn density, which counts close-step flips.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    dtv = np.full(n, np.nan, dtype=np.float64)
    dtv[1:] = tv[1:] - tv[:-1]
    sign = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        d = dtv[i]
        if not np.isfinite(d) or abs(d) <= float(ttd_eps):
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
    ttd_z = rolling_zscore(signed, look)
    ttd_level = rolling_mean(level_raw, look)
    return ttd_z, ttd_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-turn density: sign(sum Δc) × fraction of tick-volume step sign flips.
  - Arm |ttd_z|≥Z_HI ∧ level≥TTD_FLOOR → Clear/Fail/Both.
  - Not a span/wick/body/close beta. Distinct from close-turn density.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TTD_FLOOR = 0.50  # mean close-turn density floor",
    "TTD_FLOOR = 0.50  # mean tick-turn density floor; lock after probe",
)
s = s.replace(
    '"""Close-turn-density Clear/Fail."""',
    '"""Tick-turn-density Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_turn_density_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_turn_density_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_turn_density_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ttd files")
print("preserved", preserve)
