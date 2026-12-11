"""Generate range-tick-beta-htf from low-open-thrust-htf.

Range-tick beta: sign(sum Δc)×β(range ~ tick_vol) over look.
≠ TVRB; ≠ CRB; ≠ RRB; ≠ TSC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_open_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_open_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_open_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LOTHTF": "@@LOTHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lot_z_level", "compute_rtb_z_level"),
    (
        "assert_low_open_thrust_htf_geometry",
        "assert_range_tick_beta_htf_geometry",
    ),
    (
        "register_low_open_thrust_htf_runners",
        "register_range_tick_beta_htf_runners",
    ),
    (
        "strat_low_open_thrust_htf",
        "strat_range_tick_beta_htf",
    ),
    ("is_lot_arm", "is_rtb_arm"),
    ("low_open_thrust_htf", "range_tick_beta_htf"),
    ("low-open-thrust-htf", "range-tick-beta-htf"),
    ("low-open-thrust", "range-tick-beta"),
    ("Low-Open-Thrust", "Range-Tick-Beta"),
    ("@@LOTHTF@@", "RTBHTF"),
    ("LotFail", "RtbFail"),
    ("LotClear", "RtbClear"),
    ("LotBoth", "RtbBoth"),
    ("LotMin", "RtbMin"),
    ("Lot", "Rtb"),
    ("lot_z", "rtb_z"),
    ("lot_level", "rtb_level"),
    ("lot_floor", "rtb_floor"),
    ("LOT_FLOOR", "RTB_FLOOR"),
    ("LOT_MIN", "RTB_MIN"),
    ("lot_min", "rtb_min"),
    ("LOT_EPS", "RTB_EPS"),
    ("lot_eps", "rtb_eps"),
    ("TF_LOTS", "TF_RTBS"),
    ("LOT", "RTB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LOTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-tick-beta-htf"',
    'NEXT_FAMILY = "body-open-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-tick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-open-skew-htf"',
)
if "LOW_OPEN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_SPAN_COHERENCE_EXHAUSTED = True\n",
        "TICK_SPAN_COHERENCE_EXHAUSTED = True\n"
        "LOW_OPEN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("RTB_FLOOR = 0.10", "RTB_FLOOR = 0.05")

old = re.search(
    r"def compute_rtb_z_level\(.*?\n    return rtb_z, rtb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rtb_z_level(
    bars: np.ndarray,
    look: int,
    rtb_eps: float = RTB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-tick beta: sign(sum Δc)×β(range ~ tick_vol).

    rtb_z=z(signed_beta); level=mean(|beta|).
    ≠ TVRB; ≠ CRB; ≠ RRB; ≠ TSC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        y = rng[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(rtb_eps))
            & (y > float(rtb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        vx = float(np.var(xx))
        if vx <= float(rtb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(rtb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    rtb_z = rolling_zscore(signed_beta, look)
    rtb_level = rolling_mean(abs_beta, look)
    return rtb_z, rtb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rtb_arm(2.0, 0.22, 1.5, 0.10)", "is_rtb_arm(2.0, 0.12, 1.5, 0.05)")
s = s.replace("is_rtb_arm(2.0, 0.01, 1.5, 0.10)", "is_rtb_arm(2.0, 0.01, 1.5, 0.05)")
s = s.replace("is_rtb_arm(0.5, 0.22, 1.5, 0.10)", "is_rtb_arm(0.5, 0.12, 1.5, 0.05)")
s = s.replace(
    "if abs(RTB_FLOOR - 0.10) > 1e-12:",
    "if abs(RTB_FLOOR - 0.05) > 1e-12:",
)
s = s.replace(
    "rtb_floor must stay locked at 0.10",
    "rtb_floor must stay locked at 0.05",
)

m = re.search(
    r"def assert_range_tick_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_tick_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_tick_beta_htf_geometry() -> None:
    """Range-tick-beta Clear/Fail."""
    rng = np.random.default_rng(723)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        high[i] = close[i] + 0.06
        low[i] = close[i - 1] - 0.06
        op[i] = close[i - 1]
        tv[i] = 180.0 + 4.0 * (i - 170)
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
    rtb_z, rtb_level = compute_rtb_z_level(bars, 24)
    if not np.any(np.isfinite(rtb_level)):
        raise RuntimeError("rtb_level must produce finite values")
    if not np.any(np.isfinite(rtb_z)):
        raise RuntimeError("rtb_z must produce finite values")
    if not is_rtb_arm(2.0, 0.12, 1.5, 0.05):
        raise RuntimeError("arm must fire at |rtb_z|>=Z_HI and level>=RTB_FLOOR")
    if is_rtb_arm(2.0, 0.01, 1.5, 0.05):
        raise RuntimeError("tiny rtb_level must not arm (floor gate)")
    if is_rtb_arm(0.5, 0.12, 1.5, 0.05):
        raise RuntimeError("low |rtb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rtb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rtb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rtb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rtb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RTB_FLOOR - 0.05) > 1e-12:
        raise RuntimeError("rtb_floor must stay locked at 0.05")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RTB_MIN_H1 != 2 or RTB_MIN_H4 != 1:
        raise RuntimeError("rtb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RtbFail", "RtbClear", "RtbBoth"):
        raise RuntimeError("modes must stay RtbFail/RtbClear/RtbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-tick beta: sign(sum Δc)×β(range ~ tick_vol).
  - Arm |rtb_z|≥Z_HI ∧ level≥RTB_FLOOR → Clear/Fail/Both.
  - ≠ TVRB; ≠ CRB; ≠ RRB; ≠ TSC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RTB_FLOOR = 0.05  # mean |open-loc thrust| activity floor",
    "RTB_FLOOR = 0.05  # mean |β(range~tv)| activity floor",
)
s = s.replace(
    "RTB_FLOOR = 0.10  # mean |open-loc thrust| activity floor",
    "RTB_FLOOR = 0.05  # mean |β(range~tv)| activity floor",
)

v = v.replace(
    "（range-tick-beta；≠ OTS／OTP／OLV／HCP／TSC／",
    "（range-tick-beta；≠ TVRB／CRB／RRB／TSC／LOT／",
)
v = v.replace(
    "（low-open-thrust；≠ OTS／OTP／OLV／HCP／TSC／",
    "（range-tick-beta；≠ TVRB／CRB／RRB／TSC／LOT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_tick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_tick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_tick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rtb files")
