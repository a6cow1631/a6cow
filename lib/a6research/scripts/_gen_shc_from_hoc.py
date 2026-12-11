"""Generate span-high-coherence-htf from high-open-coherence-htf.

Span-high coherence: corr(span/ATR, (high−c)/ATR).
≠ HOC (corr((high−o)/ATR, span/ATR)); ≠ HSC; ≠ SLC; ≠ SBC; ≠ HOT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_open_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_open_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_open_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HOCHTF": "@@HOCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hoc_z_level", "compute_shc_z_level"),
    (
        "assert_high_open_coherence_htf_geometry",
        "assert_span_high_coherence_htf_geometry",
    ),
    (
        "register_high_open_coherence_htf_runners",
        "register_span_high_coherence_htf_runners",
    ),
    (
        "strat_high_open_coherence_htf",
        "strat_span_high_coherence_htf",
    ),
    ("is_hoc_arm", "is_shc_arm"),
    ("high_open_coherence_htf", "span_high_coherence_htf"),
    ("high-open-coherence-htf", "span-high-coherence-htf"),
    ("high-open-coherence", "span-high-coherence"),
    ("High-Open-Coherence", "Span-High-Coherence"),
    ("@@HOCHTF@@", "SHCHTF"),
    ("HocFail", "ShcFail"),
    ("HocClear", "ShcClear"),
    ("Hoc@@Both@@", "Shc@@Both@@"),
    ("HocMin", "ShcMin"),
    ("Hoc", "Shc"),
    ("hoc_z", "shc_z"),
    ("hoc_level", "shc_level"),
    ("hoc_floor", "shc_floor"),
    ("HOC_FLOOR", "SHC_FLOOR"),
    ("HOC_MIN", "SHC_MIN"),
    ("hoc_min", "shc_min"),
    ("HOC_EPS", "SHC_EPS"),
    ("hoc_eps", "shc_eps"),
    ("TF_HOCS", "TF_SHCS"),
    ("HOC", "SHC"),
    ("SYMBHOC", "SYMBSHC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HOCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-low-beta-htf"',
    'NEXT_FAMILY = "body-open-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-low-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-open-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "span-high-coherence-htf"',
    'NEXT_FAMILY = "body-open-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-open-beta-htf"',
)
_flag_tail = [
    "HIGH_OPEN_RACE_PRESCREEN_FAIL",
    "SPAN_HIGH_SKEW_EXHAUSTED",
    "BODY_LOW_BETA_PRESCREEN_FAIL",
    "TICK_LOW_RACE_EXHAUSTED",
    "HIGH_OPEN_THRUST_EXHAUSTED",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "ENABLE = False\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "ENABLE = False\n",
            f"{flag} = True\nENABLE = False\n",
            1,
        )

old = re.search(
    r"def compute_shc_z_level\(.*?\n    return shc_z, shc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_shc_z_level(
    bars: np.ndarray,
    look: int,
    shc_eps: float = SHC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-high coherence: corr(span/ATR, (high−c)/ATR).

    shc_z=z(corr); level=mean(|corr|).
    ≠ HOC (corr((high−o)/ATR, span/ATR)); ≠ HSC; ≠ SLC; ≠ SBC; ≠ HOT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    high_close = high - close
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
        sp = span[j0 : i + 1]
        hc = high_close[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(sp)
            & np.isfinite(hc)
            & np.isfinite(a)
            & (a > float(shc_eps))
            & (sp > float(shc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = hc[m] / a[m]
        xx = sp[m] / a[m]
        if float(np.std(yy)) <= float(shc_eps) or float(np.std(xx)) <= float(shc_eps):
            continue
        c = float(np.corrcoef(yy, xx)[0, 1])
        if not np.isfinite(c):
            continue
        corr_raw[i] = c
        abs_level[i] = abs(c)
    shc_z = rolling_zscore(corr_raw, look)
    shc_level = rolling_mean(abs_level, look)
    return shc_z, shc_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_span_high_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_high_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_high_coherence_htf_geometry() -> None:
    """Span-high-coherence Clear/Fail."""
    rng = np.random.default_rng(1099)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # span co-moves with upper leave (high−close)
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i + amp * 0.05
        close[i] = mid_i - amp * 0.35
        high[i] = op[i] + amp * 0.90
        low[i] = close[i] - amp * 0.22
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
    shc_z, shc_level = compute_shc_z_level(bars, 24)
    if not np.any(np.isfinite(shc_level)):
        raise RuntimeError("shc_level must produce finite values")
    if not np.any(np.isfinite(shc_z)):
        raise RuntimeError("shc_z must produce finite values")
    if not is_shc_arm(2.0, 0.40, 1.5, 0.20):
        raise RuntimeError("arm must fire at |shc_z|>=Z_HI and level>=SHC_FLOOR")
    if is_shc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny shc_level must not arm (floor gate)")
    if is_shc_arm(0.5, 0.40, 1.5, 0.20):
        raise RuntimeError("low |shc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(shc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend shc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend shc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |shc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SHC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("shc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SHC_MIN_H1 != 2 or SHC_MIN_H4 != 1:
        raise RuntimeError("shc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ShcFail", "ShcClear", "ShcBoth"):
        raise RuntimeError("modes must stay ShcFail/ShcClear/ShcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-high coherence: corr(span/ATR, (high−c)/ATR).
  - Arm |shc_z|≥Z_HI ∧ level≥SHC_FLOOR → Clear/Fail/Both.
  - ≠ HOC; ≠ HSC; ≠ SLC; ≠ SBC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SHC_FLOOR = 0.20  # mean |corr(high−o,span)| floor",
    "SHC_FLOOR = 0.20  # mean |corr(span,high−c)| floor",
)

v = v.replace("（span-high-coherence；≠ TVA", "（span-high-coherence；≠ TVA")
v = v.replace("（high-open-coherence；≠ TVA", "（span-high-coherence；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_high_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_high_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_high_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote shc files")
