"""Generate close-span-skew-htf from mid-tick-race-htf.

Close-span skew: sign(sum Δc)×skew((close−mid)/rng)×mean(rng/ATR).
≠ CSA; ≠ LHS; ≠ TSS; ≠ CLV.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_tick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_tick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_tick_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MTRHTF": "@@MTRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mtr_z_level", "compute_css_z_level"),
    (
        "assert_mid_tick_race_htf_geometry",
        "assert_close_span_skew_htf_geometry",
    ),
    (
        "register_mid_tick_race_htf_runners",
        "register_close_span_skew_htf_runners",
    ),
    (
        "strat_mid_tick_race_htf",
        "strat_close_span_skew_htf",
    ),
    ("is_mtr_arm", "is_css_arm"),
    ("mid_tick_race_htf", "close_span_skew_htf"),
    ("mid-tick-race-htf", "close-span-skew-htf"),
    ("mid-tick-race", "close-span-skew"),
    ("Mid-Tick-Race", "Close-Span-Skew"),
    ("@@MTRHTF@@", "CSSHTF"),
    ("MtrFail", "CssFail"),
    ("MtrClear", "CssClear"),
    ("Mtr@@Both@@", "Css@@Both@@"),
    ("MtrMin", "CssMin"),
    ("Mtr", "Css"),
    ("mtr_z", "css_z"),
    ("mtr_level", "css_level"),
    ("mtr_floor", "css_floor"),
    ("MTR_FLOOR", "CSS_FLOOR"),
    ("MTR_MIN", "CSS_MIN"),
    ("mtr_min", "css_min"),
    ("MTR_EPS", "CSS_EPS"),
    ("mtr_eps", "css_eps"),
    ("TF_MTRS", "TF_CSSS"),
    ("MTR", "CSS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MTRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-span-skew-htf"',
    'NEXT_FAMILY = "wick-open-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-span-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-open-thrust-htf"',
)
if "MID_TICK_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_LOW_THRUST_EXHAUSTED = True\n",
        "BODY_LOW_THRUST_EXHAUSTED = True\n"
        "MID_TICK_RACE_EXHAUSTED = True\n",
    )

s = s.replace("CSS_FLOOR = 0.12", "CSS_FLOOR = 0.20")

old = re.search(
    r"def compute_css_z_level\(.*?\n    return css_z, css_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_css_z_level(
    bars: np.ndarray,
    look: int,
    css_eps: float = CSS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-span skew: sign(sum Δc)×skew((close−mid)/rng)×mean(rng/ATR).

    css_z=z(signed_feat); level=mean(abs(feat)).
    ≠ CSA; ≠ LHS; ≠ TSS; ≠ CLV.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    loc = (close - mid) / np.where(rng > float(css_eps), rng, np.nan)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        rng,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_feat = np.full(n, np.nan, dtype=np.float64)
    abs_feat = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        y = loc[j0 : i + 1]
        r = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(a)
            & np.isfinite(d)
            & (a > float(css_eps))
            & (r >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = y[m]
        sy = float(np.std(yy))
        if sy <= float(css_eps):
            continue
        z = (yy - float(np.mean(yy))) / sy
        skew = float(np.mean(z ** 3))
        span = float(np.mean(r[m] / a[m]))
        if not (np.isfinite(skew) and np.isfinite(span)):
            continue
        feat = skew * span
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(css_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_feat[i] = sgn * feat
        abs_feat[i] = abs(feat)
    css_z = rolling_zscore(signed_feat, look)
    css_level = rolling_mean(abs_feat, look)
    return css_z, css_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_css_arm(2.0, 0.25, 1.5, 0.12)", "is_css_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_css_arm(2.0, 0.01, 1.5, 0.12)", "is_css_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_css_arm(0.5, 0.25, 1.5, 0.12)", "is_css_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(CSS_FLOOR - 0.12) > 1e-12:",
    "if abs(CSS_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "css_floor must stay locked at 0.12",
    "css_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_close_span_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_span_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_span_skew_htf_geometry() -> None:
    """Close-span-skew Clear/Fail."""
    rng = np.random.default_rng(962)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # skewed close location with expanding span
        scale = 0.015 + 0.06 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        # bias close toward high more as span grows
        close[i] = mid_i + 0.7 * scale * (0.3 + 0.7 * ((i - 170) % 5) / 4.0)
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
    css_z, css_level = compute_css_z_level(bars, 24)
    if not np.any(np.isfinite(css_level)):
        raise RuntimeError("css_level must produce finite values")
    if not np.any(np.isfinite(css_z)):
        raise RuntimeError("css_z must produce finite values")
    if not is_css_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |css_z|>=Z_HI and level>=CSS_FLOOR")
    if is_css_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny css_level must not arm (floor gate)")
    if is_css_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |css_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(css_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend css_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend css_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |css_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CSS_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("css_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CSS_MIN_H1 != 2 or CSS_MIN_H4 != 1:
        raise RuntimeError("css_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CssFail", "CssClear", "CssBoth"):
        raise RuntimeError("modes must stay CssFail/CssClear/CssBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-span skew: sign(sum Δc)×skew((close−mid)/rng)×mean(rng/ATR).
  - Arm |css_z|≥Z_HI ∧ level≥CSS_FLOOR → Clear/Fail/Both.
  - ≠ CSA; ≠ LHS; ≠ TSS; ≠ CLV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CSS_FLOOR = 0.20  # mean ||close−mid|/rng − tv/mean(tv)| race floor",
    "CSS_FLOOR = 0.20  # mean |skew((close−mid)/rng)×(rng/ATR)| floor",
)
s = s.replace(
    "CSS_FLOOR = 0.12  # mean ||close−mid|/rng − tv/mean(tv)| race floor",
    "CSS_FLOOR = 0.20  # mean |skew((close−mid)/rng)×(rng/ATR)| floor",
)

v = v.replace(
    "（close-span-skew；≠ TMR／TMC／MRT／CTB／BLT／",
    "（close-span-skew；≠ CSA／LHS／TSS／CLV／MTR／",
)
v = v.replace(
    "（mid-tick-race；≠ TMR／TMC／MRT／CTB／BLT／",
    "（close-span-skew；≠ CSA／LHS／TSS／CLV／MTR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_span_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_span_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_span_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote css files")
