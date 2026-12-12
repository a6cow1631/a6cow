"""Generate close-step-volume-rise-fall-htf from close-step-range-rank-spread-htf.

Close-step volume rise fall: sign(window close displacement) × fraction of
consecutive look-window pairs where tick volume rises and the absolute
close-to-close step falls. Not peak lag, not shrink share alone, not
close-volume step-sign agreement, and not range-rank spread.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_step_range_rank_spread_htf_strats_v1.py",
    ROOT / "lib/a6research/close_step_range_rank_spread_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_step_range_rank_spread_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_csrrs_z_level|is_csrrs_arm|csrrs_.*|CSRRS_.*|CSRRSS|TF_CSRRSS|_CSRRSS.*|CSRRSHTF|THICK_EDGE_CSRRSHTF.*|Csrrs.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Ss][Rr][Rr][Ss][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CSRRS" in tok or "csrrs" in tok or "Csrrs" in tok:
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
    "CSRRSHTF": "@@XXCSRRSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_csrrs_z_level", "compute_csvrf_z_level"),
    (
        "assert_close_step_range_rank_spread_htf_geometry",
        "assert_close_step_volume_rise_fall_htf_geometry",
    ),
    (
        "register_close_step_range_rank_spread_htf_runners",
        "register_close_step_volume_rise_fall_htf_runners",
    ),
    ("strat_close_step_range_rank_spread_htf", "strat_close_step_volume_rise_fall_htf"),
    ("is_csrrs_arm", "is_csvrf_arm"),
    ("close_step_range_rank_spread_htf", "close_step_volume_rise_fall_htf"),
    ("close-step-range-rank-spread-htf", "close-step-volume-rise-fall-htf"),
    ("close-step-range-rank-spread", "close-step-volume-rise-fall"),
    ("Close-Step-Range-Rank-Spread", "Close-Step-Volume-Rise-Fall"),
    ("@@XXCSRRSHTF@@", "CSVRFHTF"),
    ("CsrrsFail", "CsvrfFail"),
    ("CsrrsClear", "CsvrfClear"),
    ("Csrrs@@XXBTH@@", "Csvrf@@XXBTH@@"),
    ("CsrrsMin", "CsvrfMin"),
    ("Csrrs", "Csvrf"),
    ("csrrs_z", "csvrf_z"),
    ("csrrs_level", "csvrf_level"),
    ("csrrs_floor", "csvrf_floor"),
    ("CSRRS_FLOOR", "CSVRF_FLOOR"),
    ("CSRRS_MIN", "CSVRF_MIN"),
    ("csrrs_min", "csvrf_min"),
    ("CSRRS_EPS", "CSVRF_EPS"),
    ("csrrs_eps", "csvrf_eps"),
    ("TF_CSRRSS", "TF_CSVRF"),
    ("_CSRRSS", "_CSVRF"),
    ("CSRRSS", "CSVRF"),
    ("CSRRS", "CSVRF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CSRRSHTF":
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
    'NEXT_FAMILY = "tick-volume-latest-rank-htf"',
    'NEXT_FAMILY = "close-step-volume-median-disagree-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-latest-rank-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-volume-median-disagree-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = tick-volume-latest-rank-htf",
    "  - Next shortest non-paused mechanism = close-step-volume-median-disagree-htf",
)
if "CLOSE_STEP_RANGE_RANK_SPREAD_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_STEP_RANGE_RANK_SPREAD_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_csvrf_z_level\(.*?\n    return csvrf_z, csvrf_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_csvrf_z_level(
    bars: np.ndarray,
    look: int,
    csvrf_eps: float = CSVRF_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-step volume rise fall: sign(window close displacement) ×
    fraction of consecutive look-window pairs where tick volume rises
    and the absolute close-to-close step falls.

    csvrf_z=z(signed share); level=mean(share).
    Not shrink share alone. Not peak lag.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        steps = []
        vols = []
        ok = True
        for j in range(j0 + 1, i + 1):
            c0 = close[j - 1]
            c1 = close[j]
            vj = vol[j]
            if not (np.isfinite(c0) and np.isfinite(c1) and np.isfinite(vj)):
                ok = False
                break
            steps.append(abs(float(c1 - c0)))
            vols.append(float(vj))
        if (not ok) or len(steps) < 3:
            continue
        step_arr = np.asarray(steps, dtype=np.float64)
        vol_arr = np.asarray(vols, dtype=np.float64)
        if float(np.max(step_arr)) <= float(csvrf_eps):
            continue
        if float(np.max(vol_arr)) <= float(csvrf_eps):
            continue
        dvol = np.diff(vol_arr)
        dstep = np.diff(step_arr)
        if len(dvol) < 1 or len(dvol) != len(dstep):
            continue
        share = float(np.mean((dvol > 0.0) & (dstep < 0.0)))
        if not np.isfinite(share):
            continue
        if share < 0.0:
            share = 0.0
        if share > 1.0:
            share = 1.0
        signed[i] = side * share
        level_raw[i] = share
    csvrf_z = rolling_zscore(signed, look)
    csvrf_level = rolling_mean(level_raw, look)
    return csvrf_z, csvrf_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-step volume rise fall: sign(window close displacement) × fraction of
    consecutive look-window pairs where tick volume rises and the absolute
    close-to-close step falls.
  - Arm |csvrf_z|≥Z_HI ∧ level≥CSVRF_FLOOR → Clear/Fail/Both.
  - Joint change share. Not peak lag. Not volume-peak spacing. Not rank gap.
    Not shrink share alone. Not close-volume step-sign agreement.
    Not return autocorrelation at any lag.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CSVRF_FLOOR = 0.18  # mean close-step-range-rank-spread floor; near median ~0.18",
    "CSVRF_FLOOR = 0.18  # mean close-step-volume-rise-fall floor; near median ~0.18",
)
s = s.replace(
    '"""Close-step-range-rank-spread Clear/Fail."""',
    '"""Close-step-volume-rise-fall Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_step_volume_rise_fall_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_step_volume_rise_fall_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_step_volume_rise_fall_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote csvrf files")
print("preserved", preserve)
