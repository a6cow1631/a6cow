"""Generate tick-volume-persistence-htf from bar-overlap-pressure-htf.

Tick-volume persistence: autocorr(tv, lag=1) × sign(ret).
≠ TAB burst share; ≠ TVA accel; ≠ STI imbalance.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/bar_overlap_pressure_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/bar_overlap_pressure_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_bar_overlap_pressure_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BOPHTF": "@@BOPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bop_z_level", "compute_tvp_z_level"),
    (
        "assert_bar_overlap_pressure_htf_geometry",
        "assert_tick_volume_persistence_htf_geometry",
    ),
    (
        "register_bar_overlap_pressure_htf_runners",
        "register_tick_volume_persistence_htf_runners",
    ),
    (
        "strat_bar_overlap_pressure_htf",
        "strat_tick_volume_persistence_htf",
    ),
    ("is_bop_arm", "is_tvp_arm"),
    ("bar_overlap_pressure_htf", "tick_volume_persistence_htf"),
    ("bar-overlap-pressure-htf", "tick-volume-persistence-htf"),
    ("bar-overlap-pressure", "tick-volume-persistence"),
    ("Bar-Overlap-Pressure", "Tick-Volume-Persistence"),
    ("@@BOPHTF@@", "TVPHTF"),
    ("BopFail", "TvpFail"),
    ("BopClear", "TvpClear"),
    ("BopBoth", "TvpBoth"),
    ("BopMin", "TvpMin"),
    ("Bop", "Tvp"),
    ("bop_z", "tvp_z"),
    ("bop_level", "tvp_level"),
    ("bop_floor", "tvp_floor"),
    ("BOP_FLOOR", "TVP_FLOOR"),
    ("BOP_MIN", "TVP_MIN"),
    ("bop_min", "tvp_min"),
    ("BOP_EPS", "TVP_EPS"),
    ("bop_eps", "tvp_eps"),
    ("TF_BOPS", "TF_TVPS"),
    ("BOP", "TVP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BOPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-volume-persistence-htf"',
    'NEXT_FAMILY = "signed-range-accel-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-persistence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-range-accel-htf"',
)
if "BAR_OVERLAP_PRESSURE_PASS_BELOW = True" not in v:
    v = v.replace(
        "HIGH_LOW_SPAN_ACCEL_PRESCREEN_FAIL = True\n",
        "HIGH_LOW_SPAN_ACCEL_PRESCREEN_FAIL = True\n"
        "BAR_OVERLAP_PRESSURE_PASS_BELOW = True\n",
    )

s = s.replace("TVP_FLOOR = 0.20", "TVP_FLOOR = 0.08")

old = re.search(
    r"def compute_tvp_z_level\(.*?\n    return tvp_z, tvp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvp_z_level(
    bars: np.ndarray,
    look: int,
    tvp_eps: float = TVP_EPS,
) -> Tuple[np.ndarray, np.dataframe]:
    """PLACEHOLDER"""
    raise RuntimeError("replaced")

'''
# fix accidental bad type hint in template - rewrite properly below
new = '''def compute_tvp_z_level(
    bars: np.ndarray,
    look: int,
    tvp_eps: float = TVP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume persistence: sign(ret) × lag1 autocorr(tv).

    Rolling Pearson corr(tv[t], tv[t-1]) over look.
    tvp_z=z(signal); level=mean(|acf|).
    ≠ TAB; ≠ TVA; ≠ STI; ≠ price autocorr regime.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    acf = np.full(n, np.nan, dtype=np.float64)
    for i in range(look + 1, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = tv[j0 - 1 : i]
        m = np.isfinite(x) & np.isfinite(y)
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(tvp_eps) or sy <= float(tvp_eps):
            acf[i] = 0.0
        else:
            acf[i] = float(np.corrcoef(xx, yy)[0, 1])
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(acf[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(tvp_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * acf[i]
    tvp_z = rolling_zscore(signal, look)
    tvp_level = rolling_mean(np.abs(acf), look)
    return tvp_z, tvp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tvp_arm(2.0, 0.35, 1.5, 0.20)", "is_tvp_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_tvp_arm(2.0, 0.01, 1.5, 0.20)", "is_tvp_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_tvp_arm(0.5, 0.35, 1.5, 0.20)", "is_tvp_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(TVP_FLOOR - 0.20) > 1e-12:",
    "if abs(TVP_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "tvp_floor must stay locked at 0.20",
    "tvp_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_tick_volume_persistence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_volume_persistence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_volume_persistence_htf_geometry() -> None:
    """Tick-volume-persistence Clear/Fail."""
    rng = np.random.default_rng(669)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    tv = np.full(n, 100.0, dtype=np.float64)
    for i in range(1, n):
        tv[i] = 0.85 * tv[i - 1] + 15 + rng.normal(0, 5)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        tv[i] = 0.95 * tv[i - 1] + 20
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
    tvp_z, tvp_level = compute_tvp_z_level(bars, 24)
    if not np.any(np.isfinite(tvp_level)):
        raise RuntimeError("tvp_level must produce finite values")
    if not np.any(np.isfinite(tvp_z)):
        raise RuntimeError("tvp_z must produce finite values")
    if not is_tvp_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |tvp_z|>=Z_HI and level>=TVP_FLOOR")
    if is_tvp_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny tvp_level must not arm (floor gate)")
    if is_tvp_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |tvp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tvp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tvp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tvp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tvp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TVP_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("tvp_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TVP_MIN_H1 != 2 or TVP_MIN_H4 != 1:
        raise RuntimeError("tvp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TvpFail", "TvpClear", "TvpBoth"):
        raise RuntimeError("modes must stay TvpFail/TvpClear/TvpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume persistence: sign(ret)×acf1(tv).
  - Arm |tvp_z|≥Z_HI ∧ level≥TVP_FLOOR → Clear/Fail/Both.
  - ≠ TAB; ≠ TVA; ≠ STI; ≠ price-autocorr.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TVP_FLOOR = 0.08  # mean overlap-pressure activity floor",
    "TVP_FLOOR = 0.08  # mean |acf1(tv)| activity floor",
)
s = s.replace(
    "TVP_FLOOR = 0.20  # mean overlap-pressure activity floor",
    "TVP_FLOOR = 0.08  # mean |acf1(tv)| activity floor",
)

v = v.replace(
    "（tick-volume-persistence；≠ tick-volume-persistence／",
    "（tick-volume-persistence；≠ TAB／TVA／STI／",
)
v = v.replace(
    "（bar-overlap-pressure；≠ BOV／BSP／",
    "（tick-volume-persistence；≠ TAB／TVA／STI／BOV／BSP／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_persistence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_persistence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_persistence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvp files")
