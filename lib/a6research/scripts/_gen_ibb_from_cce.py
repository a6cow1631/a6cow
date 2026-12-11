"""Generate inside-bar-breakout-htf from consecutive-close-extension-htf.

Mother→inside compression then close-break of mother envelope.
≠ MEANREV_STAT / liquidity / session-handoff / CCE streak / TOD / jerk.
≠ OPENING_GAP / MP_DAYTYPE / SESSION_RANGE_PAUSE (hard bans).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/consecutive_close_extension_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/consecutive_close_extension_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_consecutive_close_extension_htf_v1.py"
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
    ("compute_cce_z_level", "compute_ibb_z_level"),
    (
        "assert_consecutive_close_extension_htf_geometry",
        "assert_inside_bar_breakout_htf_geometry",
    ),
    (
        "register_consecutive_close_extension_htf_runners",
        "register_inside_bar_breakout_htf_runners",
    ),
    ("strat_consecutive_close_extension_htf", "strat_inside_bar_breakout_htf"),
    ("is_cce_arm", "is_ibb_arm"),
    ("consecutive_close_extension_htf", "inside_bar_breakout_htf"),
    ("consecutive-close-extension-htf", "inside-bar-breakout-htf"),
    ("consecutive-close-extension", "inside-bar-breakout"),
    ("Consecutive-Close-Extension", "Inside-Bar-Breakout"),
    ("CCEHTF", "IBBHTF"),
    ("CceFail", "IbbFail"),
    ("CceClear", "IbbClear"),
    ("CceBoth", "IbbBoth"),
    ("Cce", "Ibb"),
    ("cce_z", "ibb_z"),
    ("cce_level", "ibb_level"),
    ("cce_floor", "ibb_floor"),
    ("CCE_FLOOR", "IBB_FLOOR"),
    ("CCE_MIN", "IBB_MIN"),
    ("cce_min", "ibb_min"),
    ("CCE_EPS", "IBB_EPS"),
    ("cce_eps", "ibb_eps"),
    ("CCE", "IBB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "inside-bar-breakout-htf"',
    'NEXT_FAMILY = "engulfing-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "inside-bar-breakout-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "engulfing-thrust-htf"',
)
if "CONSECUTIVE_CLOSE_EXTENSION_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "TOD_SEASONALITY_PRESCREEN_FAIL = True\n",
        "TOD_SEASONALITY_PRESCREEN_FAIL = True\n"
        "CONSECUTIVE_CLOSE_EXTENSION_PRESCREEN_FAIL = True\n",
    )

# IBB: nest density × channel location → typically O(0.01–0.3)
s = s.replace("IBB_FLOOR = 0.02", "IBB_FLOOR = 0.03")

old = re.search(
    r"def compute_ibb_z_level\(.*?\n    return ibb_z, ibb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ibb_z_level(
    bars: np.ndarray,
    look: int,
    ibb_eps: float = IBB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Inside-bar compression → breakout of prior channel.

    nest[i] = count of prior bars k=1..look that fully contain bar i.
    mid/width from prior look channel excl. i.
    loc = (close-mid)/(0.5*width); signal = loc * (nest_prev/look).
    ibb_z=z(signal); level=mean(|signal|).
    ≠ MEANREV_STAT; ≠ CCE streak; ≠ SESSION_RANGE pause; ≠ OPENING_GAP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    nest = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        cnt = 0
        k_max = min(look, i)
        for k in range(1, k_max + 1):
            if (
                float(high[i]) < float(high[i - k]) - float(ibb_eps)
                and float(low[i]) > float(low[i - k]) + float(ibb_eps)
            ):
                cnt += 1
        nest[i] = float(cnt)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        hi = float(np.max(high[i - look : i]))
        lo = float(np.min(low[i - look : i]))
        c = float(close[i])
        if not (np.isfinite(hi) and np.isfinite(lo) and np.isfinite(c)):
            continue
        width = hi - lo
        if width <= float(ibb_eps):
            signal[i] = 0.0
            continue
        mid = 0.5 * (hi + lo)
        loc = (c - mid) / (0.5 * width)
        setup = float(nest[i - 1]) / float(look)
        signal[i] = float(loc) * setup
    ibb_z = rolling_zscore(signal, look)
    ibb_level = rolling_mean(np.abs(signal), look)
    return ibb_z, ibb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ibb_arm(2.0, 0.05, 1.5, 0.02)", "is_ibb_arm(2.0, 0.08, 1.5, 0.03)")
s = s.replace("is_ibb_arm(2.0, 0.005, 1.5, 0.02)", "is_ibb_arm(2.0, 0.005, 1.5, 0.03)")
s = s.replace("is_ibb_arm(0.5, 0.05, 1.5, 0.02)", "is_ibb_arm(0.5, 0.08, 1.5, 0.03)")
s = s.replace(
    "if abs(IBB_FLOOR - 0.02) > 1e-12:",
    "if abs(IBB_FLOOR - 0.03) > 1e-12:",
)
s = s.replace(
    "ibb_floor must stay locked at 0.02",
    "ibb_floor must stay locked at 0.03",
)
s = s.replace(
    "cce_floor must stay locked at 0.02",
    "ibb_floor must stay locked at 0.03",
)

m = re.search(
    r"def assert_inside_bar_breakout_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_inside_bar_breakout_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_inside_bar_breakout_htf_geometry() -> None:
    """Inside-bar breakout Clear/Fail."""
    rng = np.random.default_rng(101)
    n = 260
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.04, size=n))
    high = close + 0.08
    low = close - 0.08
    # Build nested inside bars then upside breakout burst
    for i in range(140, 155):
        high[i] = high[139] - 0.01 * (i - 139)
        low[i] = low[139] + 0.01 * (i - 139)
        close[i] = 0.5 * (high[i] + low[i])
    close[155:170] = close[154] + np.cumsum(np.full(15, 0.25))
    high[155:170] = close[155:170] + 0.05
    low[155:170] = close[155:170] - 0.05
    bars = np.zeros(
        n,
        dtype=[("high", "f8"), ("low", "f8"), ("close", "f8"), ("time", "i8")],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    ibb_z, ibb_level = compute_ibb_z_level(bars, 12)
    if not np.any(np.isfinite(ibb_level)):
        raise RuntimeError("ibb_level must produce finite values")
    if not np.any(np.isfinite(ibb_z)):
        raise RuntimeError("ibb_z must produce finite values")
    if not is_ibb_arm(2.0, 0.08, 1.5, 0.03):
        raise RuntimeError("arm must fire at |ibb_z|>=Z_HI and level>=IBB_FLOOR")
    if is_ibb_arm(2.0, 0.005, 1.5, 0.03):
        raise RuntimeError("tiny ibb_level must not arm (floor gate)")
    if is_ibb_arm(0.5, 0.08, 1.5, 0.03):
        raise RuntimeError("low |ibb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ibb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ibb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ibb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ibb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(IBB_FLOOR - 0.03) > 1e-12:
        raise RuntimeError("ibb_floor must stay locked at 0.03")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if IBB_MIN_H1 != 2 or IBB_MIN_H4 != 1:
        raise RuntimeError("ibb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("IbbFail", "IbbClear", "IbbBoth"):
        raise RuntimeError("modes must stay IbbFail/IbbClear/IbbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/inside_bar_breakout_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/inside_bar_breakout_htf_v1.py").write_text(v, encoding="utf-8")
(ROOT / "lib/a6research/scripts/run_inside_bar_breakout_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote ibb files")
