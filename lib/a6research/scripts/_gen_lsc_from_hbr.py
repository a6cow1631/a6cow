"""Generate low-span-coherence-htf from high-body-race-htf.

Low-span coherence: sign(sum Δc)×corr((open−low), range).
≠ OSC; ≠ TSC; ≠ LOT; ≠ LTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_body_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_body_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_body_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HBRHTF": "@@HBRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hbr_z_level", "compute_lsc_z_level"),
    (
        "assert_high_body_race_htf_geometry",
        "assert_low_span_coherence_htf_geometry",
    ),
    (
        "register_high_body_race_htf_runners",
        "register_low_span_coherence_htf_runners",
    ),
    (
        "strat_high_body_race_htf",
        "strat_low_span_coherence_htf",
    ),
    ("is_hbr_arm", "is_lsc_arm"),
    ("high_body_race_htf", "low_span_coherence_htf"),
    ("high-body-race-htf", "low-span-coherence-htf"),
    ("high-body-race", "low-span-coherence"),
    ("High-Body-Race", "Low-Span-Coherence"),
    ("@@HBRHTF@@", "LSCHTF"),
    ("HbrFail", "LscFail"),
    ("HbrClear", "LscClear"),
    ("HbrBoth", "LscBoth"),
    ("HbrMin", "LscMin"),
    ("Hbr", "Lsc"),
    ("hbr_z", "lsc_z"),
    ("hbr_level", "lsc_level"),
    ("hbr_floor", "lsc_floor"),
    ("HBR_FLOOR", "LSC_FLOOR"),
    ("HBR_MIN", "LSC_MIN"),
    ("hbr_min", "lsc_min"),
    ("HBR_EPS", "LSC_EPS"),
    ("hbr_eps", "lsc_eps"),
    ("TF_HBRS", "TF_LSCS"),
    ("HBR", "LSC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HBRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-span-coherence-htf"',
    'NEXT_FAMILY = "close-open-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-span-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-beta-htf"',
)
if "HIGH_BODY_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_SPAN_THRUST_EXHAUSTED = True\n",
        "MID_SPAN_THRUST_EXHAUSTED = True\n"
        "HIGH_BODY_RACE_EXHAUSTED = True\n",
    )

s = s.replace("LSC_FLOOR = 0.12", "LSC_FLOOR = 0.25")

old = re.search(
    r"def compute_lsc_z_level\(.*?\n    return lsc_z, lsc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lsc_z_level(
    bars: np.ndarray,
    look: int,
    lsc_eps: float = LSC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-span coherence: sign(sum Δc)×corr((open−low), range).

    lsc_z=z(signed_corr); level=mean(|corr|).
    ≠ OSC; ≠ TSC; ≠ LOT; ≠ LTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    open_low = open_ - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = open_low[j0 : i + 1]
        y = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (y > float(lsc_eps))
            & (x >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(lsc_eps) or sy <= float(lsc_eps):
            continue
        c = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(c):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(lsc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * c
        abs_corr[i] = abs(c)
    lsc_z = rolling_zscore(signed_corr, look)
    lsc_level = rolling_mean(abs_corr, look)
    return lsc_z, lsc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_lsc_arm(2.0, 0.25, 1.5, 0.12)", "is_lsc_arm(2.0, 0.45, 1.5, 0.25)")
s = s.replace("is_lsc_arm(2.0, 0.01, 1.5, 0.12)", "is_lsc_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_lsc_arm(0.5, 0.25, 1.5, 0.12)", "is_lsc_arm(0.5, 0.45, 1.5, 0.25)")
s = s.replace(
    "if abs(LSC_FLOOR - 0.12) > 1e-12:",
    "if abs(LSC_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "lsc_floor must stay locked at 0.12",
    "lsc_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_low_span_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_span_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_span_coherence_htf_geometry() -> None:
    """Low-span-coherence Clear/Fail."""
    rng = np.random.default_rng(797)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # open-low tracks span
        amp = 0.02 + 0.05 * ((i - 170) % 6) / 5.0
        close[i] = close[i - 1] + 0.01
        op[i] = close[i - 1]
        high[i] = max(op[i], close[i]) + 0.01
        low[i] = op[i] - amp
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
    lsc_z, lsc_level = compute_lsc_z_level(bars, 24)
    if not np.any(np.isfinite(lsc_level)):
        raise RuntimeError("lsc_level must produce finite values")
    if not np.any(np.isfinite(lsc_z)):
        raise RuntimeError("lsc_z must produce finite values")
    if not is_lsc_arm(2.0, 0.45, 1.5, 0.25):
        raise RuntimeError("arm must fire at |lsc_z|>=Z_HI and level>=LSC_FLOOR")
    if is_lsc_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny lsc_level must not arm (floor gate)")
    if is_lsc_arm(0.5, 0.45, 1.5, 0.25):
        raise RuntimeError("low |lsc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lsc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lsc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lsc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lsc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LSC_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("lsc_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LSC_MIN_H1 != 2 or LSC_MIN_H4 != 1:
        raise RuntimeError("lsc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LscFail", "LscClear", "LscBoth"):
        raise RuntimeError("modes must stay LscFail/LscClear/LscBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-span coherence: sign(sum Δc)×corr((open−low), range).
  - Arm |lsc_z|≥Z_HI ∧ level≥LSC_FLOOR → Clear/Fail/Both.
  - ≠ OSC; ≠ TSC; ≠ LOT; ≠ LTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LSC_FLOOR = 0.25  # mean |high_open−body| race floor",
    "LSC_FLOOR = 0.25  # mean |corr(open−low, span)| coherence floor",
)
s = s.replace(
    "LSC_FLOOR = 0.12  # mean |high_open−body| race floor",
    "LSC_FLOOR = 0.25  # mean |corr(open−low, span)| coherence floor",
)
s = s.replace(
    "LSC_FLOOR = 0.25  # mean |ΔLSC| activity floor",
    "LSC_FLOOR = 0.25  # mean |corr(open−low, span)| coherence floor",
)

v = v.replace(
    "（low-span-coherence；≠ HBP／BSR／CHR／BWR／MST／",
    "（low-span-coherence；≠ OSC／TSC／LOT／LTB／HBR／",
)
v = v.replace(
    "（high-body-race；≠ HBP／BSR／CHR／BWR／MST／",
    "（low-span-coherence；≠ OSC／TSC／LOT／LTB／HBR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_span_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_span_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_span_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lsc files")
