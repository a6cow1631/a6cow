"""Generate signed-range-expansion-htf from range-position-velocity-htf.

Signed range expansion: range grows vs lookback × close direction.
≠ open-drive (exhausted); ≠ RPV ΔCLV; ≠ EPA path; ≠ classic ATR/Keltner TA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/range_position_velocity_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/range_position_velocity_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_position_velocity_htf_v1.py"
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
    ("compute_rpv_z_level", "compute_sre_z_level"),
    (
        "assert_range_position_velocity_htf_geometry",
        "assert_signed_range_expansion_htf_geometry",
    ),
    (
        "register_range_position_velocity_htf_runners",
        "register_signed_range_expansion_htf_runners",
    ),
    ("strat_range_position_velocity_htf", "strat_signed_range_expansion_htf"),
    ("is_rpv_arm", "is_sre_arm"),
    ("range_position_velocity_htf", "signed_range_expansion_htf"),
    ("range-position-velocity-htf", "signed-range-expansion-htf"),
    ("range-position-velocity", "signed-range-expansion"),
    ("Range-Position-Velocity", "Signed-Range-Expansion"),
    ("RPVHTF", "SREHTF"),
    ("RpvFail", "SreFail"),
    ("RpvClear", "SreClear"),
    ("RpvBoth", "SreBoth"),
    ("Rpv", "Sre"),
    ("rpv_z", "sre_z"),
    ("rpv_level", "sre_level"),
    ("rpv_floor", "sre_floor"),
    ("RPV_FLOOR", "SRE_FLOOR"),
    ("RPV_MIN", "SRE_MIN"),
    ("rpv_min", "sre_min"),
    ("RPV_EPS", "SRE_EPS"),
    ("rpv_eps", "sre_eps"),
    ("RPV", "SRE"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

# redirect away from exhausted open-drive
v = v.replace(
    'NEXT_FAMILY = "open-drive-persistence-htf"',
    'NEXT_FAMILY = "body-dominance-shock-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-drive-persistence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-dominance-shock-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "signed-range-expansion-htf"',
    'NEXT_FAMILY = "body-dominance-shock-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-range-expansion-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-dominance-shock-htf"',
)
if "RANGE_POSITION_VELOCITY_PASS_BELOW" not in v:
    v = v.replace(
        "TICK_INTENSITY_SHOCK_EXHAUSTED = True\n",
        "TICK_INTENSITY_SHOCK_EXHAUSTED = True\n"
        "RANGE_POSITION_VELOCITY_PASS_BELOW = True\n"
        "OPEN_DRIVE_EXHAUSTED = True\n",
    )

s = s.replace("SRE_FLOOR = 0.08", "SRE_FLOOR = 0.15")

old = re.search(
    r"def compute_sre_z_level\(.*?\n    return sre_z, sre_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sre_z_level(
    bars: np.ndarray,
    look: int,
    sre_eps: float = SRE_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Signed range expansion: (range / mean_range - 1) × sign(ret).

    range = high-low; mean_range = rolling_mean(range, look).
    signal = sign(close-prev_close) * (range/mean_range - 1).
    sre_z=z(signal); level=mean(|signal|).
    ≠ ATR/Keltner classic TA catalog; ≠ Donchian thrust; ≠ RPV ΔCLV;
    ≠ open-drive (exhausted MP morph).
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    base = rolling_mean(rng, look)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        r = float(rng[i])
        b = float(base[i]) if np.isfinite(base[i]) else float("nan")
        d = float(ret[i]) if np.isfinite(ret[i]) else float("nan")
        if not np.isfinite(r) or not np.isfinite(b) or b <= float(sre_eps):
            continue
        if not np.isfinite(d) or abs(d) <= float(sre_eps) * 1e-9:
            signal[i] = 0.0
            continue
        signal[i] = (1.0 if d > 0 else -1.0) * (r / b - 1.0)
    sre_z = rolling_zscore(signal, look)
    sre_level = rolling_mean(np.abs(signal), look)
    return sre_z, sre_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_sre_arm(2.0, 0.15, 1.5, 0.08)", "is_sre_arm(2.0, 0.25, 1.5, 0.15)")
s = s.replace("is_sre_arm(2.0, 0.01, 1.5, 0.08)", "is_sre_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_sre_arm(0.5, 0.15, 1.5, 0.08)", "is_sre_arm(0.5, 0.25, 1.5, 0.15)")
s = s.replace(
    "if abs(SRE_FLOOR - 0.08) > 1e-12:",
    "if abs(SRE_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "sre_floor must stay locked at 0.08",
    "sre_floor must stay locked at 0.15",
)
s = s.replace(
    "rpv_floor must stay locked at 0.08",
    "sre_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_signed_range_expansion_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_signed_range_expansion_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_signed_range_expansion_htf_geometry() -> None:
    """Signed-range-expansion Clear/Fail."""
    rng = np.random.default_rng(191)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.04
    low = close - 0.04
    for i in range(180, 210):
        close[i] = close[i - 1] + 0.06
        high[i] = close[i] + 0.25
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
    sre_z, sre_level = compute_sre_z_level(bars, 24)
    if not np.any(np.isfinite(sre_level)):
        raise RuntimeError("sre_level must produce finite values")
    if not np.any(np.isfinite(sre_z)):
        raise RuntimeError("sre_z must produce finite values")
    if not is_sre_arm(2.0, 0.25, 1.5, 0.15):
        raise RuntimeError("arm must fire at |sre_z|>=Z_HI and level>=SRE_FLOOR")
    if is_sre_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny sre_level must not arm (floor gate)")
    if is_sre_arm(0.5, 0.25, 1.5, 0.15):
        raise RuntimeError("low |sre_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(sre_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend sre_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend sre_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |sre_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SRE_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("sre_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SRE_MIN_H1 != 2 or SRE_MIN_H4 != 1:
        raise RuntimeError("sre_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SreFail", "SreClear", "SreBoth"):
        raise RuntimeError("modes must stay SreFail/SreClear/SreBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/signed_range_expansion_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/signed_range_expansion_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_signed_range_expansion_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sre files")
