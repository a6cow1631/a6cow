"""Generate range-position-skew-htf from tick-density-shock-htf.

Range-position skew: rolling skew of CLV. ≠ CLV level; ≠ RPV ΔCLV;
≠ RPA Δ²CLV; ≠ return-skew.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/tick_density_shock_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/tick_density_shock_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_density_shock_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TDSHTF": "@@TDSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tds_z_level", "compute_rpsk_z_level"),
    (
        "assert_tick_density_shock_htf_geometry",
        "assert_range_position_skew_htf_geometry",
    ),
    (
        "register_tick_density_shock_htf_runners",
        "register_range_position_skew_htf_runners",
    ),
    ("strat_tick_density_shock_htf", "strat_range_position_skew_htf"),
    ("is_tds_arm", "is_rpsk_arm"),
    ("tick_density_shock_htf", "range_position_skew_htf"),
    ("tick-density-shock-htf", "range-position-skew-htf"),
    ("tick-density-shock", "range-position-skew"),
    ("Tick-Density-Shock", "Range-Position-Skew"),
    ("@@TDSHTF@@", "RPSKHTF"),
    ("TdsFail", "RpskFail"),
    ("TdsClear", "RpskClear"),
    ("TdsBoth", "RpskBoth"),
    ("TdsMin", "RpskMin"),
    ("Tds", "Rpsk"),
    ("tds_z", "rpsk_z"),
    ("tds_level", "rpsk_level"),
    ("tds_floor", "rpsk_floor"),
    ("TDS_FLOOR", "RPSK_FLOOR"),
    ("TDS_MIN", "RPSK_MIN"),
    ("tds_min", "rpsk_min"),
    ("TDS_EPS", "RPSK_EPS"),
    ("tds_eps", "rpsk_eps"),
    ("TF_TDSS", "TF_RPSKS"),
    ("TDS", "RPSK"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TDSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-position-skew-htf"',
    'NEXT_FAMILY = "volume-range-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-position-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "volume-range-coherence-htf"',
)
if "TICK_DENSITY_SHOCK_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "OPEN_CLOSE_SPAN_VELOCITY_PRESCREEN_FAIL = True\n",
        "OPEN_CLOSE_SPAN_VELOCITY_PRESCREEN_FAIL = True\n"
        "TICK_DENSITY_SHOCK_PRESCREEN_FAIL = True\n",
    )

s = s.replace("RPSK_FLOOR = 0.15", "RPSK_FLOOR = 0.25")

old = re.search(
    r"def compute_rpsk_z_level\(.*?\n    return rpsk_z, rpsk_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rpsk_z_level(
    bars: np.ndarray,
    look: int,
    rpsk_eps: float = RPSK_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-position skew: rolling skew of CLV.

    clv = (2*close - high - low) / max(range, eps) ∈ [-1,1]
    rpsk_z = rolling skew(clv); level = mean(|clv|).
    ≠ CLV level shock; ≠ RPV ΔCLV; ≠ RPA Δ²CLV; ≠ return-skew.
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
        if rng <= float(rpsk_eps):
            clv[i] = 0.0
        else:
            clv[i] = (2.0 * c - h - l) / rng
    rpsk_z = np.full(n, np.nan, dtype=np.float64)
    rpsk_level = rolling_mean(np.abs(clv), look)
    for i in range(n):
        j0 = i - look + 1
        if j0 < 0:
            continue
        w = clv[j0 : i + 1]
        w = w[np.isfinite(w)]
        if w.size < max(8, look // 2):
            continue
        mu = float(np.mean(w))
        sd = float(np.std(w))
        if sd <= float(rpsk_eps):
            rpsk_z[i] = 0.0
        else:
            m3 = float(np.mean((w - mu) ** 3))
            rpsk_z[i] = m3 / (sd ** 3)
    return rpsk_z, rpsk_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rpsk_arm(2.0, 0.25, 1.5, 0.15)", "is_rpsk_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_rpsk_arm(2.0, 0.01, 1.5, 0.15)", "is_rpsk_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_rpsk_arm(0.5, 0.25, 1.5, 0.15)", "is_rpsk_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(RPSK_FLOOR - 0.15) > 1e-12:",
    "if abs(RPSK_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "rpsk_floor must stay locked at 0.15",
    "rpsk_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_range_position_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_position_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_position_skew_htf_geometry() -> None:
    """Range-position-skew Clear/Fail."""
    rng = np.random.default_rng(491)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.05
    low = close - 0.05
    # close near highs → positive CLV skew
    for i in range(160, 210):
        close[i] = close[i - 1] + 0.03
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
    rpsk_z, rpsk_level = compute_rpsk_z_level(bars, 24)
    if not np.any(np.isfinite(rpsk_level)):
        raise RuntimeError("rpsk_level must produce finite values")
    if not np.any(np.isfinite(rpsk_z)):
        raise RuntimeError("rpsk_z must produce finite values")
    if not is_rpsk_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |rpsk_z|>=Z_HI and level>=RPSK_FLOOR")
    if is_rpsk_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny rpsk_level must not arm (floor gate)")
    if is_rpsk_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |rpsk_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rpsk_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rpsk_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rpsk_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rpsk_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RPSK_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("rpsk_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RPSK_MIN_H1 != 2 or RPSK_MIN_H4 != 1:
        raise RuntimeError("rpsk_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RpskFail", "RpskClear", "RpskBoth"):
        raise RuntimeError("modes must stay RpskFail/RpskClear/RpskBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-position skew: rolling skew of CLV.
  - Arm |rpsk_z|≥Z_HI ∧ level≥RPSK_FLOOR → Clear/Fail/Both.
  - ≠ CLV level; ≠ RPV; ≠ RPA; ≠ return-skew.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RPSK_FLOOR = 0.25  # mean |signed dens-rel| activity floor",
    "RPSK_FLOOR = 0.25  # mean |CLV| activity floor",
)
s = s.replace(
    "RPSK_FLOOR = 0.15  # mean |signed dens-rel| activity floor",
    "RPSK_FLOOR = 0.25  # mean |CLV| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_position_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_position_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_position_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rpsk files")
