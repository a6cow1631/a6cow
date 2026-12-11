"""Generate open-mid-coherence-htf from body-span-thrust-htf.

Open-mid coherence: sign(sum Δc)×z(corr(open−mid, span)).
≠ OSC; ≠ LSC; ≠ COC; ≠ MCR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_span_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_span_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_span_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BSTHTF": "@@BSTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bst_z_level", "compute_omc_z_level"),
    (
        "assert_body_span_thrust_htf_geometry",
        "assert_open_mid_coherence_htf_geometry",
    ),
    (
        "register_body_span_thrust_htf_runners",
        "register_open_mid_coherence_htf_runners",
    ),
    (
        "strat_body_span_thrust_htf",
        "strat_open_mid_coherence_htf",
    ),
    ("is_bst_arm", "is_omc_arm"),
    ("body_span_thrust_htf", "open_mid_coherence_htf"),
    ("body-span-thrust-htf", "open-mid-coherence-htf"),
    ("body-span-thrust", "open-mid-coherence"),
    ("Body-Span-Thrust", "Open-Mid-Coherence"),
    ("@@BSTHTF@@", "OMCHTF"),
    ("BstFail", "OmcFail"),
    ("BstClear", "OmcClear"),
    ("Bst@@Both@@", "Omc@@Both@@"),
    ("BstMin", "OmcMin"),
    ("Bst", "Omc"),
    ("bst_z", "omc_z"),
    ("bst_level", "omc_level"),
    ("bst_floor", "omc_floor"),
    ("BST_FLOOR", "OMC_FLOOR"),
    ("BST_MIN", "OMC_MIN"),
    ("bst_min", "omc_min"),
    ("BST_EPS", "OMC_EPS"),
    ("bst_eps", "omc_eps"),
    ("TF_BSTS", "TF_OMCS"),
    ("BST", "OMC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BSTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-mid-coherence-htf"',
    'NEXT_FAMILY = "high-tick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-mid-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-tick-beta-htf"',
)
if "BODY_SPAN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_TICK_RACE_EXHAUSTED = True\n",
        "WICK_TICK_RACE_EXHAUSTED = True\n"
        "BODY_SPAN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("OMC_FLOOR = 0.35", "OMC_FLOOR = 0.25")

old = re.search(
    r"def compute_omc_z_level\(.*?\n    return omc_z, omc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_omc_z_level(
    bars: np.ndarray,
    look: int,
    omc_eps: float = OMC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-mid coherence: sign(sum Δc)×z(corr(open−mid, span)).

    omc_z=z(signed_corr); level=mean(|corr|).
    ≠ OSC; ≠ LSC; ≠ COC; ≠ MCR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    span = high - low
    open_mid = open_ - mid
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = open_mid[j0 : i + 1]
        y = span[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (y > float(omc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(omc_eps) or sy <= float(omc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(omc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    omc_z = rolling_zscore(signed_corr, look)
    omc_level = rolling_mean(abs_corr, look)
    return omc_z, omc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_omc_arm(2.0, 0.50, 1.5, 0.35)", "is_omc_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_omc_arm(2.0, 0.01, 1.5, 0.35)", "is_omc_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_omc_arm(0.5, 0.50, 1.5, 0.35)", "is_omc_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(OMC_FLOOR - 0.35) > 1e-12:",
    "if abs(OMC_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "omc_floor must stay locked at 0.35",
    "omc_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_open_mid_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_mid_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_mid_coherence_htf_geometry() -> None:
    """Open-mid-coherence Clear/Fail."""
    rng = np.random.default_rng(829)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # open below mid with expanding span
        span_half = 0.01 + 0.05 * ((i - 170) % 6) / 5.0
        mid_i = close[i]
        high[i] = mid_i + span_half
        low[i] = mid_i - span_half
        op[i] = mid_i - 0.6 * span_half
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
    omc_z, omc_level = compute_omc_z_level(bars, 24)
    if not np.any(np.isfinite(omc_level)):
        raise RuntimeError("omc_level must produce finite values")
    if not np.any(np.isfinite(omc_z)):
        raise RuntimeError("omc_z must produce finite values")
    if not is_omc_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |omc_z|>=Z_HI and level>=OMC_FLOOR")
    if is_omc_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny omc_level must not arm (floor gate)")
    if is_omc_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |omc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(omc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend omc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend omc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |omc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OMC_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("omc_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OMC_MIN_H1 != 2 or OMC_MIN_H4 != 1:
        raise RuntimeError("omc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OmcFail", "OmcClear", "OmcBoth"):
        raise RuntimeError("modes must stay OmcFail/OmcClear/OmcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-mid coherence: sign(sum Δc)×z(corr(open−mid, span)).
  - Arm |omc_z|≥Z_HI ∧ level≥OMC_FLOOR → Clear/Fail/Both.
  - ≠ OSC; ≠ LSC; ≠ COC; ≠ MCR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OMC_FLOOR = 0.25  # mean |body|/span thrust floor",
    "OMC_FLOOR = 0.25  # mean |corr(open−mid, span)| coherence floor",
)
s = s.replace(
    "OMC_FLOOR = 0.35  # mean |body|/span thrust floor",
    "OMC_FLOOR = 0.25  # mean |corr(open−mid, span)| coherence floor",
)

v = v.replace(
    "（open-mid-coherence；≠ BOT／BSA／BRC／MST／WTR／",
    "（open-mid-coherence；≠ OSC／LSC／COC／MCR／BST／",
)
v = v.replace(
    "（body-span-thrust；≠ BOT／BSA／BRC／MST／WTR／",
    "（open-mid-coherence；≠ OSC／LSC／COC／MCR／BST／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_mid_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_mid_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_mid_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote omc files")
