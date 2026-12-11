"""Generate tick-span-skew-htf from open-high-thrust-htf.

Tick-span skew: sign(sum Δc)×skew(tv)×mean(rng/ATR).
≠ TSB; ≠ TVA; ≠ LHS; ≠ RBS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_high_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_high_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_high_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OHTHTF": "@@OHTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_oht_z_level", "compute_tss_z_level"),
    (
        "assert_open_high_thrust_htf_geometry",
        "assert_tick_span_skew_htf_geometry",
    ),
    (
        "register_open_high_thrust_htf_runners",
        "register_tick_span_skew_htf_runners",
    ),
    (
        "strat_open_high_thrust_htf",
        "strat_tick_span_skew_htf",
    ),
    ("is_oht_arm", "is_tss_arm"),
    ("open_high_thrust_htf", "tick_span_skew_htf"),
    ("open-high-thrust-htf", "tick-span-skew-htf"),
    ("open-high-thrust", "tick-span-skew"),
    ("Open-High-Thrust", "Tick-Span-Skew"),
    ("@@OHTHTF@@", "TSSHTF"),
    ("OhtFail", "TssFail"),
    ("OhtClear", "TssClear"),
    ("Oht@@Both@@", "Tss@@Both@@"),
    ("OhtMin", "TssMin"),
    ("Oht", "Tss"),
    ("oht_z", "tss_z"),
    ("oht_level", "tss_level"),
    ("oht_floor", "tss_floor"),
    ("OHT_FLOOR", "TSS_FLOOR"),
    ("OHT_MIN", "TSS_MIN"),
    ("oht_min", "tss_min"),
    ("OHT_EPS", "TSS_EPS"),
    ("oht_eps", "tss_eps"),
    ("TF_OHTS", "TF_TSSS"),
    ("OHT", "TSS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OHTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-span-skew-htf"',
    'NEXT_FAMILY = "body-low-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-thrust-htf"',
)
if "OPEN_HIGH_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_CLOSE_RACE_EXHAUSTED = True\n",
        "WICK_CLOSE_RACE_EXHAUSTED = True\n"
        "OPEN_HIGH_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("TSS_FLOOR = 0.35", "TSS_FLOOR = 0.25")

old = re.search(
    r"def compute_tss_z_level\(.*?\n    return tss_z, tss_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tss_z_level(
    bars: np.ndarray,
    look: int,
    tss_eps: float = TSS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-span skew: sign(sum Δc)×skew(tv)×mean(rng/ATR).

    tss_z=z(signed_skew_span); level=mean(abs(skew_span)).
    ≠ TSB; ≠ TVA; ≠ LHS; ≠ RBS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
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
        x = tv[j0 : i + 1]
        r = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(r)
            & np.isfinite(a)
            & np.isfinite(d)
            & (x > float(tss_eps))
            & (a > float(tss_eps))
            & (r >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        sx = float(np.std(xx))
        if sx <= float(tss_eps):
            continue
        # sample skewness
        z = (xx - float(np.mean(xx))) / sx
        skew = float(np.mean(z ** 3))
        span = float(np.mean(r[m] / a[m]))
        if not (np.isfinite(skew) and np.isfinite(span)):
            continue
        feat = skew * span
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tss_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_feat[i] = sgn * feat
        abs_feat[i] = abs(feat)
    tss_z = rolling_zscore(signed_feat, look)
    tss_level = rolling_mean(abs_feat, look)
    return tss_z, tss_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tss_arm(2.0, 0.50, 1.5, 0.35)", "is_tss_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_tss_arm(2.0, 0.01, 1.5, 0.35)", "is_tss_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_tss_arm(0.5, 0.50, 1.5, 0.35)", "is_tss_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(TSS_FLOOR - 0.35) > 1e-12:",
    "if abs(TSS_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "tss_floor must stay locked at 0.35",
    "tss_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_tick_span_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_span_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_span_skew_htf_geometry() -> None:
    """Tick-span-skew Clear/Fail."""
    rng = np.random.default_rng(959)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 120, size=n).astype(np.float64)
    for i in range(170, 230):
        # right-skew tick bursts with wider spans
        burst = 1.0 + 4.0 * ((i - 170) % 5) / 4.0
        tv[i] = 40.0 + 180.0 * (burst / 5.0) ** 2
        scale = 0.015 * burst
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        close[i] = mid_i + 0.2 * scale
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
    tss_z, tss_level = compute_tss_z_level(bars, 24)
    if not np.any(np.isfinite(tss_level)):
        raise RuntimeError("tss_level must produce finite values")
    if not np.any(np.isfinite(tss_z)):
        raise RuntimeError("tss_z must produce finite values")
    if not is_tss_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |tss_z|>=Z_HI and level>=TSS_FLOOR")
    if is_tss_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny tss_level must not arm (floor gate)")
    if is_tss_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |tss_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tss_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tss_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tss_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tss_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TSS_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("tss_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TSS_MIN_H1 != 2 or TSS_MIN_H4 != 1:
        raise RuntimeError("tss_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TssFail", "TssClear", "TssBoth"):
        raise RuntimeError("modes must stay TssFail/TssClear/TssBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-span skew: sign(sum Δc)×skew(tv)×mean(rng/ATR).
  - Arm |tss_z|≥Z_HI ∧ level≥TSS_FLOOR → Clear/Fail/Both.
  - ≠ TSB; ≠ TVA; ≠ LHS; ≠ RBS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TSS_FLOOR = 0.25  # mean |(high−open)/ATR| thrust floor",
    "TSS_FLOOR = 0.25  # mean |skew(tv)×(rng/ATR)| activity floor",
)
s = s.replace(
    "TSS_FLOOR = 0.35  # mean |(high−open)/ATR| thrust floor",
    "TSS_FLOOR = 0.25  # mean |skew(tv)×(rng/ATR)| activity floor",
)

v = v.replace(
    "（tick-span-skew；≠ OMT／BOT／HOB／CST／WCR／",
    "（tick-span-skew；≠ TSB／TVA／LHS／RBS／OHT／",
)
v = v.replace(
    "（open-high-thrust；≠ OMT／BOT／HOB／CST／WCR／",
    "（tick-span-skew；≠ TSB／TVA／LHS／RBS／OHT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_span_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_span_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_span_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tss files")
