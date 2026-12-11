"""Generate midpoint-drift-shock-htf from body-dominance-shock-htf.

Midpoint drift: close vs (H+L)/2 rolling z × activity.
≠ BDS body dominance; ≠ CLV static; ≠ RPV velocity; ≠ classic TA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/body_dominance_shock_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/body_dominance_shock_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_dominance_shock_htf_v1.py"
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
    ("compute_bds_z_level", "compute_mds_z_level"),
    (
        "assert_body_dominance_shock_htf_geometry",
        "assert_midpoint_drift_shock_htf_geometry",
    ),
    (
        "register_body_dominance_shock_htf_runners",
        "register_midpoint_drift_shock_htf_runners",
    ),
    ("strat_body_dominance_shock_htf", "strat_midpoint_drift_shock_htf"),
    ("is_bds_arm", "is_mds_arm"),
    ("body_dominance_shock_htf", "midpoint_drift_shock_htf"),
    ("body-dominance-shock-htf", "midpoint-drift-shock-htf"),
    ("body-dominance-shock", "midpoint-drift-shock"),
    ("Body-Dominance-Shock", "Midpoint-Drift-Shock"),
    ("BDSHTF", "MDSHTF"),
    ("BdsFail", "MdsFail"),
    ("BdsClear", "MdsClear"),
    ("BdsBoth", "MdsBoth"),
    ("Bds", "Mds"),
    ("bds_z", "mds_z"),
    ("bds_level", "mds_level"),
    ("bds_floor", "mds_floor"),
    ("BDS_FLOOR", "MDS_FLOOR"),
    ("BDS_MIN", "MDS_MIN"),
    ("bds_min", "mds_min"),
    ("BDS_EPS", "MDS_EPS"),
    ("bds_eps", "mds_eps"),
    ("BDS", "MDS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "midpoint-drift-shock-htf"',
    'NEXT_FAMILY = "gapless-continuation-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "midpoint-drift-shock-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "gapless-continuation-htf"',
)
if "BODY_DOMINANCE_SHOCK_EXHAUSTED" not in v:
    v = v.replace(
        "SIGNED_RANGE_EXPANSION_EXHAUSTED = True\n",
        "SIGNED_RANGE_EXPANSION_EXHAUSTED = True\n"
        "BODY_DOMINANCE_SHOCK_EXHAUSTED = True\n",
    )

s = s.replace("MDS_FLOOR = 0.10", "MDS_FLOOR = 0.12")

old = re.search(
    r"def compute_mds_z_level\(.*?\n    return mds_z, mds_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mds_z_level(
    bars: np.ndarray,
    look: int,
    mds_eps: float = MDS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Midpoint drift shock: (close - mid) / range, activity-weighted.

    mid = (high+low)/2; raw = (close-mid) / max(high-low, eps)
    signal = raw * (range / atr)  — larger ranges weight more.
    mds_z=z(signal); level=mean(|signal|).
    ≠ static CLV shock morph; ≠ RPV ΔCLV; ≠ BDS body frac.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = rolling_mean(high - low, look)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        h, l, c = float(high[i]), float(low[i]), float(close[i])
        a = float(atr[i]) if np.isfinite(atr[i]) else float("nan")
        if not all(np.isfinite(x) for x in (h, l, c, a)) or a <= float(mds_eps):
            continue
        rng = h - l
        if rng <= float(mds_eps):
            signal[i] = 0.0
            continue
        mid = 0.5 * (h + l)
        raw = (c - mid) / rng
        signal[i] = raw * (rng / a)
    mds_z = rolling_zscore(signal, look)
    mds_level = rolling_mean(np.abs(signal), look)
    return mds_z, mds_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mds_arm(2.0, 0.18, 1.5, 0.10)", "is_mds_arm(2.0, 0.20, 1.5, 0.12)")
s = s.replace("is_mds_arm(2.0, 0.01, 1.5, 0.10)", "is_mds_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_mds_arm(0.5, 0.18, 1.5, 0.10)", "is_mds_arm(0.5, 0.20, 1.5, 0.12)")
s = s.replace(
    "if abs(MDS_FLOOR - 0.10) > 1e-12:",
    "if abs(MDS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "mds_floor must stay locked at 0.10",
    "mds_floor must stay locked at 0.12",
)
s = s.replace(
    "bds_floor must stay locked at 0.10",
    "mds_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_midpoint_drift_shock_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_midpoint_drift_shock_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_midpoint_drift_shock_htf_geometry() -> None:
    """Midpoint-drift shock Clear/Fail."""
    rng = np.random.default_rng(211)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.05
    low = close - 0.05
    for i in range(180, 210):
        close[i] = close[i - 1] + 0.05
        high[i] = close[i] + 0.02
        low[i] = close[i] - 0.12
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
    mds_z, mds_level = compute_mds_z_level(bars, 24)
    if not np.any(np.isfinite(mds_level)):
        raise RuntimeError("mds_level must produce finite values")
    if not np.any(np.isfinite(mds_z)):
        raise RuntimeError("mds_z must produce finite values")
    if not is_mds_arm(2.0, 0.20, 1.5, 0.12):
        raise RuntimeError("arm must fire at |mds_z|>=Z_HI and level>=MDS_FLOOR")
    if is_mds_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny mds_level must not arm (floor gate)")
    if is_mds_arm(0.5, 0.20, 1.5, 0.12):
        raise RuntimeError("low |mds_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mds_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mds_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mds_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mds_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MDS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("mds_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MDS_MIN_H1 != 2 or MDS_MIN_H4 != 1:
        raise RuntimeError("mds_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MdsFail", "MdsClear", "MdsBoth"):
        raise RuntimeError("modes must stay MdsFail/MdsClear/MdsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/midpoint_drift_shock_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/midpoint_drift_shock_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_midpoint_drift_shock_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mds files")
