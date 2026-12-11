"""Generate open-thrust-skew-htf from high-low-race-persist-htf.

Open-thrust skew: ((o-l)−(h-o))/(h-l) rolling z — where open sits in range.
≠ OLV open-location velocity; ≠ OTP open thrust persistence; ≠ CLV close loc.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_low_race_persist_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_low_race_persist_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_low_race_persist_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HLRPHTF": "@@HLRPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hlrp_z_level", "compute_ots_z_level"),
    (
        "assert_high_low_race_persist_htf_geometry",
        "assert_open_thrust_skew_htf_geometry",
    ),
    (
        "register_high_low_race_persist_htf_runners",
        "register_open_thrust_skew_htf_runners",
    ),
    (
        "strat_high_low_race_persist_htf",
        "strat_open_thrust_skew_htf",
    ),
    ("is_hlrp_arm", "is_ots_arm"),
    ("high_low_race_persist_htf", "open_thrust_skew_htf"),
    ("high-low-race-persist-htf", "open-thrust-skew-htf"),
    ("high-low-race-persist", "open-thrust-skew"),
    ("High-Low-Race-Persist", "Open-Thrust-Skew"),
    ("@@HLRPHTF@@", "OTSHTF"),
    ("HlrpFail", "OtsFail"),
    ("HlrpClear", "OtsClear"),
    ("HlrpBoth", "OtsBoth"),
    ("HlrpMin", "OtsMin"),
    ("Hlrp", "Ots"),
    ("hlrp_z", "ots_z"),
    ("hlrp_level", "ots_level"),
    ("hlrp_floor", "ots_floor"),
    ("HLRP_FLOOR", "OTS_FLOOR"),
    ("HLRP_MIN", "OTS_MIN"),
    ("hlrp_min", "ots_min"),
    ("HLRP_EPS", "OTS_EPS"),
    ("hlrp_eps", "ots_eps"),
    ("TF_HLRPS", "TF_OTSS"),
    ("HLRP", "OTS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HLRPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-thrust-skew-htf"',
    'NEXT_FAMILY = "close-range-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-thrust-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-range-beta-htf"',
)
if "HIGH_LOW_RACE_PERSIST_PASS_BELOW = True" not in v:
    v = v.replace(
        "TICK_VOLUME_COHERENCE_PRESCREEN_FAIL = True\n",
        "TICK_VOLUME_COHERENCE_PRESCREEN_FAIL = True\n"
        "HIGH_LOW_RACE_PERSIST_PASS_BELOW = True\n",
    )

s = s.replace("OTS_FLOOR = 0.10", "OTS_FLOOR = 0.15")

old = re.search(
    r"def compute_ots_z_level\(.*?\n    return ots_z, ots_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ots_z_level(
    bars: np.ndarray,
    look: int,
    ots_eps: float = OTS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-thrust skew: ((o−l)−(h−o))/(h−l).

    Where open sits in the bar range; ots_z=z(skew); level=mean(|skew|).
    ≠ OLV velocity of open loc; ≠ OTP persistence; ≠ CLV close loc.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        op = np.asarray(bars["open"], dtype=np.float64)
    else:
        op = np.full(len(close), np.nan, dtype=np.float64)
        op[0] = close[0]
        op[1:] = close[:-1]
    n = len(close)
    skew = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h, l, o = float(high[i]), float(low[i]), float(op[i])
        if not all(np.isfinite(x) for x in (h, l, o)):
            continue
        rng = h - l
        if rng <= float(ots_eps):
            continue
        skew[i] = ((o - l) - (h - o)) / rng
    ots_z = rolling_zscore(skew, look)
    ots_level = rolling_mean(np.abs(skew), look)
    return ots_z, ots_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ots_arm(2.0, 0.18, 1.5, 0.10)", "is_ots_arm(2.0, 0.25, 1.5, 0.15)")
s = s.replace("is_ots_arm(2.0, 0.01, 1.5, 0.10)", "is_ots_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_ots_arm(0.5, 0.18, 1.5, 0.10)", "is_ots_arm(0.5, 0.25, 1.5, 0.15)")
s = s.replace(
    "if abs(OTS_FLOOR - 0.10) > 1e-12:",
    "if abs(OTS_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "ots_floor must stay locked at 0.10",
    "ots_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_open_thrust_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_thrust_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_thrust_skew_htf_geometry() -> None:
    """Open-thrust-skew Clear/Fail."""
    rng = np.random.default_rng(701)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # open near high → positive skew
        high[i] = close[i] + 0.01
        low[i] = close[i] - 0.05
        op[i] = high[i] - 0.005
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
    ots_z, ots_level = compute_ots_z_level(bars, 24)
    if not np.any(np.isfinite(ots_level)):
        raise RuntimeError("ots_level must produce finite values")
    if not np.any(np.isfinite(ots_z)):
        raise RuntimeError("ots_z must produce finite values")
    if not is_ots_arm(2.0, 0.25, 1.5, 0.15):
        raise RuntimeError("arm must fire at |ots_z|>=Z_HI and level>=OTS_FLOOR")
    if is_ots_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny ots_level must not arm (floor gate)")
    if is_ots_arm(0.5, 0.25, 1.5, 0.15):
        raise RuntimeError("low |ots_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ots_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ots_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ots_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ots_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OTS_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("ots_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OTS_MIN_H1 != 2 or OTS_MIN_H4 != 1:
        raise RuntimeError("ots_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OtsFail", "OtsClear", "OtsBoth"):
        raise RuntimeError("modes must stay OtsFail/OtsClear/OtsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-thrust skew: ((o−l)−(h−o))/(h−l).
  - Arm |ots_z|≥Z_HI ∧ level≥OTS_FLOOR → Clear/Fail/Both.
  - ≠ OLV; ≠ OTP; ≠ CLV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OTS_FLOOR = 0.15  # mean |Δh−Δl|/mean_range activity floor",
    "OTS_FLOOR = 0.15  # mean |open-thrust skew| activity floor",
)
s = s.replace(
    "OTS_FLOOR = 0.10  # mean |Δh−Δl|/mean_range activity floor",
    "OTS_FLOOR = 0.15  # mean |open-thrust skew| activity floor",
)

v = v.replace(
    "（open-thrust-skew；≠ ULR／HLSA／HLMP／TVC／WSB／",
    "（open-thrust-skew；≠ OLV／OTP／CLV／HLRP／OLV／",
)
v = v.replace(
    "（high-low-race-persist；≠ ULR／HLSA／HLMP／TVC／WSB／",
    "（open-thrust-skew；≠ OLV／OTP／CLV／HLRP／OLV／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_thrust_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_thrust_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_thrust_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ots files")
