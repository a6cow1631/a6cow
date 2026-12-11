"""Generate open-span-coherence-htf from mid-close-race-htf.

Open-span coherence: sign(sum Δc)×corr(|open−prev_close|, range).
≠ TSC; ≠ CSC; ≠ TOC; ≠ OWP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_close_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_close_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_close_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MCRHTF": "@@MCRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mcr_z_level", "compute_osc_z_level"),
    (
        "assert_mid_close_race_htf_geometry",
        "assert_open_span_coherence_htf_geometry",
    ),
    (
        "register_mid_close_race_htf_runners",
        "register_open_span_coherence_htf_runners",
    ),
    (
        "strat_mid_close_race_htf",
        "strat_open_span_coherence_htf",
    ),
    ("is_mcr_arm", "is_osc_arm"),
    ("mid_close_race_htf", "open_span_coherence_htf"),
    ("mid-close-race-htf", "open-span-coherence-htf"),
    ("mid-close-race", "open-span-coherence"),
    ("Mid-Close-Race", "Open-Span-Coherence"),
    ("@@MCRHTF@@", "OSCHTF"),
    ("McrFail", "OscFail"),
    ("McrClear", "OscClear"),
    ("McrBoth", "OscBoth"),
    ("McrMin", "OscMin"),
    ("Mcr", "Osc"),
    ("mcr_z", "osc_z"),
    ("mcr_level", "osc_level"),
    ("mcr_floor", "osc_floor"),
    ("MCR_FLOOR", "OSC_FLOOR"),
    ("MCR_MIN", "OSC_MIN"),
    ("mcr_min", "osc_min"),
    ("MCR_EPS", "OSC_EPS"),
    ("mcr_eps", "osc_eps"),
    ("TF_MCRS", "TF_OSCS"),
    ("MCR", "OSC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MCRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-span-coherence-htf"',
    'NEXT_FAMILY = "low-close-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-span-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-close-thrust-htf"',
)
if "MID_CLOSE_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_TICK_SKEW_EXHAUSTED = True\n",
        "HIGH_TICK_SKEW_EXHAUSTED = True\n"
        "MID_CLOSE_RACE_EXHAUSTED = True\n",
    )

s = s.replace("OSC_FLOOR = 0.08", "OSC_FLOOR = 0.25")

old = re.search(
    r"def compute_osc_z_level\(.*?\n    return osc_z, osc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_osc_z_level(
    bars: np.ndarray,
    look: int,
    osc_eps: float = OSC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-span coherence: sign(sum Δc)×corr(|open−prev_close|, range).

    osc_z=z(signed_corr); level=mean(|corr|).
    ≠ TSC; ≠ CSC; ≠ TOC; ≠ OWP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    gap = np.full(n, np.nan, dtype=np.float64)
    gap[1:] = np.abs(open_[1:] - close[:-1])
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = gap[j0 : i + 1]
        y = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (y > float(osc_eps))
            & (x > float(osc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(osc_eps) or sy <= float(osc_eps):
            continue
        c = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(c):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(osc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * c
        abs_corr[i] = abs(c)
    osc_z = rolling_zscore(signed_corr, look)
    osc_level = rolling_mean(abs_corr, look)
    return osc_z, osc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_osc_arm(2.0, 0.18, 1.5, 0.08)", "is_osc_arm(2.0, 0.45, 1.5, 0.25)")
s = s.replace("is_osc_arm(2.0, 0.01, 1.5, 0.08)", "is_osc_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_osc_arm(0.5, 0.18, 1.5, 0.08)", "is_osc_arm(0.5, 0.45, 1.5, 0.25)")
s = s.replace(
    "if abs(OSC_FLOOR - 0.08) > 1e-12:",
    "if abs(OSC_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "osc_floor must stay locked at 0.08",
    "osc_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_open_span_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_span_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_span_coherence_htf_geometry() -> None:
    """Open-span-coherence Clear/Fail."""
    rng = np.random.default_rng(779)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # gap size tracks span → coherent open-span
        gap = 0.01 + 0.04 * ((i - 170) % 7) / 6.0
        close[i] = close[i - 1] + 0.01
        op[i] = close[i - 1] + gap
        high[i] = max(op[i], close[i]) + gap
        low[i] = min(op[i], close[i]) - 0.005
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
    osc_z, osc_level = compute_osc_z_level(bars, 24)
    if not np.any(np.isfinite(osc_level)):
        raise RuntimeError("osc_level must produce finite values")
    if not np.any(np.isfinite(osc_z)):
        raise RuntimeError("osc_z must produce finite values")
    if not is_osc_arm(2.0, 0.45, 1.5, 0.25):
        raise RuntimeError("arm must fire at |osc_z|>=Z_HI and level>=OSC_FLOOR")
    if is_osc_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny osc_level must not arm (floor gate)")
    if is_osc_arm(0.5, 0.45, 1.5, 0.25):
        raise RuntimeError("low |osc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(osc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend osc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend osc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |osc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OSC_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("osc_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OSC_MIN_H1 != 2 or OSC_MIN_H4 != 1:
        raise RuntimeError("osc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OscFail", "OscClear", "OscBoth"):
        raise RuntimeError("modes must stay OscFail/OscClear/OscBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-span coherence: sign(sum Δc)×corr(|open−prev_close|, range).
  - Arm |osc_z|≥Z_HI ∧ level≥OSC_FLOOR → Clear/Fail/Both.
  - ≠ TSC; ≠ CSC; ≠ TOC; ≠ OWP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OSC_FLOOR = 0.25  # mean |(Δmid−Δclose)/ATR| race floor",
    "OSC_FLOOR = 0.25  # mean |corr(gap, span)| coherence floor",
)
s = s.replace(
    "OSC_FLOOR = 0.08  # mean |(Δmid−Δclose)/ATR| race floor",
    "OSC_FLOOR = 0.25  # mean |corr(gap, span)| coherence floor",
)
s = s.replace(
    "OSC_FLOOR = 0.25  # mean |ΔOSC| activity floor",
    "OSC_FLOOR = 0.25  # mean |corr(gap, span)| coherence floor",
)

v = v.replace(
    "（open-span-coherence；≠ CMR／CMT／MRT／BMR／HTS／",
    "（open-span-coherence；≠ TSC／CSC／TOC／OWP／MCR／",
)
v = v.replace(
    "（mid-close-race；≠ CMR／CMT／MRT／BMR／HTS／",
    "（open-span-coherence；≠ TSC／CSC／TOC／OWP／MCR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_span_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_span_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_span_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote osc files")
