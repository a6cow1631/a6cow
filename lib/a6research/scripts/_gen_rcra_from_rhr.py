"""Generate range-close-race-htf from range-high-race-htf.

Range-close race: sign(sum Δc)×mean(|(rng/mean(rng))−((close−low)/rng)|).
≠ RHR because (close−low)/rng = 1−(high−close)/rng and |a−(1−b)| ≠ |a−b|.
≠ RCC corr; ≠ CLR close−low vs tick; ≠ RLR lower-wick race.
Token RCRAHTF: RCRHTF is range-compression-release.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_high_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_high_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_high_race_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
    "AUSCRORR_REGIME_PRESCREEN_FAIL",
    "CRHRS_RANK_HTF",
    "CRHRS_BETA_PASS_BELOW",
    "CRHRS_VOL_EXHAUSTED",
    "CRHRS_CORR_EXHAUSTED",
    "CRHRS_DISPERSION_EXHAUSTED",
    "CRHRS_RANK_EXHAUSTED",
]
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
    "RHRHTF": "@@XXRHRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rhr_z_level", "compute_rcra_z_level"),
    (
        "assert_range_high_race_htf_geometry",
        "assert_range_close_race_htf_geometry",
    ),
    (
        "register_range_high_race_htf_runners",
        "register_range_close_race_htf_runners",
    ),
    (
        "strat_range_high_race_htf",
        "strat_range_close_race_htf",
    ),
    ("is_rhr_arm", "is_rcra_arm"),
    ("range_high_race_htf", "range_close_race_htf"),
    ("range-high-race-htf", "range-close-race-htf"),
    ("range-high-race", "range-close-race"),
    ("Range-High-Race", "Range-Close-Race"),
    ("@@XXRHRHTF@@", "RCRAHTF"),
    ("RhrFail", "RcraFail"),
    ("RhrClear", "RcraClear"),
    ("Rhr@@XXBTH@@", "Rcra@@XXBTH@@"),
    ("RhrMin", "RcraMin"),
    ("Rhr", "Rcra"),
    ("rhr_z", "rcra_z"),
    ("rhr_level", "rcra_level"),
    ("rhr_floor", "rcra_floor"),
    ("RHR_FLOOR", "RCRA_FLOOR"),
    ("RHR_MIN", "RCRA_MIN"),
    ("rhr_min", "rcra_min"),
    ("RHR_EPS", "RCRA_EPS"),
    ("rhr_eps", "rcra_eps"),
    ("TF_RHRS", "TF_RCRAS"),
    ("_RHRS", "_RCRAS"),
    ("RHRS", "RCRAS"),
    ("RHR", "RCRA"),
    ("SYMBRHR", "SYMBRCRA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RHRHTF":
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
    'NEXT_FAMILY = "range-upper-coherence-htf"',
    'NEXT_FAMILY = "range-tick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-upper-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-tick-coherence-htf"',
)
if "RANGE_LOWER_SKEW_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_LOWER_SKEW_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_rcra_z_level\(.*?\n    return rcra_z, rcra_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rcra_z_level(
    bars: np.ndarray,
    look: int,
    rcra_eps: float = RCRA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-close race: sign(sum Δc)×mean(|(rng/mean(rng))−((close−low)/rng)|).

    rcra_z=z(signed_race); level=mean(abs(race)).
    ≠ RHR high-close race; ≠ RCC close-share corr; ≠ CLR close−low vs tick.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    lower_leave = close - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rg = rng[j0 : i + 1]
        ll = lower_leave[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(rg)
            & np.isfinite(ll)
            & np.isfinite(d)
            & (rg > float(rcra_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_rg = float(np.mean(rg[m]))
        if mean_rg <= float(rcra_eps):
            continue
        race_vals = np.abs((rg[m] / mean_rg) - (ll[m] / rg[m]))
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(rcra_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    rcra_z = rolling_zscore(signed_race, look)
    rcra_level = rolling_mean(abs_race, look)
    return rcra_z, rcra_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-close race: sign(sum Δc)×mean(|(rng/mean(rng))−((close−low)/rng)|).
  - Arm |rcra_z|≥Z_HI ∧ level≥RCRA_FLOOR → Clear/Fail/Both.
  - ≠ RHR high-close race; ≠ RCC close-share corr; ≠ CLR close−low vs tick.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RCRA_FLOOR = 0.58  # mean |(rng/mean(rng))−((high−close)/rng)| race floor; p50≈0.586",
    "RCRA_FLOOR = 0.58  # mean |(rng/mean(rng))−((close−low)/rng)| race floor; lock after probe",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_close_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_close_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_close_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rcra files")
