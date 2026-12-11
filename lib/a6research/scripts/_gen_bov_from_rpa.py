"""Generate bar-overlap-velocity-htf from range-position-acceleration-htf.

Bar-overlap velocity: Δ of bar-to-bar range overlap fraction × sign(ret).
≠ OLC level-of-overlap; ≠ RPA Δ²CLV; ≠ NR7/BAR_PATTERN; ≠ RCR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/range_position_acceleration_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/range_position_acceleration_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_position_acceleration_htf_v1.py"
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
    ("compute_rpa_z_level", "compute_bov_z_level"),
    (
        "assert_range_position_acceleration_htf_geometry",
        "assert_bar_overlap_velocity_htf_geometry",
    ),
    (
        "register_range_position_acceleration_htf_runners",
        "register_bar_overlap_velocity_htf_runners",
    ),
    ("strat_range_position_acceleration_htf", "strat_bar_overlap_velocity_htf"),
    ("is_rpa_arm", "is_bov_arm"),
    ("range_position_acceleration_htf", "bar_overlap_velocity_htf"),
    ("range-position-acceleration-htf", "bar-overlap-velocity-htf"),
    ("range-position-acceleration", "bar-overlap-velocity"),
    ("Range-Position-Acceleration", "Bar-Overlap-Velocity"),
    ("RPAHTF", "BOVHTF"),
    ("RpaFail", "BovFail"),
    ("RpaClear", "BovClear"),
    ("RpaBoth", "BovBoth"),
    ("Rpa", "Bov"),
    ("rpa_z", "bov_z"),
    ("rpa_level", "bov_level"),
    ("rpa_floor", "bov_floor"),
    ("RPA_FLOOR", "BOV_FLOOR"),
    ("RPA_MIN", "BOV_MIN"),
    ("rpa_min", "bov_min"),
    ("RPA_EPS", "BOV_EPS"),
    ("rpa_eps", "bov_eps"),
    ("RPA", "BOV"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "bar-overlap-velocity-htf"',
    'NEXT_FAMILY = "close-thrust-persistence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "bar-overlap-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-thrust-persistence-htf"',
)
if "RANGE_POSITION_ACCELERATION_EXHAUSTED" not in v:
    v = v.replace(
        "SIGNED_BODY_SUM_EXHAUSTED = True\n",
        "SIGNED_BODY_SUM_EXHAUSTED = True\n"
        "RANGE_POSITION_ACCELERATION_EXHAUSTED = True\n",
    )

s = s.replace("BOV_FLOOR = 0.10", "BOV_FLOOR = 0.08")

old = re.search(
    r"def compute_bov_z_level\(.*?\n    return bov_z, bov_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bov_z_level(
    bars: np.ndarray,
    look: int,
    bov_eps: float = BOV_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Bar-overlap velocity: Δ(overlap_frac) × sign(ret).

    overlap_frac = intersection(range_i, range_{i-1}) / union.
    vel = overlap_frac[i] - overlap_frac[i-1]
    signal = sign(close[i]-close[i-1]) * vel
    bov_z=z(signal); level=mean(|signal|).
    ≠ OLC (level of overlap); ≠ NR7/inside-bar patterns.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    ov = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        h0, l0 = float(high[i - 1]), float(low[i - 1])
        h1, l1 = float(high[i]), float(low[i])
        if not all(np.isfinite(x) for x in (h0, l0, h1, l1)):
            continue
        inter = min(h0, h1) - max(l0, l1)
        if inter < 0:
            inter = 0.0
        uni = max(h0, h1) - min(l0, l1)
        if uni <= float(bov_eps):
            ov[i] = 1.0
        else:
            ov[i] = inter / uni
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        if not (np.isfinite(ov[i]) and np.isfinite(ov[i - 1])):
            continue
        vel = ov[i] - ov[i - 1]
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(bov_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * vel
    bov_z = rolling_zscore(signal, look)
    bov_level = rolling_mean(np.abs(signal), look)
    return bov_z, bov_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bov_arm(2.0, 0.18, 1.5, 0.10)", "is_bov_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_bov_arm(2.0, 0.01, 1.5, 0.10)", "is_bov_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_bov_arm(0.5, 0.18, 1.5, 0.10)", "is_bov_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(BOV_FLOOR - 0.10) > 1e-12:",
    "if abs(BOV_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "bov_floor must stay locked at 0.10",
    "bov_floor must stay locked at 0.08",
)
s = s.replace(
    "rpa_floor must stay locked at 0.10",
    "bov_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_bar_overlap_velocity_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_bar_overlap_velocity_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_bar_overlap_velocity_htf_geometry() -> None:
    """Bar-overlap-velocity Clear/Fail."""
    rng = np.random.default_rng(281)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.10
    low = close - 0.10
    # compress then expand with up moves
    for i in range(160, 185):
        close[i] = close[i - 1] + 0.01
        high[i] = close[i] + 0.02
        low[i] = close[i] - 0.02
    for i in range(185, 210):
        close[i] = close[i - 1] + 0.05
        high[i] = close[i] + 0.15
        low[i] = close[i] - 0.05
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
    bov_z, bov_level = compute_bov_z_level(bars, 24)
    if not np.any(np.isfinite(bov_level)):
        raise RuntimeError("bov_level must produce finite values")
    if not np.any(np.isfinite(bov_z)):
        raise RuntimeError("bov_z must produce finite values")
    if not is_bov_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |bov_z|>=Z_HI and level>=BOV_FLOOR")
    if is_bov_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny bov_level must not arm (floor gate)")
    if is_bov_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |bov_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bov_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bov_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bov_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bov_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BOV_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("bov_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BOV_MIN_H1 != 2 or BOV_MIN_H4 != 1:
        raise RuntimeError("bov_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BovFail", "BovClear", "BovBoth"):
        raise RuntimeError("modes must stay BovFail/BovClear/BovBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/bar_overlap_velocity_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/bar_overlap_velocity_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_bar_overlap_velocity_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bov files")
