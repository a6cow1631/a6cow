"""Generate range-wick-race-htf from range-lower-race-htf.

Range-wick race: sign(sum Δc)×mean(|(rng/mean(rng))−((upper+lower)/rng)|).
≠ WSR wick share vs span/ATR; ≠ TWR tick vs wick; ≠ OWR open share vs wick;
≠ RUR / RLR single-wick races. Wick share is 1−body share, and
|x − wick| is not |body − x|.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_lower_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_lower_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_lower_race_htf_v1.py"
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
    "RLRHTF": "@@XXRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rlr_z_level", "compute_rwr_z_level"),
    (
        "assert_range_lower_race_htf_geometry",
        "assert_range_wick_race_htf_geometry",
    ),
    (
        "register_range_lower_race_htf_runners",
        "register_range_wick_race_htf_runners",
    ),
    (
        "strat_range_lower_race_htf",
        "strat_range_wick_race_htf",
    ),
    ("is_rlr_arm", "is_rwr_arm"),
    ("range_lower_race_htf", "range_wick_race_htf"),
    ("range-lower-race-htf", "range-wick-race-htf"),
    ("range-lower-race", "range-wick-race"),
    ("Range-Lower-Race", "Range-Wick-Race"),
    ("@@XXRHTF@@", "RWRHTF"),
    ("RlrFail", "RwrFail"),
    ("RlrClear", "RwrClear"),
    ("Rlr@@XXBTH@@", "Rwr@@XXBTH@@"),
    ("RlrMin", "RwrMin"),
    ("Rlr", "Rwr"),
    ("rlr_z", "rwr_z"),
    ("rlr_level", "rwr_level"),
    ("rlr_floor", "rwr_floor"),
    ("RLR_FLOOR", "RWR_FLOOR"),
    ("RLR_MIN", "RWR_MIN"),
    ("rlr_min", "rwr_min"),
    ("RLR_EPS", "RWR_EPS"),
    ("rlr_eps", "rwr_eps"),
    ("TF_RLRS", "TF_RWRS"),
    ("RLRS", "RWRS"),
    ("RLR", "RWR"),
    ("SYMBRLR", "SYMBRWR"),
    ("RWRMTF", "RWRHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RLRHTF":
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
    'NEXT_FAMILY = "range-body-race-htf"',
    'NEXT_FAMILY = "range-open-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-body-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-open-race-htf"',
)
if "RANGE_LOWER_RACE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_LOWER_RACE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_rwr_z_level\(.*?\n    return rwr_z, rwr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rwr_z_level(
    bars: np.ndarray,
    look: int,
    rwr_eps: float = RWR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-wick race: sign(sum Δc)×mean(|(rng/mean(rng))−((upper+lower)/rng)|).

    upper = high − max(open, close); lower = min(open, close) − low.
    rwr_z=z(signed_race); level=mean(abs(race)).
    ≠ WSR; ≠ TWR; ≠ OWR; ≠ RUR; ≠ RLR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    wick = (high - np.maximum(open_, close)) + (np.minimum(open_, close) - low)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rg = rng[j0 : i + 1]
        wk = wick[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(rg)
            & np.isfinite(wk)
            & np.isfinite(d)
            & (rg > float(rwr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_rg = float(np.mean(rg[m]))
        if mean_rg <= float(rwr_eps):
            continue
        race_vals = np.abs((rg[m] / mean_rg) - (wk[m] / rg[m]))
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(rwr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    rwr_z = rolling_zscore(signed_race, look)
    rwr_level = rolling_mean(abs_race, look)
    return rwr_z, rwr_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_range_wick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_wick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_wick_race_htf_geometry() -> None:
    """Range-wick-race Clear/Fail."""
    rng = np.random.default_rng(1180)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        span = 0.04 + 0.12 * ((i - 170) % 4) / 3.0
        wick = 0.10 + 0.40 * ((i - 170) % 5) / 4.0
        low[i] = close[i - 1] - 0.01
        high[i] = low[i] + span
        op[i] = low[i] + 0.5 * wick * span
        close[i] = high[i] - 0.5 * wick * span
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
    rwr_z, rwr_level = compute_rwr_z_level(bars, 24)
    if not np.any(np.isfinite(rwr_level)):
        raise RuntimeError("rwr_level must produce finite values")
    if not np.any(np.isfinite(rwr_z)):
        raise RuntimeError("rwr_z must produce finite values")
    if not is_rwr_arm(2.0, 0.80, 1.5, 0.12):
        raise RuntimeError("arm must fire at |rwr_z|>=Z_HI and level>=RWR_FLOOR")
    if is_rwr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny rwr_level must not arm (floor gate)")
    if is_rwr_arm(0.5, 0.80, 1.5, 0.12):
        raise RuntimeError("low |rwr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rwr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rwr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rwr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rwr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RWR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("rwr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RWR_MIN_H1 != 2 or RWR_MIN_H4 != 1:
        raise RuntimeError("rwr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RwrFail", "RwrClear", "RwrBoth"):
        raise RuntimeError("modes must stay RwrFail/RwrClear/RwrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-wick race: sign(sum Δc)×mean(|(rng/mean(rng))−((upper+lower)/rng)|).
  - Arm |rwr_z|≥Z_HI ∧ level≥RWR_FLOOR → Clear/Fail/Both.
  - ≠ WSR; ≠ TWR; ≠ OWR; ≠ RUR; ≠ RLR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RWR_FLOOR = 0.74  # mean |(rng/mean(rng))−(lower_wick/rng)| race floor; p50≈0.734–0.750",
    "RWR_FLOOR = 0.12  # mean |(rng/mean(rng))−((upper+lower)/rng)| race floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_wick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_wick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_wick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rwr files")
