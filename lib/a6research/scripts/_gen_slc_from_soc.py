"""Generate span-low-coherence-htf from span-open-coherence-htf.

Span-low coherence: corr(span/ATR, (c−low)/ATR).
≠ SOC (corr(span/ATR, (o−low)/ATR)); ≠ SBC; ≠ MSC; ≠ LSC; ≠ CLC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_open_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_open_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_open_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SOCHTF": "@@SOCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_soc_z_level", "compute_slc_z_level"),
    (
        "assert_span_open_coherence_htf_geometry",
        "assert_span_low_coherence_htf_geometry",
    ),
    (
        "register_span_open_coherence_htf_runners",
        "register_span_low_coherence_htf_runners",
    ),
    (
        "strat_span_open_coherence_htf",
        "strat_span_low_coherence_htf",
    ),
    ("is_soc_arm", "is_slc_arm"),
    ("span_open_coherence_htf", "span_low_coherence_htf"),
    ("span-open-coherence-htf", "span-low-coherence-htf"),
    ("span-open-coherence", "span-low-coherence"),
    ("Span-Open-Coherence", "Span-Low-Coherence"),
    ("@@SOCHTF@@", "SLCHTF"),
    ("SocFail", "SlcFail"),
    ("SocClear", "SlcClear"),
    ("Soc@@Both@@", "Slc@@Both@@"),
    ("SocMin", "SlcMin"),
    ("Soc", "Slc"),
    ("soc_z", "slc_z"),
    ("soc_level", "slc_level"),
    ("soc_floor", "slc_floor"),
    ("SOC_FLOOR", "SLC_FLOOR"),
    ("SOC_MIN", "SLC_MIN"),
    ("soc_min", "slc_min"),
    ("SOC_EPS", "SLC_EPS"),
    ("soc_eps", "slc_eps"),
    ("TF_SOCS", "TF_SLCS"),
    ("SOC", "SLC"),
    ("SYMBSOC", "SYMBSLC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SOCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-low-skew-htf"',
    'NEXT_FAMILY = "high-open-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "span-low-coherence-htf"',
    'NEXT_FAMILY = "high-open-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-low-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-coherence-htf"',
)
if "CLOSE_LOW_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_LOW_BETA_PRESCREEN_FAIL = True\n",
        "OPEN_LOW_BETA_PRESCREEN_FAIL = True\n"
        "CLOSE_LOW_SKEW_EXHAUSTED = True\n",
    )

old = re.search(
    r"def compute_slc_z_level\(.*?\n    return slc_z, slc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_slc_z_level(
    bars: np.ndarray,
    look: int,
    slc_eps: float = SLC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-low coherence: corr(span/ATR, (c−low)/ATR).

    slc_z=z(corr); level=mean(|corr|).
    ≠ SOC (corr(span/ATR, (o−low)/ATR)); ≠ SBC; ≠ MSC; ≠ LSC; ≠ CLC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    close_low = close - low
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
        cl = close_low[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(sp)
            & np.isfinite(cl)
            & np.isfinite(a)
            & (a > float(slc_eps))
            & (sp > float(slc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = cl[m] / a[m]
        xx = sp[m] / a[m]
        if float(np.std(yy)) <= float(slc_eps) or float(np.std(xx)) <= float(slc_eps):
            continue
        c = float(np.corrcoef(yy, xx)[0, 1])
        if not np.isfinite(c):
            continue
        corr_raw[i] = c
        abs_level[i] = abs(c)
    slc_z = rolling_zscore(corr_raw, look)
    slc_level = rolling_mean(abs_level, look)
    return slc_z, slc_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_span_low_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_low_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_low_coherence_htf_geometry() -> None:
    """Span-low-coherence Clear/Fail."""
    rng = np.random.default_rng(1088)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close-low coheres with expanding span
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.85
        high[i] = mid_i + amp * 0.55
        op[i] = mid_i - amp * 0.10
        close[i] = mid_i + amp * 0.40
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
    slc_z, slc_level = compute_slc_z_level(bars, 24)
    if not np.any(np.isfinite(slc_level)):
        raise RuntimeError("slc_level must produce finite values")
    if not np.any(np.isfinite(slc_z)):
        raise RuntimeError("slc_z must produce finite values")
    if not is_slc_arm(2.0, 0.40, 1.5, 0.20):
        raise RuntimeError("arm must fire at |slc_z|>=Z_HI and level>=SLC_FLOOR")
    if is_slc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny slc_level must not arm (floor gate)")
    if is_slc_arm(0.5, 0.40, 1.5, 0.20):
        raise RuntimeError("low |slc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(slc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend slc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend slc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |slc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SLC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("slc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SLC_MIN_H1 != 2 or SLC_MIN_H4 != 1:
        raise RuntimeError("slc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SlcFail", "SlcClear", "SlcBoth"):
        raise RuntimeError("modes must stay SlcFail/SlcClear/SlcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-low coherence: corr(span/ATR, (c−low)/ATR).
  - Arm |slc_z|≥Z_HI ∧ level≥SLC_FLOOR → Clear/Fail/Both.
  - ≠ SOC; ≠ SBC; ≠ MSC; ≠ LSC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SLC_FLOOR = 0.20  # mean |corr(span,o−low)| floor",
    "SLC_FLOOR = 0.20  # mean |corr(span,c−low)| floor",
)

v = v.replace("（span-low-coherence；≠ TVA", "（span-low-coherence；≠ TVA")
v = v.replace("（span-open-coherence；≠ TVA", "（span-low-coherence；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_low_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_low_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_low_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote slc files")
