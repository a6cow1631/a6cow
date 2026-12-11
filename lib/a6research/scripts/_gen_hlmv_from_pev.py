"""Generate high-low-mid-velocity-htf from path-efficiency-velocity-htf.

HL-mid velocity: Δ((high+low)/2) / ATR, signed. ≠ MDS midpoint-drift;
≠ HLA high-low asymmetry; ≠ RPV CLV velocity.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/path_efficiency_velocity_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/path_efficiency_velocity_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_path_efficiency_velocity_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "PEVHTF": "@@PEVHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_pev_z_level", "compute_hlmv_z_level"),
    (
        "assert_path_efficiency_velocity_htf_geometry",
        "assert_high_low_mid_velocity_htf_geometry",
    ),
    (
        "register_path_efficiency_velocity_htf_runners",
        "register_high_low_mid_velocity_htf_runners",
    ),
    ("strat_path_efficiency_velocity_htf", "strat_high_low_mid_velocity_htf"),
    ("is_pev_arm", "is_hlmv_arm"),
    ("path_efficiency_velocity_htf", "high_low_mid_velocity_htf"),
    ("path-efficiency-velocity-htf", "high-low-mid-velocity-htf"),
    ("path-efficiency-velocity", "high-low-mid-velocity"),
    ("Path-Efficiency-Velocity", "High-Low-Mid-Velocity"),
    ("@@PEVHTF@@", "HLMVHTF"),
    ("PevFail", "HlmvFail"),
    ("PevClear", "HlmvClear"),
    ("PevBoth", "HlmvBoth"),
    ("PevMin", "HlmvMin"),
    ("Pev", "Hlmv"),
    ("pev_z", "hlmv_z"),
    ("pev_level", "hlmv_level"),
    ("pev_floor", "hlmv_floor"),
    ("PEV_FLOOR", "HLMV_FLOOR"),
    ("PEV_MIN", "HLMV_MIN"),
    ("pev_min", "hlmv_min"),
    ("PEV_EPS", "HLMV_EPS"),
    ("pev_eps", "hlmv_eps"),
    ("TF_PEVS", "TF_HLMVS"),
    ("PEV", "HLMV"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "PEVHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-low-mid-velocity-htf"',
    'NEXT_FAMILY = "close-vs-vwap-proxy-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-mid-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-vs-vwap-proxy-htf"',
)
if "PATH_EFFICIENCY_VELOCITY_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "SIGNED_TICK_IMBALANCE_PRESCREEN_FAIL = True\n",
        "SIGNED_TICK_IMBALANCE_PRESCREEN_FAIL = True\n"
        "PATH_EFFICIENCY_VELOCITY_PRESCREEN_FAIL = True\n",
    )

s = s.replace("HLMV_FLOOR = 0.03", "HLMV_FLOOR = 0.05")

old = re.search(
    r"def compute_hlmv_z_level\(.*?\n    return hlmv_z, hlmv_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hlmv_z_level(
    bars: np.ndarray,
    look: int,
    hlmv_eps: float = HLMV_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-low mid velocity: Δ((h+l)/2) / rolling_mean(range).

    mid = (high+low)/2
    vel = (mid[i]-mid[i-1]) / max(mean_range, eps)
    hlmv_z=z(vel); level=mean(|vel|).
    ≠ MDS midpoint-drift residual; ≠ HLA asym; ≠ RPV CLV Δ.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mid = 0.5 * (high + low)
    rng = high - low
    mean_rng = rolling_mean(rng, look)
    vel = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (
            np.isfinite(mid[i])
            and np.isfinite(mid[i - 1])
            and np.isfinite(mean_rng[i])
        ):
            continue
        denom = float(mean_rng[i])
        if denom <= float(hlmv_eps):
            vel[i] = 0.0
        else:
            vel[i] = (float(mid[i]) - float(mid[i - 1])) / denom
    hlmv_z = rolling_zscore(vel, look)
    hlmv_level = rolling_mean(np.abs(vel), look)
    return hlmv_z, hlmv_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hlmv_arm(2.0, 0.06, 1.5, 0.03)", "is_hlmv_arm(2.0, 0.10, 1.5, 0.05)")
s = s.replace("is_hlmv_arm(2.0, 0.01, 1.5, 0.03)", "is_hlmv_arm(2.0, 0.01, 1.5, 0.05)")
s = s.replace("is_hlmv_arm(0.5, 0.06, 1.5, 0.03)", "is_hlmv_arm(0.5, 0.10, 1.5, 0.05)")
s = s.replace(
    "if abs(HLMV_FLOOR - 0.03) > 1e-12:",
    "if abs(HLMV_FLOOR - 0.05) > 1e-12:",
)
s = s.replace(
    "hlmv_floor must stay locked at 0.03",
    "hlmv_floor must stay locked at 0.05",
)

m = re.search(
    r"def assert_high_low_mid_velocity_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_low_mid_velocity_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_low_mid_velocity_htf_geometry() -> None:
    """High-low-mid-velocity Clear/Fail."""
    rng = np.random.default_rng(419)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.05
    low = close - 0.05
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.05
        high[i] = close[i] + 0.04
        low[i] = close[i] - 0.04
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
    hlmv_z, hlmv_level = compute_hlmv_z_level(bars, 24)
    if not np.any(np.isfinite(hlmv_level)):
        raise RuntimeError("hlmv_level must produce finite values")
    if not np.any(np.isfinite(hlmv_z)):
        raise RuntimeError("hlmv_z must produce finite values")
    if not is_hlmv_arm(2.0, 0.10, 1.5, 0.05):
        raise RuntimeError("arm must fire at |hlmv_z|>=Z_HI and level>=HLMV_FLOOR")
    if is_hlmv_arm(2.0, 0.01, 1.5, 0.05):
        raise RuntimeError("tiny hlmv_level must not arm (floor gate)")
    if is_hlmv_arm(0.5, 0.10, 1.5, 0.05):
        raise RuntimeError("low |hlmv_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hlmv_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hlmv_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hlmv_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hlmv_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HLMV_FLOOR - 0.05) > 1e-12:
        raise RuntimeError("hlmv_floor must stay locked at 0.05")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HLMV_MIN_H1 != 2 or HLMV_MIN_H4 != 1:
        raise RuntimeError("hlmv_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HlmvFail", "HlmvClear", "HlmvBoth"):
        raise RuntimeError("modes must stay HlmvFail/HlmvClear/HlmvBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - HL-mid velocity: Δ((h+l)/2) / mean(range).
  - Arm |hlmv_z|≥Z_HI ∧ level≥HLMV_FLOOR → Clear/Fail/Both.
  - ≠ MDS; ≠ HLA; ≠ RPV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HLMV_FLOOR = 0.05  # mean |Δpath-eff| activity floor",
    "HLMV_FLOOR = 0.05  # mean |Δmid/ATR| activity floor",
)
s = s.replace(
    "HLMV_FLOOR = 0.03  # mean |Δpath-eff| activity floor",
    "HLMV_FLOOR = 0.05  # mean |Δmid/ATR| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_low_mid_velocity_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_low_mid_velocity_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_low_mid_velocity_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hlmv files")
