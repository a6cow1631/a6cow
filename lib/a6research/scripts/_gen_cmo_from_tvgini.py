"""Generate close-mid-occupancy-htf from tick-volume-gini-htf.

Close-mid occupancy: sign(sum Δc) × fraction of window bars whose close sits
on the same side of that bar's own midpoint as the window net displacement.
Bar-local occupancy, not path hold versus the window-start close.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_gini_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_gini_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_gini_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvgini_z_level|is_tvgini_arm|tvgini_.*|TVGINI_.*|TVGINIS|TF_TVGINIS|_TVGINIS.*|TVGINIHTF|THICK_EDGE_TVGINIHTF.*|Tvgini.*|_gini)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Gg][Ii][Nn][Ii][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVGINI" in tok or "tvgini" in tok or "Tvgini" in tok:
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
    "TVGINIHTF": "@@XXTVGINIHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvgini_z_level", "compute_cmo_z_level"),
    (
        "assert_tick_volume_gini_htf_geometry",
        "assert_close_mid_occupancy_htf_geometry",
    ),
    (
        "register_tick_volume_gini_htf_runners",
        "register_close_mid_occupancy_htf_runners",
    ),
    ("strat_tick_volume_gini_htf", "strat_close_mid_occupancy_htf"),
    ("is_tvgini_arm", "is_cmo_arm"),
    ("tick_volume_gini_htf", "close_mid_occupancy_htf"),
    ("tick-volume-gini-htf", "close-mid-occupancy-htf"),
    ("tick-volume-gini", "close-mid-occupancy"),
    ("Tick-Volume-Gini", "Close-Mid-Occupancy"),
    ("@@XXTVGINIHTF@@", "CMOHTF"),
    ("TvginiFail", "CmoFail"),
    ("TvginiClear", "CmoClear"),
    ("Tvgini@@XXBTH@@", "Cmo@@XXBTH@@"),
    ("TvginiMin", "CmoMin"),
    ("Tvgini", "Cmo"),
    ("tvgini_z", "cmo_z"),
    ("tvgini_level", "cmo_level"),
    ("tvgini_floor", "cmo_floor"),
    ("TVGINI_FLOOR", "CMO_FLOOR"),
    ("TVGINI_MIN", "CMO_MIN"),
    ("tvgini_min", "cmo_min"),
    ("TVGINI_EPS", "CMO_EPS"),
    ("tvgini_eps", "cmo_eps"),
    ("TF_TVGINIS", "TF_CMOS"),
    ("_TVGINIS", "_CMOS"),
    ("TVGINIS", "CMOS"),
    ("TVGINI", "CMO"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVGINIHTF":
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
    'NEXT_FAMILY = "close-displacement-share-htf"',
    'NEXT_FAMILY = "tick-close-divergence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-displacement-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-close-divergence-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-displacement-share-htf",
    "  - Next shortest non-paused mechanism = tick-close-divergence-htf",
)
if "TICK_VOLUME_GINI_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_GINI_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

# Drop leftover Gini helper if the rename left it.
s = re.sub(
    r"def _gini\(vals: np\.ndarray\) -> float:.*?return float\(\(2\.0 \* np\.sum\(idx \* x\) / \(n \* total\)\) - \(n \+ 1\.0\) / n\)\n\n\n",
    "",
    s,
    count=1,
    flags=re.S,
)

old = re.search(
    r"def compute_cmo_z_level\(.*?\n    return cmo_z, cmo_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cmo_z_level(
    bars: np.ndarray,
    look: int,
    cmo_eps: float = CMO_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-mid occupancy: sign(sum Δc) × fraction of bars whose close
    sits on the same side of that bar's own midpoint as the window net.

    cmo_z=z(signed occupancy); level=mean(occupancy).
    Bar-local occupancy. Distinct from path hold versus window-start close.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        net = float(np.nansum(ret[j0 : i + 1]))
        if not np.isfinite(net):
            continue
        side = 1.0 if net >= 0.0 else -1.0
        hits = 0
        used = 0
        for j in range(j0, i + 1):
            if not (np.isfinite(close[j]) and np.isfinite(mid[j])):
                continue
            used += 1
            disp = float(close[j] - mid[j])
            if abs(disp) <= float(cmo_eps):
                hits += 1
            elif (disp > 0.0 and side > 0.0) or (disp < 0.0 and side < 0.0):
                hits += 1
        if used <= 0:
            continue
        frac = hits / float(used)
        signed[i] = side * frac
        level_raw[i] = frac
    cmo_z = rolling_zscore(signed, look)
    cmo_level = rolling_mean(level_raw, look)
    return cmo_z, cmo_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-mid occupancy: sign(sum Δc) × fraction of window bars whose close
    sits on the same side of that bar's own midpoint as the window net.
  - Arm |cmo_z|≥Z_HI ∧ level≥CMO_FLOOR → Clear/Fail/Both.
  - Bar-local occupancy. Distinct from path hold versus window-start close.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CMO_FLOOR = 0.28  # mean tick-volume-gini floor",
    "CMO_FLOOR = 0.28  # mean close-mid-occupancy floor; lock after probe",
)
s = s.replace(
    '"""Tick-volume-gini Clear/Fail."""',
    '"""Close-mid-occupancy Clear/Fail."""',
)

# Geometry fixture: offset close from each bar midpoint so occupancy is not pinned.
s = s.replace(
    'bars["open"] = close - 0.01 - 0.02 * np.sin(np.arange(n) * 0.21)\n'
    '    bars["high"] = high\n'
    '    bars["low"] = low\n'
    '    bars["close"] = close\n'
    '    bars["high"] = close + 0.05 + 0.03 * np.sin(np.arange(n) * 0.35)\n'
    '    bars["low"] = close - 0.05 - 0.03 * np.sin(np.arange(n) * 0.35)',
    'bars["open"] = close - 0.01 - 0.02 * np.sin(np.arange(n) * 0.21)\n'
    '    bars["close"] = close\n'
    '    bars["high"] = close + 0.02 + 0.04 * (np.sin(np.arange(n) * 0.35) > 0)\n'
    '    bars["low"] = close - 0.08 - 0.02 * (np.sin(np.arange(n) * 0.35) <= 0)',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_mid_occupancy_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_mid_occupancy_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_mid_occupancy_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cmo files")
print("preserved", preserve)
