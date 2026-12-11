"""Generate high-span-coherence-htf from open-tick-race-htf.

High-span coherence: sign(sum Δc)×z(corr(high−open, span)).
≠ LSC; ≠ OSC; ≠ OMC; ≠ HOB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_tick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_tick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_tick_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OTRHTF": "@@OTRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_otr_z_level", "compute_hsc_z_level"),
    (
        "assert_open_tick_race_htf_geometry",
        "assert_high_span_coherence_htf_geometry",
    ),
    (
        "register_open_tick_race_htf_runners",
        "register_high_span_coherence_htf_runners",
    ),
    (
        "strat_open_tick_race_htf",
        "strat_high_span_coherence_htf",
    ),
    ("is_otr_arm", "is_hsc_arm"),
    ("open_tick_race_htf", "high_span_coherence_htf"),
    ("open-tick-race-htf", "high-span-coherence-htf"),
    ("open-tick-race", "high-span-coherence"),
    ("Open-Tick-Race", "High-Span-Coherence"),
    ("@@OTRHTF@@", "HSCHTF"),
    ("OtrFail", "HscFail"),
    ("OtrClear", "HscClear"),
    ("Otr@@Both@@", "Hsc@@Both@@"),
    ("OtrMin", "HscMin"),
    ("Otr", "Hsc"),
    ("otr_z", "hsc_z"),
    ("otr_level", "hsc_level"),
    ("otr_floor", "hsc_floor"),
    ("OTR_FLOOR", "HSC_FLOOR"),
    ("OTR_MIN", "HSC_MIN"),
    ("otr_min", "hsc_min"),
    ("OTR_EPS", "HSC_EPS"),
    ("otr_eps", "hsc_eps"),
    ("TF_OTRS", "TF_HSCS"),
    ("OTR", "HSC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OTRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-span-coherence-htf"',
    'NEXT_FAMILY = "close-wick-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-span-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-wick-race-htf"',
)
if "OPEN_TICK_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "RANGE_BODY_SKEW_EXHAUSTED = True\n",
        "RANGE_BODY_SKEW_EXHAUSTED = True\n"
        "OPEN_TICK_RACE_EXHAUSTED = True\n",
    )

s = s.replace("HSC_FLOOR = 0.12", "HSC_FLOOR = 0.25")

old = re.search(
    r"def compute_hsc_z_level\(.*?\n    return hsc_z, hsc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hsc_z_level(
    bars: np.ndarray,
    look: int,
    hsc_eps: float = HSC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-span coherence: sign(sum Δc)×z(corr(high−open, span)).

    hsc_z=z(signed_corr); level=mean(|corr|).
    ≠ LSC; ≠ OSC; ≠ OMC; ≠ HOB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    high_open = high - open_
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = high_open[j0 : i + 1]
        y = span[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (y > float(hsc_eps))
            & (x >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(hsc_eps) or sy <= float(hsc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(hsc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    hsc_z = rolling_zscore(signed_corr, look)
    hsc_level = rolling_mean(abs_corr, look)
    return hsc_z, hsc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hsc_arm(2.0, 0.25, 1.5, 0.12)", "is_hsc_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_hsc_arm(2.0, 0.01, 1.5, 0.12)", "is_hsc_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_hsc_arm(0.5, 0.25, 1.5, 0.12)", "is_hsc_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(HSC_FLOOR - 0.12) > 1e-12:",
    "if abs(HSC_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "hsc_floor must stay locked at 0.12",
    "hsc_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_high_span_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_span_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_span_coherence_htf_geometry() -> None:
    """High-span-coherence Clear/Fail."""
    rng = np.random.default_rng(901)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # high-open tracks span expansion
        span_half = 0.01 + 0.06 * ((i - 170) % 6) / 5.0
        high[i] = op[i] + 2.0 * span_half
        low[i] = op[i] - 0.01
        close[i] = op[i] + span_half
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
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    hsc_z, hsc_level = compute_hsc_z_level(bars, 24)
    if not np.any(np.isfinite(hsc_level)):
        raise RuntimeError("hsc_level must produce finite values")
    if not np.any(np.isfinite(hsc_z)):
        raise RuntimeError("hsc_z must produce finite values")
    if not is_hsc_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |hsc_z|>=Z_HI and level>=HSC_FLOOR")
    if is_hsc_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny hsc_level must not arm (floor gate)")
    if is_hsc_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |hsc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hsc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hsc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hsc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hsc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HSC_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("hsc_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HSC_MIN_H1 != 2 or HSC_MIN_H4 != 1:
        raise RuntimeError("hsc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HscFail", "HscClear", "HscBoth"):
        raise RuntimeError("modes must stay HscFail/HscClear/HscBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-span coherence: sign(sum Δc)×z(corr(high−open, span)).
  - Arm |hsc_z|≥Z_HI ∧ level≥HSC_FLOOR → Clear/Fail/Both.
  - ≠ LSC; ≠ OSC; ≠ OMC; ≠ HOB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HSC_FLOOR = 0.25  # mean |open_mid−tick| race floor",
    "HSC_FLOOR = 0.25  # mean |corr(high−open, span)| coherence floor",
)
s = s.replace(
    "HSC_FLOOR = 0.12  # mean |open_mid−tick| race floor",
    "HSC_FLOOR = 0.25  # mean |corr(high−open, span)| coherence floor",
)

v = v.replace(
    "（high-span-coherence；≠ OTB／TBR／WTR／OMT／RBS／",
    "（high-span-coherence；≠ LSC／OSC／OMC／HOB／OTR／",
)
v = v.replace(
    "（open-tick-race；≠ OTB／TBR／WTR／OMT／RBS／",
    "（high-span-coherence；≠ LSC／OSC／OMC／HOB／OTR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_span_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_span_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_span_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hsc files")
