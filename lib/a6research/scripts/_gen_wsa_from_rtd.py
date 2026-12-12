"""Generate wick-sum-acceleration-htf from range-turn-density-htf.

Wick-sum acceleration: sign(ret) × Δ²(upper wick + lower wick) / mean(range).
Not a turn-density rename. Not a span/wick/body/close beta.
Distinct from wick-to-body acceleration, which uses Δ²(wick/body).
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
    ("compute_rtd_z_level", "compute_wsa_z_level"),
    (
        "assert_range_turn_density_htf_geometry",
        "assert_wick_sum_acceleration_htf_geometry",
    ),
    (
        "register_range_turn_density_htf_runners",
        "register_wick_sum_acceleration_htf_runners",
    ),
    (
        "strat_range_turn_density_htf",
        "strat_wick_sum_acceleration_htf",
    ),
    ("is_rtd_arm", "is_wsa_arm"),
    ("range_turn_density_htf", "wick_sum_acceleration_htf"),
    ("range-turn-density-htf", "wick-sum-acceleration-htf"),
    ("range-turn-density", "wick-sum-acceleration"),
    ("Range-Turn-Density", "Wick-Sum-Acceleration"),
    ("@@XXRTDHTF@@", "WSAHTF"),
    ("RtdFail", "WsaFail"),
    ("RtdClear", "WsaClear"),
    ("Rtd@@XXBTH@@", "Wsa@@XXBTH@@"),
    ("RtdMin", "WsaMin"),
    ("Rtd", "Wsa"),
    ("rtd_z", "wsa_z"),
    ("rtd_level", "wsa_level"),
    ("rtd_floor", "wsa_floor"),
    ("RTD_FLOOR", "WSA_FLOOR"),
    ("RTD_MIN", "WSA_MIN"),
    ("rtd_min", "wsa_min"),
    ("RTD_EPS", "WSA_EPS"),
    ("rtd_eps", "wsa_eps"),
    ("TF_RTDS", "TF_WSAS"),
    ("_RTDS", "_WSAS"),
    ("RTDS", "WSAS"),
    ("RTD", "WSA"),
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
    'NEXT_FAMILY = "body-length-acceleration-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-turn-density-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-length-acceleration-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = wick-turn-density-htf",
    "  - Next shortest non-paused mechanism = body-length-acceleration-htf",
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
    r"def compute_wsa_z_level\(.*?\n    return wsa_z, wsa_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wsa_z_level(
    bars: np.ndarray,
    look: int,
    wsa_eps: float = WSA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-sum acceleration: sign(ret) × Δ²(upper+lower wick) / mean(range).

    wsa_z=z(signed accel); level=mean(|accel|).
    Not a turn density. Distinct from wick-to-body acceleration.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick = upper + lower
    rng = high - low
    n = len(close)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    accel = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        if not (np.isfinite(wick[i]) and np.isfinite(wick[i - 1]) and np.isfinite(wick[i - 2])):
            continue
        accel[i] = wick[i] - 2.0 * wick[i - 1] + wick[i - 2]
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    mean_rng = rolling_mean(rng, look)
    for i in range(look, n):
        mr = float(mean_rng[i])
        a = float(accel[i])
        rt = float(ret[i])
        if not np.isfinite(mr) or mr <= float(wsa_eps) or not np.isfinite(a) or not np.isfinite(rt):
            continue
        mag = a / mr
        signed[i] = (1.0 if rt >= 0.0 else -1.0) * mag
        level_raw[i] = abs(mag)
    wsa_z = rolling_zscore(signed, look)
    wsa_level = rolling_mean(level_raw, look)
    return wsa_z, wsa_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-sum acceleration: sign(ret) × Δ²(upper wick + lower wick) / mean(range).
  - Arm |wsa_z|≥Z_HI ∧ level≥WSA_FLOOR → Clear/Fail/Both.
  - Not a turn-density rename. Distinct from wick-to-body acceleration.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WSA_FLOOR = 0.60  # mean range-turn density floor",
    "WSA_FLOOR = 0.60  # mean wick-sum acceleration floor; lock after probe",
)
s = s.replace(
    '"""Range-turn-density Clear/Fail."""',
    '"""Wick-sum-acceleration Clear/Fail."""',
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
(ROOT / "lib/a6research/wick_sum_acceleration_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_sum_acceleration_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_sum_acceleration_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wsa files")
print("preserved", preserve)
