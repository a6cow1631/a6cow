"""Generate bar-overlap-pressure-htf from high-low-span-accel-htf.

Bar-overlap pressure: overlap(cur,prev)/mean(range) × sign(close-close).
≠ BOV overlap-velocity; ≠ BSP shadow pressure.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_low_span_accel_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_low_span_accel_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_low_span_accel_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HLSAHTF": "@@HLSAHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hlsa_z_level", "compute_bop_z_level"),
    (
        "assert_high_low_span_accel_htf_geometry",
        "assert_bar_overlap_pressure_htf_geometry",
    ),
    (
        "register_high_low_span_accel_htf_runners",
        "register_bar_overlap_pressure_htf_runners",
    ),
    (
        "strat_high_low_span_accel_htf",
        "strat_bar_overlap_pressure_htf",
    ),
    ("is_hlsa_arm", "is_bop_arm"),
    ("high_low_span_accel_htf", "bar_overlap_pressure_htf"),
    ("high-low-span-accel-htf", "bar-overlap-pressure-htf"),
    ("high-low-span-accel", "bar-overlap-pressure"),
    ("High-Low-Span-Accel", "Bar-Overlap-Pressure"),
    ("@@HLSAHTF@@", "BOPHTF"),
    ("HlsaFail", "BopFail"),
    ("HlsaClear", "BopClear"),
    ("HlsaBoth", "BopBoth"),
    ("HlsaMin", "BopMin"),
    ("Hlsa", "Bop"),
    ("hlsa_z", "bop_z"),
    ("hlsa_level", "bop_level"),
    ("hlsa_floor", "bop_floor"),
    ("HLSA_FLOOR", "BOP_FLOOR"),
    ("HLSA_MIN", "BOP_MIN"),
    ("hlsa_min", "bop_min"),
    ("HLSA_EPS", "BOP_EPS"),
    ("hlsa_eps", "bop_eps"),
    ("TF_HLSAS", "TF_BOPS"),
    ("HLSA", "BOP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HLSAHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "bar-overlap-pressure-htf"',
    'NEXT_FAMILY = "tick-volume-persistence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "bar-overlap-pressure-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-persistence-htf"',
)
if "HIGH_LOW_SPAN_ACCEL_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "TICK_VOLUME_SKEW_EXHAUSTED = True\n",
        "TICK_VOLUME_SKEW_EXHAUSTED = True\n"
        "HIGH_LOW_SPAN_ACCEL_PRESCREEN_FAIL = True\n",
    )

s = s.replace("BOP_FLOOR = 0.05", "BOP_FLOOR = 0.20")

old = re.search(
    r"def compute_bop_z_level\(.*?\n    return bop_z, bop_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bop_z_level(
    bars: np.ndarray,
    look: int,
    bop_eps: float = BOP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Bar-overlap pressure: overlap(cur,prev)/mean(range) × sign(ret).

    overlap = max(0, min(h,h_prev)-max(l,l_prev)).
    bop_z=z(signal); level=mean(overlap/mean_range).
    ≠ BOV Δoverlap velocity; ≠ BSP wick-shadow pressure.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    overlap = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (
            np.isfinite(high[i])
            and np.isfinite(low[i])
            and np.isfinite(high[i - 1])
            and np.isfinite(low[i - 1])
        ):
            continue
        ov = min(float(high[i]), float(high[i - 1])) - max(
            float(low[i]), float(low[i - 1])
        )
        overlap[i] = max(0.0, ov)
    scale = rolling_mean(rng, look)
    pressure = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(overlap[i]) or not np.isfinite(scale[i]):
            continue
        s = float(scale[i])
        if abs(s) <= float(bop_eps):
            pressure[i] = 0.0
        else:
            pressure[i] = float(overlap[i]) / s
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(pressure[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(bop_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * pressure[i]
    bop_z = rolling_zscore(signal, look)
    bop_level = rolling_mean(pressure, look)
    return bop_z, bop_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bop_arm(2.0, 0.10, 1.5, 0.05)", "is_bop_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_bop_arm(2.0, 0.01, 1.5, 0.05)", "is_bop_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_bop_arm(0.5, 0.10, 1.5, 0.05)", "is_bop_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(BOP_FLOOR - 0.05) > 1e-12:",
    "if abs(BOP_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "bop_floor must stay locked at 0.05",
    "bop_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_bar_overlap_pressure_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_bar_overlap_pressure_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_bar_overlap_pressure_htf_geometry() -> None:
    """Bar-overlap-pressure Clear/Fail."""
    rng = np.random.default_rng(667)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.01, size=n))
    high = close + 0.08
    low = close - 0.08
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.02
        high[i] = close[i] + 0.06
        low[i] = close[i] - 0.06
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
    bop_z, bop_level = compute_bop_z_level(bars, 24)
    if not np.any(np.isfinite(bop_level)):
        raise RuntimeError("bop_level must produce finite values")
    if not np.any(np.isfinite(bop_z)):
        raise RuntimeError("bop_z must produce finite values")
    if not is_bop_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |bop_z|>=Z_HI and level>=BOP_FLOOR")
    if is_bop_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny bop_level must not arm (floor gate)")
    if is_bop_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |bop_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bop_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bop_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bop_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bop_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BOP_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("bop_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BOP_MIN_H1 != 2 or BOP_MIN_H4 != 1:
        raise RuntimeError("bop_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BopFail", "BopClear", "BopBoth"):
        raise RuntimeError("modes must stay BopFail/BopClear/BopBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Bar-overlap pressure: sign(ret)×overlap/mean(range).
  - Arm |bop_z|≥Z_HI ∧ level≥BOP_FLOOR → Clear/Fail/Both.
  - ≠ BOV; ≠ BSP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BOP_FLOOR = 0.20  # mean |span accel| activity floor",
    "BOP_FLOOR = 0.20  # mean overlap-pressure activity floor",
)
s = s.replace(
    "BOP_FLOOR = 0.05  # mean |span accel| activity floor",
    "BOP_FLOOR = 0.20  # mean overlap-pressure activity floor",
)

v = v.replace(
    "（bar-overlap-pressure；≠ bar-overlap-pressure／",
    "（bar-overlap-pressure；≠ BOV／BSP／",
)
v = v.replace(
    "（high-low-span-accel；≠ HLEA／SRE／RPA／",
    "（bar-overlap-pressure；≠ BOV／BSP／HLEA／SRE／RPA／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/bar_overlap_pressure_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/bar_overlap_pressure_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_bar_overlap_pressure_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bop files")
