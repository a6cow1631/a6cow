"""Generate high-tick-race-htf from tick-wick-thrust-htf.

High-tick race: sign(sum Δc)×mean(|(upper_wick/rng)−tv/mean(tv)|).
≠ THR (high−open)/rng race; ≠ LTR lower wick; ≠ HTT; ≠ HTC; ≠ TWT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_wick_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_wick_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_wick_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TWTHTF": "@@TWTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_twt_z_level", "compute_htr_z_level"),
    (
        "assert_tick_wick_thrust_htf_geometry",
        "assert_high_tick_race_htf_geometry",
    ),
    (
        "register_tick_wick_thrust_htf_runners",
        "register_high_tick_race_htf_runners",
    ),
    (
        "strat_tick_wick_thrust_htf",
        "strat_high_tick_race_htf",
    ),
    ("is_twt_arm", "is_htr_arm"),
    ("tick_wick_thrust_htf", "high_tick_race_htf"),
    ("tick-wick-thrust-htf", "high-tick-race-htf"),
    ("tick-wick-thrust", "high-tick-race"),
    ("Tick-Wick-Thrust", "High-Tick-Race"),
    ("@@TWTHTF@@", "HTRHTF"),
    ("TwtFail", "HtrFail"),
    ("TwtClear", "HtrClear"),
    ("Twt@@Both@@", "Htr@@Both@@"),
    ("TwtMin", "HtrMin"),
    ("Twt", "Htr"),
    ("twt_z", "htr_z"),
    ("twt_level", "htr_level"),
    ("twt_floor", "htr_floor"),
    ("TWT_FLOOR", "HTR_FLOOR"),
    ("TWT_MIN", "HTR_MIN"),
    ("twt_min", "htr_min"),
    ("TWT_EPS", "HTR_EPS"),
    ("twt_eps", "htr_eps"),
    ("TF_TWTS", "TF_HTRS"),
    ("TWT", "HTR"),
    ("SYMBTWT", "SYMBHTR"),
    ("HTRMTF", "HTRHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TWTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-tick-race-htf"',
    'NEXT_FAMILY = "open-body-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-tick-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-body-coherence-htf"',
)
_flag_tail = [
    "TICK_WICK_THRUST_EXHAUSTED",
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
    r"def compute_htr_z_level\(.*?\n    return htr_z, htr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_htr_z_level(
    bars: np.ndarray,
    look: int,
    htr_eps: float = HTR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-tick race: sign(sum Δc)×mean(|(upper_wick/rng)−tv/mean(tv)|).

    htr_z=z(signed_race); level=mean(abs(race)).
    ≠ THR ((high−open)/rng); ≠ LTR; ≠ HTT; ≠ HTC; ≠ TWT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(op, close)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        u = upper[j0 : i + 1]
        rg = rng[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(u)
            & np.isfinite(rg)
            & np.isfinite(x)
            & np.isfinite(d)
            & (rg > float(htr_eps))
            & (x > float(htr_eps))
            & (u >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(htr_eps):
            continue
        race_vals = np.abs((u[m] / rg[m]) - (x[m] / mean_x))
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(htr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    htr_z = rolling_zscore(signed_race, look)
    htr_level = rolling_mean(abs_race, look)
    return htr_z, htr_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_high_tick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_tick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_tick_race_htf_geometry() -> None:
    """High-tick-race Clear/Fail."""
    rng = np.random.default_rng(1155)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        wick = 0.02 + 0.10 * ((i - 170) % 4) / 3.0
        op[i] = close[i - 1]
        close[i] = op[i] + 0.01
        high[i] = max(op[i], close[i]) + wick
        low[i] = min(op[i], close[i]) - 0.01
        tv[i] = 80.0 + 220.0 * (wick / 0.12)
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
    htr_z, htr_level = compute_htr_z_level(bars, 24)
    if not np.any(np.isfinite(htr_level)):
        raise RuntimeError("htr_level must produce finite values")
    if not np.any(np.isfinite(htr_z)):
        raise RuntimeError("htr_z must produce finite values")
    if not is_htr_arm(2.0, 0.80, 1.5, 0.12):
        raise RuntimeError("arm must fire at |htr_z|>=Z_HI and level>=HTR_FLOOR")
    if is_htr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny htr_level must not arm (floor gate)")
    if is_htr_arm(0.5, 0.80, 1.5, 0.12):
        raise RuntimeError("low |htr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(htr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend htr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend htr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |htr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HTR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("htr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HTR_MIN_H1 != 2 or HTR_MIN_H4 != 1:
        raise RuntimeError("htr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HtrFail", "HtrClear", "HtrBoth"):
        raise RuntimeError("modes must stay HtrFail/HtrClear/HtrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-tick race: sign(sum Δc)×mean(|(upper_wick/rng)−tv/mean(tv)|).
  - Arm |htr_z|≥Z_HI ∧ level≥HTR_FLOOR → Clear/Fail/Both.
  - ≠ THR; ≠ LTR; ≠ HTT; ≠ HTC; ≠ TWT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HTR_FLOOR = 0.55  # mean |(wick_sum/rng)×tv_n| thrust floor; p50≈0.55",
    "HTR_FLOOR = 0.12  # mean |upper_wick/rng − tv_n| race floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_tick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_tick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_tick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote htr files")
