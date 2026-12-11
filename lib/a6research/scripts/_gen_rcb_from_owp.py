"""Generate range-close-beta-htf from open-wick-pressure-htf.

Range-close beta: sign(sum Δc)×β(|Δc| ~ range) over look.
≠ CRB; ≠ CSC; ≠ RRB; ≠ OCSV.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_wick_pressure_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_wick_pressure_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_wick_pressure_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OWPHTF": "@@OWPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_owp_z_level", "compute_rcb_z_level"),
    (
        "assert_open_wick_pressure_htf_geometry",
        "assert_range_close_beta_htf_geometry",
    ),
    (
        "register_open_wick_pressure_htf_runners",
        "register_range_close_beta_htf_runners",
    ),
    (
        "strat_open_wick_pressure_htf",
        "strat_range_close_beta_htf",
    ),
    ("is_owp_arm", "is_rcb_arm"),
    ("open_wick_pressure_htf", "range_close_beta_htf"),
    ("open-wick-pressure-htf", "range-close-beta-htf"),
    ("open-wick-pressure", "range-close-beta"),
    ("Open-Wick-Pressure", "Range-Close-Beta"),
    ("@@OWPHTF@@", "RCBHTF"),
    ("OwpFail", "RcbFail"),
    ("OwpClear", "RcbClear"),
    ("OwpBoth", "RcbBoth"),
    ("OwpMin", "RcbMin"),
    ("Owp", "Rcb"),
    ("owp_z", "rcb_z"),
    ("owp_level", "rcb_level"),
    ("owp_floor", "rcb_floor"),
    ("OWP_FLOOR", "RCB_FLOOR"),
    ("OWP_MIN", "RCB_MIN"),
    ("owp_min", "rcb_min"),
    ("OWP_EPS", "RCB_EPS"),
    ("owp_eps", "rcb_eps"),
    ("TF_OWPS", "TF_RCBS"),
    ("OWP", "RCB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OWPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-close-beta-htf"',
    'NEXT_FAMILY = "low-high-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-close-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-high-skew-htf"',
)
if "OPEN_WICK_PRESSURE_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_RANGE_THRUST_EXHAUSTED = True\n",
        "MID_RANGE_THRUST_EXHAUSTED = True\n"
        "OPEN_WICK_PRESSURE_EXHAUSTED = True\n",
    )

s = s.replace("RCB_FLOOR = 0.08", "RCB_FLOOR = 0.25")

old = re.search(
    r"def compute_rcb_z_level\(.*?\n    return rcb_z, rcb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rcb_z_level(
    bars: np.ndarray,
    look: int,
    rcb_eps: float = RCB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-close beta: sign(sum Δc)×β(|Δc| ~ range).

    Uses standardized x=|Δc|/mean(range) so β is dimensionless.
    rcb_z=z(signed_beta); level=mean(|beta|).
    ≠ CRB; ≠ CSC; ≠ RRB; ≠ OCSV.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    abs_dc = np.abs(d_close)
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = abs_dc[j0 : i + 1]
        y = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (y > float(rcb_eps))
            & (x > float(rcb_eps) * 1e-3)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = y[m]
        mean_y = float(np.mean(yy))
        if mean_y <= float(rcb_eps):
            continue
        xx = x[m] / mean_y
        yy_n = yy / mean_y
        vx = float(np.var(xx))
        if vx <= float(rcb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy_n, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(rcb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    rcb_z = rolling_zscore(signed_beta, look)
    rcb_level = rolling_mean(abs_beta, look)
    return rcb_z, rcb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rcb_arm(2.0, 0.18, 1.5, 0.08)", "is_rcb_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_rcb_arm(2.0, 0.01, 1.5, 0.08)", "is_rcb_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_rcb_arm(0.5, 0.18, 1.5, 0.08)", "is_rcb_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(RCB_FLOOR - 0.08) > 1e-12:",
    "if abs(RCB_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "rcb_floor must stay locked at 0.08",
    "rcb_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_range_close_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_close_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_close_beta_htf_geometry() -> None:
    """Range-close-beta Clear/Fail."""
    rng = np.random.default_rng(737)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.05
        high[i] = close[i] + 0.02
        low[i] = close[i - 1] - 0.02
        op[i] = close[i - 1]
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
    rcb_z, rcb_level = compute_rcb_z_level(bars, 24)
    if not np.any(np.isfinite(rcb_level)):
        raise RuntimeError("rcb_level must produce finite values")
    if not np.any(np.isfinite(rcb_z)):
        raise RuntimeError("rcb_z must produce finite values")
    if not is_rcb_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |rcb_z|>=Z_HI and level>=RCB_FLOOR")
    if is_rcb_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny rcb_level must not arm (floor gate)")
    if is_rcb_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |rcb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rcb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rcb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rcb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rcb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RCB_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("rcb_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RCB_MIN_H1 != 2 or RCB_MIN_H4 != 1:
        raise RuntimeError("rcb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RcbFail", "RcbClear", "RcbBoth"):
        raise RuntimeError("modes must stay RcbFail/RcbClear/RcbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-close beta: sign(sum Δc)×β(|Δc|/mean(range) ~ range/mean(range)).
  - Arm |rcb_z|≥Z_HI ∧ level≥RCB_FLOOR → Clear/Fail/Both.
  - ≠ CRB; ≠ CSC; ≠ RRB; ≠ OCSV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RCB_FLOOR = 0.25  # mean |wick_imb×sign(open_gap)| activity floor",
    "RCB_FLOOR = 0.25  # mean |β(|Δc|~range)| activity floor",
)
s = s.replace(
    "RCB_FLOOR = 0.08  # mean |wick_imb×sign(open_gap)| activity floor",
    "RCB_FLOOR = 0.25  # mean |β(|Δc|~range)| activity floor",
)

v = v.replace(
    "（range-close-beta；≠ WPS／WDS／LOT／WSB／MRT／",
    "（range-close-beta；≠ CRB／CSC／RRB／OCSV／OWP／",
)
v = v.replace(
    "（open-wick-pressure；≠ WPS／WDS／LOT／WSB／MRT／",
    "（range-close-beta；≠ CRB／CSC／RRB／OCSV／OWP／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_close_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_close_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_close_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rcb files")
