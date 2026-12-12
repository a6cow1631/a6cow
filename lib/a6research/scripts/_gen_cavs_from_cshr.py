"""Generate close-aligned-volume-share-htf from close-step-shrink-share-htf.

Close-aligned volume share: sign(window close displacement) × share of
window tick volume on bars whose close step has the same sign as that
window displacement. Not a shrink or grow share of step size, not a
high-volume split of the close-step path, and not a location inside a bar.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_step_shrink_share_htf_strats_v1.py",
    ROOT / "lib/a6research/close_step_shrink_share_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_step_shrink_share_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_cshr_z_level|is_cshr_arm|cshr_.*|CSHR_.*|CSHRS|TF_CSHRS|_CSHRS.*|CSHRHTF|THICK_EDGE_CSHRHTF.*|Cshr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Ss][Hh][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CSHR" in tok or "cshr" in tok or "Cshr" in tok:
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
    "CSHRHTF": "@@XXCSHRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cshr_z_level", "compute_cavs_z_level"),
    (
        "assert_close_step_shrink_share_htf_geometry",
        "assert_close_aligned_volume_share_htf_geometry",
    ),
    (
        "register_close_step_shrink_share_htf_runners",
        "register_close_aligned_volume_share_htf_runners",
    ),
    ("strat_close_step_shrink_share_htf", "strat_close_aligned_volume_share_htf"),
    ("is_cshr_arm", "is_cavs_arm"),
    ("close_step_shrink_share_htf", "close_aligned_volume_share_htf"),
    ("close-step-shrink-share-htf", "close-aligned-volume-share-htf"),
    ("close-step-shrink-share", "close-aligned-volume-share"),
    ("Close-Step-Shrink-Share", "Close-Aligned-Volume-Share"),
    ("@@XXCSHRHTF@@", "CAVSHTF"),
    ("CshrFail", "CavsFail"),
    ("CshrClear", "CavsClear"),
    ("Cshr@@XXBTH@@", "Cavs@@XXBTH@@"),
    ("CshrMin", "CavsMin"),
    ("Cshr", "Cavs"),
    ("cshr_z", "cavs_z"),
    ("cshr_level", "cavs_level"),
    ("cshr_floor", "cavs_floor"),
    ("CSHR_FLOOR", "CAVS_FLOOR"),
    ("CSHR_MIN", "CAVS_MIN"),
    ("cshr_min", "cavs_min"),
    ("CSHR_EPS", "CAVS_EPS"),
    ("cshr_eps", "cavs_eps"),
    ("TF_CSHRS", "TF_CAVSS"),
    ("_CSHRS", "_CAVSS"),
    ("CSHRS", "CAVSS"),
    ("CSHR", "CAVS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CSHRHTF":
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
    'NEXT_FAMILY = "close-step-expand-share-htf"',
    'NEXT_FAMILY = "close-volume-lag-share-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-expand-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-volume-lag-share-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-step-expand-share-htf",
    "  - Next shortest non-paused mechanism = close-volume-lag-share-htf",
)
if "CLOSE_STEP_SHRINK_SHARE_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_STEP_SHRINK_SHARE_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_cavs_z_level\(.*?\n    return cavs_z, cavs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cavs_z_level(
    bars: np.ndarray,
    look: int,
    cavs_eps: float = CAVS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-aligned volume share: sign(window close displacement) × share of
    window tick volume on bars whose close step matches that displacement sign.

    cavs_z=z(signed share); level=mean(share).
    Not a step-size shrink share. Not a high-volume path split.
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
        aligned = 0.0
        total = 0.0
        for j in range(j0 + 1, i + 1):
            a = close[j - 1]
            b = close[j]
            vol = tv[j]
            if not (np.isfinite(a) and np.isfinite(b) and np.isfinite(vol)):
                continue
            if vol < 0.0:
                continue
            total += float(vol)
            step = float(b - a)
            if side * step > float(cavs_eps):
                aligned += float(vol)
        if total <= float(cavs_eps):
            continue
        frac = aligned / total
        if frac < 0.0:
            frac = 0.0
        if frac > 1.0:
            frac = 1.0
        signed[i] = side * frac
        level_raw[i] = frac
    cavs_z = rolling_zscore(signed, look)
    cavs_level = rolling_mean(level_raw, look)
    return cavs_z, cavs_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-aligned volume share: sign(window close displacement) × share of
    window tick volume on bars whose close step matches that displacement sign.
  - Arm |cavs_z|≥Z_HI ∧ level≥CAVS_FLOOR → Clear/Fail/Both.
  - Volume share on direction-aligned close steps. Not a shrink or grow share
    of consecutive step size. Not a high-volume split of the close-step path.
    Not a location inside a bar.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CAVS_FLOOR = 0.50  # mean close-step-shrink-share floor; near median ~0.50",
    "CAVS_FLOOR = 0.50  # mean close-aligned-volume-share floor; lock after probe",
)
s = s.replace(
    '"""Close-step-shrink-share Clear/Fail."""',
    '"""Close-aligned-volume-share Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_aligned_volume_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_aligned_volume_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_aligned_volume_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cavs files")
print("preserved", preserve)
