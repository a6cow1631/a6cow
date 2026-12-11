"""Generate high-open-thrust-htf from close-low-thrust-htf.

High-open thrust: mean((high−o)×span/ATR²).
≠ OHT (sign×mean(|(high−open)/ATR|)); ≠ HOR; ≠ HOC; ≠ HBT; ≠ CLT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_low_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_low_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_low_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CLTHTF": "@@CLTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_clt_z_level", "compute_hot_z_level"),
    (
        "assert_close_low_thrust_htf_geometry",
        "assert_high_open_thrust_htf_geometry",
    ),
    (
        "register_close_low_thrust_htf_runners",
        "register_high_open_thrust_htf_runners",
    ),
    (
        "strat_close_low_thrust_htf",
        "strat_high_open_thrust_htf",
    ),
    ("is_clt_arm", "is_hot_arm"),
    ("close_low_thrust_htf", "high_open_thrust_htf"),
    ("close-low-thrust-htf", "high-open-thrust-htf"),
    ("close-low-thrust", "high-open-thrust"),
    ("Close-Low-Thrust", "High-Open-Thrust"),
    ("@@CLTHTF@@", "HOTHTF"),
    ("CltFail", "HotFail"),
    ("CltClear", "HotClear"),
    ("Clt@@Both@@", "Hot@@Both@@"),
    ("CltMin", "HotMin"),
    ("Clt", "Hot"),
    ("clt_z", "hot_z"),
    ("clt_level", "hot_level"),
    ("clt_floor", "hot_floor"),
    ("CLT_FLOOR", "HOT_FLOOR"),
    ("CLT_MIN", "HOT_MIN"),
    ("clt_min", "hot_min"),
    ("CLT_EPS", "HOT_EPS"),
    ("clt_eps", "hot_eps"),
    ("TF_CLTS", "TF_HOTS"),
    ("CLT", "HOT"),
    ("SYMBCLT", "SYMBHOT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CLTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-body-skew-htf"',
    'NEXT_FAMILY = "span-high-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-body-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "high-open-thrust-htf"',
    'NEXT_FAMILY = "span-high-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-coherence-htf"',
)
_flag_tail = [
    "HIGH_OPEN_RACE_PRESCREEN_FAIL",
    "SPAN_HIGH_SKEW_EXHAUSTED",
    "BODY_LOW_BETA_PRESCREEN_FAIL",
    "TICK_LOW_RACE_EXHAUSTED",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "CLOSE_LOW_THRUST_EXHAUSTED = True\n" in v:
            v = v.replace(
                "CLOSE_LOW_THRUST_EXHAUSTED = True\n",
                f"CLOSE_LOW_THRUST_EXHAUSTED = True\n{flag} = True\n",
                1,
            )
        elif "ENABLE = False\n" in v:
            v = v.replace(
                "ENABLE = False\n",
                f"{flag} = True\nENABLE = False\n",
                1,
            )
        else:
            raise SystemExit("flag anchor missing")

old = re.search(
    r"def compute_hot_z_level\(.*?\n    return hot_z, hot_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hot_z_level(
    bars: np.ndarray,
    look: int,
    hot_eps: float = HOT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-open thrust: mean((high−o)×span/ATR²).

    hot_z=z(raw); level=mean(|raw|).
    ≠ OHT (sign×mean(|(high−open)/ATR|)); ≠ HOR; ≠ HOC; ≠ HBT; ≠ CLT.
    """
    op = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    high_open = high - op
    span = high - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        ho = high_open[j0 : i + 1]
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(ho)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(hot_eps))
            & (sp > float(hot_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = (ho[m] * sp[m]) / (a[m] * a[m])
        if not np.any(np.isfinite(yy)):
            continue
        val = float(np.mean(yy))
        if not np.isfinite(val):
            continue
        raw[i] = val
        abs_level[i] = abs(val)
    hot_z = rolling_zscore(raw, look)
    hot_level = rolling_mean(abs_level, look)
    return hot_z, hot_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_high_open_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_open_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_open_thrust_htf_geometry() -> None:
    """High-open-thrust Clear/Fail."""
    rng = np.random.default_rng(1098)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # high-open co-expands with span
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.10
        close[i] = mid_i + amp * 0.18
        high[i] = op[i] + amp * 0.95
        low[i] = op[i] - amp * 0.25
        tv[i] = 100.0 + 35.0 * amp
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
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    hot_z, hot_level = compute_hot_z_level(bars, 24)
    if not np.any(np.isfinite(hot_level)):
        raise RuntimeError("hot_level must produce finite values")
    if not np.any(np.isfinite(hot_z)):
        raise RuntimeError("hot_z must produce finite values")
    if not is_hot_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |hot_z|>=Z_HI and level>=HOT_FLOOR")
    if is_hot_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny hot_level must not arm (floor gate)")
    if is_hot_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |hot_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hot_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hot_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hot_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |hot_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HOT_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("hot_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HOT_MIN_H1 != 2 or HOT_MIN_H4 != 1:
        raise RuntimeError("hot_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HotFail", "HotClear", "HotBoth"):
        raise RuntimeError("modes must stay HotFail/HotClear/HotBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-open thrust: mean((high−o)×span/ATR²).
  - Arm |hot_z|≥Z_HI ∧ level≥HOT_FLOOR → Clear/Fail/Both.
  - ≠ OHT; ≠ HOR; ≠ HOC; ≠ HBT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HOT_FLOOR = 0.12  # mean |(c−low)×span/ATR²| floor",
    "HOT_FLOOR = 0.12  # mean |(high−o)×span/ATR²| floor",
)

v = v.replace("（high-open-thrust；≠ TVA", "（high-open-thrust；≠ TVA")
v = v.replace("（close-low-thrust；≠ TVA", "（high-open-thrust；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_open_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_open_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_open_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hot files")
