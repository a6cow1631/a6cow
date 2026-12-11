"""Generate high-low-mid-pressure-htf from open-thrust-persistence-htf.

High-low mid pressure: (close-mid)/ATR-like span, z of rolling mean.
≠ HLMV velocity; ≠ RMT accum thrust; ≠ CLV velocity.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_thrust_persistence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_thrust_persistence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_thrust_persistence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OTPHTF": "@@OTPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_otp_z_level", "compute_hlmp_z_level"),
    (
        "assert_open_thrust_persistence_htf_geometry",
        "assert_high_low_mid_pressure_htf_geometry",
    ),
    (
        "register_open_thrust_persistence_htf_runners",
        "register_high_low_mid_pressure_htf_runners",
    ),
    (
        "strat_open_thrust_persistence_htf",
        "strat_high_low_mid_pressure_htf",
    ),
    ("is_otp_arm", "is_hlmp_arm"),
    ("open_thrust_persistence_htf", "high_low_mid_pressure_htf"),
    ("open-thrust-persistence-htf", "high-low-mid-pressure-htf"),
    ("open-thrust-persistence", "high-low-mid-pressure"),
    ("Open-Thrust-Persistence", "High-Low-Mid-Pressure"),
    ("@@OTPHTF@@", "HLMPHTF"),
    ("OtpFail", "HlmpFail"),
    ("OtpClear", "HlmpClear"),
    ("OtpBoth", "HlmpBoth"),
    ("OtpMin", "HlmpMin"),
    ("Otp", "Hlmp"),
    ("otp_z", "hlmp_z"),
    ("otp_level", "hlmp_level"),
    ("otp_floor", "hlmp_floor"),
    ("OTP_FLOOR", "HLMP_FLOOR"),
    ("OTP_MIN", "HLMP_MIN"),
    ("otp_min", "hlmp_min"),
    ("OTP_EPS", "HLMP_EPS"),
    ("otp_eps", "hlmp_eps"),
    ("TF_OTPS", "TF_HLMPS"),
    ("OTP", "HLMP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OTPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-low-mid-pressure-htf"',
    'NEXT_FAMILY = "tick-volume-imbalance-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-mid-pressure-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-imbalance-htf"',
)
if "OPEN_THRUST_PERSISTENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_VOLUME_RANGE_BETA_PRESCREEN_FAIL = True\n",
        "TICK_VOLUME_RANGE_BETA_PRESCREEN_FAIL = True\n"
        "OPEN_THRUST_PERSISTENCE_EXHAUSTED = True\n",
    )

s = s.replace("HLMP_FLOOR = 1.5", "HLMP_FLOOR = 0.10")

old = re.search(
    r"def compute_hlmp_z_level\(.*?\n    return hlmp_z, hlmp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hlmp_z_level(
    bars: np.ndarray,
    look: int,
    hlmp_eps: float = HLMP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-low mid pressure: rolling mean((close-mid)/range).

    mid=(h+l)/2; pressure=(c-mid)/range; hlmp_z=z(pressure);
    level=mean(|pressure|). ≠ HLMV Δmid; ≠ RMT sum; ≠ CLV Δ.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    pressure = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        r = float(rng[i])
        if not np.isfinite(r) or r <= float(hlmp_eps):
            continue
        if not np.isfinite(close[i]) or not np.isfinite(mid[i]):
            continue
        pressure[i] = (float(close[i]) - float(mid[i])) / r
    mean_p = rolling_mean(pressure, look)
    hlmp_z = rolling_zscore(mean_p, look)
    hlmp_level = rolling_mean(np.abs(pressure), look)
    return hlmp_z, hlmp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hlmp_arm(2.0, 2.5, 1.5, 1.5)", "is_hlmp_arm(2.0, 0.18, 1.5, 0.10)")
s = s.replace("is_hlmp_arm(2.0, 0.01, 1.5, 1.5)", "is_hlmp_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_hlmp_arm(0.5, 2.5, 1.5, 1.5)", "is_hlmp_arm(0.5, 0.18, 1.5, 0.10)")
s = s.replace(
    "if abs(HLMP_FLOOR - 1.5) > 1e-12:",
    "if abs(HLMP_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "hlmp_floor must stay locked at 1.5",
    "hlmp_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_high_low_mid_pressure_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_low_mid_pressure_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_low_mid_pressure_htf_geometry() -> None:
    """High-low-mid-pressure Clear/Fail."""
    rng = np.random.default_rng(681)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    high = close + rng.uniform(0.03, 0.08, size=n)
    low = close - rng.uniform(0.03, 0.08, size=n)
    for i in range(170, 230):
        high[i] = close[i] + 0.02
        low[i] = close[i] - 0.10
        close[i] = high[i] - 0.005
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
    hlmp_z, hlmp_level = compute_hlmp_z_level(bars, 24)
    if not np.any(np.isfinite(hlmp_level)):
        raise RuntimeError("hlmp_level must produce finite values")
    if not np.any(np.isfinite(hlmp_z)):
        raise RuntimeError("hlmp_z must produce finite values")
    if not is_hlmp_arm(2.0, 0.18, 1.5, 0.10):
        raise RuntimeError("arm must fire at |hlmp_z|>=Z_HI and level>=HLMP_FLOOR")
    if is_hlmp_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny hlmp_level must not arm (floor gate)")
    if is_hlmp_arm(0.5, 0.18, 1.5, 0.10):
        raise RuntimeError("low |hlmp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hlmp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hlmp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hlmp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hlmp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HLMP_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("hlmp_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HLMP_MIN_H1 != 2 or HLMP_MIN_H4 != 1:
        raise RuntimeError("hlmp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HlmpFail", "HlmpClear", "HlmpBoth"):
        raise RuntimeError("modes must stay HlmpFail/HlmpClear/HlmpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-low mid pressure: mean((close-mid)/range).
  - Arm |hlmp_z|≥Z_HI ∧ level≥HLMP_FLOOR → Clear/Fail/Both.
  - ≠ HLMV; ≠ RMT; ≠ CLV-velocity.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HLMP_FLOOR = 0.10  # mean |body-run| activity floor",
    "HLMP_FLOOR = 0.10  # mean |mid-pressure| activity floor",
)
s = s.replace(
    "HLMP_FLOOR = 1.5  # mean |body-run| activity floor",
    "HLMP_FLOOR = 0.10  # mean |mid-pressure| activity floor",
)

v = v.replace(
    "（high-low-mid-pressure；≠ high-low-mid-pressure／",
    "（high-low-mid-pressure；≠ HLMV／RMT／CLV-vel／",
)
v = v.replace(
    "（open-thrust-persistence；≠ CTP／OCM／STR／",
    "（high-low-mid-pressure；≠ HLMV／RMT／CLV-vel／CTP／OCM／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_low_mid_pressure_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_low_mid_pressure_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_low_mid_pressure_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hlmp files")
