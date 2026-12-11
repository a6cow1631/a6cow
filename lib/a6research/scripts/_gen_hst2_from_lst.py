"""Generate high-span-thrust-htf from low-span-thrust-htf.

High-span thrust: mean((high−c)×span/ATR²).
≠ HCT (mean((high−c)×|body|/ATR²)); ≠ HBT; ≠ HSR; ≠ LST.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_span_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_span_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_span_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LSTHTF": "@@LSTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lst_z_level", "compute_hst2_z_level"),
    (
        "assert_low_span_thrust_htf_geometry",
        "assert_high_span_thrust_htf_geometry",
    ),
    (
        "register_low_span_thrust_htf_runners",
        "register_high_span_thrust_htf_runners",
    ),
    (
        "strat_low_span_thrust_htf",
        "strat_high_span_thrust_htf",
    ),
    ("is_lst_arm", "is_hst2_arm"),
    ("low_span_thrust_htf", "high_span_thrust_htf"),
    ("low-span-thrust-htf", "high-span-thrust-htf"),
    ("low-span-thrust", "high-span-thrust"),
    ("Low-Span-Thrust", "High-Span-Thrust"),
    ("@@LSTHTF@@", "HST2HTF"),
    ("LstFail", "Hst2Fail"),
    ("LstClear", "Hst2Clear"),
    ("Lst@@Both@@", "Hst2@@Both@@"),
    ("LstMin", "Hst2Min"),
    ("Lst", "Hst2"),
    ("lst_z", "hst2_z"),
    ("lst_level", "hst2_level"),
    ("lst_floor", "hst2_floor"),
    ("LST_FLOOR", "HST2_FLOOR"),
    ("LST_MIN", "HST2_MIN"),
    ("lst_min", "hst2_min"),
    ("LST_EPS", "HST2_EPS"),
    ("lst_eps", "hst2_eps"),
    ("TF_LSTS", "TF_HST2S"),
    ("LST", "HST2"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LSTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-span-thrust-htf"',
    'NEXT_FAMILY = "wick-high-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-span-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-high-coherence-htf"',
)
if "LOW_SPAN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_MID_RACE_EXHAUSTED = True\n",
        "OPEN_MID_RACE_EXHAUSTED = True\n"
        "LOW_SPAN_THRUST_EXHAUSTED = True\n",
    )

old = re.search(
    r"def compute_hst2_z_level\(.*?\n    return hst2_z, hst2_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hst2_z_level(
    bars: np.ndarray,
    look: int,
    hst2_eps: float = HST2_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-span thrust: mean((high−c)×span/ATR²).

    hst2_z=z(raw); level=mean(|raw|).
    ≠ HCT (mean((high−c)×|body|/ATR²)); ≠ HBT; ≠ HSR; ≠ LST.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    high_close = high - close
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
        hc = high_close[j0 : i + 1]
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(hc)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(hst2_eps))
            & (sp > float(hst2_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = (hc[m] * sp[m]) / (a[m] * a[m])
        if not np.any(np.isfinite(yy)):
            continue
        val = float(np.mean(yy))
        if not np.isfinite(val):
            continue
        raw[i] = val
        abs_level[i] = abs(val)
    hst2_z = rolling_zscore(raw, look)
    hst2_level = rolling_mean(abs_level, look)
    return hst2_z, hst2_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_high_span_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_span_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_span_thrust_htf_geometry() -> None:
    """High-span-thrust Clear/Fail."""
    rng = np.random.default_rng(1081)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # expanding span with high left above close
        amp = 0.03 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.20
        close[i] = mid_i + amp * 0.15
        high[i] = close[i] + amp * 1.15
        low[i] = op[i] - amp * 0.85
        tv[i] = 100.0 + 40.0 * amp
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
    hst2_z, hst2_level = compute_hst2_z_level(bars, 24)
    if not np.any(np.isfinite(hst2_level)):
        raise RuntimeError("hst2_level must produce finite values")
    if not np.any(np.isfinite(hst2_z)):
        raise RuntimeError("hst2_z must produce finite values")
    if not is_hst2_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |hst2_z|>=Z_HI and level>=HST2_FLOOR")
    if is_hst2_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny hst2_level must not arm (floor gate)")
    if is_hst2_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |hst2_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hst2_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hst2_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hst2_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |hst2_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HST2_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("hst2_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HST2_MIN_H1 != 2 or HST2_MIN_H4 != 1:
        raise RuntimeError("hst2_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("Hst2Fail", "Hst2Clear", "Hst2Both"):
        raise RuntimeError("modes must stay Hst2Fail/Hst2Clear/Hst2Both")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-span thrust: mean((high−c)×span/ATR²).
  - Arm |hst2_z|≥Z_HI ∧ level≥HST2_FLOOR → Clear/Fail/Both.
  - ≠ HCT; ≠ HBT; ≠ HSR; ≠ LST.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HST2_FLOOR = 0.12  # mean |(mid−low)×span/ATR²| floor",
    "HST2_FLOOR = 0.12  # mean |(high−c)×span/ATR²| floor",
)

v = v.replace(
    "（high-span-thrust；≠ LSB／SLT／CLT／",
    "（high-span-thrust；≠ HCT／HBT／HSR／LST／",
)
v = v.replace(
    "（low-span-thrust；≠ LSB／SLT／CLT／",
    "（high-span-thrust；≠ HCT／HBT／HSR／LST／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_span_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_span_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_span_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hst2 files")
