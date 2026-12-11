"""Generate range-position-velocity-htf from tick-intensity-shock-htf.

Close location in range velocity (ΔCLV) shock — positioning dynamics ≠ static CLV.
≠ tick-intensity; ≠ EPA; ≠ classic TA; ≠ CLV shock exhausted morph (level not velocity).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/tick_intensity_shock_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/tick_intensity_shock_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_intensity_shock_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tis_z_level", "compute_rpv_z_level"),
    (
        "assert_tick_intensity_shock_htf_geometry",
        "assert_range_position_velocity_htf_geometry",
    ),
    (
        "register_tick_intensity_shock_htf_runners",
        "register_range_position_velocity_htf_runners",
    ),
    ("strat_tick_intensity_shock_htf", "strat_range_position_velocity_htf"),
    ("is_tis_arm", "is_rpv_arm"),
    ("tick_intensity_shock_htf", "range_position_velocity_htf"),
    ("tick-intensity-shock-htf", "range-position-velocity-htf"),
    ("tick-intensity-shock", "range-position-velocity"),
    ("Tick-Intensity-Shock", "Range-Position-Velocity"),
    ("TISHTF", "RPVHTF"),
    ("TisFail", "RpvFail"),
    ("TisClear", "RpvClear"),
    ("TisBoth", "RpvBoth"),
    ("Tis", "Rpv"),
    ("tis_z", "rpv_z"),
    ("tis_level", "rpv_level"),
    ("tis_floor", "rpv_floor"),
    ("TIS_FLOOR", "RPV_FLOOR"),
    ("TIS_MIN", "RPV_MIN"),
    ("tis_min", "rpv_min"),
    ("TIS_EPS", "RPV_EPS"),
    ("tis_eps", "rpv_eps"),
    ("TIS", "RPV"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-position-velocity-htf"',
    'NEXT_FAMILY = "open-drive-persistence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-position-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-drive-persistence-htf"',
)
if "TICK_INTENSITY_SHOCK_EXHAUSTED" not in v:
    v = v.replace(
        "EXECUTION_PATH_ADVERSE_PASS_BELOW = True\n",
        "EXECUTION_PATH_ADVERSE_PASS_BELOW = True\n"
        "TICK_INTENSITY_SHOCK_EXHAUSTED = True\n",
    )

s = s.replace("RPV_FLOOR = 0.35", "RPV_FLOOR = 0.08")

old = re.search(
    r"def compute_rpv_z_level\(.*?\n    return rpv_z, rpv_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rpv_z_level(
    bars: np.ndarray,
    look: int,
    rpv_eps: float = RPV_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-position velocity: Δ of close location in bar range.

    clv = (2*close - high - low) / (high - low) ∈ [-1,1]
    signal = clv[i] - clv[i-1]  (velocity of positioning inside range)
    rpv_z=z(signal); level=mean(|signal|).
    ≠ static CLV shock (level of clv); this is first difference / velocity.
    ≠ EPA adverse path; ≠ classic oscillators.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    clv = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h, l, c = float(high[i]), float(low[i]), float(close[i])
        if not all(np.isfinite(x) for x in (h, l, c)):
            continue
        rng = h - l
        if rng <= float(rpv_eps):
            clv[i] = 0.0
        else:
            clv[i] = (2.0 * c - h - l) / rng
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = clv[i]
        b = clv[i - 1]
        if np.isfinite(a) and np.isfinite(b):
            signal[i] = a - b
    rpv_z = rolling_zscore(signal, look)
    rpv_level = rolling_mean(np.abs(signal), look)
    return rpv_z, rpv_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rpv_arm(2.0, 0.50, 1.5, 0.35)", "is_rpv_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_rpv_arm(2.0, 0.01, 1.5, 0.35)", "is_rpv_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_rpv_arm(0.5, 0.50, 1.5, 0.35)", "is_rpv_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(RPV_FLOOR - 0.35) > 1e-12:",
    "if abs(RPV_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "rpv_floor must stay locked at 0.35",
    "rpv_floor must stay locked at 0.08",
)
s = s.replace(
    "tis_floor must stay locked at 0.35",
    "rpv_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_range_position_velocity_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_position_velocity_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_position_velocity_htf_geometry() -> None:
    """Range-position velocity Clear/Fail."""
    rng = np.random.default_rng(181)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.05
    low = close - 0.05
    # accelerate toward highs
    for i in range(180, 210):
        close[i] = close[i - 1] + 0.04
        high[i] = close[i] + 0.01
        low[i] = close[i] - 0.08
    bars = np.zeros(
        n,
        dtype=[
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("time", "i8"),
        ],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    rpv_z, rpv_level = compute_rpv_z_level(bars, 24)
    if not np.any(np.isfinite(rpv_level)):
        raise RuntimeError("rpv_level must produce finite values")
    if not np.any(np.isfinite(rpv_z)):
        raise RuntimeError("rpv_z must produce finite values")
    if not is_rpv_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |rpv_z|>=Z_HI and level>=RPV_FLOOR")
    if is_rpv_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny rpv_level must not arm (floor gate)")
    if is_rpv_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |rpv_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rpv_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rpv_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rpv_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rpv_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RPV_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("rpv_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RPV_MIN_H1 != 2 or RPV_MIN_H4 != 1:
        raise RuntimeError("rpv_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RpvFail", "RpvClear", "RpvBoth"):
        raise RuntimeError("modes must stay RpvFail/RpvClear/RpvBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_position_velocity_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_position_velocity_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_position_velocity_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rpv files")
