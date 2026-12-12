"""Generate close-range-sign-agree-htf from open-location-acceleration-htf.

Close-range sign agree: sign(sum Δc) × fraction of bars where
sign(Δclose) agrees with sign(Δrange).
Mechanism change. Not another OHLC acceleration field, not a turn density,
and not a span/wick/body/close beta.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/open_location_acceleration_htf_strats_v1.py",
    ROOT / "lib/a6research/open_location_acceleration_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_open_location_acceleration_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_ola_z_level|is_ola_arm|ola_.*|OLA_.*|OLAS|TF_OLAS|_OLAS.*|OLAHTF|THICK_EDGE_OLAHTF.*|Ola.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Oo][Ll][Aa][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "OLA" in tok or "ola" in tok or "Ola" in tok:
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
    "OLAHTF": "@@XXOLAHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ola_z_level", "compute_crsa_z_level"),
    (
        "assert_open_location_acceleration_htf_geometry",
        "assert_close_range_sign_agree_htf_geometry",
    ),
    (
        "register_open_location_acceleration_htf_runners",
        "register_close_range_sign_agree_htf_runners",
    ),
    (
        "strat_open_location_acceleration_htf",
        "strat_close_range_sign_agree_htf",
    ),
    ("is_ola_arm", "is_crsa_arm"),
    ("open_location_acceleration_htf", "close_range_sign_agree_htf"),
    ("open-location-acceleration-htf", "close-range-sign-agree-htf"),
    ("open-location-acceleration", "close-range-sign-agree"),
    ("Open-Location-Acceleration", "Close-Range-Sign-Agree"),
    ("@@XXOLAHTF@@", "CRSAHTF"),
    ("OlaFail", "CrsaFail"),
    ("OlaClear", "CrsaClear"),
    ("Ola@@XXBTH@@", "Crsa@@XXBTH@@"),
    ("OlaMin", "CrsaMin"),
    ("Ola", "Crsa"),
    ("ola_z", "crsa_z"),
    ("ola_level", "crsa_level"),
    ("ola_floor", "crsa_floor"),
    ("OLA_FLOOR", "CRSA_FLOOR"),
    ("OLA_MIN", "CRSA_MIN"),
    ("ola_min", "crsa_min"),
    ("OLA_EPS", "CRSA_EPS"),
    ("ola_eps", "crsa_eps"),
    ("TF_OLAS", "TF_CRSAS"),
    ("_OLAS", "_CRSAS"),
    ("OLAS", "CRSAS"),
    ("OLA", "CRSA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OLAHTF":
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
    'NEXT_FAMILY = "close-location-acceleration-htf"',
    'NEXT_FAMILY = "range-median-shock-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-location-acceleration-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-median-shock-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-location-acceleration-htf",
    "  - Next shortest non-paused mechanism = range-median-shock-htf",
)
if "OPEN_LOCATION_ACCELERATION_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "OPEN_LOCATION_ACCELERATION_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_crsa_z_level\(.*?\n    return crsa_z, crsa_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_crsa_z_level(
    bars: np.ndarray,
    look: int,
    crsa_eps: float = CRSA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-range sign agree: sign(sum Δc) × fraction of Δclose/Δrange sign matches.

    crsa_z=z(signed agree); level=mean(agree fraction).
    Not an acceleration. Distinct from close-open coherence and from corr/beta.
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
    agree = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        rc = ret[i]
        rr = dr[i]
        if not np.isfinite(rc) or not np.isfinite(rr):
            continue
        if abs(rc) <= float(crsa_eps) or abs(rr) <= float(crsa_eps):
            continue
        if (rc > 0.0) == (rr > 0.0):
            agree[i] = 1.0
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        sl = slice(j0, i + 1)
        frac = float(np.mean(agree[sl]))
        net = float(np.nansum(ret[sl]))
        if not np.isfinite(frac) or not np.isfinite(net):
            continue
        signed[i] = (1.0 if net >= 0.0 else -1.0) * frac
        level_raw[i] = frac
    crsa_z = rolling_zscore(signed, look)
    crsa_level = rolling_mean(level_raw, look)
    return crsa_z, crsa_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-range sign agree: sign(sum Δc) × fraction of bars where sign(Δclose) matches sign(Δrange).
  - Arm |crsa_z|≥Z_HI ∧ level≥CRSA_FLOOR → Clear/Fail/Both.
  - Mechanism change. Not an OHLC acceleration field. Distinct from close-open coherence.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CRSA_FLOOR = 0.62  # mean open-location acceleration floor",
    "CRSA_FLOOR = 0.62  # mean close-range sign-agree floor; lock after probe",
)
s = s.replace(
    '"""Open-location-acceleration Clear/Fail."""',
    '"""Close-range-sign-agree Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_range_sign_agree_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_range_sign_agree_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_range_sign_agree_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote crsa files")
print("preserved", preserve)
