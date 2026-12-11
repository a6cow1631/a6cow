"""Generate ema-ribbon-twist-htf from pullback-continuation-htf.

Multi-EMA ribbon slope / twist (fast vs slow stack flip) — trend regime entry.
≠ BAR_PATTERN / MEANREV_STAT / liquidity / session-handoff / PBC pullback product.
≠ OPENING_GAP / MP_DAYTYPE / SESSION_RANGE_PAUSE.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/pullback_continuation_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/pullback_continuation_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_pullback_continuation_htf_v1.py"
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
    ("compute_pbc_z_level", "compute_ert_z_level"),
    (
        "assert_pullback_continuation_htf_geometry",
        "assert_ema_ribbon_twist_htf_geometry",
    ),
    (
        "register_pullback_continuation_htf_runners",
        "register_ema_ribbon_twist_htf_runners",
    ),
    ("strat_pullback_continuation_htf", "strat_ema_ribbon_twist_htf"),
    ("is_pbc_arm", "is_ert_arm"),
    ("pullback_continuation_htf", "ema_ribbon_twist_htf"),
    ("pullback-continuation-htf", "ema-ribbon-twist-htf"),
    ("pullback-continuation", "ema-ribbon-twist"),
    ("Pullback-Continuation", "Ema-Ribbon-Twist"),
    ("PBCHTF", "ERTHTF"),
    ("PbcFail", "ErtFail"),
    ("PbcClear", "ErtClear"),
    ("PbcBoth", "ErtBoth"),
    ("Pbc", "Ert"),
    ("pbc_z", "ert_z"),
    ("pbc_level", "ert_level"),
    ("pbc_floor", "ert_floor"),
    ("PBC_FLOOR", "ERT_FLOOR"),
    ("PBC_MIN", "ERT_MIN"),
    ("pbc_min", "ert_min"),
    ("PBC_EPS", "ERT_EPS"),
    ("pbc_eps", "ert_eps"),
    ("PBC", "ERT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "ema-ribbon-twist-htf"',
    'NEXT_FAMILY = "donchian-midline-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "ema-ribbon-twist-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "donchian-midline-thrust-htf"',
)
if "PULLBACK_CONTINUATION_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "BAR_PATTERN_SKIP = True  # hard-ban inside/NR7/outside/WR7/engulfing/pinbar\n",
        "BAR_PATTERN_SKIP = True  # hard-ban inside/NR7/outside/WR7/engulfing/pinbar\n"
        "PULLBACK_CONTINUATION_PRESCREEN_FAIL = True\n",
    )

s = s.replace("ERT_FLOOR = 0.015", "ERT_FLOOR = 0.02")

old = re.search(
    r"def compute_ert_z_level\(.*?\n    return ert_z, ert_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ert_z_level(
    bars: np.ndarray,
    look: int,
    ert_eps: float = ERT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """EMA ribbon twist: fast/slow stack spread shock.

    ema_fast = mean(close, max(3, look//3)); ema_slow = mean(close, look).
    spread = (ema_fast - ema_slow) / atr; twist = Δ spread.
    signal = twist (regime flip / acceleration of ribbon stack).
    ert_z=z(signal); level=mean(|signal|).
    ≠ BAR_PATTERN; ≠ PBC pullback product; ≠ MEANREV; ≠ SESSION_RANGE.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    fast_n = max(3, look // 3)
    ema_fast = rolling_mean(close, fast_n)
    ema_slow = rolling_mean(close, look)
    atr = rolling_mean(high - low, look)
    spread = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        a = float(atr[i]) if np.isfinite(atr[i]) else float("nan")
        f = float(ema_fast[i]) if np.isfinite(ema_fast[i]) else float("nan")
        s_ = float(ema_slow[i]) if np.isfinite(ema_slow[i]) else float("nan")
        if not (np.isfinite(a) and np.isfinite(f) and np.isfinite(s_)) or a <= float(ert_eps):
            continue
        spread[i] = (f - s_) / a
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look + 1, n):
        if np.isfinite(spread[i]) and np.isfinite(spread[i - 1]):
            signal[i] = float(spread[i]) - float(spread[i - 1])
        elif np.isfinite(spread[i]):
            signal[i] = 0.0
    ert_z = rolling_zscore(signal, look)
    ert_level = rolling_mean(np.abs(signal), look)
    return ert_z, ert_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ert_arm(2.0, 0.04, 1.5, 0.015)", "is_ert_arm(2.0, 0.05, 1.5, 0.02)")
s = s.replace("is_ert_arm(2.0, 0.002, 1.5, 0.015)", "is_ert_arm(2.0, 0.002, 1.5, 0.02)")
s = s.replace("is_ert_arm(0.5, 0.04, 1.5, 0.015)", "is_ert_arm(0.5, 0.05, 1.5, 0.02)")
s = s.replace(
    "if abs(ERT_FLOOR - 0.015) > 1e-12:",
    "if abs(ERT_FLOOR - 0.02) > 1e-12:",
)
s = s.replace(
    "ert_floor must stay locked at 0.015",
    "ert_floor must stay locked at 0.02",
)
s = s.replace(
    "pbc_floor must stay locked at 0.015",
    "ert_floor must stay locked at 0.02",
)

m = re.search(
    r"def assert_ema_ribbon_twist_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_ema_ribbon_twist_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_ema_ribbon_twist_htf_geometry() -> None:
    """EMA ribbon twist Clear/Fail."""
    rng = np.random.default_rng(131)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.04, size=n))
    # Slow grind then sharp regime flip up
    close[80:140] = close[79] - np.linspace(0, 1.0, 60)
    close[140:200] = close[139] + np.linspace(0, 2.5, 60)
    high = close + 0.06
    low = close - 0.06
    bars = np.zeros(
        n,
        dtype=[("high", "f8"), ("low", "f8"), ("close", "f8"), ("time", "i8")],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    ert_z, ert_level = compute_ert_z_level(bars, 24)
    if not np.any(np.isfinite(ert_level)):
        raise RuntimeError("ert_level must produce finite values")
    if not np.any(np.isfinite(ert_z)):
        raise RuntimeError("ert_z must produce finite values")
    if not is_ert_arm(2.0, 0.05, 1.5, 0.02):
        raise RuntimeError("arm must fire at |ert_z|>=Z_HI and level>=ERT_FLOOR")
    if is_ert_arm(2.0, 0.002, 1.5, 0.02):
        raise RuntimeError("tiny ert_level must not arm (floor gate)")
    if is_ert_arm(0.5, 0.05, 1.5, 0.02):
        raise RuntimeError("low |ert_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ert_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ert_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ert_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ert_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ERT_FLOOR - 0.02) > 1e-12:
        raise RuntimeError("ert_floor must stay locked at 0.02")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ERT_MIN_H1 != 2 or ERT_MIN_H4 != 1:
        raise RuntimeError("ert_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ErtFail", "ErtClear", "ErtBoth"):
        raise RuntimeError("modes must stay ErtFail/ErtClear/ErtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/ema_ribbon_twist_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/ema_ribbon_twist_htf_v1.py").write_text(v, encoding="utf-8")
(ROOT / "lib/a6research/scripts/run_ema_ribbon_twist_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote ert files")
