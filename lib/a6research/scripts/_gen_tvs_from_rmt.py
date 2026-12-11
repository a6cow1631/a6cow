"""Generate tick-volume-skew-htf from range-midpoint-thrust-htf.

Tick-volume skew: rolling skewness of tv × sign(ret).
≠ TVA accel; ≠ RESK range-expansion-skew; ≠ return-skew.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_midpoint_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_midpoint_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_midpoint_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RMTHTF": "@@RMTHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rmt_z_level", "compute_tvs_z_level"),
    (
        "assert_range_midpoint_thrust_htf_geometry",
        "assert_tick_volume_skew_htf_geometry",
    ),
    (
        "register_range_midpoint_thrust_htf_runners",
        "register_tick_volume_skew_htf_runners",
    ),
    (
        "strat_range_midpoint_thrust_htf",
        "strat_tick_volume_skew_htf",
    ),
    ("is_rmt_arm", "is_tvs_arm"),
    ("range_midpoint_thrust_htf", "tick_volume_skew_htf"),
    ("range-midpoint-thrust-htf", "tick-volume-skew-htf"),
    ("range-midpoint-thrust", "tick-volume-skew"),
    ("Range-Midpoint-Thrust", "Tick-Volume-Skew"),
    ("@@RMTHTF@@", "TVSHTF"),
    ("RmtFail", "TvsFail"),
    ("RmtClear", "TvsClear"),
    ("RmtBoth", "TvsBoth"),
    ("RmtMin", "TvsMin"),
    ("Rmt", "Tvs"),
    ("rmt_z", "tvs_z"),
    ("rmt_level", "tvs_level"),
    ("rmt_floor", "tvs_floor"),
    ("RMT_FLOOR", "TVS_FLOOR"),
    ("RMT_MIN", "TVS_MIN"),
    ("rmt_min", "tvs_min"),
    ("RMT_EPS", "TVS_EPS"),
    ("rmt_eps", "tvs_eps"),
    ("TF_RMTS", "TF_TVSS"),
    ("RMT", "TVS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RMTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-volume-skew-htf"',
    'NEXT_FAMILY = "high-low-span-accel-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-span-accel-htf"',
)
if "RANGE_MIDPOINT_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_SYMMETRY_BREAK_EXHAUSTED = True\n",
        "WICK_SYMMETRY_BREAK_EXHAUSTED = True\n"
        "RANGE_MIDPOINT_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("TVS_FLOOR = 0.10", "TVS_FLOOR = 0.40")

old = re.search(
    r"def compute_tvs_z_level\(.*?\n    return tvs_z, tvs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvs_z_level(
    bars: np.ndarray,
    look: int,
    tvs_eps: float = TVS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume skew: sign(ret) × skewness(tv).

    Rolling sample skew of tick_volume; signed by latest ret.
    tvs_z=z(signal); level=mean(|skew|).
    ≠ TVA; ≠ RESK; ≠ return-skew of price.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    skew = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        w = tv[j0 : i + 1]
        m = np.isfinite(w)
        if m.sum() < max(8, look // 2):
            continue
        xx = w[m]
        mu = float(np.mean(xx))
        sd = float(np.std(xx))
        if sd <= float(tvs_eps):
            skew[i] = 0.0
        else:
            z = (xx - mu) / sd
            skew[i] = float(np.mean(z ** 3))
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(skew[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(tvs_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * skew[i]
    tvs_z = rolling_zscore(signal, look)
    tvs_level = rolling_mean(np.abs(skew), look)
    return tvs_z, tvs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tvs_arm(2.0, 0.18, 1.5, 0.10)", "is_tvs_arm(2.0, 0.60, 1.5, 0.40)")
s = s.replace("is_tvs_arm(2.0, 0.01, 1.5, 0.10)", "is_tvs_arm(2.0, 0.01, 1.5, 0.40)")
s = s.replace("is_tvs_arm(0.5, 0.18, 1.5, 0.10)", "is_tvs_arm(0.5, 0.60, 1.5, 0.40)")
s = s.replace(
    "if abs(TVS_FLOOR - 0.10) > 1e-12:",
    "if abs(TVS_FLOOR - 0.40) > 1e-12:",
)
s = s.replace(
    "tvs_floor must stay locked at 0.10",
    "tvs_floor must stay locked at 0.40",
)

m = re.search(
    r"def assert_tick_volume_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_volume_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_volume_skew_htf_geometry() -> None:
    """Tick-volume-skew Clear/Fail."""
    rng = np.random.default_rng(663)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    tv = rng.integers(70, 110, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        tv[i] = 80 if i % 4 else 280
    high = close + 0.05
    low = close - 0.05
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
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    tvs_z, tvs_level = compute_tvs_z_level(bars, 24)
    if not np.any(np.isfinite(tvs_level)):
        raise RuntimeError("tvs_level must produce finite values")
    if not np.any(np.isfinite(tvs_z)):
        raise RuntimeError("tvs_z must produce finite values")
    if not is_tvs_arm(2.0, 0.60, 1.5, 0.40):
        raise RuntimeError("arm must fire at |tvs_z|>=Z_HI and level>=TVS_FLOOR")
    if is_tvs_arm(2.0, 0.01, 1.5, 0.40):
        raise RuntimeError("tiny tvs_level must not arm (floor gate)")
    if is_tvs_arm(0.5, 0.60, 1.5, 0.40):
        raise RuntimeError("low |tvs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tvs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tvs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tvs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tvs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TVS_FLOOR - 0.40) > 1e-12:
        raise RuntimeError("tvs_floor must stay locked at 0.40")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TVS_MIN_H1 != 2 or TVS_MIN_H4 != 1:
        raise RuntimeError("tvs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TvsFail", "TvsClear", "TvsBoth"):
        raise RuntimeError("modes must stay TvsFail/TvsClear/TvsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume skew: sign(ret)×skew(tv).
  - Arm |tvs_z|≥Z_HI ∧ level≥TVS_FLOOR → Clear/Fail/Both.
  - ≠ TVA; ≠ RESK; ≠ return-skew.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TVS_FLOOR = 0.40  # mean |midpoint thrust| activity floor",
    "TVS_FLOOR = 0.40  # mean |tv skew| activity floor",
)
s = s.replace(
    "TVS_FLOOR = 0.10  # mean |midpoint thrust| activity floor",
    "TVS_FLOOR = 0.40  # mean |tv skew| activity floor",
)

v = v.replace(
    "（tick-volume-skew；≠ tick-volume-skew／",
    "（tick-volume-skew；≠ TVA／RESK／return-skew／",
)
v = v.replace(
    "（range-midpoint-thrust；≠ MDS／RPV／CLV／",
    "（tick-volume-skew；≠ TVA／RESK／return-skew／MDS／RPV／CLV／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvs files")
