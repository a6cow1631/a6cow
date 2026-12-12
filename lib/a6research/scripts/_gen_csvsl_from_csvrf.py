"""Generate close-step-volume-step-lead-htf from close-step-volume-rise-fall-htf.

Close-step volume-step lead: sign(window close displacement) × fraction of
look-window triples where the prior tick-volume change sign matches the next
absolute close-step change sign. Not contemporaneous volume rise and step fall.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_step_volume_rise_fall_htf_strats_v1.py",
    ROOT / "lib/a6research/close_step_volume_rise_fall_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_step_volume_rise_fall_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_csvrf_z_level|is_csvrf_arm|csvrf_.*|CSVRF_.*|CSVRF|TF_CSVRF|_CSVRF.*|CSVRFHTF|THICK_EDGE_CSVRFHTF.*|Csvrf.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Ss][Vv][Rr][Ff][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CSVRF" in tok or "csvrf" in tok or "Csvrf" in tok:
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
    "CSVRFHTF": "@@XXCSVRFHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_csvrf_z_level", "compute_csvsl_z_level"),
    (
        "assert_close_step_volume_rise_fall_htf_geometry",
        "assert_close_step_volume_step_lead_htf_geometry",
    ),
    (
        "register_close_step_volume_rise_fall_htf_runners",
        "register_close_step_volume_step_lead_htf_runners",
    ),
    ("strat_close_step_volume_rise_fall_htf", "strat_close_step_volume_step_lead_htf"),
    ("is_csvrf_arm", "is_csvsl_arm"),
    ("close_step_volume_rise_fall_htf", "close_step_volume_step_lead_htf"),
    ("close-step-volume-rise-fall-htf", "close-step-volume-step-lead-htf"),
    ("close-step-volume-rise-fall", "close-step-volume-step-lead"),
    ("Close-Step-Volume-Rise-Fall", "Close-Step-Volume-Step-Lead"),
    ("@@XXCSVRFHTF@@", "CSVSLHTF"),
    ("CsvrfFail", "CsvslFail"),
    ("CsvrfClear", "CsvslClear"),
    ("Csvrf@@XXBTH@@", "Csvsl@@XXBTH@@"),
    ("CsvrfMin", "CsvslMin"),
    ("Csvrf", "Csvsl"),
    ("csvrf_z", "csvsl_z"),
    ("csvrf_level", "csvsl_level"),
    ("csvrf_floor", "csvsl_floor"),
    ("CSVRF_FLOOR", "CSVSL_FLOOR"),
    ("CSVRF_MIN", "CSVSL_MIN"),
    ("csvrf_min", "csvsl_min"),
    ("CSVRF_EPS", "CSVSL_EPS"),
    ("csvrf_eps", "csvsl_eps"),
    ("TF_CSVRF", "TF_CSVSL"),
    ("_CSVRF", "_CSVSL"),
    ("CSVRF", "CSVSL"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CSVRFHTF":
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
    'NEXT_FAMILY = "close-step-volume-median-disagree-htf"',
    'NEXT_FAMILY = "close-up-down-volume-contrast-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-volume-median-disagree-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-up-down-volume-contrast-htf"',
)
if "CLOSE_STEP_VOLUME_RISE_FALL_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_STEP_VOLUME_RISE_FALL_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_csvsl_z_level\(.*?\n    return csvsl_z, csvsl_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_csvsl_z_level(
    bars: np.ndarray,
    look: int,
    csvsl_eps: float = CSVSL_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-step volume-step lead: sign(window close displacement) ×
    fraction of look-window triples where the prior tick-volume change
    sign matches the next absolute close-step change sign.

    csvsl_z=z(signed lead); level=mean(lead fraction).
    Not contemporaneous volume rise and step fall.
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
        if (not ok) or len(steps) < 4:
            continue
        step_arr = np.asarray(steps, dtype=np.float64)
        vol_arr = np.asarray(vols, dtype=np.float64)
        if float(np.max(step_arr)) <= float(csvsl_eps):
            continue
        if float(np.max(vol_arr)) <= float(csvsl_eps):
            continue
        dvol = np.diff(vol_arr)
        dstep = np.diff(step_arr)
        if len(dvol) < 2 or len(dvol) != len(dstep):
            continue
        prior = np.sign(dvol[:-1])
        nxt = np.sign(dstep[1:])
        mask = (prior != 0.0) & (nxt != 0.0)
        if int(np.sum(mask)) < 3:
            continue
        share = float(np.mean(prior[mask] == nxt[mask]))
        if not np.isfinite(share):
            continue
        if share < 0.0:
            share = 0.0
        if share > 1.0:
            share = 1.0
        signed[i] = side * share
        level_raw[i] = share
    csvsl_z = rolling_zscore(signed, look)
    csvsl_level = rolling_mean(level_raw, look)
    return csvsl_z, csvsl_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-step volume-step lead: sign(window close displacement) × fraction of
    look-window triples where the prior tick-volume change sign matches the next
    absolute close-step change sign.
  - Arm |csvsl_z|≥Z_HI ∧ level≥CSVSL_FLOOR → Clear/Fail/Both.
  - Lagged sign agreement. Not contemporaneous volume rise and step fall.
    Not peak lag. Not a median or high-volume split of close-step share.
    Not range-rank spread. Not return autocorrelation at any lag.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CSVSL_FLOOR = 0.18  # mean close-step-volume-step-lead floor; near median ~0.18",
    "CSVSL_FLOOR = 0.48  # mean close-step-volume-step-lead floor; near median ~0.48",
)
s = s.replace(
    '"""Close-step-volume-rise-fall Clear/Fail."""',
    '"""Close-step-volume-step-lead Clear/Fail."""',
)
s = s.replace(
    "if not is_csvsl_arm(2.0, 0.95, 1.5, 0.18):",
    "if not is_csvsl_arm(2.0, 0.95, 1.5, 0.48):",
)
s = s.replace(
    "if is_csvsl_arm(2.0, 0.01, 1.5, 0.18):",
    "if is_csvsl_arm(2.0, 0.20, 1.5, 0.48):",
)
s = s.replace(
    "if abs(CSVSL_FLOOR - 0.18) > 1e-12:",
    "if abs(CSVSL_FLOOR - 0.48) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("csvrf_floor must stay locked at 0.18")',
    'raise RuntimeError("csvsl_floor must stay locked at 0.48")',
)
s = s.replace(
    'raise RuntimeError("csvsl_floor must stay locked at 0.18")',
    'raise RuntimeError("csvsl_floor must stay locked at 0.48")',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_step_volume_step_lead_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_step_volume_step_lead_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_step_volume_step_lead_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote csvsl files")
print("preserved", preserve)
