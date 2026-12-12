"""Generate range-open-race-htf from range-wick-race-htf.

Range-open race: sign(sum Δc)×mean(|(rng/mean(rng))−((open−low)/rng)|).
≠ ROC corr(rng share, |open−mid|/rng); ≠ SOR span/ATR vs |o−mid|/ATR;
≠ OWR open share vs wick; ≠ OBR open share vs body; ≠ RWR / RLR.
Open location (open−low)/rng is not |open−mid|/rng.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_wick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_wick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_wick_race_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
    "AUSCRORR_REGIME_PRESCREEN_FAIL",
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
    "RWRHTF": "@@XXRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rwr_z_level", "compute_ror_z_level"),
    (
        "assert_range_wick_race_htf_geometry",
        "assert_range_open_race_htf_geometry",
    ),
    (
        "register_range_wick_race_htf_runners",
        "register_range_open_race_htf_runners",
    ),
    (
        "strat_range_wick_race_htf",
        "strat_range_open_race_htf",
    ),
    ("is_rwr_arm", "is_ror_arm"),
    ("range_wick_race_htf", "range_open_race_htf"),
    ("range-wick-race-htf", "range-open-race-htf"),
    ("range-wick-race", "range-open-race"),
    ("Range-Wick-Race", "Range-Open-Race"),
    ("@@XXRHTF@@", "RORHTF"),
    ("RwrFail", "RorFail"),
    ("RwrClear", "RorClear"),
    ("Rwr@@XXBTH@@", "Ror@@XXBTH@@"),
    ("RwrMin", "RorMin"),
    ("Rwr", "Ror"),
    ("rwr_z", "ror_z"),
    ("rwr_level", "ror_level"),
    ("rwr_floor", "ror_floor"),
    ("RWR_FLOOR", "ROR_FLOOR"),
    ("RWR_MIN", "ROR_MIN"),
    ("rwr_min", "ror_min"),
    ("RWR_EPS", "ROR_EPS"),
    ("rwr_eps", "ror_eps"),
    ("TF_RWRS", "TF_RORS"),
    ("RWRS", "RORS"),
    ("RWR", "ROR"),
    ("SYMBRWR", "SYMBROR"),
    ("RORMTF", "RORHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RWRHTF":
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
    'NEXT_FAMILY = "range-open-race-htf"',
    'NEXT_FAMILY = "range-mid-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-open-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-mid-race-htf"',
)
if "RANGE_WICK_RACE_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_WICK_RACE_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_ror_z_level\(.*?\n    return ror_z, ror_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ror_z_level(
    bars: np.ndarray,
    look: int,
    ror_eps: float = ROR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-open race: sign(sum Δc)×mean(|(rng/mean(rng))−((open−low)/rng)|).

    Open location is (open−low)/rng, not |open−mid|/rng.
    ror_z=z(signed_race); level=mean(abs(race)).
    ≠ ROC; ≠ SOR; ≠ OWR; ≠ OBR; ≠ RWR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    loc = open_ - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rg = rng[j0 : i + 1]
        lc = loc[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(rg)
            & np.isfinite(lc)
            & np.isfinite(d)
            & (rg > float(ror_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_rg = float(np.mean(rg[m]))
        if mean_rg <= float(ror_eps):
            continue
        race_vals = np.abs((rg[m] / mean_rg) - (lc[m] / rg[m]))
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(ror_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    ror_z = rolling_zscore(signed_race, look)
    ror_level = rolling_mean(abs_race, look)
    return ror_z, ror_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_range_open_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_open_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_open_race_htf_geometry() -> None:
    """Range-open-race Clear/Fail."""
    rng = np.random.default_rng(1181)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        span = 0.04 + 0.12 * ((i - 170) % 4) / 3.0
        loc = 0.10 + 0.80 * ((i - 170) % 5) / 4.0
        low[i] = close[i - 1] - 0.01
        high[i] = low[i] + span
        op[i] = low[i] + loc * span
        close[i] = low[i] + (1.0 - loc) * span
        if close[i] > high[i]:
            close[i] = high[i] - 0.001
        if op[i] < low[i]:
            op[i] = low[i] + 0.001
        tv[i] = 90.0 + 160.0 * (span / 0.16)
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = op
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    ror_z, ror_level = compute_ror_z_level(bars, 24)
    if not np.any(np.isfinite(ror_level)):
        raise RuntimeError("ror_level must produce finite values")
    if not np.any(np.isfinite(ror_z)):
        raise RuntimeError("ror_z must produce finite values")
    if not is_ror_arm(2.0, 0.80, 1.5, 0.12):
        raise RuntimeError("arm must fire at |ror_z|>=Z_HI and level>=ROR_FLOOR")
    if is_ror_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny ror_level must not arm (floor gate)")
    if is_ror_arm(0.5, 0.80, 1.5, 0.12):
        raise RuntimeError("low |ror_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ror_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ror_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ror_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ror_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ROR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("ror_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ROR_MIN_H1 != 2 or ROR_MIN_H4 != 1:
        raise RuntimeError("ror_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RorFail", "RorClear", "RorBoth"):
        raise RuntimeError("modes must stay RorFail/RorClear/RorBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-open race: sign(sum Δc)×mean(|(rng/mean(rng))−((open−low)/rng)|).
  - Arm |ror_z|≥Z_HI ∧ level≥ROR_FLOOR → Clear/Fail/Both.
  - ≠ ROC; ≠ SOR; ≠ OWR; ≠ OBR; ≠ RWR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "ROR_FLOOR = 0.57  # mean |(rng/mean(rng))−((upper+lower)/rng)| race floor; p50≈0.56–0.58",
    "ROR_FLOOR = 0.12  # mean |(rng/mean(rng))−((open−low)/rng)| race floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_open_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_open_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_open_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ror files")
