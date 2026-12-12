"""Generate close-move-volume-share-htf from close-path-extreme-timing-htf.

Close-move volume share: sign(window close displacement) × share of the
window absolute close-step path that sits on bars at or above the window
median tick volume. Not a location inside a bar, not extreme timing,
not tick-volume Gini, and not |net|/path.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_path_extreme_timing_htf_strats_v1.py",
    ROOT / "lib/a6research/close_path_extreme_timing_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_path_extreme_timing_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_cpet_z_level|is_cpet_arm|cpet_.*|CPET_.*|CPETS|TF_CPETS|_CPETS.*|CPETHTF|THICK_EDGE_CPETHTF.*|Cpet.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Pp][Ee][Tt][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CPET" in tok or "cpet" in tok or "Cpet" in tok:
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
    "CPETHTF": "@@XXCPETHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cpet_z_level", "compute_cmvs_z_level"),
    (
        "assert_close_path_extreme_timing_htf_geometry",
        "assert_close_move_volume_share_htf_geometry",
    ),
    (
        "register_close_path_extreme_timing_htf_runners",
        "register_close_move_volume_share_htf_runners",
    ),
    ("strat_close_path_extreme_timing_htf", "strat_close_move_volume_share_htf"),
    ("is_cpet_arm", "is_cmvs_arm"),
    ("close_path_extreme_timing_htf", "close_move_volume_share_htf"),
    ("close-path-extreme-timing-htf", "close-move-volume-share-htf"),
    ("close-path-extreme-timing", "close-move-volume-share"),
    ("Close-Path-Extreme-Timing", "Close-Move-Volume-Share"),
    ("@@XXCPETHTF@@", "CMVSHTF"),
    ("CpetFail", "CmvsFail"),
    ("CpetClear", "CmvsClear"),
    ("Cpet@@XXBTH@@", "Cmvs@@XXBTH@@"),
    ("CpetMin", "CmvsMin"),
    ("Cpet", "Cmvs"),
    ("cpet_z", "cmvs_z"),
    ("cpet_level", "cmvs_level"),
    ("cpet_floor", "cmvs_floor"),
    ("CPET_FLOOR", "CMVS_FLOOR"),
    ("CPET_MIN", "CMVS_MIN"),
    ("cpet_min", "cmvs_min"),
    ("CPET_EPS", "CMVS_EPS"),
    ("cpet_eps", "cmvs_eps"),
    ("TF_CPETS", "TF_CMVSS"),
    ("_CPETS", "_CMVSS"),
    ("CPETS", "CMVSS"),
    ("CPET", "CMVS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CPETHTF":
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
    'NEXT_FAMILY = "close-path-giveback-htf"',
    'NEXT_FAMILY = "close-step-cluster-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-path-giveback-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-cluster-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-path-giveback-htf",
    "  - Next shortest non-paused mechanism = close-step-cluster-htf",
)
if "CLOSE_PATH_EXTREME_TIMING_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_PATH_EXTREME_TIMING_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_cmvs_z_level\(.*?\n    return cmvs_z, cmvs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cmvs_z_level(
    bars: np.ndarray,
    look: int,
    cmvs_eps: float = CMVS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-move volume share: sign(window close displacement) × share of
    the absolute close-step path on bars at or above the window median tick volume.

    cmvs_z=z(signed share); level=mean(share).
    Not a location inside a bar. Not extreme timing. Not tick-volume Gini.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        vols = []
        steps = []
        for j in range(j0 + 1, i + 1):
            a = close[j - 1]
            b = close[j]
            vol = tv[j]
            if not (np.isfinite(a) and np.isfinite(b) and np.isfinite(vol)):
                continue
            vols.append(float(vol))
            steps.append(abs(float(b - a)))
        if not steps:
            continue
        med = float(np.median(np.asarray(vols, dtype=np.float64)))
        path = float(np.sum(steps))
        if path <= float(cmvs_eps):
            continue
        hi = 0.0
        for step, vol in zip(steps, vols):
            if vol + float(cmvs_eps) >= med:
                hi += step
        frac = hi / path
        if frac < 0.0:
            frac = 0.0
        if frac > 1.0:
            frac = 1.0
        signed[i] = side * frac
        level_raw[i] = frac
    cmvs_z = rolling_zscore(signed, look)
    cmvs_level = rolling_mean(level_raw, look)
    return cmvs_z, cmvs_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-move volume share: sign(window close displacement) × share of the
    absolute close-step path on bars at or above the window median tick volume.
  - Arm |cmvs_z|≥Z_HI ∧ level≥CMVS_FLOOR → Clear/Fail/Both.
  - Path share on the high-volume half. Not a location inside a bar.
    Not extreme timing. Not tick-volume Gini. Not |net|/path.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CMVS_FLOOR = 0.75  # mean close-path-extreme-timing floor; near median ~0.74",
    "CMVS_FLOOR = 0.50  # mean close-move-volume-share floor; lock after probe",
)
s = s.replace(
    '"""Close-path-extreme-timing Clear/Fail."""',
    '"""Close-move-volume-share Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_move_volume_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_move_volume_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_move_volume_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cmvs files")
print("preserved", preserve)
