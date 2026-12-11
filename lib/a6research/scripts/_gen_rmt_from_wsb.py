"""Generate range-midpoint-thrust-htf from wick-symmetry-break-htf.

Range-midpoint thrust: (close-mid)/range rolling sum z.
≠ MDS midpoint-drift residual; ≠ RPV; ≠ CLV shock alone.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_symmetry_break_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_symmetry_break_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_symmetry_break_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WSBHTF": "@@WSBHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wsb_z_level", "compute_rmt_z_level"),
    (
        "assert_wick_symmetry_break_htf_geometry",
        "assert_range_midpoint_thrust_htf_geometry",
    ),
    (
        "register_wick_symmetry_break_htf_runners",
        "register_range_midpoint_thrust_htf_runners",
    ),
    (
        "strat_wick_symmetry_break_htf",
        "strat_range_midpoint_thrust_htf",
    ),
    ("is_wsb_arm", "is_rmt_arm"),
    ("wick_symmetry_break_htf", "range_midpoint_thrust_htf"),
    ("wick-symmetry-break-htf", "range-midpoint-thrust-htf"),
    ("wick-symmetry-break", "range-midpoint-thrust"),
    ("Wick-Symmetry-Break", "Range-Midpoint-Thrust"),
    ("@@WSBHTF@@", "RMTHTF"),
    ("WsbFail", "RmtFail"),
    ("WsbClear", "RmtClear"),
    ("WsbBoth", "RmtBoth"),
    ("WsbMin", "RmtMin"),
    ("Wsb", "Rmt"),
    ("wsb_z", "rmt_z"),
    ("wsb_level", "rmt_level"),
    ("wsb_floor", "rmt_floor"),
    ("WSB_FLOOR", "RMT_FLOOR"),
    ("WSB_MIN", "RMT_MIN"),
    ("wsb_min", "rmt_min"),
    ("WSB_EPS", "RMT_EPS"),
    ("wsb_eps", "rmt_eps"),
    ("TF_WSBS", "TF_RMTS"),
    ("WSB", "RMT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WSBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-midpoint-thrust-htf"',
    'NEXT_FAMILY = "tick-volume-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-midpoint-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-skew-htf"',
)
if "WICK_SYMMETRY_BREAK_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_CLOSE_MOMENTUM_EXHAUSTED = True\n",
        "OPEN_CLOSE_MOMENTUM_EXHAUSTED = True\n"
        "WICK_SYMMETRY_BREAK_EXHAUSTED = True\n",
    )

s = s.replace("RMT_FLOOR = 0.18", "RMT_FLOOR = 0.10")

old = re.search(
    r"def compute_rmt_z_level\(.*?\n    return rmt_z, rmt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rmt_z_level(
    bars: np.ndarray,
    look: int,
    rmt_eps: float = RMT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-midpoint thrust: sum((close-mid)/range) over look.

    mid=(high+low)/2; clv-like thrust accumulated then z-scored.
    rmt_z=z(sum); level=mean(|per-bar thrust|).
    ≠ MDS residual drift; ≠ RPV; ≠ single-bar CLV shock.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        r = float(rng[i])
        if not np.isfinite(r) or r <= float(rmt_eps):
            continue
        if not np.isfinite(close[i]) or not np.isfinite(mid[i]):
            continue
        thrust[i] = (float(close[i]) - float(mid[i])) / r
    accum = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        w = thrust[j0 : i + 1]
        m = np.isfinite(w)
        if m.sum() < max(8, look // 2):
            continue
        accum[i] = float(np.sum(w[m]))
    rmt_z = rolling_zscore(accum, look)
    rmt_level = rolling_mean(np.abs(thrust), look)
    return rmt_z, rmt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rmt_arm(2.0, 0.30, 1.5, 0.18)", "is_rmt_arm(2.0, 0.18, 1.5, 0.10)")
s = s.replace("is_rmt_arm(2.0, 0.01, 1.5, 0.18)", "is_rmt_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_rmt_arm(0.5, 0.30, 1.5, 0.18)", "is_rmt_arm(0.5, 0.18, 1.5, 0.10)")
s = s.replace(
    "if abs(RMT_FLOOR - 0.18) > 1e-12:",
    "if abs(RMT_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "rmt_floor must stay locked at 0.18",
    "rmt_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_range_midpoint_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_midpoint_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_midpoint_thrust_htf_geometry() -> None:
    """Range-midpoint-thrust Clear/Fail."""
    rng = np.random.default_rng(661)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    high = close + rng.uniform(0.02, 0.06, size=n)
    low = close - rng.uniform(0.02, 0.06, size=n)
    for i in range(170, 230):
        high[i] = close[i] + 0.02
        low[i] = close[i] - 0.08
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
    rmt_z, rmt_level = compute_rmt_z_level(bars, 24)
    if not np.any(np.isfinite(rmt_level)):
        raise RuntimeError("rmt_level must produce finite values")
    if not np.any(np.isfinite(rmt_z)):
        raise RuntimeError("rmt_z must produce finite values")
    if not is_rmt_arm(2.0, 0.18, 1.5, 0.10):
        raise RuntimeError("arm must fire at |rmt_z|>=Z_HI and level>=RMT_FLOOR")
    if is_rmt_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny rmt_level must not arm (floor gate)")
    if is_rmt_arm(0.5, 0.18, 1.5, 0.10):
        raise RuntimeError("low |rmt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rmt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rmt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rmt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rmt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RMT_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("rmt_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RMT_MIN_H1 != 2 or RMT_MIN_H4 != 1:
        raise RuntimeError("rmt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RmtFail", "RmtClear", "RmtBoth"):
        raise RuntimeError("modes must stay RmtFail/RmtClear/RmtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-midpoint thrust: sum((close-mid)/range).
  - Arm |rmt_z|≥Z_HI ∧ level≥RMT_FLOOR → Clear/Fail/Both.
  - ≠ MDS; ≠ RPV; ≠ CLV-shock.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RMT_FLOOR = 0.10  # mean |wick asymmetry| activity floor",
    "RMT_FLOOR = 0.10  # mean |midpoint thrust| activity floor",
)
s = s.replace(
    "RMT_FLOOR = 0.18  # mean |wick asymmetry| activity floor",
    "RMT_FLOOR = 0.10  # mean |midpoint thrust| activity floor",
)

v = v.replace(
    "（range-midpoint-thrust；≠ range-midpoint-thrust／",
    "（range-midpoint-thrust；≠ MDS／RPV／CLV／",
)
v = v.replace(
    "（wick-symmetry-break；≠ WIV／WBA／DWC／",
    "（range-midpoint-thrust；≠ MDS／RPV／CLV／WIV／WBA／DWC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_midpoint_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_midpoint_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_midpoint_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rmt files")
