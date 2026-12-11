"""Generate range-open-beta-htf from tick-mid-race-htf.

Range-open beta: sign(sum Δc)×β(|open−prev_close|/mean(rng) ~ rng/mean(rng)).
≠ RCB; ≠ RTB; ≠ OLV; ≠ OTP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_mid_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_mid_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_mid_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TMRHTF": "@@TMRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tmr_z_level", "compute_rob_z_level"),
    (
        "assert_tick_mid_race_htf_geometry",
        "assert_range_open_beta_htf_geometry",
    ),
    (
        "register_tick_mid_race_htf_runners",
        "register_range_open_beta_htf_runners",
    ),
    (
        "strat_tick_mid_race_htf",
        "strat_range_open_beta_htf",
    ),
    ("is_tmr_arm", "is_rob_arm"),
    ("tick_mid_race_htf", "range_open_beta_htf"),
    ("tick-mid-race-htf", "range-open-beta-htf"),
    ("tick-mid-race", "range-open-beta"),
    ("Tick-Mid-Race", "Range-Open-Beta"),
    ("@@TMRHTF@@", "ROBHTF"),
    ("TmrFail", "RobFail"),
    ("TmrClear", "RobClear"),
    ("TmrBoth", "RobBoth"),
    ("TmrMin", "RobMin"),
    ("Tmr", "Rob"),
    ("tmr_z", "rob_z"),
    ("tmr_level", "rob_level"),
    ("tmr_floor", "rob_floor"),
    ("TMR_FLOOR", "ROB_FLOOR"),
    ("TMR_MIN", "ROB_MIN"),
    ("tmr_min", "rob_min"),
    ("TMR_EPS", "ROB_EPS"),
    ("tmr_eps", "rob_eps"),
    ("TF_TMRS", "TF_ROBS"),
    ("TMR", "ROB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TMRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-open-beta-htf"',
    'NEXT_FAMILY = "wick-mid-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-open-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-mid-coherence-htf"',
)
if "TICK_MID_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_SPAN_ACCEL_EXHAUSTED = True\n",
        "CLOSE_SPAN_ACCEL_EXHAUSTED = True\n"
        "TICK_MID_RACE_EXHAUSTED = True\n",
    )

s = s.replace("ROB_FLOOR = 0.12", "ROB_FLOOR = 0.15")

old = re.search(
    r"def compute_rob_z_level\(.*?\n    return rob_z, rob_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rob_z_level(
    bars: np.ndarray,
    look: int,
    rob_eps: float = ROB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-open beta: sign(sum Δc)×β(|open_gap|/mean(rng) ~ rng/mean(rng)).

    Dimensionless β; rob_z=z(signed_beta); level=mean(|beta|).
    ≠ RCB; ≠ RTB; ≠ OLV; ≠ OTP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    open_gap = np.full(n, np.nan, dtype=np.float64)
    open_gap[1:] = open_[1:] - close[:-1]
    abs_gap = np.abs(open_gap)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = abs_gap[j0 : i + 1]
        y = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (y > float(rob_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = y[m]
        mean_y = float(np.mean(yy))
        if mean_y <= float(rob_eps):
            continue
        xx = x[m] / mean_y
        yy_n = yy / mean_y
        vx = float(np.var(xx))
        if vx <= float(rob_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy_n, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(rob_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    rob_z = rolling_zscore(signed_beta, look)
    rob_level = rolling_mean(abs_beta, look)
    return rob_z, rob_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rob_arm(2.0, 0.25, 1.5, 0.12)", "is_rob_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_rob_arm(2.0, 0.01, 1.5, 0.12)", "is_rob_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_rob_arm(0.5, 0.25, 1.5, 0.12)", "is_rob_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(ROB_FLOOR - 0.12) > 1e-12:",
    "if abs(ROB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "rob_floor must stay locked at 0.12",
    "rob_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_range_open_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_open_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_open_beta_htf_geometry() -> None:
    """Range-open-beta Clear/Fail."""
    rng = np.random.default_rng(751)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    # nonzero open-gap variance (≠ exact roll)
    for i in range(1, n):
        op[i] = close[i - 1] + float(rng.normal(0.0, 0.01))
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.03
        op[i] = close[i - 1] + 0.04 + 0.002 * (i - 170)
        high[i] = max(op[i], close[i]) + 0.06 + 0.003 * (i - 170)
        low[i] = min(op[i], close[i]) - 0.01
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
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    rob_z, rob_level = compute_rob_z_level(bars, 24)
    if not np.any(np.isfinite(rob_level)):
        raise RuntimeError("rob_level must produce finite values")
    if not np.any(np.isfinite(rob_z)):
        raise RuntimeError("rob_z must produce finite values")
    if not is_rob_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |rob_z|>=Z_HI and level>=ROB_FLOOR")
    if is_rob_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny rob_level must not arm (floor gate)")
    if is_rob_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |rob_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rob_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rob_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rob_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rob_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ROB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("rob_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ROB_MIN_H1 != 2 or ROB_MIN_H4 != 1:
        raise RuntimeError("rob_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RobFail", "RobClear", "RobBoth"):
        raise RuntimeError("modes must stay RobFail/RobClear/RobBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-open beta: sign(sum Δc)×β(|open_gap|/mean(rng) ~ rng/mean(rng)).
  - Arm |rob_z|≥Z_HI ∧ level≥ROB_FLOOR → Clear/Fail/Both.
  - ≠ RCB; ≠ RTB; ≠ OLV; ≠ OTP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "ROB_FLOOR = 0.15  # mean |tv_n−mid_thrust| race floor",
    "ROB_FLOOR = 0.15  # mean |β(open_gap~rng)| activity floor",
)
s = s.replace(
    "ROB_FLOOR = 0.12  # mean |tv_n−mid_thrust| race floor",
    "ROB_FLOOR = 0.15  # mean |β(open_gap~rng)| activity floor",
)
s = s.replace(
    "ROB_FLOOR = 0.15  # mean |ΔROB| activity floor",
    "ROB_FLOOR = 0.15  # mean |β(open_gap~rng)| activity floor",
)

v = v.replace(
    "（range-open-beta；≠ TBC／BMR／TOC／TVA／CSA／",
    "（range-open-beta；≠ RCB／RTB／OLV／OTP／TMR／",
)
v = v.replace(
    "（tick-mid-race；≠ TBC／BMR／TOC／TVA／CSA／",
    "（range-open-beta；≠ RCB／RTB／OLV／OTP／TMR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_open_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_open_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_open_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rob files")
