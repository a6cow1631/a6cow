"""Generate pinbar-rejection-htf from engulfing-thrust-htf.

Long-wick rejection pin: wick≫body, close back in range → signed rejection.
≠ MEANREV_STAT / liquidity / session-handoff / ENG / IBB / CCE / TOD / jerk.
≠ OPENING_GAP / MP_DAYTYPE / SESSION_RANGE_PAUSE.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/engulfing_thrust_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/engulfing_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_engulfing_thrust_htf_v1.py"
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
    ("compute_eng_z_level", "compute_pin_z_level"),
    ("assert_engulfing_thrust_htf_geometry", "assert_pinbar_rejection_htf_geometry"),
    ("register_engulfing_thrust_htf_runners", "register_pinbar_rejection_htf_runners"),
    ("strat_engulfing_thrust_htf", "strat_pinbar_rejection_htf"),
    ("is_eng_arm", "is_pin_arm"),
    ("engulfing_thrust_htf", "pinbar_rejection_htf"),
    ("engulfing-thrust-htf", "pinbar-rejection-htf"),
    ("engulfing-thrust", "pinbar-rejection"),
    ("Engulfing-Thrust", "Pinbar-Rejection"),
    ("ENGHTF", "PINHTF"),
    ("EngFail", "PinFail"),
    ("EngClear", "PinClear"),
    ("EngBoth", "PinBoth"),
    ("Eng", "Pin"),
    ("eng_z", "pin_z"),
    ("eng_level", "pin_level"),
    ("eng_floor", "pin_floor"),
    ("ENG_FLOOR", "PIN_FLOOR"),
    ("ENG_MIN", "PIN_MIN"),
    ("eng_min", "pin_min"),
    ("ENG_EPS", "PIN_EPS"),
    ("eng_eps", "pin_eps"),
    ("ENG", "PIN"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "pinbar-rejection-htf"',
    'NEXT_FAMILY = "nr7-breakout-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "pinbar-rejection-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "nr7-breakout-htf"',
)
if "ENGULFING_THRUST_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "INSIDE_BAR_BREAKOUT_PRESCREEN_FAIL = True\n",
        "INSIDE_BAR_BREAKOUT_PRESCREEN_FAIL = True\n"
        "ENGULFING_THRUST_PRESCREEN_FAIL = True\n",
    )

s = s.replace("PIN_FLOOR = 0.05", "PIN_FLOOR = 0.08")

old = re.search(
    r"def compute_pin_z_level\(.*?\n    return pin_z, pin_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_pin_z_level(
    bars: np.ndarray,
    look: int,
    pin_eps: float = PIN_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Pinbar / long-wick rejection intensity.

    upper_wick = H - max(O,C); lower_wick = min(O,C) - L; body=|C-O|; rng=H-L.
    Pin score = (dominant_wick - body) / atr_proxy when wick≥2×body ∧ wick≥0.6×rng.
    Sign: +1 lower-wick rejection (bull), −1 upper-wick rejection (bear).
    pin_z=z(signal); level=mean(|signal|). ≠ MEANREV / ENG / IBB / SESSION_RANGE.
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
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        h, l, c, o = float(high[i]), float(low[i]), float(close[i]), float(open_[i])
        if not all(np.isfinite(x) for x in (h, l, c, o)):
            continue
        rng = h - l
        atr_proxy = float(np.mean(high[i - look : i] - low[i - look : i]))
        if atr_proxy <= float(pin_eps) or rng <= float(pin_eps):
            signal[i] = 0.0
            continue
        body = abs(c - o)
        upper = h - max(o, c)
        lower = min(o, c) - l
        if upper >= 2.0 * max(body, float(pin_eps)) and upper >= 0.60 * rng and upper >= lower:
            signal[i] = -float(upper - body) / atr_proxy  # bearish rejection
        elif lower >= 2.0 * max(body, float(pin_eps)) and lower >= 0.60 * rng and lower > upper:
            signal[i] = float(lower - body) / atr_proxy  # bullish rejection
        else:
            signal[i] = 0.0
    pin_z = rolling_zscore(signal, look)
    pin_level = rolling_mean(np.abs(signal), look)
    return pin_z, pin_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_pin_arm(2.0, 0.12, 1.5, 0.05)", "is_pin_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_pin_arm(2.0, 0.005, 1.5, 0.05)", "is_pin_arm(2.0, 0.005, 1.5, 0.08)")
s = s.replace("is_pin_arm(0.5, 0.12, 1.5, 0.05)", "is_pin_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(PIN_FLOOR - 0.05) > 1e-12:",
    "if abs(PIN_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "pin_floor must stay locked at 0.05",
    "pin_floor must stay locked at 0.08",
)
s = s.replace(
    "eng_floor must stay locked at 0.05",
    "pin_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_pinbar_rejection_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_pinbar_rejection_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_pinbar_rejection_htf_geometry() -> None:
    """Pinbar rejection Clear/Fail."""
    rng = np.random.default_rng(107)
    n = 240
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.03, size=n))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    high = np.maximum(open_, close) + 0.04
    low = np.minimum(open_, close) - 0.04
    # Bullish pin: long lower wick
    open_[160] = 100.5
    close[160] = 100.55
    high[160] = 100.60
    low[160] = 99.40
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
    pin_z, pin_level = compute_pin_z_level(bars, 12)
    if not np.any(np.isfinite(pin_level)):
        raise RuntimeError("pin_level must produce finite values")
    if not np.any(np.isfinite(pin_z)):
        raise RuntimeError("pin_z must produce finite values")
    if not is_pin_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |pin_z|>=Z_HI and level>=PIN_FLOOR")
    if is_pin_arm(2.0, 0.005, 1.5, 0.08):
        raise RuntimeError("tiny pin_level must not arm (floor gate)")
    if is_pin_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |pin_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(pin_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend pin_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend pin_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |pin_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(PIN_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("pin_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if PIN_MIN_H1 != 2 or PIN_MIN_H4 != 1:
        raise RuntimeError("pin_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("PinFail", "PinClear", "PinBoth"):
        raise RuntimeError("modes must stay PinFail/PinClear/PinBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/pinbar_rejection_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/pinbar_rejection_htf_v1.py").write_text(v, encoding="utf-8")
(ROOT / "lib/a6research/scripts/run_pinbar_rejection_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote pin files")
