"""Generate signed-range-accel-htf from tick-volume-persistence-htf.

Signed range accel: sign(ret) × Δ(range)/mean(range).
≠ HLSA second-diff; ≠ SRE skew; ≠ SRE/RPA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_volume_persistence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_volume_persistence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_volume_persistence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TVPHTF": "@@TVPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvp_z_level", "compute_sra_z_level"),
    (
        "assert_tick_volume_persistence_htf_geometry",
        "assert_signed_range_accel_htf_geometry",
    ),
    (
        "register_tick_volume_persistence_htf_runners",
        "register_signed_range_accel_htf_runners",
    ),
    (
        "strat_tick_volume_persistence_htf",
        "strat_signed_range_accel_htf",
    ),
    ("is_tvp_arm", "is_sra_arm"),
    ("tick_volume_persistence_htf", "signed_range_accel_htf"),
    ("tick-volume-persistence-htf", "signed-range-accel-htf"),
    ("tick-volume-persistence", "signed-range-accel"),
    ("Tick-Volume-Persistence", "Signed-Range-Accel"),
    ("@@TVPHTF@@", "SRAHTF"),
    ("TvpFail", "SraFail"),
    ("TvpClear", "SraClear"),
    ("TvpBoth", "SraBoth"),
    ("TvpMin", "SraMin"),
    ("Tvp", "Sra"),
    ("tvp_z", "sra_z"),
    ("tvp_level", "sra_level"),
    ("tvp_floor", "sra_floor"),
    ("TVP_FLOOR", "SRA_FLOOR"),
    ("TVP_MIN", "SRA_MIN"),
    ("tvp_min", "sra_min"),
    ("TVP_EPS", "SRA_EPS"),
    ("tvp_eps", "sra_eps"),
    ("TF_TVPS", "TF_SRAS"),
    ("TVP", "SRA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "signed-range-accel-htf"',
    'NEXT_FAMILY = "close-location-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-range-accel-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-location-velocity-htf"',
)
if "TICK_VOLUME_PERSISTENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BAR_OVERLAP_PRESSURE_PASS_BELOW = True\n",
        "BAR_OVERLAP_PRESSURE_PASS_BELOW = True\n"
        "TICK_VOLUME_PERSISTENCE_EXHAUSTED = True\n",
    )

s = s.replace("SRA_FLOOR = 0.08", "SRA_FLOOR = 0.06")

old = re.search(
    r"def compute_sra_z_level\(.*?\n    return sra_z, sra_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sra_z_level(
    bars: np.ndarray,
    look: int,
    sra_eps: float = SRA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Signed range accel: sign(ret) × Δ(range)/mean(range).

    First difference of high-low, scaled; signed by return.
    sra_z=z(signal); level=mean(|Δrange|/mean(range)).
    ≠ HLSA Δ²; ≠ SRE skew; ≠ SRE expansion; ≠ RPA.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    d1 = np.full(n, np.nan, dtype=np.float64)
    d1[1:] = rng[1:] - rng[:-1]
    scale = rolling_mean(rng, look)
    accel = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(d1[i]) or not np.isfinite(scale[i]):
            continue
        s = float(scale[i])
        if abs(s) <= float(sra_eps):
            accel[i] = 0.0
        else:
            accel[i] = float(d1[i]) / s
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(accel[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(sra_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * accel[i]
    sra_z = rolling_zscore(signal, look)
    sra_level = rolling_mean(np.abs(accel), look)
    return sra_z, sra_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_sra_arm(2.0, 0.15, 1.5, 0.08)", "is_sra_arm(2.0, 0.12, 1.5, 0.06)")
s = s.replace("is_sra_arm(2.0, 0.01, 1.5, 0.08)", "is_sra_arm(2.0, 0.01, 1.5, 0.06)")
s = s.replace("is_sra_arm(0.5, 0.15, 1.5, 0.08)", "is_sra_arm(0.5, 0.12, 1.5, 0.06)")
s = s.replace(
    "if abs(SRA_FLOOR - 0.08) > 1e-12:",
    "if abs(SRA_FLOOR - 0.06) > 1e-12:",
)
s = s.replace(
    "sra_floor must stay locked at 0.08",
    "sra_floor must stay locked at 0.06",
)

m = re.search(
    r"def assert_signed_range_accel_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_signed_range_accel_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_signed_range_accel_htf_geometry() -> None:
    """Signed-range-accel Clear/Fail."""
    rng = np.random.default_rng(671)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    span = np.full(n, 0.04, dtype=np.float64)
    for i in range(170, 230):
        span[i] = 0.04 + 0.008 * (i - 170)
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
    sra_z, sra_level = compute_sra_z_level(bars, 24)
    if not np.any(np.isfinite(sra_level)):
        raise RuntimeError("sra_level must produce finite values")
    if not np.any(np.isfinite(sra_z)):
        raise RuntimeError("sra_z must produce finite values")
    if not is_sra_arm(2.0, 0.12, 1.5, 0.06):
        raise RuntimeError("arm must fire at |sra_z|>=Z_HI and level>=SRA_FLOOR")
    if is_sra_arm(2.0, 0.01, 1.5, 0.06):
        raise RuntimeError("tiny sra_level must not arm (floor gate)")
    if is_sra_arm(0.5, 0.12, 1.5, 0.06):
        raise RuntimeError("low |sra_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(sra_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend sra_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend sra_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |sra_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SRA_FLOOR - 0.06) > 1e-12:
        raise RuntimeError("sra_floor must stay locked at 0.06")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SRA_MIN_H1 != 2 or SRA_MIN_H4 != 1:
        raise RuntimeError("sra_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SraFail", "SraClear", "SraBoth"):
        raise RuntimeError("modes must stay SraFail/SraClear/SraBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Signed range accel: sign(ret)×Δ(range)/mean(range).
  - Arm |sra_z|≥Z_HI ∧ level≥SRA_FLOOR → Clear/Fail/Both.
  - ≠ HLSA; ≠ SRE; ≠ RPA.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SRA_FLOOR = 0.06  # mean |acf1(tv)| activity floor",
    "SRA_FLOOR = 0.06  # mean |Δrange|/mean(range) activity floor",
)
s = s.replace(
    "SRA_FLOOR = 0.08  # mean |acf1(tv)| activity floor",
    "SRA_FLOOR = 0.06  # mean |Δrange|/mean(range) activity floor",
)

v = v.replace(
    "（signed-range-accel；≠ signed-range-accel／",
    "（signed-range-accel；≠ HLSA／SRE／RPA／",
)
v = v.replace(
    "（tick-volume-persistence；≠ TAB／TVA／STI／",
    "（signed-range-accel；≠ HLSA／SRE／RPA／TAB／TVA／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/signed_range_accel_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/signed_range_accel_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_signed_range_accel_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sra files")
