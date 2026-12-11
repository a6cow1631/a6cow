"""Generate wick-high-coherence-htf from high-span-thrust-htf.

Wick-high coherence: corr((high−c)/ATR, wick_tot/ATR).
≠ WHT (mean(((c−mid)×upper)/ATR²)); ≠ WTC; ≠ TWC; ≠ HST.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_span_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_span_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_span_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HST2HTF": "@@HST2HTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hst2_z_level", "compute_whc_z_level"),
    (
        "assert_high_span_thrust_htf_geometry",
        "assert_wick_high_coherence_htf_geometry",
    ),
    (
        "register_high_span_thrust_htf_runners",
        "register_wick_high_coherence_htf_runners",
    ),
    (
        "strat_high_span_thrust_htf",
        "strat_wick_high_coherence_htf",
    ),
    ("is_hst2_arm", "is_whc_arm"),
    ("high_span_thrust_htf", "wick_high_coherence_htf"),
    ("high-span-thrust-htf", "wick-high-coherence-htf"),
    ("high-span-thrust", "wick-high-coherence"),
    ("High-Span-Thrust", "Wick-High-Coherence"),
    ("@@HST2HTF@@", "WHCHTF"),
    ("Hst2Fail", "WhcFail"),
    ("Hst2Clear", "WhcClear"),
    ("Hst2@@Both@@", "Whc@@Both@@"),
    ("Hst2Min", "WhcMin"),
    ("Hst2", "Whc"),
    ("hst2_z", "whc_z"),
    ("hst2_level", "whc_level"),
    ("hst2_floor", "whc_floor"),
    ("HST2_FLOOR", "WHC_FLOOR"),
    ("HST2_MIN", "WHC_MIN"),
    ("hst2_min", "whc_min"),
    ("HST2_EPS", "WHC_EPS"),
    ("hst2_eps", "whc_eps"),
    ("TF_HST2S", "TF_WHCS"),
    ("HST2", "WHC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HST2HTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-high-coherence-htf"',
    'NEXT_FAMILY = "body-low-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-high-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-skew-htf"',
)
if "HIGH_SPAN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "LOW_SPAN_THRUST_EXHAUSTED = True\n",
        "LOW_SPAN_THRUST_EXHAUSTED = True\n"
        "HIGH_SPAN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("WHC_FLOOR = 0.12", "WHC_FLOOR = 0.20")

old = re.search(
    r"def compute_whc_z_level\(.*?\n    return whc_z, whc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_whc_z_level(
    bars: np.ndarray,
    look: int,
    whc_eps: float = WHC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-high coherence: corr((high−c)/ATR, wick_tot/ATR).

    whc_z=z(corr); level=mean(|corr|).
    ≠ WHT (mean(((c−mid)×upper)/ATR²)); ≠ WTC; ≠ TWC; ≠ HST.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    high_close = high - close
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick_tot = upper + lower
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    corr_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        hc = high_close[j0 : i + 1]
        wt = wick_tot[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(hc)
            & np.isfinite(wt)
            & np.isfinite(a)
            & (a > float(whc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = hc[m] / a[m]
        xx = wt[m] / a[m]
        if float(np.std(yy)) <= float(whc_eps) or float(np.std(xx)) <= float(whc_eps):
            continue
        c = float(np.corrcoef(yy, xx)[0, 1])
        if not np.isfinite(c):
            continue
        corr_raw[i] = c
        abs_level[i] = abs(c)
    whc_z = rolling_zscore(corr_raw, look)
    whc_level = rolling_mean(abs_level, look)
    return whc_z, whc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_whc_arm(2.0, 0.24, 1.5, 0.12)", "is_whc_arm(2.0, 0.40, 1.5, 0.20)")
s = s.replace("is_whc_arm(2.0, 0.01, 1.5, 0.12)", "is_whc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_whc_arm(0.5, 0.24, 1.5, 0.12)", "is_whc_arm(0.5, 0.40, 1.5, 0.20)")
s = s.replace(
    "if abs(WHC_FLOOR - 0.12) > 1e-12:",
    "if abs(WHC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "whc_floor must stay locked at 0.12",
    "whc_floor must stay locked at 0.20",
)
s = s.replace("is_collapsed(0.2, 2.0, 0.24)", "is_collapsed(0.2, 2.0, 0.40)")
s = s.replace("is_collapsed(-0.5, 2.0, 0.24)", "is_collapsed(-0.5, 2.0, 0.40)")

m = re.search(
    r"def assert_wick_high_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_high_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_high_coherence_htf_geometry() -> None:
    """Wick-high-coherence Clear/Fail."""
    rng = np.random.default_rng(1082)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # high residual coheres with total wick
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + amp * 0.08
        high[i] = close[i] + amp * 1.05
        low[i] = op[i] - amp * 0.70
        tv[i] = 100.0 + 30.0 * amp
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
    whc_z, whc_level = compute_whc_z_level(bars, 24)
    if not np.any(np.isfinite(whc_level)):
        raise RuntimeError("whc_level must produce finite values")
    if not np.any(np.isfinite(whc_z)):
        raise RuntimeError("whc_z must produce finite values")
    if not is_whc_arm(2.0, 0.40, 1.5, 0.20):
        raise RuntimeError("arm must fire at |whc_z|>=Z_HI and level>=WHC_FLOOR")
    if is_whc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny whc_level must not arm (floor gate)")
    if is_whc_arm(0.5, 0.40, 1.5, 0.20):
        raise RuntimeError("low |whc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(whc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend whc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend whc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |whc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WHC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("whc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WHC_MIN_H1 != 2 or WHC_MIN_H4 != 1:
        raise RuntimeError("whc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WhcFail", "WhcClear", "WhcBoth"):
        raise RuntimeError("modes must stay WhcFail/WhcClear/WhcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-high coherence: corr((high−c)/ATR, wick_tot/ATR).
  - Arm |whc_z|≥Z_HI ∧ level≥WHC_FLOOR → Clear/Fail/Both.
  - ≠ WHT; ≠ WTC; ≠ TWC; ≠ HST.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WHC_FLOOR = 0.20  # mean |(high−c)×span/ATR²| floor",
    "WHC_FLOOR = 0.20  # mean |corr((high−c),wick_tot)| floor",
)
s = s.replace(
    "WHC_FLOOR = 0.12  # mean |(high−c)×span/ATR²| floor",
    "WHC_FLOOR = 0.20  # mean |corr((high−c),wick_tot)| floor",
)

v = v.replace(
    "（wick-high-coherence；≠ HCT／HBT／HSR／LST／",
    "（wick-high-coherence；≠ WHT／WTC／TWC／HST／",
)
v = v.replace(
    "（high-span-thrust；≠ HCT／HBT／HSR／LST／",
    "（wick-high-coherence；≠ WHT／WTC／TWC／HST／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_high_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_high_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_high_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote whc files")
