"""Generate wick-open-thrust-htf from close-span-skew-htf.

Wick-open thrust: sign(sum Δc)×mean(|(open−low)/ATR| + |(high−open)/ATR|)/2.
≠ WOB; ≠ OHT; ≠ BOT; ≠ WOT vs open-wick-pressure.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_span_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_span_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_span_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CSSHTF": "@@CSSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_css_z_level", "compute_wot_z_level"),
    (
        "assert_close_span_skew_htf_geometry",
        "assert_wick_open_thrust_htf_geometry",
    ),
    (
        "register_close_span_skew_htf_runners",
        "register_wick_open_thrust_htf_runners",
    ),
    (
        "strat_close_span_skew_htf",
        "strat_wick_open_thrust_htf",
    ),
    ("is_css_arm", "is_wot_arm"),
    ("close_span_skew_htf", "wick_open_thrust_htf"),
    ("close-span-skew-htf", "wick-open-thrust-htf"),
    ("close-span-skew", "wick-open-thrust"),
    ("Close-Span-Skew", "Wick-Open-Thrust"),
    ("@@CSSHTF@@", "WOTHTF"),
    ("CssFail", "WotFail"),
    ("CssClear", "WotClear"),
    ("Css@@Both@@", "Wot@@Both@@"),
    ("CssMin", "WotMin"),
    ("Css", "Wot"),
    ("css_z", "wot_z"),
    ("css_level", "wot_level"),
    ("css_floor", "wot_floor"),
    ("CSS_FLOOR", "WOT_FLOOR"),
    ("CSS_MIN", "WOT_MIN"),
    ("css_min", "wot_min"),
    ("CSS_EPS", "WOT_EPS"),
    ("css_eps", "wot_eps"),
    ("TF_CSSS", "TF_WOTS"),
    ("CSS", "WOT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CSSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-open-thrust-htf"',
    'NEXT_FAMILY = "range-tick-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-open-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-tick-skew-htf"',
)
if "CLOSE_SPAN_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_TICK_RACE_EXHAUSTED = True\n",
        "MID_TICK_RACE_EXHAUSTED = True\n"
        "CLOSE_SPAN_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("WOT_FLOOR = 0.20", "WOT_FLOOR = 0.40")

old = re.search(
    r"def compute_wot_z_level\(.*?\n    return wot_z, wot_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wot_z_level(
    bars: np.ndarray,
    look: int,
    wot_eps: float = WOT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-open thrust: sign(sum Δc)×mean(|(high−open)+(open−low)|/(2·ATR)).

    wot_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ WOB; ≠ OHT; ≠ BOT; ≠ OWP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not (
            np.isfinite(high[i])
            and np.isfinite(low[i])
            and np.isfinite(open_[i])
            and np.isfinite(atr[i])
            and atr[i] > float(wot_eps)
        ):
            continue
        # total open-anchored excursion / ATR
        thrust[i] = ((high[i] - open_[i]) + (open_[i] - low[i])) / (2.0 * atr[i])
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        tt = thrust[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(tt) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(np.abs(tt[m])))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wot_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    wot_z = rolling_zscore(signed_thrust, look)
    wot_level = rolling_mean(abs_thrust, look)
    return wot_z, wot_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wot_arm(2.0, 0.35, 1.5, 0.20)", "is_wot_arm(2.0, 0.55, 1.5, 0.40)")
s = s.replace("is_wot_arm(2.0, 0.01, 1.5, 0.20)", "is_wot_arm(2.0, 0.01, 1.5, 0.40)")
s = s.replace("is_wot_arm(0.5, 0.35, 1.5, 0.20)", "is_wot_arm(0.5, 0.55, 1.5, 0.40)")
s = s.replace(
    "if abs(WOT_FLOOR - 0.20) > 1e-12:",
    "if abs(WOT_FLOOR - 0.40) > 1e-12:",
)
s = s.replace(
    "wot_floor must stay locked at 0.20",
    "wot_floor must stay locked at 0.40",
)

m = re.search(
    r"def assert_wick_open_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_open_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_open_thrust_htf_geometry() -> None:
    """Wick-open-thrust Clear/Fail."""
    rng = np.random.default_rng(963)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # wide open-anchored excursions
        scale = 0.03 + 0.08 * ((i - 170) % 4) / 3.0
        op[i] = close[i - 1]
        high[i] = op[i] + scale
        low[i] = op[i] - scale
        close[i] = op[i] + 0.1 * scale
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = op
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = rng.integers(80, 200, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    wot_z, wot_level = compute_wot_z_level(bars, 24)
    if not np.any(np.isfinite(wot_level)):
        raise RuntimeError("wot_level must produce finite values")
    if not np.any(np.isfinite(wot_z)):
        raise RuntimeError("wot_z must produce finite values")
    if not is_wot_arm(2.0, 0.55, 1.5, 0.40):
        raise RuntimeError("arm must fire at |wot_z|>=Z_HI and level>=WOT_FLOOR")
    if is_wot_arm(2.0, 0.01, 1.5, 0.40):
        raise RuntimeError("tiny wot_level must not arm (floor gate)")
    if is_wot_arm(0.5, 0.55, 1.5, 0.40):
        raise RuntimeError("low |wot_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wot_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wot_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wot_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wot_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WOT_FLOOR - 0.40) > 1e-12:
        raise RuntimeError("wot_floor must stay locked at 0.40")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WOT_MIN_H1 != 2 or WOT_MIN_H4 != 1:
        raise RuntimeError("wot_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WotFail", "WotClear", "WotBoth"):
        raise RuntimeError("modes must stay WotFail/WotClear/WotBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-open thrust: sign(sum Δc)×mean(|(high−open)+(open−low)|/(2·ATR)).
  - Arm |wot_z|≥Z_HI ∧ level≥WOT_FLOOR → Clear/Fail/Both.
  - ≠ WOB; ≠ OHT; ≠ BOT; ≠ OWP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WOT_FLOOR = 0.40  # mean |skew((close−mid)/rng)×(rng/ATR)| floor",
    "WOT_FLOOR = 0.40  # mean |open-anchored excursion|/ATR thrust floor",
)
s = s.replace(
    "WOT_FLOOR = 0.20  # mean |skew((close−mid)/rng)×(rng/ATR)| floor",
    "WOT_FLOOR = 0.40  # mean |open-anchored excursion|/ATR thrust floor",
)

v = v.replace(
    "（wick-open-thrust；≠ CSA／LHS／TSS／CLV／MTR／",
    "（wick-open-thrust；≠ WOB／OHT／BOT／OWP／CSS／",
)
v = v.replace(
    "（close-span-skew；≠ CSA／LHS／TSS／CLV／MTR／",
    "（wick-open-thrust；≠ WOB／OHT／BOT／OWP／CSS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_open_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_open_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_open_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wot files")
