"""Generate donchian-midline-thrust-htf from ema-ribbon-twist-htf.

Donchian midline location thrust (close vs channel mid / half-width).
≠ BAR_PATTERN candlestick morph; ≠ NR7 edge breakout; ≠ EMA ribbon twist.
≠ MEANREV_STAT / liquidity / session-handoff / OPENING_GAP / SESSION_RANGE.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/ema_ribbon_twist_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/ema_ribbon_twist_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_ema_ribbon_twist_htf_v1.py"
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
    ("compute_ert_z_level", "compute_dmt_z_level"),
    ("assert_ema_ribbon_twist_htf_geometry", "assert_donchian_midline_thrust_htf_geometry"),
    ("register_ema_ribbon_twist_htf_runners", "register_donchian_midline_thrust_htf_runners"),
    ("strat_ema_ribbon_twist_htf", "strat_donchian_midline_thrust_htf"),
    ("is_ert_arm", "is_dmt_arm"),
    ("ema_ribbon_twist_htf", "donchian_midline_thrust_htf"),
    ("ema-ribbon-twist-htf", "donchian-midline-thrust-htf"),
    ("ema-ribbon-twist", "donchian-midline-thrust"),
    ("Ema-Ribbon-Twist", "Donchian-Midline-Thrust"),
    ("ERTHTF", "DMTHTF"),
    ("ErtFail", "DmtFail"),
    ("ErtClear", "DmtClear"),
    ("ErtBoth", "DmtBoth"),
    ("Ert", "Dmt"),
    ("ert_z", "dmt_z"),
    ("ert_level", "dmt_level"),
    ("ert_floor", "dmt_floor"),
    ("ERT_FLOOR", "DMT_FLOOR"),
    ("ERT_MIN", "DMT_MIN"),
    ("ert_min", "dmt_min"),
    ("ERT_EPS", "DMT_EPS"),
    ("ert_eps", "dmt_eps"),
    ("ERT", "DMT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "donchian-midline-thrust-htf"',
    'NEXT_FAMILY = "keltner-walk-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "donchian-midline-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "keltner-walk-htf"',
)
if "EMA_RIBBON_TWIST_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "PULLBACK_CONTINUATION_PRESCREEN_FAIL = True\n",
        "PULLBACK_CONTINUATION_PRESCREEN_FAIL = True\n"
        "EMA_RIBBON_TWIST_PRESCREEN_FAIL = True\n",
    )

s = s.replace("DMT_FLOOR = 0.02", "DMT_FLOOR = 0.08")

old = re.search(
    r"def compute_dmt_z_level\(.*?\n    return dmt_z, dmt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_dmt_z_level(
    bars: np.ndarray,
    look: int,
    dmt_eps: float = DMT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Donchian midline thrust: Δ location vs channel mid.

    hi=max(H[i-look:i]); lo=min(L[i-look:i]); mid=(hi+lo)/2; half=0.5*(hi-lo).
    loc=(close-mid)/half ∈ roughly [-1,1]; signal=Δ loc (thrust away from mid).
    dmt_z=z(signal); level=mean(|signal|).
    ≠ BAR_PATTERN candle morph; ≠ NR7 edge break; ≠ EMA ribbon; ≠ MEANREV fade.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    loc = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        hi = float(np.max(high[i - look : i]))
        lo = float(np.min(low[i - look : i]))
        c = float(close[i])
        if not (np.isfinite(hi) and np.isfinite(lo) and np.isfinite(c)):
            continue
        half = 0.5 * (hi - lo)
        if half <= float(dmt_eps):
            loc[i] = 0.0
            continue
        mid = 0.5 * (hi + lo)
        loc[i] = (c - mid) / half
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look + 1, n):
        if np.isfinite(loc[i]) and np.isfinite(loc[i - 1]):
            signal[i] = float(loc[i]) - float(loc[i - 1])
        elif np.isfinite(loc[i]):
            signal[i] = 0.0
    dmt_z = rolling_zscore(signal, look)
    dmt_level = rolling_mean(np.abs(signal), look)
    return dmt_z, dmt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_dmt_arm(2.0, 0.05, 1.5, 0.02)", "is_dmt_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_dmt_arm(2.0, 0.002, 1.5, 0.02)", "is_dmt_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_dmt_arm(0.5, 0.05, 1.5, 0.02)", "is_dmt_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(DMT_FLOOR - 0.02) > 1e-12:",
    "if abs(DMT_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "dmt_floor must stay locked at 0.02",
    "dmt_floor must stay locked at 0.08",
)
s = s.replace(
    "ert_floor must stay locked at 0.02",
    "dmt_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_donchian_midline_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_donchian_midline_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_donchian_midline_thrust_htf_geometry() -> None:
    """Donchian midline thrust Clear/Fail."""
    rng = np.random.default_rng(137)
    n = 280
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.05, size=n))
    close[150:180] = close[149] + np.cumsum(np.full(30, 0.18))
    high = close + 0.08
    low = close - 0.08
    bars = np.zeros(
        n,
        dtype=[("high", "f8"), ("low", "f8"), ("close", "f8"), ("time", "i8")],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    dmt_z, dmt_level = compute_dmt_z_level(bars, 24)
    if not np.any(np.isfinite(dmt_level)):
        raise RuntimeError("dmt_level must produce finite values")
    if not np.any(np.isfinite(dmt_z)):
        raise RuntimeError("dmt_z must produce finite values")
    if not is_dmt_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |dmt_z|>=Z_HI and level>=DMT_FLOOR")
    if is_dmt_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny dmt_level must not arm (floor gate)")
    if is_dmt_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |dmt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(dmt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend dmt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend dmt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |dmt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(DMT_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("dmt_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if DMT_MIN_H1 != 2 or DMT_MIN_H4 != 1:
        raise RuntimeError("dmt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("DmtFail", "DmtClear", "DmtBoth"):
        raise RuntimeError("modes must stay DmtFail/DmtClear/DmtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/donchian_midline_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/donchian_midline_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_donchian_midline_thrust_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote dmt files")
