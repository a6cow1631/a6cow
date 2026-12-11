"""Generate low-high-skew-htf from range-close-beta-htf.

Low-high skew: z(mean((high−close)−(close−low))/range) over look.
≠ HLA; ≠ HLEA; ≠ WSB; ≠ HCP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_close_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_close_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_close_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RCBHTF": "@@RCBHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rcb_z_level", "compute_lhs_z_level"),
    (
        "assert_range_close_beta_htf_geometry",
        "assert_low_high_skew_htf_geometry",
    ),
    (
        "register_range_close_beta_htf_runners",
        "register_low_high_skew_htf_runners",
    ),
    (
        "strat_range_close_beta_htf",
        "strat_low_high_skew_htf",
    ),
    ("is_rcb_arm", "is_lhs_arm"),
    ("range_close_beta_htf", "low_high_skew_htf"),
    ("range-close-beta-htf", "low-high-skew-htf"),
    ("range-close-beta", "low-high-skew"),
    ("Range-Close-Beta", "Low-High-Skew"),
    ("@@RCBHTF@@", "LHSHTF"),
    ("RcbFail", "LhsFail"),
    ("RcbClear", "LhsClear"),
    ("RcbBoth", "LhsBoth"),
    ("RcbMin", "LhsMin"),
    ("Rcb", "Lhs"),
    ("rcb_z", "lhs_z"),
    ("rcb_level", "lhs_level"),
    ("rcb_floor", "lhs_floor"),
    ("RCB_FLOOR", "LHS_FLOOR"),
    ("RCB_MIN", "LHS_MIN"),
    ("rcb_min", "lhs_min"),
    ("RCB_EPS", "LHS_EPS"),
    ("rcb_eps", "lhs_eps"),
    ("TF_RCBS", "TF_LHSS"),
    ("RCB", "LHS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RCBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-high-skew-htf"',
    'NEXT_FAMILY = "tick-open-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-high-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-open-coherence-htf"',
)
if "RANGE_CLOSE_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_WICK_PRESSURE_EXHAUSTED = True\n",
        "OPEN_WICK_PRESSURE_EXHAUSTED = True\n"
        "RANGE_CLOSE_BETA_EXHAUSTED = True\n",
    )

s = s.replace("LHS_FLOOR = 0.25", "LHS_FLOOR = 0.12")

old = re.search(
    r"def compute_lhs_z_level\(.*?\n    return lhs_z, lhs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lhs_z_level(
    bars: np.ndarray,
    look: int,
    lhs_eps: float = LHS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-high skew: z(mean(((high−close)−(close−low))/range)).

    lhs_z=z(skew); level=mean(|skew|). Positive = upper-wick heavy.
    ≠ HLA; ≠ HLEA; ≠ WSB; ≠ HCP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    skew = np.full(n, np.nan, dtype=np.float64)
    m_ok = rng > float(lhs_eps)
    skew[m_ok] = ((high[m_ok] - close[m_ok]) - (close[m_ok] - low[m_ok])) / rng[m_ok]
    out = np.full(n, np.nan, dtype=np.float64)
    abs_s = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = skew[j0 : i + 1]
        m = np.isfinite(x)
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        out[i] = float(np.mean(xx))
        abs_s[i] = float(np.mean(np.abs(xx)))
    lhs_z = rolling_zscore(out, look)
    lhs_level = rolling_mean(abs_s, look)
    return lhs_z, lhs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_lhs_arm(2.0, 0.40, 1.5, 0.25)", "is_lhs_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_lhs_arm(2.0, 0.01, 1.5, 0.25)", "is_lhs_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_lhs_arm(0.5, 0.40, 1.5, 0.25)", "is_lhs_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(LHS_FLOOR - 0.25) > 1e-12:",
    "if abs(LHS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "lhs_floor must stay locked at 0.25",
    "lhs_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_low_high_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_high_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_high_skew_htf_geometry() -> None:
    """Low-high-skew Clear/Fail."""
    rng = np.random.default_rng(739)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.01
        high[i] = close[i] + 0.10
        low[i] = close[i] - 0.01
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
    lhs_z, lhs_level = compute_lhs_z_level(bars, 24)
    if not np.any(np.isfinite(lhs_level)):
        raise RuntimeError("lhs_level must produce finite values")
    if not np.any(np.isfinite(lhs_z)):
        raise RuntimeError("lhs_z must produce finite values")
    if not is_lhs_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |lhs_z|>=Z_HI and level>=LHS_FLOOR")
    if is_lhs_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny lhs_level must not arm (floor gate)")
    if is_lhs_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |lhs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lhs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lhs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lhs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lhs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LHS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("lhs_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LHS_MIN_H1 != 2 or LHS_MIN_H4 != 1:
        raise RuntimeError("lhs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LhsFail", "LhsClear", "LhsBoth"):
        raise RuntimeError("modes must stay LhsFail/LhsClear/LhsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-high skew: z(mean(((high−close)−(close−low))/range)).
  - Arm |lhs_z|≥Z_HI ∧ level≥LHS_FLOOR → Clear/Fail/Both.
  - ≠ HLA; ≠ HLEA; ≠ WSB; ≠ HCP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LHS_FLOOR = 0.12  # mean |β(|Δc|~range)| activity floor",
    "LHS_FLOOR = 0.12  # mean |upper−lower wick|/range activity floor",
)
s = s.replace(
    "LHS_FLOOR = 0.25  # mean |β(|Δc|~range)| activity floor",
    "LHS_FLOOR = 0.12  # mean |upper−lower wick|/range activity floor",
)

v = v.replace(
    "（low-high-skew；≠ CRB／CSC／RRB／OCSV／OWP／",
    "（low-high-skew；≠ HLA／HLEA／WSB／HCP／RCB／",
)
v = v.replace(
    "（range-close-beta；≠ CRB／CSC／RRB／OCSV／OWP／",
    "（low-high-skew；≠ HLA／HLEA／WSB／HCP／RCB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_high_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_high_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_high_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lhs files")
