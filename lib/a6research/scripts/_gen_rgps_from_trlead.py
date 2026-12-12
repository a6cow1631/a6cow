"""Generate range-gap-persist-htf from tick-range-lead-htf.

Range-gap persist: sign(sum Δc) × mean consecutive same-sign
range-versus-median run, scaled by look.
Not Δrange run persistence, not tick-range lead, and not an acceleration field.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_range_lead_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_range_lead_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_range_lead_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_trlead_z_level|is_trlead_arm|trlead_.*|TRLEAD_.*|TRLEADS|TF_TRLEADS|_TRLEADS.*|TRLEADHTF|THICK_EDGE_TRLEADHTF.*|Trlead.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Rr][Ll][Ee][Aa][Dd][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TRLEAD" in tok or "trlead" in tok or "Trlead" in tok:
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
    "TRLEADHTF": "@@XXTRLEADHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_trlead_z_level", "compute_rgps_z_level"),
    (
        "assert_tick_range_lead_htf_geometry",
        "assert_range_gap_persist_htf_geometry",
    ),
    (
        "register_tick_range_lead_htf_runners",
        "register_range_gap_persist_htf_runners",
    ),
    ("strat_tick_range_lead_htf", "strat_range_gap_persist_htf"),
    ("is_trlead_arm", "is_rgps_arm"),
    ("tick_range_lead_htf", "range_gap_persist_htf"),
    ("tick-range-lead-htf", "range-gap-persist-htf"),
    ("tick-range-lead", "range-gap-persist"),
    ("Tick-Range-Lead", "Range-Gap-Persist"),
    ("@@XXTRLEADHTF@@", "RGPSHTF"),
    ("TrleadFail", "RgpsFail"),
    ("TrleadClear", "RgpsClear"),
    ("Trlead@@XXBTH@@", "Rgps@@XXBTH@@"),
    ("TrleadMin", "RgpsMin"),
    ("Trlead", "Rgps"),
    ("trlead_z", "rgps_z"),
    ("trlead_level", "rgps_level"),
    ("trlead_floor", "rgps_floor"),
    ("TRLEAD_FLOOR", "RGPS_FLOOR"),
    ("TRLEAD_MIN", "RGPS_MIN"),
    ("trlead_min", "rgps_min"),
    ("TRLEAD_EPS", "RGPS_EPS"),
    ("trlead_eps", "rgps_eps"),
    ("TF_TRLEADS", "TF_RGPSS"),
    ("_TRLEADS", "_RGPSS"),
    ("TRLEADS", "RGPSS"),
    ("TRLEAD", "RGPS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TRLEADHTF":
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
    'NEXT_FAMILY = "range-gap-persist-htf"',
    'NEXT_FAMILY = "close-tick-rank-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-gap-persist-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-tick-rank-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = range-gap-persist-htf",
    "  - Next shortest non-paused mechanism = close-tick-rank-htf",
)
if "TICK_RANGE_LEAD_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_RANGE_LEAD_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_rgps_z_level\(.*?\n    return rgps_z, rgps_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rgps_z_level(
    bars: np.ndarray,
    look: int,
    rgps_eps: float = RGPS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-gap persist: sign(sum Δc) × mean same-sign range-minus-median run / look.

    Gap is range minus the window median, not the prior range.
    rgps_z=z(signed persist); level=mean(run/look).
    Distinct from signed-range persistence, which uses Δrange sign.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    rng = high - low
    n = len(close)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        w = rng[j0 : i + 1]
        if not np.all(np.isfinite(w)):
            continue
        med = float(np.median(w))
        gap = w - med
        run = 1
        runs = []
        prev = 0
        for g in gap:
            if abs(float(g)) <= float(rgps_eps):
                cur = 0
            else:
                cur = 1 if g > 0.0 else -1
            if cur != 0 and cur == prev:
                run += 1
            else:
                if prev != 0:
                    runs.append(run)
                run = 1
            prev = cur
        if prev != 0:
            runs.append(run)
        if not runs:
            persist = 0.0
        else:
            persist = float(np.mean(runs)) / float(look)
        net = float(np.nansum(ret[j0 : i + 1]))
        if not np.isfinite(persist) or not np.isfinite(net):
            continue
        signed[i] = (1.0 if net >= 0.0 else -1.0) * persist
        level_raw[i] = persist
    rgps_z = rolling_zscore(signed, look)
    rgps_level = rolling_mean(level_raw, look)
    return rgps_z, rgps_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-gap persist: sign(sum Δc) × mean same-sign run of (range − window median), divided by look.
  - Arm |rgps_z|≥Z_HI ∧ level≥RGPS_FLOOR → Clear/Fail/Both.
  - Gap is versus the window median. Distinct from signed-range persistence Δrange runs.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RGPS_FLOOR = 0.48  # mean tick-range lead floor",
    "RGPS_FLOOR = 0.48  # mean range-gap persist floor; lock after probe",
)
s = s.replace(
    '"""Tick-range-lead Clear/Fail."""',
    '"""Range-gap-persist Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_gap_persist_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_gap_persist_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_gap_persist_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rgps files")
print("preserved", preserve)
