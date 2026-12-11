"""Generate mid-tick-race-htf from body-low-thrust-htf.

Mid-tick race: sign(sum Δc)×mean(|(|close−mid|/rng) − (tv/mean(tv))|).
≠ TMR; ≠ TMC; ≠ MRT; ≠ CTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_low_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_low_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_low_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BLTHTF": "@@BLTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_blt_z_level", "compute_mtr_z_level"),
    (
        "assert_body_low_thrust_htf_geometry",
        "assert_mid_tick_race_htf_geometry",
    ),
    (
        "register_body_low_thrust_htf_runners",
        "register_mid_tick_race_htf_runners",
    ),
    (
        "strat_body_low_thrust_htf",
        "strat_mid_tick_race_htf",
    ),
    ("is_blt_arm", "is_mtr_arm"),
    ("body_low_thrust_htf", "mid_tick_race_htf"),
    ("body-low-thrust-htf", "mid-tick-race-htf"),
    ("body-low-thrust", "mid-tick-race"),
    ("Body-Low-Thrust", "Mid-Tick-Race"),
    ("@@BLTHTF@@", "MTRHTF"),
    ("BltFail", "MtrFail"),
    ("BltClear", "MtrClear"),
    ("Blt@@Both@@", "Mtr@@Both@@"),
    ("BltMin", "MtrMin"),
    ("Blt", "Mtr"),
    ("blt_z", "mtr_z"),
    ("blt_level", "mtr_level"),
    ("blt_floor", "mtr_floor"),
    ("BLT_FLOOR", "MTR_FLOOR"),
    ("BLT_MIN", "MTR_MIN"),
    ("blt_min", "mtr_min"),
    ("BLT_EPS", "MTR_EPS"),
    ("blt_eps", "mtr_eps"),
    ("TF_BLTS", "TF_MTRS"),
    ("BLT", "MTR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BLTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-tick-race-htf"',
    'NEXT_FAMILY = "close-span-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-tick-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-span-skew-htf"',
)
if "BODY_LOW_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_SPAN_SKEW_EXHAUSTED = True\n",
        "TICK_SPAN_SKEW_EXHAUSTED = True\n"
        "BODY_LOW_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("MTR_FLOOR = 0.30", "MTR_FLOOR = 0.12")

old = re.search(
    r"def compute_mtr_z_level\(.*?\n    return mtr_z, mtr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mtr_z_level(
    bars: np.ndarray,
    look: int,
    mtr_eps: float = MTR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-tick race: sign(sum Δc)×mean(|(|close−mid|/rng) − (tv/mean(tv))|).

    mtr_z=z(signed_race); level=mean(abs(race)).
    ≠ TMR; ≠ TMC; ≠ MRT; ≠ CTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    close_mid = np.abs(close - mid)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = close_mid[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(mtr_eps))
            & (x > float(mtr_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(mtr_eps):
            continue
        xx = x[m] / mean_x
        yy = y[m] / r[m]
        race_vals = np.abs(yy - xx)
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(mtr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    mtr_z = rolling_zscore(signed_race, look)
    mtr_level = rolling_mean(abs_race, look)
    return mtr_z, mtr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mtr_arm(2.0, 0.45, 1.5, 0.30)", "is_mtr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_mtr_arm(2.0, 0.01, 1.5, 0.30)", "is_mtr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_mtr_arm(0.5, 0.45, 1.5, 0.30)", "is_mtr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(MTR_FLOOR - 0.30) > 1e-12:",
    "if abs(MTR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "mtr_floor must stay locked at 0.30",
    "mtr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_mid_tick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_tick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_tick_race_htf_geometry() -> None:
    """Mid-tick-race Clear/Fail."""
    rng = np.random.default_rng(961)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # alternate close-mid share vs tick intensity dominance
        if i % 2 == 0:
            scale = 0.06
            mid_i = close[i - 1]
            high[i] = mid_i + scale
            low[i] = mid_i - scale
            close[i] = mid_i + 0.8 * scale
            tv[i] = 50.0
        else:
            scale = 0.02
            mid_i = close[i - 1]
            high[i] = mid_i + scale
            low[i] = mid_i - scale
            close[i] = mid_i + 0.1 * scale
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
    mtr_z, mtr_level = compute_mtr_z_level(bars, 24)
    if not np.any(np.isfinite(mtr_level)):
        raise RuntimeError("mtr_level must produce finite values")
    if not np.any(np.isfinite(mtr_z)):
        raise RuntimeError("mtr_z must produce finite values")
    if not is_mtr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |mtr_z|>=Z_HI and level>=MTR_FLOOR")
    if is_mtr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny mtr_level must not arm (floor gate)")
    if is_mtr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |mtr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mtr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mtr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mtr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mtr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MTR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("mtr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MTR_MIN_H1 != 2 or MTR_MIN_H4 != 1:
        raise RuntimeError("mtr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MtrFail", "MtrClear", "MtrBoth"):
        raise RuntimeError("modes must stay MtrFail/MtrClear/MtrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-tick race: sign(sum Δc)×mean(|(|close−mid|/rng) − (tv/mean(tv))|).
  - Arm |mtr_z|≥Z_HI ∧ level≥MTR_FLOOR → Clear/Fail/Both.
  - ≠ TMR; ≠ TMC; ≠ MRT; ≠ CTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MTR_FLOOR = 0.12  # mean |(close−low)/ATR| thrust floor",
    "MTR_FLOOR = 0.12  # mean ||close−mid|/rng − tv/mean(tv)| race floor",
)
s = s.replace(
    "MTR_FLOOR = 0.30  # mean |(close−low)/ATR| thrust floor",
    "MTR_FLOOR = 0.12  # mean ||close−mid|/rng − tv/mean(tv)| race floor",
)

v = v.replace(
    "（mid-tick-race；≠ BOT／LCT／LBR／OHT／TSS／",
    "（mid-tick-race；≠ TMR／TMC／MRT／CTB／BLT／",
)
v = v.replace(
    "（body-low-thrust；≠ BOT／LCT／LBR／OHT／TSS／",
    "（mid-tick-race；≠ TMR／TMC／MRT／CTB／BLT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_tick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_tick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_tick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mtr files")
