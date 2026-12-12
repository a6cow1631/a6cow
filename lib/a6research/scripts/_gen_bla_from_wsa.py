"""Generate body-length-acceleration-htf from wick-sum-acceleration-htf.

Body-length acceleration: sign(ret) × Δ²(|close-open|) / mean(range).
Not a turn-density rename. Not a span/wick/body/close beta.
Distinct from body-span accel and signed-body-sum.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/wick_sum_acceleration_htf_strats_v1.py",
    ROOT / "lib/a6research/wick_sum_acceleration_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_wick_sum_acceleration_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_wsa_z_level|is_wsa_arm|wsa_.*|WSA_.*|WSAS|TF_WSAS|_WSAS.*|WSAHTF|THICK_EDGE_WSAHTF.*|Wsa.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ww][Ss][Aa][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "WSA" in tok or "wsa" in tok or "Wsa" in tok:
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
    "WSAHTF": "@@XXWSAHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wsa_z_level", "compute_bla_z_level"),
    (
        "assert_wick_sum_acceleration_htf_geometry",
        "assert_body_length_acceleration_htf_geometry",
    ),
    (
        "register_wick_sum_acceleration_htf_runners",
        "register_body_length_acceleration_htf_runners",
    ),
    (
        "strat_wick_sum_acceleration_htf",
        "strat_body_length_acceleration_htf",
    ),
    ("is_wsa_arm", "is_bla_arm"),
    ("wick_sum_acceleration_htf", "body_length_acceleration_htf"),
    ("wick-sum-acceleration-htf", "body-length-acceleration-htf"),
    ("wick-sum-acceleration", "body-length-acceleration"),
    ("Wick-Sum-Acceleration", "Body-Length-Acceleration"),
    ("@@XXWSAHTF@@", "BLAHTF"),
    ("WsaFail", "BlaFail"),
    ("WsaClear", "BlaClear"),
    ("Wsa@@XXBTH@@", "Bla@@XXBTH@@"),
    ("WsaMin", "BlaMin"),
    ("Wsa", "Bla"),
    ("wsa_z", "bla_z"),
    ("wsa_level", "bla_level"),
    ("wsa_floor", "bla_floor"),
    ("WSA_FLOOR", "BLA_FLOOR"),
    ("WSA_MIN", "BLA_MIN"),
    ("wsa_min", "bla_min"),
    ("WSA_EPS", "BLA_EPS"),
    ("wsa_eps", "bla_eps"),
    ("TF_WSAS", "TF_BLAS"),
    ("_WSAS", "_BLAS"),
    ("WSAS", "BLAS"),
    ("WSA", "BLA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WSAHTF":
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
    'NEXT_FAMILY = "body-length-acceleration-htf"',
    'NEXT_FAMILY = "open-location-acceleration-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-length-acceleration-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-location-acceleration-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = body-length-acceleration-htf",
    "  - Next shortest non-paused mechanism = open-location-acceleration-htf",
)
if "WICK_SUM_ACCELERATION_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "WICK_SUM_ACCELERATION_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_bla_z_level\(.*?\n    return bla_z, bla_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bla_z_level(
    bars: np.ndarray,
    look: int,
    bla_eps: float = BLA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-length acceleration: sign(ret) × Δ²(|close-open|) / mean(range).

    bla_z=z(signed accel); level=mean(|accel|).
    Not a turn density. Distinct from body-span accel and signed-body-sum.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    body = np.abs(close - open_)
    rng = high - low
    n = len(close)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    accel = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        if not (np.isfinite(body[i]) and np.isfinite(body[i - 1]) and np.isfinite(body[i - 2])):
            continue
        accel[i] = body[i] - 2.0 * body[i - 1] + body[i - 2]
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    mean_rng = rolling_mean(rng, look)
    for i in range(look, n):
        mr = float(mean_rng[i])
        a = float(accel[i])
        rt = float(ret[i])
        if not np.isfinite(mr) or mr <= float(bla_eps) or not np.isfinite(a) or not np.isfinite(rt):
            continue
        mag = a / mr
        signed[i] = (1.0 if rt >= 0.0 else -1.0) * mag
        level_raw[i] = abs(mag)
    bla_z = rolling_zscore(signed, look)
    bla_level = rolling_mean(level_raw, look)
    return bla_z, bla_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-length acceleration: sign(ret) × Δ²(|close-open|) / mean(range).
  - Arm |bla_z|≥Z_HI ∧ level≥BLA_FLOOR → Clear/Fail/Both.
  - Not a turn-density rename. Distinct from body-span accel and signed-body-sum.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BLA_FLOOR = 0.50  # mean wick-sum acceleration floor",
    "BLA_FLOOR = 0.50  # mean body-length acceleration floor; lock after probe",
)
s = s.replace(
    '"""Wick-sum-acceleration Clear/Fail."""',
    '"""Body-length-acceleration Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_length_acceleration_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_length_acceleration_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_length_acceleration_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bla files")
print("preserved", preserve)
