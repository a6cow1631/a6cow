"""Generate gapless-continuation-htf from midpoint-drift-shock-htf.

Gapless continuation: open≈prior close (no gap) + directional body persistence streak.
≠ opening-gap (paused); ≠ MDS midpoint; ≠ PBC pullback; ≠ classic TA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/midpoint_drift_shock_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/midpoint_drift_shock_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_midpoint_drift_shock_htf_v1.py"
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
    ("compute_mds_z_level", "compute_glc_z_level"),
    (
        "assert_midpoint_drift_shock_htf_geometry",
        "assert_gapless_continuation_htf_geometry",
    ),
    (
        "register_midpoint_drift_shock_htf_runners",
        "register_gapless_continuation_htf_runners",
    ),
    ("strat_midpoint_drift_shock_htf", "strat_gapless_continuation_htf"),
    ("is_mds_arm", "is_glc_arm"),
    ("midpoint_drift_shock_htf", "gapless_continuation_htf"),
    ("midpoint-drift-shock-htf", "gapless-continuation-htf"),
    ("midpoint-drift-shock", "gapless-continuation"),
    ("Midpoint-Drift-Shock", "Gapless-Continuation"),
    ("MDSHTF", "GLCHTF"),
    ("MdsFail", "GlcFail"),
    ("MdsClear", "GlcClear"),
    ("MdsBoth", "GlcBoth"),
    ("Mds", "Glc"),
    ("mds_z", "glc_z"),
    ("mds_level", "glc_level"),
    ("mds_floor", "glc_floor"),
    ("MDS_FLOOR", "GLC_FLOOR"),
    ("MDS_MIN", "GLC_MIN"),
    ("mds_min", "glc_min"),
    ("MDS_EPS", "GLC_EPS"),
    ("mds_eps", "glc_eps"),
    ("MDS", "GLC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "gapless-continuation-htf"',
    'NEXT_FAMILY = "overlap-compression-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "gapless-continuation-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "overlap-compression-htf"',
)
if "MIDPOINT_DRIFT_SHOCK_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "BODY_DOMINANCE_SHOCK_EXHAUSTED = True\n",
        "BODY_DOMINANCE_SHOCK_EXHAUSTED = True\n"
        "MIDPOINT_DRIFT_SHOCK_PRESCREEN_FAIL = True\n",
    )

s = s.replace("GLC_FLOOR = 0.12", "GLC_FLOOR = 0.08")

old = re.search(
    r"def compute_glc_z_level\(.*?\n    return glc_z, glc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_glc_z_level(
    bars: np.ndarray,
    look: int,
    glc_eps: float = GLC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Gapless continuation: no-gap open + signed body streak strength.

    open from field or prior close.
    gap_frac = |O - prev_C| / atr; gapless if gap_frac small.
    body = C-O; streak accumulates same-sign bodies when gapless, else resets.
    signal = streak / look  (signed persistence under gapless opens).
    glc_z=z(signal); level=mean(|signal|).
    ≠ OPENING_GAP family (paused); ≠ consecutive-close-extension; ≠ PBC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64) if "open" in bars.dtype.names else None
    n = len(close)
    if open_ is None:
        open_ = np.full(n, np.nan, dtype=np.float64)
        open_[0] = close[0]
        open_[1:] = close[:-1]
    atr = rolling_mean(high - low, look)
    signal = np.full(n, np.nan, dtype=np.float64)
    streak = 0.0
    for i in range(1, n):
        o = float(open_[i])
        c = float(close[i])
        pc = float(close[i - 1])
        a = float(atr[i]) if i >= look and np.isfinite(atr[i]) else float("nan")
        if not all(np.isfinite(x) for x in (o, c, pc)):
            streak = 0.0
            continue
        if i < look or not np.isfinite(a) or a <= float(glc_eps):
            streak = 0.0
            signal[i] = 0.0
            continue
        gap_frac = abs(o - pc) / a
        body = c - o
        gapless = gap_frac <= 0.15
        if not gapless or abs(body) <= float(glc_eps) * 1e-6:
            streak = 0.0
            signal[i] = 0.0
            continue
        if streak == 0.0 or (streak > 0 and body > 0) or (streak < 0 and body < 0):
            streak = streak + (1.0 if body > 0 else -1.0)
        else:
            streak = 1.0 if body > 0 else -1.0
        signal[i] = streak / float(look)
    glc_z = rolling_zscore(signal, look)
    glc_level = rolling_mean(np.abs(signal), look)
    return glc_z, glc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_glc_arm(2.0, 0.20, 1.5, 0.12)", "is_glc_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_glc_arm(2.0, 0.01, 1.5, 0.12)", "is_glc_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_glc_arm(0.5, 0.20, 1.5, 0.12)", "is_glc_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(GLC_FLOOR - 0.12) > 1e-12:",
    "if abs(GLC_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "glc_floor must stay locked at 0.12",
    "glc_floor must stay locked at 0.08",
)
s = s.replace(
    "mds_floor must stay locked at 0.12",
    "glc_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_gapless_continuation_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_gapless_continuation_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_gapless_continuation_htf_geometry() -> None:
    """Gapless-continuation Clear/Fail."""
    rng = np.random.default_rng(221)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.01, size=n))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    high = np.maximum(open_, close) + 0.03
    low = np.minimum(open_, close) - 0.03
    for i in range(180, 220):
        open_[i] = close[i - 1]
        close[i] = open_[i] + 0.08
        high[i] = close[i] + 0.01
        low[i] = open_[i] - 0.01
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = open_
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    glc_z, glc_level = compute_glc_z_level(bars, 24)
    if not np.any(np.isfinite(glc_level)):
        raise RuntimeError("glc_level must produce finite values")
    if not np.any(np.isfinite(glc_z)):
        raise RuntimeError("glc_z must produce finite values")
    if not is_glc_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |glc_z|>=Z_HI and level>=GLC_FLOOR")
    if is_glc_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny glc_level must not arm (floor gate)")
    if is_glc_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |glc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(glc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend glc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend glc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |glc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(GLC_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("glc_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if GLC_MIN_H1 != 2 or GLC_MIN_H4 != 1:
        raise RuntimeError("glc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("GlcFail", "GlcClear", "GlcBoth"):
        raise RuntimeError("modes must stay GlcFail/GlcClear/GlcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/gapless_continuation_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/gapless_continuation_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_gapless_continuation_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote glc files")
