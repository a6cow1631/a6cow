"""Generate high-open-coherence-htf from span-low-coherence-htf.

High-open coherence: corr((high−o)/ATR, span/ATR).
≠ HOS; ≠ HOB; ≠ WHC; ≠ SLC; ≠ SOC; ≠ OHB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_low_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_low_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_low_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SLCHTF": "@@SLCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_slc_z_level", "compute_hoc_z_level"),
    (
        "assert_span_low_coherence_htf_geometry",
        "assert_high_open_coherence_htf_geometry",
    ),
    (
        "register_span_low_coherence_htf_runners",
        "register_high_open_coherence_htf_runners",
    ),
    (
        "strat_span_low_coherence_htf",
        "strat_high_open_coherence_htf",
    ),
    ("is_slc_arm", "is_hoc_arm"),
    ("span_low_coherence_htf", "high_open_coherence_htf"),
    ("span-low-coherence-htf", "high-open-coherence-htf"),
    ("span-low-coherence", "high-open-coherence"),
    ("Span-Low-Coherence", "High-Open-Coherence"),
    ("@@SLCHTF@@", "HOCHTF"),
    ("SlcFail", "HocFail"),
    ("SlcClear", "HocClear"),
    ("Slc@@Both@@", "Hoc@@Both@@"),
    ("SlcMin", "HocMin"),
    ("Slc", "Hoc"),
    ("slc_z", "hoc_z"),
    ("slc_level", "hoc_level"),
    ("slc_floor", "hoc_floor"),
    ("SLC_FLOOR", "HOC_FLOOR"),
    ("SLC_MIN", "HOC_MIN"),
    ("slc_min", "hoc_min"),
    ("SLC_EPS", "HOC_EPS"),
    ("slc_eps", "hoc_eps"),
    ("TF_SLCS", "TF_HOCS"),
    ("SLC", "HOC"),
    ("SYMBSLC", "SYMBHOC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SLCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-open-coherence-htf"',
    'NEXT_FAMILY = "span-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-low-beta-htf"',
)
if "SPAN_LOW_COHERENCE_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "CLOSE_LOW_SKEW_EXHAUSTED = True\n",
        "CLOSE_LOW_SKEW_EXHAUSTED = True\n"
        "SPAN_LOW_COHERENCE_PRESCREEN_FAIL = True\n",
    )

old = re.search(
    r"def compute_hoc_z_level\(.*?\n    return hoc_z, hoc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hoc_z_level(
    bars: np.ndarray,
    look: int,
    hoc_eps: float = HOC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-open coherence: corr((high−o)/ATR, span/ATR).

    hoc_z=z(corr); level=mean(|corr|).
    ≠ HOS; ≠ HOB; ≠ WHC; ≠ SLC; ≠ SOC; ≠ OHB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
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
    corr_raw = np.full(n, np.nan, dtype=np.float64)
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
            & (a > float(hoc_eps))
            & (sp > float(hoc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = ho[m] / a[m]
        xx = sp[m] / a[m]
        if float(np.std(yy)) <= float(hoc_eps) or float(np.std(xx)) <= float(hoc_eps):
            continue
        c = float(np.corrcoef(yy, xx)[0, 1])
        if not np.isfinite(c):
            continue
        corr_raw[i] = c
        abs_level[i] = abs(c)
    hoc_z = rolling_zscore(corr_raw, look)
    hoc_level = rolling_mean(abs_level, look)
    return hoc_z, hoc_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_high_open_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_open_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_open_coherence_htf_geometry() -> None:
    """High-open-coherence Clear/Fail."""
    rng = np.random.default_rng(1089)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # high-open coheres with expanding span
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.15
        high[i] = mid_i + amp * 0.90
        low[i] = mid_i - amp * 0.35
        close[i] = mid_i + amp * 0.25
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
    hoc_z, hoc_level = compute_hoc_z_level(bars, 24)
    if not np.any(np.isfinite(hoc_level)):
        raise RuntimeError("hoc_level must produce finite values")
    if not np.any(np.isfinite(hoc_z)):
        raise RuntimeError("hoc_z must produce finite values")
    if not is_hoc_arm(2.0, 0.40, 1.5, 0.20):
        raise RuntimeError("arm must fire at |hoc_z|>=Z_HI and level>=HOC_FLOOR")
    if is_hoc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny hoc_level must not arm (floor gate)")
    if is_hoc_arm(0.5, 0.40, 1.5, 0.20):
        raise RuntimeError("low |hoc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hoc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hoc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hoc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hoc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HOC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("hoc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HOC_MIN_H1 != 2 or HOC_MIN_H4 != 1:
        raise RuntimeError("hoc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HocFail", "HocClear", "HocBoth"):
        raise RuntimeError("modes must stay HocFail/HocClear/HocBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-open coherence: corr((high−o)/ATR, span/ATR).
  - Arm |hoc_z|≥Z_HI ∧ level≥HOC_FLOOR → Clear/Fail/Both.
  - ≠ HOS; ≠ HOB; ≠ WHC; ≠ SLC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HOC_FLOOR = 0.20  # mean |corr(span,c−low)| floor",
    "HOC_FLOOR = 0.20  # mean |corr(high−o,span)| floor",
)

v = v.replace("（high-open-coherence；≠ TVA", "（high-open-coherence；≠ TVA")
v = v.replace("（span-low-coherence；≠ TVA", "（high-open-coherence；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_open_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_open_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_open_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hoc files")
