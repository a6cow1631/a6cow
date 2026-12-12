"""Generate close-turn-density-htf from close-thrust-persistence-htf.

Close-turn density: sign(sum Δc) × fraction of close-step sign flips.
Not a span/wick/body/close beta. Distinct from close-thrust persistence,
which measures same-sign run length, and from price-jerk acceleration.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_thrust_persistence_htf_strats_v1.py",
    ROOT / "lib/a6research/close_thrust_persistence_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_thrust_persistence_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_ctp_z_level|is_ctp_arm|ctp_.*|CTP_.*|CTPS|TF_CTPS|_CTPS.*|CTPHTF|THICK_EDGE_CTPHTF.*|Ctp.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Tt][Pp][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CTP" in tok or "ctp" in tok or "Ctp" in tok:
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
    "CTPHTF": "@@XXCTPHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ctp_z_level", "compute_ctd_z_level"),
    (
        "assert_close_thrust_persistence_htf_geometry",
        "assert_close_turn_density_htf_geometry",
    ),
    (
        "register_close_thrust_persistence_htf_runners",
        "register_close_turn_density_htf_runners",
    ),
    (
        "strat_close_thrust_persistence_htf",
        "strat_close_turn_density_htf",
    ),
    ("is_ctp_arm", "is_ctd_arm"),
    ("close_thrust_persistence_htf", "close_turn_density_htf"),
    ("close-thrust-persistence-htf", "close-turn-density-htf"),
    ("close-thrust-persistence", "close-turn-density"),
    ("Close-Thrust-Persistence", "Close-Turn-Density"),
    ("@@XXCTPHTF@@", "CTDHTF"),
    ("CtpFail", "CtdFail"),
    ("CtpClear", "CtdClear"),
    ("Ctp@@XXBTH@@", "Ctd@@XXBTH@@"),
    ("CtpMin", "CtdMin"),
    ("Ctp", "Ctd"),
    ("ctp_z", "ctd_z"),
    ("ctp_level", "ctd_level"),
    ("ctp_floor", "ctd_floor"),
    ("CTP_FLOOR", "CTD_FLOOR"),
    ("CTP_MIN", "CTD_MIN"),
    ("ctp_min", "ctd_min"),
    ("CTP_EPS", "CTD_EPS"),
    ("ctp_eps", "ctd_eps"),
    ("TF_CTPS", "TF_CTDS"),
    ("_CTPS", "_CTDS"),
    ("CTPS", "CTDS"),
    ("CTP", "CTD"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CTPHTF":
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
    'NEXT_FAMILY = "wick-imbalance-velocity-htf"',
    'NEXT_FAMILY = "tick-turn-density-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-imbalance-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-turn-density-htf"',
)
if "SPAN_BODY_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "SPAN_BODY_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_ctd_z_level\(.*?\n    return ctd_z, ctd_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ctd_z_level(
    bars: np.ndarray,
    look: int,
    ctd_eps: float = CTD_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-turn density: sign(sum Δc) × fraction of close-step sign flips.

    ctd_z=z(signed density); level=mean(turn density).
    Not a beta. Distinct from close-thrust persistence run length and from
    price-jerk acceleration.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    sign = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        d = ret[i]
        if not np.isfinite(d) or abs(d) <= float(ctd_eps):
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
    ctd_z = rolling_zscore(signed, look)
    ctd_level = rolling_mean(level_raw, look)
    return ctd_z, ctd_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-turn density: sign(sum Δc) × fraction of close-step sign flips.
  - Arm |ctd_z|≥Z_HI ∧ level≥CTD_FLOOR → Clear/Fail/Both.
  - Not a span/wick/body/close beta. Distinct from close-thrust persistence
    and from price-jerk acceleration.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CTD_FLOOR = 0.12  # mean |run×|ret|| activity floor",
    "CTD_FLOOR = 0.12  # mean close-turn density floor; lock after probe",
)
s = s.replace(
    '"""Close-thrust-persistence Clear/Fail."""',
    '"""Close-turn-density Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_turn_density_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_turn_density_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_turn_density_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ctd files")
print("preserved", preserve)
