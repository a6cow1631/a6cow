"""Generate close-path-extreme-timing-htf from tick-volume-gini-htf.

Close-path extreme timing: sign(window close displacement) × fraction of the
look window elapsed before the close reaches its extreme in that direction.
Uses the close path only. Not a location inside a bar and not prior-bar geometry.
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
    ("compute_tvgini_z_level", "compute_cpet_z_level"),
    (
        "assert_tick_volume_gini_htf_geometry",
        "assert_close_path_extreme_timing_htf_geometry",
    ),
    (
        "register_tick_volume_gini_htf_runners",
        "register_close_path_extreme_timing_htf_runners",
    ),
    ("strat_tick_volume_gini_htf", "strat_close_path_extreme_timing_htf"),
    ("is_tvgini_arm", "is_cpet_arm"),
    ("tick_volume_gini_htf", "close_path_extreme_timing_htf"),
    ("tick-volume-gini-htf", "close-path-extreme-timing-htf"),
    ("tick-volume-gini", "close-path-extreme-timing"),
    ("Tick-Volume-Gini", "Close-Path-Extreme-Timing"),
    ("@@XXTVGINIHTF@@", "CPETHTF"),
    ("TvginiFail", "CpetFail"),
    ("TvginiClear", "CpetClear"),
    ("Tvgini@@XXBTH@@", "Cpet@@XXBTH@@"),
    ("TvginiMin", "CpetMin"),
    ("Tvgini", "Cpet"),
    ("tvgini_z", "cpet_z"),
    ("tvgini_level", "cpet_level"),
    ("tvgini_floor", "cpet_floor"),
    ("TVGINI_FLOOR", "CPET_FLOOR"),
    ("TVGINI_MIN", "CPET_MIN"),
    ("tvgini_min", "cpet_min"),
    ("TVGINI_EPS", "CPET_EPS"),
    ("tvgini_eps", "cpet_eps"),
    ("TF_TVGINIS", "TF_CPETS"),
    ("_TVGINIS", "_CPETS"),
    ("TVGINIS", "CPETS"),
    ("TVGINI", "CPET"),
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
    'NEXT_FAMILY = "close-path-giveback-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-displacement-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-path-giveback-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-displacement-share-htf",
    "  - Next shortest non-paused mechanism = close-path-giveback-htf",
)
if "TICK_VOLUME_GINI_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_GINI_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

s = re.sub(
    r"def _gini\(vals: np\.ndarray\) -> float:.*?return float\(\(2\.0 \* np\.sum\(idx \* x\) / \(n \* total\)\) - \(n \+ 1\.0\) / n\)\n\n\n",
    "",
    s,
    count=1,
    flags=re.S,
)

old = re.search(
    r"def compute_cpet_z_level\(.*?\n    return cpet_z, cpet_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cpet_z_level(
    bars: np.ndarray,
    look: int,
    cpet_eps: float = CPET_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-path extreme timing: sign(window close displacement) × fraction
    of the look window elapsed before the close extreme in that direction.

    cpet_z=z(signed timing); level=mean(timing).
    Close-path timing. Not a location inside a bar.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    span = max(int(look) - 1, 1)
    for i in range(look - 1, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        best = start
        best_k = 0
        used = 0
        for k, j in enumerate(range(j0, i + 1)):
            px = close[j]
            if not np.isfinite(px):
                continue
            used += 1
            if side > 0.0:
                if px > best + float(cpet_eps) or used == 1:
                    best = float(px)
                    best_k = k
            else:
                if px < best - float(cpet_eps) or used == 1:
                    best = float(px)
                    best_k = k
        if used <= 0:
            continue
        frac = float(best_k) / float(span)
        if frac < 0.0:
            frac = 0.0
        if frac > 1.0:
            frac = 1.0
        signed[i] = side * frac
        level_raw[i] = frac
    cpet_z = rolling_zscore(signed, look)
    cpet_level = rolling_mean(level_raw, look)
    return cpet_z, cpet_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-path extreme timing: sign(window close displacement) × fraction of
    the look window elapsed before the close reaches its extreme in that direction.
  - Arm |cpet_z|≥Z_HI ∧ level≥CPET_FLOOR → Clear/Fail/Both.
  - Close-path timing. Not a location inside a bar and not prior-bar geometry.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CPET_FLOOR = 0.28  # mean tick-volume-gini floor",
    "CPET_FLOOR = 0.28  # mean close-path-extreme-timing floor; lock after probe",
)
s = s.replace(
    '"""Tick-volume-gini Clear/Fail."""',
    '"""Close-path-extreme-timing Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_path_extreme_timing_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_path_extreme_timing_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_path_extreme_timing_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cpet files")
print("preserved", preserve)
