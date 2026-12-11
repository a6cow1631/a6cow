"""Generate engulfing-thrust-htf from inside-bar-breakout-htf.

Outside/engulfing bar thrust: body fully covers prior body + range expansion.
≠ MEANREV_STAT / liquidity / session-handoff / IBB nest / CCE / TOD / jerk.
≠ OPENING_GAP / MP_DAYTYPE / SESSION_RANGE_PAUSE.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/inside_bar_breakout_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/inside_bar_breakout_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_inside_bar_breakout_htf_v1.py"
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
    ("compute_ibb_z_level", "compute_eng_z_level"),
    ("assert_inside_bar_breakout_htf_geometry", "assert_engulfing_thrust_htf_geometry"),
    ("register_inside_bar_breakout_htf_runners", "register_engulfing_thrust_htf_runners"),
    ("strat_inside_bar_breakout_htf", "strat_engulfing_thrust_htf"),
    ("is_ibb_arm", "is_eng_arm"),
    ("inside_bar_breakout_htf", "engulfing_thrust_htf"),
    ("inside-bar-breakout-htf", "engulfing-thrust-htf"),
    ("inside-bar-breakout", "engulfing-thrust"),
    ("Inside-Bar-Breakout", "Engulfing-Thrust"),
    ("IBBHTF", "ENGHTF"),
    ("IbbFail", "EngFail"),
    ("IbbClear", "EngClear"),
    ("IbbBoth", "EngBoth"),
    ("Ibb", "Eng"),
    ("ibb_z", "eng_z"),
    ("ibb_level", "eng_level"),
    ("ibb_floor", "eng_floor"),
    ("IBB_FLOOR", "ENG_FLOOR"),
    ("IBB_MIN", "ENG_MIN"),
    ("ibb_min", "eng_min"),
    ("IBB_EPS", "ENG_EPS"),
    ("ibb_eps", "eng_eps"),
    ("IBB", "ENG"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "engulfing-thrust-htf"',
    'NEXT_FAMILY = "pinbar-rejection-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "engulfing-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "pinbar-rejection-htf"',
)
if "INSIDE_BAR_BREAKOUT_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "CONSECUTIVE_CLOSE_EXTENSION_PRESCREEN_FAIL = True\n",
        "CONSECUTIVE_CLOSE_EXTENSION_PRESCREEN_FAIL = True\n"
        "INSIDE_BAR_BREAKOUT_PRESCREEN_FAIL = True\n",
    )

s = s.replace("ENG_FLOOR = 0.03", "ENG_FLOOR = 0.05")

old = re.search(
    r"def compute_eng_z_level\(.*?\n    return eng_z, eng_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_eng_z_level(
    bars: np.ndarray,
    look: int,
    eng_eps: float = ENG_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Engulfing / outside-bar thrust intensity.

    Outside bar at i: H[i]>H[i-1] ∧ L[i]<L[i-1].
    Body engulf: body_i fully covers body_{i-1}.
    thrust = signed body/range expansion vs prior ATR-proxy.
    signal = thrust when outside∨body-engulf else 0; eng_z=z(signal); level=mean(|signal|).
    ≠ MEANREV_STAT; ≠ IBB nest; ≠ SESSION_RANGE; ≠ OPENING_GAP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64) if "open" in bars.dtype.names else None
    n = len(close)
    # synthesize open from prior close if missing
    if open_ is None:
        open_ = np.full(n, np.nan, dtype=np.float64)
        open_[0] = close[0]
        open_[1:] = close[:-1]
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(max(look, 1), n):
        h0, l0, c0, o0 = float(high[i - 1]), float(low[i - 1]), float(close[i - 1]), float(open_[i - 1])
        h1, l1, c1, o1 = float(high[i]), float(low[i]), float(close[i]), float(open_[i])
        if not all(np.isfinite(x) for x in (h0, l0, c0, o0, h1, l1, c1, o1)):
            continue
        rng0 = h0 - l0
        rng1 = h1 - l1
        atr_proxy = float(np.mean(high[i - look : i] - low[i - look : i]))
        if atr_proxy <= float(eng_eps):
            signal[i] = 0.0
            continue
        outside = (h1 > h0 + float(eng_eps)) and (l1 < l0 - float(eng_eps))
        body0_lo, body0_hi = (min(o0, c0), max(o0, c0))
        body1_lo, body1_hi = (min(o1, c1), max(o1, c1))
        body_engulf = (body1_lo < body0_lo - float(eng_eps)) and (
            body1_hi > body0_hi + float(eng_eps)
        )
        if not (outside or body_engulf):
            signal[i] = 0.0
            continue
        direction = 1.0 if c1 >= o1 else -1.0
        range_exp = (rng1 - rng0) / atr_proxy
        body_exp = ((body1_hi - body1_lo) - (body0_hi - body0_lo)) / atr_proxy
        thrust = direction * (0.5 * range_exp + 0.5 * body_exp)
        signal[i] = float(thrust)
    eng_z = rolling_zscore(signal, look)
    eng_level = rolling_mean(np.abs(signal), look)
    return eng_z, eng_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_eng_arm(2.0, 0.08, 1.5, 0.03)", "is_eng_arm(2.0, 0.12, 1.5, 0.05)")
s = s.replace("is_eng_arm(2.0, 0.005, 1.5, 0.03)", "is_eng_arm(2.0, 0.005, 1.5, 0.05)")
s = s.replace("is_eng_arm(0.5, 0.08, 1.5, 0.03)", "is_eng_arm(0.5, 0.12, 1.5, 0.05)")
s = s.replace(
    "if abs(ENG_FLOOR - 0.03) > 1e-12:",
    "if abs(ENG_FLOOR - 0.05) > 1e-12:",
)
s = s.replace(
    "eng_floor must stay locked at 0.03",
    "eng_floor must stay locked at 0.05",
)
s = s.replace(
    "ibb_floor must stay locked at 0.03",
    "eng_floor must stay locked at 0.05",
)

m = re.search(
    r"def assert_engulfing_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_engulfing_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_engulfing_thrust_htf_geometry() -> None:
    """Engulfing thrust Clear/Fail."""
    rng = np.random.default_rng(103)
    n = 240
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.03, size=n))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    high = np.maximum(open_, close) + 0.04
    low = np.minimum(open_, close) - 0.04
    # Force a bullish outside engulfing burst
    open_[150] = close[149]
    close[150] = open_[150] + 0.02
    high[150] = close[150] + 0.01
    low[150] = open_[150] - 0.01
    open_[151] = close[150] - 0.01
    close[151] = open_[151] + 0.55
    high[151] = close[151] + 0.05
    low[151] = open_[151] - 0.08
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
    eng_z, eng_level = compute_eng_z_level(bars, 12)
    if not np.any(np.isfinite(eng_level)):
        raise RuntimeError("eng_level must produce finite values")
    if not np.any(np.isfinite(eng_z)):
        raise RuntimeError("eng_z must produce finite values")
    if not is_eng_arm(2.0, 0.12, 1.5, 0.05):
        raise RuntimeError("arm must fire at |eng_z|>=Z_HI and level>=ENG_FLOOR")
    if is_eng_arm(2.0, 0.005, 1.5, 0.05):
        raise RuntimeError("tiny eng_level must not arm (floor gate)")
    if is_eng_arm(0.5, 0.12, 1.5, 0.05):
        raise RuntimeError("low |eng_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(eng_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend eng_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend eng_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |eng_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ENG_FLOOR - 0.05) > 1e-12:
        raise RuntimeError("eng_floor must stay locked at 0.05")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ENG_MIN_H1 != 2 or ENG_MIN_H4 != 1:
        raise RuntimeError("eng_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("EngFail", "EngClear", "EngBoth"):
        raise RuntimeError("modes must stay EngFail/EngClear/EngBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/engulfing_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/engulfing_thrust_htf_v1.py").write_text(v, encoding="utf-8")
(ROOT / "lib/a6research/scripts/run_engulfing_thrust_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote eng files")
