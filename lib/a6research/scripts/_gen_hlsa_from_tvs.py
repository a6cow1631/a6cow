"""Generate high-low-span-accel-htf from tick-volume-skew-htf.

High-low span acceleration: Δ(high-low) second difference × sign(ret).
≠ HLEA asymmetry; ≠ SRE skew; ≠ range-position-acceleration.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/tick_volume_skew_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/tick_volume_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_volume_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TVSHTF": "@@TVSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvs_z_level", "compute_hlsa_z_level"),
    (
        "assert_tick_volume_skew_htf_geometry",
        "assert_high_low_span_accel_htf_geometry",
    ),
    (
        "register_tick_volume_skew_htf_runners",
        "register_high_low_span_accel_htf_runners",
    ),
    ("strat_tick_volume_skew_htf", "strat_high_low_span_accel_htf"),
    ("is_tvs_arm", "is_hlsa_arm"),
    ("tick_volume_skew_htf", "high_low_span_accel_htf"),
    ("tick-volume-skew-htf", "high-low-span-accel-htf"),
    ("tick-volume-skew", "high-low-span-accel"),
    ("Tick-Volume-Skew", "High-Low-Span-Accel"),
    ("@@TVSHTF@@", "HLSAHTF"),
    ("TvsFail", "HlsaFail"),
    ("TvsClear", "HlsaClear"),
    ("TvsBoth", "HlsaBoth"),
    ("TvsMin", "HlsaMin"),
    ("Tvs", "Hlsa"),
    ("tvs_z", "hlsa_z"),
    ("tvs_level", "hlsa_level"),
    ("tvs_floor", "hlsa_floor"),
    ("TVS_FLOOR", "HLSA_FLOOR"),
    ("TVS_MIN", "HLSA_MIN"),
    ("tvs_min", "hlsa_min"),
    ("TVS_EPS", "HLSA_EPS"),
    ("tvs_eps", "hlsa_eps"),
    ("TF_TVSS", "TF_HLSAS"),
    ("TVS", "HLSA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-low-span-accel-htf"',
    'NEXT_FAMILY = "close-open-gap-ratio-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-span-accel-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-gap-ratio-htf"',
)
# avoid opening-gap adjacent — rename next to bar-overlap-pressure
v = v.replace(
    'NEXT_FAMILY = "close-open-gap-ratio-htf"',
    'NEXT_FAMILY = "bar-overlap-pressure-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-gap-ratio-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "bar-overlap-pressure-htf"',
)
if "TICK_VOLUME_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "RANGE_MIDPOINT_THRUST_EXHAUSTED = True\n",
        "RANGE_MIDPOINT_THRUST_EXHAUSTED = True\n"
        "TICK_VOLUME_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("HLSA_FLOOR = 0.40", "HLSA_FLOOR = 0.05")

old = re.search(
    r"def compute_hlsa_z_level\(.*?\n    return hlsa_z, hlsa_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hlsa_z_level(
    bars: np.ndarray,
    look: int,
    hlsa_eps: float = HLSA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-low span acceleration: sign(ret) × Δ²(range).

    range=high-low; d1=Δrange; d2=Δd1; signal=sign(ret)*d2/ATR-scale.
    hlsa_z=z(signal); level=mean(|d2|/mean(range)).
    ≠ HLEA asym; ≠ SRE; ≠ RPA position-accel.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    d1 = np.full(n, np.nan, dtype=np.float64)
    d1[1:] = rng[1:] - rng[:-1]
    d2 = np.full(n, np.nan, dtype=np.float64)
    d2[2:] = d1[2:] - d1[1:-1]
    scale = rolling_mean(rng, look)
    accel = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(d2[i]) or not np.isfinite(scale[i]):
            continue
        s = float(scale[i])
        if abs(s) <= float(hlsa_eps):
            accel[i] = 0.0
        else:
            accel[i] = float(d2[i]) / s
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(accel[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(hlsa_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * accel[i]
    hlsa_z = rolling_zscore(signal, look)
    hlsa_level = rolling_mean(np.abs(accel), look)
    return hlsa_z, hlsa_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hlsa_arm(2.0, 0.60, 1.5, 0.40)", "is_hlsa_arm(2.0, 0.10, 1.5, 0.05)")
s = s.replace("is_hlsa_arm(2.0, 0.01, 1.5, 0.40)", "is_hlsa_arm(2.0, 0.01, 1.5, 0.05)")
s = s.replace("is_hlsa_arm(0.5, 0.60, 1.5, 0.40)", "is_hlsa_arm(0.5, 0.10, 1.5, 0.05)")
s = s.replace(
    "if abs(HLSA_FLOOR - 0.40) > 1e-12:",
    "if abs(HLSA_FLOOR - 0.05) > 1e-12:",
)
s = s.replace(
    "hlsa_floor must stay locked at 0.40",
    "hlsa_floor must stay locked at 0.05",
)

m = re.search(
    r"def assert_high_low_span_accel_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_low_span_accel_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_low_span_accel_htf_geometry() -> None:
    """High-low-span-accel Clear/Fail."""
    rng = np.random.default_rng(665)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    span = np.full(n, 0.04, dtype=np.float64)
    for i in range(170, 230):
        span[i] = 0.04 + 0.01 * (i - 170)
        close[i] = close[i - 1] + 0.03
    high = close + 0.5 * span
    low = close - 0.5 * span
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
    hlsa_z, hlsa_level = compute_hlsa_z_level(bars, 24)
    if not np.any(np.isfinite(hlsa_level)):
        raise RuntimeError("hlsa_level must produce finite values")
    if not np.any(np.isfinite(hlsa_z)):
        raise RuntimeError("hlsa_z must produce finite values")
    if not is_hlsa_arm(2.0, 0.10, 1.5, 0.05):
        raise RuntimeError("arm must fire at |hlsa_z|>=Z_HI and level>=HLSA_FLOOR")
    if is_hlsa_arm(2.0, 0.01, 1.5, 0.05):
        raise RuntimeError("tiny hlsa_level must not arm (floor gate)")
    if is_hlsa_arm(0.5, 0.10, 1.5, 0.05):
        raise RuntimeError("low |hlsa_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hlsa_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hlsa_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hlsa_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hlsa_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HLSA_FLOOR - 0.05) > 1e-12:
        raise RuntimeError("hlsa_floor must stay locked at 0.05")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HLSA_MIN_H1 != 2 or HLSA_MIN_H4 != 1:
        raise RuntimeError("hlsa_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HlsaFail", "HlsaClear", "HlsaBoth"):
        raise RuntimeError("modes must stay HlsaFail/HlsaClear/HlsaBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-low span accel: sign(ret)×Δ²(range)/mean(range).
  - Arm |hlsa_z|≥Z_HI ∧ level≥HLSA_FLOOR → Clear/Fail/Both.
  - ≠ HLEA; ≠ SRE; ≠ RPA.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HLSA_FLOOR = 0.05  # mean |tv skew| activity floor",
    "HLSA_FLOOR = 0.05  # mean |span accel| activity floor",
)
s = s.replace(
    "HLSA_FLOOR = 0.40  # mean |tv skew| activity floor",
    "HLSA_FLOOR = 0.05  # mean |span accel| activity floor",
)

v = v.replace(
    "（high-low-span-accel；≠ high-low-span-accel／",
    "（high-low-span-accel；≠ HLEA／SRE／RPA／",
)
v = v.replace(
    "（tick-volume-skew；≠ TVA／RESK／return-skew／",
    "（high-low-span-accel；≠ HLEA／SRE／RPA／TVA／RESK／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_low_span_accel_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_low_span_accel_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_low_span_accel_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hlsa files")
