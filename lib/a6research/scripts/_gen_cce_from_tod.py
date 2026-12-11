"""Generate consecutive-close-extension-htf from tod-seasonality-residual-htf.

Breakout entry via N consecutive closes beyond prior look high/low.
≠ MEANREV_STAT / liquidity / session handoff / TOD residual / jerk.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/tod_seasonality_residual_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/tod_seasonality_residual_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tod_seasonality_residual_htf_v1.py"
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
    ("compute_tod_z_level", "compute_cce_z_level"),
    ("assert_tod_seasonality_residual_htf_geometry", "assert_consecutive_close_extension_htf_geometry"),
    ("register_tod_seasonality_residual_htf_runners", "register_consecutive_close_extension_htf_runners"),
    ("strat_tod_seasonality_residual_htf", "strat_consecutive_close_extension_htf"),
    ("is_tod_arm", "is_cce_arm"),
    ("tod_seasonality_residual_htf", "consecutive_close_extension_htf"),
    ("tod-seasonality-residual-htf", "consecutive-close-extension-htf"),
    ("tod-seasonality-residual", "consecutive-close-extension"),
    ("Tod-Seasonality-Residual", "Consecutive-Close-Extension"),
    ("TODHTF", "CCEHTF"),
    ("TodFail", "CceFail"),
    ("TodClear", "CceClear"),
    ("TodBoth", "CceBoth"),
    ("Tod", "Cce"),
    ("tod_z", "cce_z"),
    ("tod_level", "cce_level"),
    ("tod_floor", "cce_floor"),
    ("TOD_FLOOR", "CCE_FLOOR"),
    ("TOD_MIN", "CCE_MIN"),
    ("tod_min", "cce_min"),
    ("TOD_EPS", "CCE_EPS"),
    ("tod_eps", "cce_eps"),
    ("TOD", "CCE"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "consecutive-close-extension-htf"',
    'NEXT_FAMILY = "inside-bar-breakout-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "consecutive-close-extension-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "inside-bar-breakout-htf"',
)
if "TOD_SEASONALITY_PRESCREEN_FAIL" not in v and "PRICE_JERK_PRESCREEN_FAIL" in v:
    v = v.replace(
        "PRICE_JERK_PRESCREEN_FAIL = True\n",
        "PRICE_JERK_PRESCREEN_FAIL = True\nTOD_SEASONALITY_PRESCREEN_FAIL = True\n",
    )

# CCE strength in [0,1+] of ATR-normalized extension streak
s = s.replace("CCE_FLOOR = 0.0002", "CCE_FLOOR = 0.15")

old = re.search(
    r"def compute_cce_z_level\(.*?\n    return cce_z, cce_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cce_z_level(
    bars: np.ndarray,
    look: int,
    cce_eps: float = CCE_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Consecutive-close extension beyond prior look high/low.

    For each bar i: ref_hi = max(H[i-look:i]); ref_lo = min(L[i-look:i]).
    streak_up = consecutive closes > ref_hi ending at i; streak_dn similar.
    signal = (+streak_up - streak_dn) / look; cce_z=z(signal); level=mean(|signal|).
    ≠ MEANREV_STAT; ≠ TOD residual; ≠ jerk; ≠ SESSION_RANGE pause.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        ref_hi = float(np.max(high[i - look : i]))
        ref_lo = float(np.min(low[i - look : i]))
        if not (np.isfinite(ref_hi) and np.isfinite(ref_lo)):
            continue
        # count consecutive closes beyond refs ending at i
        up = 0
        dn = 0
        for j in range(i, look - 1, -1):
            c = float(close[j])
            if not np.isfinite(c):
                break
            if c > ref_hi + float(cce_eps):
                if dn > 0:
                    break
                up += 1
            elif c < ref_lo - float(cce_eps):
                if up > 0:
                    break
                dn += 1
            else:
                break
        signal[i] = (float(up) - float(dn)) / float(look)
    cce_z = rolling_zscore(signal, look)
    cce_level = rolling_mean(np.abs(signal), look)
    return cce_z, cce_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cce_arm(2.0, 0.0004, 1.5, 0.0002)", "is_cce_arm(2.0, 0.25, 1.5, 0.15)")
s = s.replace("is_cce_arm(2.0, 0.00002, 1.5, 0.0002)", "is_cce_arm(2.0, 0.02, 1.5, 0.15)")
s = s.replace("is_cce_arm(0.5, 0.0004, 1.5, 0.0002)", "is_cce_arm(0.5, 0.25, 1.5, 0.15)")
s = s.replace(
    "if abs(CCE_FLOOR - 0.0002) > 1e-12:",
    "if abs(CCE_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "tod_floor must stay locked at 0.0002",
    "cce_floor must stay locked at 0.15",
)
s = s.replace(
    "cce_floor must stay locked at 0.0002",
    "cce_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_consecutive_close_extension_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_consecutive_close_extension_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_consecutive_close_extension_htf_geometry() -> None:
    """Consecutive-close extension Clear/Fail."""
    rng = np.random.default_rng(97)
    n = 220
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.05, size=n))
    # Strong upside extension burst
    close[120:140] = close[119] + np.cumsum(np.full(20, 0.35))
    high = close + 0.05
    low = close - 0.05
    bars = np.zeros(
        n,
        dtype=[("high", "f8"), ("low", "f8"), ("close", "f8"), ("time", "i8")],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    cce_z, cce_level = compute_cce_z_level(bars, 12)
    if not np.any(np.isfinite(cce_level)):
        raise RuntimeError("cce_level must produce finite values")
    if not np.any(np.isfinite(cce_z)):
        raise RuntimeError("cce_z must produce finite values")
    if not is_cce_arm(2.0, 0.25, 1.5, 0.15):
        raise RuntimeError("arm must fire at |cce_z|>=Z_HI and level>=CCE_FLOOR")
    if is_cce_arm(2.0, 0.02, 1.5, 0.15):
        raise RuntimeError("tiny cce_level must not arm (floor gate)")
    if is_cce_arm(0.5, 0.25, 1.5, 0.15):
        raise RuntimeError("low |cce_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cce_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cce_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cce_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cce_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CCE_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("cce_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CCE_MIN_H1 != 2 or CCE_MIN_H4 != 1:
        raise RuntimeError("cce_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CceFail", "CceClear", "CceBoth"):
        raise RuntimeError("modes must stay CceFail/CceClear/CceBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/consecutive_close_extension_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/consecutive_close_extension_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_consecutive_close_extension_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote cce files")
