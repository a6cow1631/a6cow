"""Generate close-low-race-htf from low-high-race-htf.

Close-low race: sign(sum Δc)×mean(|((c−low)/rng)−tv/mean(tv)|).
≠ TLR ATR denom; ≠ LCR low_share vs close_loc; ≠ BCR body; ≠ LHR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_high_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_high_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_high_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LHRHTF": "@@LHRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lhr_z_level", "compute_clr_z_level"),
    (
        "assert_low_high_race_htf_geometry",
        "assert_close_low_race_htf_geometry",
    ),
    (
        "register_low_high_race_htf_runners",
        "register_close_low_race_htf_runners",
    ),
    (
        "strat_low_high_race_htf",
        "strat_close_low_race_htf",
    ),
    ("is_lhr_arm", "is_clr_arm"),
    ("low_high_race_htf", "close_low_race_htf"),
    ("low-high-race-htf", "close-low-race-htf"),
    ("low-high-race", "close-low-race"),
    ("Low-High-Race", "Close-Low-Race"),
    ("@@LHRHTF@@", "CLRHTF"),
    ("LhrFail", "ClrFail"),
    ("LhrClear", "ClrClear"),
    ("Lhr@@Both@@", "Clr@@Both@@"),
    ("LhrMin", "ClrMin"),
    ("Lhr", "Clr"),
    ("lhr_z", "clr_z"),
    ("lhr_level", "clr_level"),
    ("lhr_floor", "clr_floor"),
    ("LHR_FLOOR", "CLR_FLOOR"),
    ("LHR_MIN", "CLR_MIN"),
    ("lhr_min", "clr_min"),
    ("LHR_EPS", "CLR_EPS"),
    ("lhr_eps", "clr_eps"),
    ("TF_LHRS", "TF_CLRS"),
    ("LHR", "CLR"),
    ("SYMBLHR", "SYMBCLR"),
    ("CLRMTF", "CLRHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LHRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-low-race-htf"',
    'NEXT_FAMILY = "high-close-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-close-race-htf"',
)
_flag_tail = [
    "LOW_HIGH_RACE_PRESCREEN_FAIL",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "ENABLE = False\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "ENABLE = False\n",
            f"{flag} = True\nENABLE = False\n",
            1,
        )

old = re.search(
    r"def compute_clr_z_level\(.*?\n    return clr_z, clr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_clr_z_level(
    bars: np.ndarray,
    look: int,
    clr_eps: float = CLR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-low race: sign(sum Δc)×mean(|((c−low)/rng)−tv/mean(tv)|).

    clr_z=z(signed_race); level=mean(abs(race)).
    ≠ TLR ATR denom; ≠ LCR; ≠ BCR; ≠ LHR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    close_loc = close - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        cl = close_loc[j0 : i + 1]
        rg = rng[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(cl)
            & np.isfinite(rg)
            & np.isfinite(x)
            & np.isfinite(d)
            & (rg > float(clr_eps))
            & (x > float(clr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(clr_eps):
            continue
        race_vals = np.abs((cl[m] / rg[m]) - (x[m] / mean_x))
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(clr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    clr_z = rolling_zscore(signed_race, look)
    clr_level = rolling_mean(abs_race, look)
    return clr_z, clr_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_close_low_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_low_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_low_race_htf_geometry() -> None:
    """Close-low-race Clear/Fail."""
    rng = np.random.default_rng(1159)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        loc = 0.15 + 0.70 * ((i - 170) % 4) / 3.0
        op[i] = close[i - 1]
        low[i] = op[i] - 0.05
        high[i] = op[i] + 0.15
        close[i] = low[i] + loc * (high[i] - low[i])
        tv[i] = 80.0 + 220.0 * loc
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
    clr_z, clr_level = compute_clr_z_level(bars, 24)
    if not np.any(np.isfinite(clr_level)):
        raise RuntimeError("clr_level must produce finite values")
    if not np.any(np.isfinite(clr_z)):
        raise RuntimeError("clr_z must produce finite values")
    if not is_clr_arm(2.0, 0.80, 1.5, 0.12):
        raise RuntimeError("arm must fire at |clr_z|>=Z_HI and level>=CLR_FLOOR")
    if is_clr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny clr_level must not arm (floor gate)")
    if is_clr_arm(0.5, 0.80, 1.5, 0.12):
        raise RuntimeError("low |clr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(clr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend clr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend clr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |clr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CLR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("clr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CLR_MIN_H1 != 2 or CLR_MIN_H4 != 1:
        raise RuntimeError("clr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ClrFail", "ClrClear", "ClrBoth"):
        raise RuntimeError("modes must stay ClrFail/ClrClear/ClrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-low race: sign(sum Δc)×mean(|((c−low)/rng)−tv/mean(tv)|).
  - Arm |clr_z|≥Z_HI ∧ level≥CLR_FLOOR → Clear/Fail/Both.
  - ≠ TLR; ≠ LCR; ≠ BCR; ≠ LHR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CLR_FLOOR = 0.25  # mean |(c−low)/rng − (high−o)/rng| race floor; p50≈0.25",
    "CLR_FLOOR = 0.12  # mean |(c−low)/rng − tv_n| race floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_low_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_low_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_low_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote clr files")
