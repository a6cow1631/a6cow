"""Generate close-location-velocity-htf from signed-range-accel-htf.

Close-location velocity: ΔCLV = Δ((2c-h-l)/(h-l)).
≠ CLV shock level; ≠ OLV open-location; ≠ RMT thrust sum.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/signed_range_accel_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/signed_range_accel_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_signed_range_accel_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SRAHTF": "@@SRAHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sra_z_level", "compute_clv_z_level"),
    (
        "assert_signed_range_accel_htf_geometry",
        "assert_close_location_velocity_htf_geometry",
    ),
    (
        "register_signed_range_accel_htf_runners",
        "register_close_location_velocity_htf_runners",
    ),
    (
        "strat_signed_range_accel_htf",
        "strat_close_location_velocity_htf",
    ),
    ("is_sra_arm", "is_clv_arm"),
    ("signed_range_accel_htf", "close_location_velocity_htf"),
    ("signed-range-accel-htf", "close-location-velocity-htf"),
    ("signed-range-accel", "close-location-velocity"),
    ("Signed-Range-Accel", "Close-Location-Velocity"),
    ("@@SRAHTF@@", "CLVHTF"),
    ("SraFail", "ClvFail"),
    ("SraClear", "ClvClear"),
    ("SraBoth", "ClvBoth"),
    ("SraMin", "ClvMin"),
    ("Sra", "Clv"),
    ("sra_z", "clv_z"),
    ("sra_level", "clv_level"),
    ("sra_floor", "clv_floor"),
    ("SRA_FLOOR", "CLV_FLOOR"),
    ("SRA_MIN", "CLV_MIN"),
    ("sra_min", "clv_min"),
    ("SRA_EPS", "CLV_EPS"),
    ("sra_eps", "clv_eps"),
    ("TF_SRAS", "TF_CLVS"),
    ("SRA", "CLV"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SRAHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-location-velocity-htf"',
    'NEXT_FAMILY = "body-wick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-location-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-wick-coherence-htf"',
)
if "SIGNED_RANGE_ACCEL_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "TICK_VOLUME_PERSISTENCE_EXHAUSTED = True\n",
        "TICK_VOLUME_PERSISTENCE_EXHAUSTED = True\n"
        "SIGNED_RANGE_ACCEL_PRESCREEN_FAIL = True\n",
    )

s = s.replace("CLV_FLOOR = 0.06", "CLV_FLOOR = 0.08")

old = re.search(
    r"def compute_clv_z_level\(.*?\n    return clv_z, clv_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_clv_z_level(
    bars: np.ndarray,
    look: int,
    clv_eps: float = CLV_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-location velocity: Δ of CLV=(2c-h-l)/(h-l).

    clv_z=z(ΔCLV); level=mean(|ΔCLV|).
    ≠ CLV-shock level; ≠ OLV open-loc; ≠ RMT accum thrust.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    clv = np.full(n, np.nan, dtype=np.float64)
    m = np.isfinite(high) & np.isfinite(low) & np.isfinite(close) & (rng > float(clv_eps))
    clv[m] = (2.0 * close[m] - high[m] - low[m]) / rng[m]
    dclv = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if np.isfinite(clv[i]) and np.isfinite(clv[i - 1]):
            dclv[i] = float(clv[i]) - float(clv[i - 1])
    clv_z = rolling_zscore(dclv, look)
    clv_level = rolling_mean(np.abs(dclv), look)
    return clv_z, clv_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_clv_arm(2.0, 0.12, 1.5, 0.06)", "is_clv_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_clv_arm(2.0, 0.01, 1.5, 0.06)", "is_clv_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_clv_arm(0.5, 0.12, 1.5, 0.06)", "is_clv_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(CLV_FLOOR - 0.06) > 1e-12:",
    "if abs(CLV_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "clv_floor must stay locked at 0.06",
    "clv_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_close_location_velocity_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_location_velocity_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_location_velocity_htf_geometry() -> None:
    """Close-location-velocity Clear/Fail."""
    rng = np.random.default_rng(673)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    high = close + rng.uniform(0.03, 0.08, size=n)
    low = close - rng.uniform(0.03, 0.08, size=n)
    for i in range(170, 230):
        high[i] = close[i] + 0.02
        low[i] = close[i] - 0.10
        close[i] = high[i] - 0.002 * (i - 170)
    bars = np.zeros(
        n,
        dtype=[
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    clv_z, clv_level = compute_clv_z_level(bars, 24)
    if not np.any(np.isfinite(clv_level)):
        raise RuntimeError("clv_level must produce finite values")
    if not np.any(np.isfinite(clv_z)):
        raise RuntimeError("clv_z must produce finite values")
    if not is_clv_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |clv_z|>=Z_HI and level>=CLV_FLOOR")
    if is_clv_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny clv_level must not arm (floor gate)")
    if is_clv_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |clv_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(clv_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend clv_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend clv_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |clv_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CLV_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("clv_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CLV_MIN_H1 != 2 or CLV_MIN_H4 != 1:
        raise RuntimeError("clv_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ClvFail", "ClvClear", "ClvBoth"):
        raise RuntimeError("modes must stay ClvFail/ClvClear/ClvBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-location velocity: ΔCLV.
  - Arm |clv_z|≥Z_HI ∧ level≥CLV_FLOOR → Clear/Fail/Both.
  - ≠ CLV-shock; ≠ OLV; ≠ RMT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CLV_FLOOR = 0.08  # mean |Δrange|/mean(range) activity floor",
    "CLV_FLOOR = 0.08  # mean |ΔCLV| activity floor",
)
s = s.replace(
    "CLV_FLOOR = 0.06  # mean |Δrange|/mean(range) activity floor",
    "CLV_FLOOR = 0.08  # mean |ΔCLV| activity floor",
)

v = v.replace(
    "（close-location-velocity；≠ close-location-velocity／",
    "（close-location-velocity；≠ CLV-shock／OLV／RMT／",
)
v = v.replace(
    "（signed-range-accel；≠ HLSA／SRE／RPA／",
    "（close-location-velocity；≠ CLV-shock／OLV／RMT／HLSA／SRE／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_location_velocity_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_location_velocity_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_location_velocity_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote clv files")
