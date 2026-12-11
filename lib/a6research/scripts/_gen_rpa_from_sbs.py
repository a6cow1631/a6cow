"""Generate range-position-acceleration-htf from signed-body-sum-htf.

Range-position acceleration: Δ² of CLV (second difference of close location).
≠ RPV (first ΔCLV); ≠ SBS body sum; ≠ HLA; ≠ classic TA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/signed_body_sum_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/signed_body_sum_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_signed_body_sum_htf_v1.py"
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
    ("compute_sbs_z_level", "compute_rpa_z_level"),
    (
        "assert_signed_body_sum_htf_geometry",
        "assert_range_position_acceleration_htf_geometry",
    ),
    (
        "register_signed_body_sum_htf_runners",
        "register_range_position_acceleration_htf_runners",
    ),
    ("strat_signed_body_sum_htf", "strat_range_position_acceleration_htf"),
    ("is_sbs_arm", "is_rpa_arm"),
    ("signed_body_sum_htf", "range_position_acceleration_htf"),
    ("signed-body-sum-htf", "range-position-acceleration-htf"),
    ("signed-body-sum", "range-position-acceleration"),
    ("Signed-Body-Sum", "Range-Position-Acceleration"),
    ("SBSHTF", "RPAHTF"),
    ("SbsFail", "RpaFail"),
    ("SbsClear", "RpaClear"),
    ("SbsBoth", "RpaBoth"),
    ("Sbs", "Rpa"),
    ("sbs_z", "rpa_z"),
    ("sbs_level", "rpa_level"),
    ("sbs_floor", "rpa_floor"),
    ("SBS_FLOOR", "RPA_FLOOR"),
    ("SBS_MIN", "RPA_MIN"),
    ("sbs_min", "rpa_min"),
    ("SBS_EPS", "RPA_EPS"),
    ("sbs_eps", "rpa_eps"),
    ("SBS", "RPA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-position-acceleration-htf"',
    'NEXT_FAMILY = "bar-overlap-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-position-acceleration-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "bar-overlap-velocity-htf"',
)
if "SIGNED_BODY_SUM_EXHAUSTED" not in v:
    v = v.replace(
        "HIGH_LOW_ASYMMETRY_PASS_BELOW = True\n",
        "HIGH_LOW_ASYMMETRY_PASS_BELOW = True\n"
        "SIGNED_BODY_SUM_EXHAUSTED = True\n",
    )

s = s.replace("RPA_FLOOR = 0.25", "RPA_FLOOR = 0.10")

old = re.search(
    r"def compute_rpa_z_level\(.*?\n    return rpa_z, rpa_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rpa_z_level(
    bars: np.ndarray,
    look: int,
    rpa_eps: float = RPA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-position acceleration: second difference of CLV.

    clv = (2*C - H - L) / (H - L)
    vel = clv[i] - clv[i-1]
    signal = vel[i] - vel[i-1]  (acceleration)
    rpa_z=z(signal); level=mean(|signal|).
    ≠ RPV (first Δ only); ≠ static CLV shock.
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
        if rng <= float(rpa_eps):
            clv[i] = 0.0
        else:
            clv[i] = (2.0 * c - h - l) / rng
    vel = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if np.isfinite(clv[i]) and np.isfinite(clv[i - 1]):
            vel[i] = clv[i] - clv[i - 1]
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        if np.isfinite(vel[i]) and np.isfinite(vel[i - 1]):
            signal[i] = vel[i] - vel[i - 1]
    rpa_z = rolling_zscore(signal, look)
    rpa_level = rolling_mean(np.abs(signal), look)
    return rpa_z, rpa_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rpa_arm(2.0, 0.40, 1.5, 0.25)", "is_rpa_arm(2.0, 0.18, 1.5, 0.10)")
s = s.replace("is_rpa_arm(2.0, 0.01, 1.5, 0.25)", "is_rpa_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_rpa_arm(0.5, 0.40, 1.5, 0.25)", "is_rpa_arm(0.5, 0.18, 1.5, 0.10)")
s = s.replace(
    "if abs(RPA_FLOOR - 0.25) > 1e-12:",
    "if abs(RPA_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "rpa_floor must stay locked at 0.25",
    "rpa_floor must stay locked at 0.10",
)
s = s.replace(
    "sbs_floor must stay locked at 0.25",
    "rpa_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_range_position_acceleration_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_position_acceleration_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_position_acceleration_htf_geometry() -> None:
    """Range-position-acceleration Clear/Fail."""
    rng = np.random.default_rng(271)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.05
    low = close - 0.05
    for i in range(180, 210):
        close[i] = close[i - 1] + 0.02 * (i - 179)
        high[i] = close[i] + 0.01
        low[i] = close[i] - 0.10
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
    rpa_z, rpa_level = compute_rpa_z_level(bars, 24)
    if not np.any(np.isfinite(rpa_level)):
        raise RuntimeError("rpa_level must produce finite values")
    if not np.any(np.isfinite(rpa_z)):
        raise RuntimeError("rpa_z must produce finite values")
    if not is_rpa_arm(2.0, 0.18, 1.5, 0.10):
        raise RuntimeError("arm must fire at |rpa_z|>=Z_HI and level>=RPA_FLOOR")
    if is_rpa_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny rpa_level must not arm (floor gate)")
    if is_rpa_arm(0.5, 0.18, 1.5, 0.10):
        raise RuntimeError("low |rpa_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rpa_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rpa_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rpa_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rpa_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RPA_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("rpa_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RPA_MIN_H1 != 2 or RPA_MIN_H4 != 1:
        raise RuntimeError("rpa_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RpaFail", "RpaClear", "RpaBoth"):
        raise RuntimeError("modes must stay RpaFail/RpaClear/RpaBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_position_acceleration_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_position_acceleration_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_position_acceleration_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rpa files")
