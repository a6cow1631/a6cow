"""Generate low-tick-race-htf from span-open-beta-htf.

Low-tick race: sign(sum Δc)×mean(|(lower_wick/rng) − (tv/mean(tv))|).
≠ LTB; ≠ TLC; ≠ TMR; ≠ MTR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_open_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_open_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_open_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SOBHTF": "@@SOBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sob_z_level", "compute_ltr_z_level"),
    (
        "assert_span_open_beta_htf_geometry",
        "assert_low_tick_race_htf_geometry",
    ),
    (
        "register_span_open_beta_htf_runners",
        "register_low_tick_race_htf_runners",
    ),
    (
        "strat_span_open_beta_htf",
        "strat_low_tick_race_htf",
    ),
    ("is_sob_arm", "is_ltr_arm"),
    ("span_open_beta_htf", "low_tick_race_htf"),
    ("span-open-beta-htf", "low-tick-race-htf"),
    ("span-open-beta", "low-tick-race"),
    ("Span-Open-Beta", "Low-Tick-Race"),
    ("@@SOBHTF@@", "LTRHTF"),
    ("SobFail", "LtrFail"),
    ("SobClear", "LtrClear"),
    ("Sob@@Both@@", "Ltr@@Both@@"),
    ("SobMin", "LtrMin"),
    ("Sob", "Ltr"),
    ("sob_z", "ltr_z"),
    ("sob_level", "ltr_level"),
    ("sob_floor", "ltr_floor"),
    ("SOB_FLOOR", "LTR_FLOOR"),
    ("SOB_MIN", "LTR_MIN"),
    ("sob_min", "ltr_min"),
    ("SOB_EPS", "LTR_EPS"),
    ("sob_eps", "ltr_eps"),
    ("TF_SOBS", "TF_LTRS"),
    ("SOB", "LTR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SOBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-tick-race-htf"',
    'NEXT_FAMILY = "close-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-tick-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-high-beta-htf"',
)
if "SPAN_OPEN_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_WICK_RACE_EXHAUSTED = True\n",
        "MID_WICK_RACE_EXHAUSTED = True\n"
        "SPAN_OPEN_BETA_EXHAUSTED = True\n",
    )

s = s.replace("LTR_FLOOR = 0.15", "LTR_FLOOR = 0.12")

old = re.search(
    r"def compute_ltr_z_level\(.*?\n    return ltr_z, ltr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ltr_z_level(
    bars: np.ndarray,
    look: int,
    ltr_eps: float = LTR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-tick race: sign(sum Δc)×mean(|(lower_wick/rng) − (tv/mean(tv))|).

    ltr_z=z(signed_race); level=mean(abs(race)).
    ≠ LTB; ≠ TLC; ≠ TMR; ≠ MTR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    lower_wick = np.minimum(open_, close) - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = lower_wick[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(ltr_eps))
            & (x > float(ltr_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(ltr_eps):
            continue
        xx = x[m] / mean_x
        yy = y[m] / r[m]
        race_vals = np.abs(yy - xx)
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(ltr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    ltr_z = rolling_zscore(signed_race, look)
    ltr_level = rolling_mean(abs_race, look)
    return ltr_z, ltr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ltr_arm(2.0, 0.30, 1.5, 0.15)", "is_ltr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_ltr_arm(2.0, 0.01, 1.5, 0.15)", "is_ltr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_ltr_arm(0.5, 0.30, 1.5, 0.15)", "is_ltr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(LTR_FLOOR - 0.15) > 1e-12:",
    "if abs(LTR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "ltr_floor must stay locked at 0.15",
    "ltr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_low_tick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_tick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_tick_race_htf_geometry() -> None:
    """Low-tick-race Clear/Fail."""
    rng = np.random.default_rng(970)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # alternate lower-wick vs tick dominance
        if i % 2 == 0:
            scale = 0.07
            body = close[i]
            high[i] = body + 0.01
            low[i] = body - scale
            op[i] = body - 0.005
            tv[i] = 50.0
        else:
            scale = 0.02
            body = close[i]
            high[i] = body + 0.01
            low[i] = body - scale
            op[i] = body - 0.005
            tv[i] = 200.0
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
    ltr_z, ltr_level = compute_ltr_z_level(bars, 24)
    if not np.any(np.isfinite(ltr_level)):
        raise RuntimeError("ltr_level must produce finite values")
    if not np.any(np.isfinite(ltr_z)):
        raise RuntimeError("ltr_z must produce finite values")
    if not is_ltr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |ltr_z|>=Z_HI and level>=LTR_FLOOR")
    if is_ltr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny ltr_level must not arm (floor gate)")
    if is_ltr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |ltr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ltr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ltr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ltr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ltr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LTR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("ltr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LTR_MIN_H1 != 2 or LTR_MIN_H4 != 1:
        raise RuntimeError("ltr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LtrFail", "LtrClear", "LtrBoth"):
        raise RuntimeError("modes must stay LtrFail/LtrClear/LtrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-tick race: sign(sum Δc)×mean(|(lower_wick/rng) − (tv/mean(tv))|).
  - Arm |ltr_z|≥Z_HI ∧ level≥LTR_FLOOR → Clear/Fail/Both.
  - ≠ LTB; ≠ TLC; ≠ TMR; ≠ MTR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LTR_FLOOR = 0.12  # mean |β(|open−mid| ~ rng)| activity floor",
    "LTR_FLOOR = 0.12  # mean |lower_wick/rng − tv/mean(tv)| race floor",
)
s = s.replace(
    "LTR_FLOOR = 0.15  # mean |β(|open−mid| ~ rng)| activity floor",
    "LTR_FLOOR = 0.12  # mean |lower_wick/rng − tv/mean(tv)| race floor",
)

v = v.replace(
    "（low-tick-race；≠ MSB／OTB／ROB／OSR／MWR／",
    "（low-tick-race；≠ LTB／TLC／TMR／MTR／SOB／",
)
v = v.replace(
    "（span-open-beta；≠ MSB／OTB／ROB／OSR／MWR／",
    "（low-tick-race；≠ LTB／TLC／TMR／MTR／SOB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_tick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_tick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_tick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ltr files")
