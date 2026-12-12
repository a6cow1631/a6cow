"""Generate tick-range-lead-htf from close-range-sign-agree-htf.

Tick-range lead: sign(sum Δc) × fraction of bars where
sign(Δtick_volume[t-1]) agrees with sign(Δrange[t]).
Lagged lead, not contemporaneous sign agree, not a MAD rename,
and not another OHLC acceleration field.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_range_sign_agree_htf_strats_v1.py",
    ROOT / "lib/a6research/close_range_sign_agree_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_range_sign_agree_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_crsa_z_level|is_crsa_arm|crsa_.*|CRSA_.*|CRSAS|TF_CRSAS|_CRSAS.*|CRSAHTF|THICK_EDGE_CRSAHTF.*|Crsa.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Rr][Ss][Aa][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CRSA" in tok or "crsa" in tok or "Crsa" in tok:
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
    "CRSAHTF": "@@XXCRSAHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_crsa_z_level", "compute_trlead_z_level"),
    (
        "assert_close_range_sign_agree_htf_geometry",
        "assert_tick_range_lead_htf_geometry",
    ),
    (
        "register_close_range_sign_agree_htf_runners",
        "register_tick_range_lead_htf_runners",
    ),
    (
        "strat_close_range_sign_agree_htf",
        "strat_tick_range_lead_htf",
    ),
    ("is_crsa_arm", "is_trlead_arm"),
    ("close_range_sign_agree_htf", "tick_range_lead_htf"),
    ("close-range-sign-agree-htf", "tick-range-lead-htf"),
    ("close-range-sign-agree", "tick-range-lead"),
    ("Close-Range-Sign-Agree", "Tick-Range-Lead"),
    ("@@XXCRSAHTF@@", "TRLEADHTF"),
    ("CrsaFail", "TrleadFail"),
    ("CrsaClear", "TrleadClear"),
    ("Crsa@@XXBTH@@", "Trlead@@XXBTH@@"),
    ("CrsaMin", "TrleadMin"),
    ("Crsa", "Trlead"),
    ("crsa_z", "trlead_z"),
    ("crsa_level", "trlead_level"),
    ("crsa_floor", "trlead_floor"),
    ("CRSA_FLOOR", "TRLEAD_FLOOR"),
    ("CRSA_MIN", "TRLEAD_MIN"),
    ("crsa_min", "trlead_min"),
    ("CRSA_EPS", "TRLEAD_EPS"),
    ("crsa_eps", "trlead_eps"),
    ("TF_CRSAS", "TF_TRLEADS"),
    ("_CRSAS", "_TRLEADS"),
    ("CRSAS", "TRLEADS"),
    ("CRSA", "TRLEAD"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CRSAHTF":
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
    'NEXT_FAMILY = "range-median-dev-htf"',
    'NEXT_FAMILY = "range-gap-persist-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-median-dev-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-gap-persist-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = range-median-dev-htf",
    "  - Next shortest non-paused mechanism = range-gap-persist-htf",
)
if "CLOSE_RANGE_SIGN_AGREE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_RANGE_SIGN_AGREE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_trlead_z_level\(.*?\n    return trlead_z, trlead_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_trlead_z_level(
    bars: np.ndarray,
    look: int,
    trlead_eps: float = TRLEAD_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-range lead: sign(sum Δc) × fraction where prior Δtick agrees with next Δrange.

    trlead_z=z(signed lead); level=mean(lead fraction).
    Lagged, not contemporaneous close-range sign agree.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    rng = high - low
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    dtv = np.full(n, np.nan, dtype=np.float64)
    dtv[1:] = tv[1:] - tv[:-1]
    dr = np.full(n, np.nan, dtype=np.float64)
    dr[1:] = rng[1:] - rng[:-1]
    lead = np.zeros(n, dtype=np.float64)
    for i in range(2, n):
        prev = dtv[i - 1]
        now = dr[i]
        if not np.isfinite(prev) or not np.isfinite(now):
            continue
        if abs(prev) <= float(trlead_eps) or abs(now) <= float(trlead_eps):
            continue
        if (prev > 0.0) == (now > 0.0):
            lead[i] = 1.0
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        sl = slice(j0, i + 1)
        frac = float(np.mean(lead[sl]))
        net = float(np.nansum(ret[sl]))
        if not np.isfinite(frac) or not np.isfinite(net):
            continue
        signed[i] = (1.0 if net >= 0.0 else -1.0) * frac
        level_raw[i] = frac
    trlead_z = rolling_zscore(signed, look)
    trlead_level = rolling_mean(level_raw, look)
    return trlead_z, trlead_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-range lead: sign(sum Δc) × fraction of bars where sign(Δtick_volume[t-1]) matches sign(Δrange[t]).
  - Arm |trlead_z|≥Z_HI ∧ level≥TRLEAD_FLOOR → Clear/Fail/Both.
  - Lagged lead. Not contemporaneous close-range sign agree. Not an acceleration field.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TRLEAD_FLOOR = 0.48  # mean close-range sign-agree floor",
    "TRLEAD_FLOOR = 0.48  # mean tick-range lead floor; lock after probe",
)
s = s.replace(
    '"""Close-range-sign-agree Clear/Fail."""',
    '"""Tick-range-lead Clear/Fail."""',
)
if 'bars["tick_volume"]' not in s:
    s = s.replace(
        '    bars["time"] = np.arange(n, dtype=np.int64) * 3600\n',
        '    bars["tick_volume"] = 100.0 + 20.0 * np.sin(np.arange(n) * 0.47)\n'
        '    bars["time"] = np.arange(n, dtype=np.int64) * 3600\n',
        1,
    )

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_range_lead_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_range_lead_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_range_lead_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote trlead files")
print("preserved", preserve)
