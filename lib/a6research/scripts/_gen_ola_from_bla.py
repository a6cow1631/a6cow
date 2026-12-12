"""Generate open-location-acceleration-htf from body-length-acceleration-htf.

Open-location acceleration: sign(ret) × Δ²((open-low)/range).
Not a turn-density rename. Distinct from open-location velocity, which is
the first difference of the same location.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/body_length_acceleration_htf_strats_v1.py",
    ROOT / "lib/a6research/body_length_acceleration_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_body_length_acceleration_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_bla_z_level|is_bla_arm|bla_.*|BLA_.*|BLAS|TF_BLAS|_BLAS.*|BLAHTF|THICK_EDGE_BLAHTF.*|Bla.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Bb][Ll][Aa][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "BLA" in tok or "bla" in tok or "Bla" in tok:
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
    "BLAHTF": "@@XXBLAHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bla_z_level", "compute_ola_z_level"),
    (
        "assert_body_length_acceleration_htf_geometry",
        "assert_open_location_acceleration_htf_geometry",
    ),
    (
        "register_body_length_acceleration_htf_runners",
        "register_open_location_acceleration_htf_runners",
    ),
    (
        "strat_body_length_acceleration_htf",
        "strat_open_location_acceleration_htf",
    ),
    ("is_bla_arm", "is_ola_arm"),
    ("body_length_acceleration_htf", "open_location_acceleration_htf"),
    ("body-length-acceleration-htf", "open-location-acceleration-htf"),
    ("body-length-acceleration", "open-location-acceleration"),
    ("Body-Length-Acceleration", "Open-Location-Acceleration"),
    ("@@XXBLAHTF@@", "OLAHTF"),
    ("BlaFail", "OlaFail"),
    ("BlaClear", "OlaClear"),
    ("Bla@@XXBTH@@", "Ola@@XXBTH@@"),
    ("BlaMin", "OlaMin"),
    ("Bla", "Ola"),
    ("bla_z", "ola_z"),
    ("bla_level", "ola_level"),
    ("bla_floor", "ola_floor"),
    ("BLA_FLOOR", "OLA_FLOOR"),
    ("BLA_MIN", "OLA_MIN"),
    ("bla_min", "ola_min"),
    ("BLA_EPS", "OLA_EPS"),
    ("bla_eps", "ola_eps"),
    ("TF_BLAS", "TF_OLAS"),
    ("_BLAS", "_OLAS"),
    ("BLAS", "OLAS"),
    ("BLA", "OLA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BLAHTF":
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
    'NEXT_FAMILY = "open-location-acceleration-htf"',
    'NEXT_FAMILY = "close-location-acceleration-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-location-acceleration-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-location-acceleration-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = open-location-acceleration-htf",
    "  - Next shortest non-paused mechanism = close-location-acceleration-htf",
)
if "BODY_LENGTH_ACCELERATION_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "BODY_LENGTH_ACCELERATION_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_ola_z_level\(.*?\n    return ola_z, ola_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ola_z_level(
    bars: np.ndarray,
    look: int,
    ola_eps: float = OLA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-location acceleration: sign(ret) × Δ²((open-low)/range).

    ola_z=z(signed accel); level=mean(|accel|).
    Not a turn density. Distinct from open-location velocity.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    rng = high - low
    loc = np.full(len(close), np.nan, dtype=np.float64)
    ok = np.isfinite(rng) & (rng > float(ola_eps))
    loc[ok] = (open_[ok] - low[ok]) / rng[ok]
    n = len(close)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    accel = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        if not (np.isfinite(loc[i]) and np.isfinite(loc[i - 1]) and np.isfinite(loc[i - 2])):
            continue
        accel[i] = loc[i] - 2.0 * loc[i - 1] + loc[i - 2]
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        a = float(accel[i])
        rt = float(ret[i])
        if not np.isfinite(a) or not np.isfinite(rt):
            continue
        signed[i] = (1.0 if rt >= 0.0 else -1.0) * a
        level_raw[i] = abs(a)
    ola_z = rolling_zscore(signed, look)
    ola_level = rolling_mean(level_raw, look)
    return ola_z, ola_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-location acceleration: sign(ret) × Δ²((open-low)/range).
  - Arm |ola_z|≥Z_HI ∧ level≥OLA_FLOOR → Clear/Fail/Both.
  - Not a turn-density rename. Distinct from open-location velocity.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OLA_FLOOR = 0.72  # mean body-length acceleration floor",
    "OLA_FLOOR = 0.72  # mean open-location acceleration floor; lock after probe",
)
s = s.replace(
    '"""Body-length-acceleration Clear/Fail."""',
    '"""Open-location-acceleration Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_location_acceleration_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_location_acceleration_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_location_acceleration_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ola files")
print("preserved", preserve)
