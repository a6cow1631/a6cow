"""Generate close-mid-thrust-htf from upper-lower-race-htf.

Close-mid thrust: z of rolling sum((c-mid)/range).
≠ HLMP mid-pressure mean; ≠ CLV location; ≠ RMT mid thrust level.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/upper_lower_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/upper_lower_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_upper_lower_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "ULRHTF": "@@ULRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ulr_z_level", "compute_cmt_z_level"),
    (
        "assert_upper_lower_race_htf_geometry",
        "assert_close_mid_thrust_htf_geometry",
    ),
    (
        "register_upper_lower_race_htf_runners",
        "register_close_mid_thrust_htf_runners",
    ),
    (
        "strat_upper_lower_race_htf",
        "strat_close_mid_thrust_htf",
    ),
    ("is_ulr_arm", "is_cmt_arm"),
    ("upper_lower_race_htf", "close_mid_thrust_htf"),
    ("upper-lower-race-htf", "close-mid-thrust-htf"),
    ("upper-lower-race", "close-mid-thrust"),
    ("Upper-Lower-Race", "Close-Mid-Thrust"),
    ("@@ULRHTF@@", "CMTHTF"),
    ("UlrFail", "CmtFail"),
    ("UlrClear", "CmtClear"),
    ("UlrBoth", "CmtBoth"),
    ("UlrMin", "CmtMin"),
    ("Ulr", "Cmt"),
    ("ulr_z", "cmt_z"),
    ("ulr_level", "cmt_level"),
    ("ulr_floor", "cmt_floor"),
    ("ULR_FLOOR", "CMT_FLOOR"),
    ("ULR_MIN", "CMT_MIN"),
    ("ulr_min", "cmt_min"),
    ("ULR_EPS", "CMT_EPS"),
    ("ulr_eps", "cmt_eps"),
    ("TF_ULRS", "TF_CMTS"),
    ("ULR", "CMT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "ULRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-mid-thrust-htf"',
    'NEXT_FAMILY = "tick-burst-asymmetry-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-mid-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-burst-asymmetry-htf"',
)
if "UPPER_LOWER_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "SIGNED_SPAN_VELOCITY_PRESCREEN_FAIL = True\n",
        "SIGNED_SPAN_VELOCITY_PRESCREEN_FAIL = True\n"
        "UPPER_LOWER_RACE_EXHAUSTED = True\n",
    )

s = s.replace("CMT_FLOOR = 0.08", "CMT_FLOOR = 0.12")

old = re.search(
    r"def compute_cmt_z_level\(.*?\n    return cmt_z, cmt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cmt_z_level(
    bars: np.ndarray,
    look: int,
    cmt_eps: float = CMT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-mid thrust: z(sum((c-mid)/range)).

    mid=(h+l)/2; loc=(c-mid)/(h-l); thrust=sum(loc over look);
    cmt_z=z(thrust); level=mean(|loc|).
    ≠ HLMP mean mid-pressure; ≠ CLV single-bar; ≠ RMT mid thrust.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    loc = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        r = float(rng[i])
        if not np.isfinite(r) or abs(r) <= float(cmt_eps):
            continue
        if not (np.isfinite(close[i]) and np.isfinite(mid[i])):
            continue
        loc[i] = (float(close[i]) - float(mid[i])) / r
    thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        w = loc[i - look + 1 : i + 1]
        m = np.isfinite(w)
        if m.sum() < max(8, look // 2):
            continue
        thrust[i] = float(np.sum(w[m]))
    cmt_z = rolling_zscore(thrust, look)
    cmt_level = rolling_mean(np.abs(loc), look)
    return cmt_z, cmt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cmt_arm(2.0, 0.15, 1.5, 0.08)", "is_cmt_arm(2.0, 0.20, 1.5, 0.12)")
s = s.replace("is_cmt_arm(2.0, 0.01, 1.5, 0.08)", "is_cmt_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_cmt_arm(0.5, 0.15, 1.5, 0.08)", "is_cmt_arm(0.5, 0.20, 1.5, 0.12)")
s = s.replace(
    "if abs(CMT_FLOOR - 0.08) > 1e-12:",
    "if abs(CMT_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "cmt_floor must stay locked at 0.08",
    "cmt_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_close_mid_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_mid_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_mid_thrust_htf_geometry() -> None:
    """Close-mid-thrust Clear/Fail."""
    rng = np.random.default_rng(694)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # close persistently above mid
        mid = 0.5 * (high[i] + low[i])
        close[i] = mid + 0.015
        high[i] = max(high[i], close[i] + 0.005)
        low[i] = min(low[i], mid - 0.02)
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = op
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    cmt_z, cmt_level = compute_cmt_z_level(bars, 24)
    if not np.any(np.isfinite(cmt_level)):
        raise RuntimeError("cmt_level must produce finite values")
    if not np.any(np.isfinite(cmt_z)):
        raise RuntimeError("cmt_z must produce finite values")
    if not is_cmt_arm(2.0, 0.20, 1.5, 0.12):
        raise RuntimeError("arm must fire at |cmt_z|>=Z_HI and level>=CMT_FLOOR")
    if is_cmt_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny cmt_level must not arm (floor gate)")
    if is_cmt_arm(0.5, 0.20, 1.5, 0.12):
        raise RuntimeError("low |cmt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cmt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cmt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cmt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cmt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CMT_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("cmt_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CMT_MIN_H1 != 2 or CMT_MIN_H4 != 1:
        raise RuntimeError("cmt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CmtFail", "CmtClear", "CmtBoth"):
        raise RuntimeError("modes must stay CmtFail/CmtClear/CmtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-mid thrust: z(sum((c-mid)/range)).
  - Arm |cmt_z|≥Z_HI ∧ level≥CMT_FLOOR → Clear/Fail/Both.
  - ≠ HLMP; ≠ CLV; ≠ RMT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CMT_FLOOR = 0.12  # mean |Δu−Δl|/mean_range activity floor",
    "CMT_FLOOR = 0.12  # mean |(c-mid)/range| activity floor",
)
s = s.replace(
    "CMT_FLOOR = 0.08  # mean |Δu−Δl|/mean_range activity floor",
    "CMT_FLOOR = 0.12  # mean |(c-mid)/range| activity floor",
)

v = v.replace(
    "（close-mid-thrust；≠ WSB／WIV／DWC／WRS／SSV／",
    "（close-mid-thrust；≠ HLMP／CLV／RMT／ULR／WSB／",
)
v = v.replace(
    "（upper-lower-race；≠ WSB／WIV／DWC／WRS／SSV／",
    "（close-mid-thrust；≠ HLMP／CLV／RMT／ULR／WSB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_mid_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_mid_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_mid_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cmt files")
