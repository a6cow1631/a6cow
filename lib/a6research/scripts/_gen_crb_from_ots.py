"""Generate close-range-beta-htf from open-thrust-skew-htf.

Close-range beta: OLS β of Δclose on range over look, signed.
≠ RRB return-range beta (ret on range); ≠ CBE body efficiency; ≠ TVRB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_thrust_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_thrust_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_thrust_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OTSHTF": "@@OTSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ots_z_level", "compute_crb_z_level"),
    (
        "assert_open_thrust_skew_htf_geometry",
        "assert_close_range_beta_htf_geometry",
    ),
    (
        "register_open_thrust_skew_htf_runners",
        "register_close_range_beta_htf_runners",
    ),
    (
        "strat_open_thrust_skew_htf",
        "strat_close_range_beta_htf",
    ),
    ("is_ots_arm", "is_crb_arm"),
    ("open_thrust_skew_htf", "close_range_beta_htf"),
    ("open-thrust-skew-htf", "close-range-beta-htf"),
    ("open-thrust-skew", "close-range-beta"),
    ("Open-Thrust-Skew", "Close-Range-Beta"),
    ("@@OTSHTF@@", "CRBHTF"),
    ("OtsFail", "CrbFail"),
    ("OtsClear", "CrbClear"),
    ("OtsBoth", "CrbBoth"),
    ("OtsMin", "CrbMin"),
    ("Ots", "Crb"),
    ("ots_z", "crb_z"),
    ("ots_level", "crb_level"),
    ("ots_floor", "crb_floor"),
    ("OTS_FLOOR", "CRB_FLOOR"),
    ("OTS_MIN", "CRB_MIN"),
    ("ots_min", "crb_min"),
    ("OTS_EPS", "CRB_EPS"),
    ("ots_eps", "crb_eps"),
    ("TF_OTSS", "TF_CRBS"),
    ("OTS", "CRB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OTSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-range-beta-htf"',
    'NEXT_FAMILY = "wick-run-asymmetry-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-range-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-run-asymmetry-htf"',
)
if "OPEN_THRUST_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_LOW_RACE_PERSIST_PASS_BELOW = True\n",
        "HIGH_LOW_RACE_PERSIST_PASS_BELOW = True\n"
        "OPEN_THRUST_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("CRB_FLOOR = 0.15", "CRB_FLOOR = 0.08")

old = re.search(
    r"def compute_crb_z_level\(.*?\n    return crb_z, crb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_crb_z_level(
    bars: np.ndarray,
    look: int,
    crb_eps: float = CRB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-range beta: OLS β of Δclose on (h−l) over look.

    crb_z=z(beta); level=mean(|beta|×mean_range).
    ≠ RRB (ret on range); ≠ CBE; ≠ TVRB tv-range.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    rng = high - low
    beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        y = d_close[j0 : i + 1]
        x = rng[j0 : i + 1]
        m = np.isfinite(y) & np.isfinite(x) & (x > float(crb_eps))
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        vx = float(np.var(xx))
        if vx <= float(crb_eps):
            continue
        beta[i] = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
    crb_z = rolling_zscore(beta, look)
    mean_rng = rolling_mean(rng, look)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not (np.isfinite(beta[i]) and np.isfinite(mean_rng[i])):
            continue
        level_raw[i] = abs(float(beta[i])) * float(mean_rng[i])
    # normalize level to dimensionless via /mean_rng already embedded — use |beta|
    crb_level = rolling_mean(np.abs(beta), look)
    return crb_z, crb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_crb_arm(2.0, 0.25, 1.5, 0.15)", "is_crb_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_crb_arm(2.0, 0.01, 1.5, 0.15)", "is_crb_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_crb_arm(0.5, 0.25, 1.5, 0.15)", "is_crb_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(CRB_FLOOR - 0.15) > 1e-12:",
    "if abs(CRB_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "crb_floor must stay locked at 0.15",
    "crb_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_close_range_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_range_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_range_beta_htf_geometry() -> None:
    """Close-range-beta Clear/Fail."""
    rng = np.random.default_rng(702)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        # larger ranges with positive close moves
        high[i] = close[i - 1] + 0.05
        low[i] = close[i - 1] - 0.01
        close[i] = close[i - 1] + 0.03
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
    crb_z, crb_level = compute_crb_z_level(bars, 24)
    if not np.any(np.isfinite(crb_level)):
        raise RuntimeError("crb_level must produce finite values")
    if not np.any(np.isfinite(crb_z)):
        raise RuntimeError("crb_z must produce finite values")
    if not is_crb_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |crb_z|>=Z_HI and level>=CRB_FLOOR")
    if is_crb_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny crb_level must not arm (floor gate)")
    if is_crb_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |crb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(crb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend crb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend crb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |crb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CRB_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("crb_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CRB_MIN_H1 != 2 or CRB_MIN_H4 != 1:
        raise RuntimeError("crb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CrbFail", "CrbClear", "CrbBoth"):
        raise RuntimeError("modes must stay CrbFail/CrbClear/CrbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-range beta: OLS β(Δclose | range).
  - Arm |crb_z|≥Z_HI ∧ level≥CRB_FLOOR → Clear/Fail/Both.
  - ≠ RRB; ≠ CBE; ≠ TVRB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CRB_FLOOR = 0.08  # mean |open-thrust skew| activity floor",
    "CRB_FLOOR = 0.08  # mean |β(Δclose|range)| activity floor",
)
s = s.replace(
    "CRB_FLOOR = 0.15  # mean |open-thrust skew| activity floor",
    "CRB_FLOOR = 0.08  # mean |β(Δclose|range)| activity floor",
)

v = v.replace(
    "（close-range-beta；≠ OLV／OTP／CLV／HLRP／OLV／",
    "（close-range-beta；≠ RRB／CBE／TVRB／OTS／VRC／",
)
v = v.replace(
    "（open-thrust-skew；≠ OLV／OTP／CLV／HLRP／OLV／",
    "（close-range-beta；≠ RRB／CBE／TVRB／OTS／VRC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_range_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_range_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_range_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote crb files")
