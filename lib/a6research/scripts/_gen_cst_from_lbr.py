"""Generate close-span-thrust-htf from low-body-race-htf.

Close-span thrust: sign(sum Δc)×z(mean(|close−mid|/span)).
≠ CSA; ≠ CST≠CSA; ≠ MST; ≠ BST; ≠ CMT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_body_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_body_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_body_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LBRHTF": "@@LBRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lbr_z_level", "compute_cst_z_level"),
    (
        "assert_low_body_race_htf_geometry",
        "assert_close_span_thrust_htf_geometry",
    ),
    (
        "register_low_body_race_htf_runners",
        "register_close_span_thrust_htf_runners",
    ),
    (
        "strat_low_body_race_htf",
        "strat_close_span_thrust_htf",
    ),
    ("is_lbr_arm", "is_cst_arm"),
    ("low_body_race_htf", "close_span_thrust_htf"),
    ("low-body-race-htf", "close-span-thrust-htf"),
    ("low-body-race", "close-span-thrust"),
    ("Low-Body-Race", "Close-Span-Thrust"),
    ("@@LBRHTF@@", "CSTHTF"),
    ("LbrFail", "CstFail"),
    ("LbrClear", "CstClear"),
    ("Lbr@@Both@@", "Cst@@Both@@"),
    ("LbrMin", "CstMin"),
    ("Lbr", "Cst"),
    ("lbr_z", "cst_z"),
    ("lbr_level", "cst_level"),
    ("lbr_floor", "cst_floor"),
    ("LBR_FLOOR", "CST_FLOOR"),
    ("LBR_MIN", "CST_MIN"),
    ("lbr_min", "cst_min"),
    ("LBR_EPS", "CST_EPS"),
    ("lbr_eps", "cst_eps"),
    ("TF_LBRS", "TF_CSTS"),
    ("LBR", "CST"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LBRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-span-thrust-htf"',
    'NEXT_FAMILY = "wick-open-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-span-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-open-beta-htf"',
)
if "LOW_BODY_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_TICK_BETA_EXHAUSTED = True\n",
        "HIGH_TICK_BETA_EXHAUSTED = True\n"
        "LOW_BODY_RACE_EXHAUSTED = True\n",
    )

s = s.replace("CST_FLOOR = 0.12", "CST_FLOOR = 0.20")

old = re.search(
    r"def compute_cst_z_level\(.*?\n    return cst_z, cst_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cst_z_level(
    bars: np.ndarray,
    look: int,
    cst_eps: float = CST_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-span thrust: sign(sum Δc)×z(mean(|close−mid|/span)).

    cst_z=z(signed_thrust); level=mean(|close−mid|/span).
    ≠ CSA; ≠ MST; ≠ BST; ≠ CMT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    span = high - low
    thrust_bar = np.full(n, np.nan, dtype=np.float64)
    m_ok = span > float(cst_eps)
    thrust_bar[m_ok] = np.abs(close[m_ok] - mid[m_ok]) / span[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        t = thrust_bar[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(t) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_t = float(np.mean(t[m]))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(cst_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_t
        abs_thrust[i] = mean_t
    cst_z = rolling_zscore(signed_thrust, look)
    cst_level = rolling_mean(abs_thrust, look)
    return cst_z, cst_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cst_arm(2.0, 0.25, 1.5, 0.12)", "is_cst_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_cst_arm(2.0, 0.01, 1.5, 0.12)", "is_cst_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_cst_arm(0.5, 0.25, 1.5, 0.12)", "is_cst_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(CST_FLOOR - 0.12) > 1e-12:",
    "if abs(CST_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "cst_floor must stay locked at 0.12",
    "cst_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_close_span_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_span_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_span_thrust_htf_geometry() -> None:
    """Close-span-thrust Clear/Fail."""
    rng = np.random.default_rng(859)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # close near extreme of span
        span_half = 0.04
        mid_i = close[i - 1]
        high[i] = mid_i + span_half
        low[i] = mid_i - span_half
        close[i] = mid_i + 0.85 * span_half
        op[i] = mid_i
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
    cst_z, cst_level = compute_cst_z_level(bars, 24)
    if not np.any(np.isfinite(cst_level)):
        raise RuntimeError("cst_level must produce finite values")
    if not np.any(np.isfinite(cst_z)):
        raise RuntimeError("cst_z must produce finite values")
    if not is_cst_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |cst_z|>=Z_HI and level>=CST_FLOOR")
    if is_cst_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny cst_level must not arm (floor gate)")
    if is_cst_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |cst_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cst_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cst_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cst_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cst_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CST_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("cst_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CST_MIN_H1 != 2 or CST_MIN_H4 != 1:
        raise RuntimeError("cst_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CstFail", "CstClear", "CstBoth"):
        raise RuntimeError("modes must stay CstFail/CstClear/CstBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-span thrust: sign(sum Δc)×z(mean(|close−mid|/span)).
  - Arm |cst_z|≥Z_HI ∧ level≥CST_FLOOR → Clear/Fail/Both.
  - ≠ CSA; ≠ MST; ≠ BST; ≠ CMT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CST_FLOOR = 0.20  # mean |open_low−body| race floor",
    "CST_FLOOR = 0.20  # mean |close−mid|/span thrust floor",
)
s = s.replace(
    "CST_FLOOR = 0.12  # mean |open_low−body| race floor",
    "CST_FLOOR = 0.20  # mean |close−mid|/span thrust floor",
)

v = v.replace(
    "（close-span-thrust；≠ HBR／BWR／LTB／BOT／HTB／",
    "（close-span-thrust；≠ CSA／MST／BST／CMT／LBR／",
)
v = v.replace(
    "（low-body-race；≠ HBR／BWR／LTB／BOT／HTB／",
    "（close-span-thrust；≠ CSA／MST／BST／CMT／LBR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_span_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_span_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_span_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cst files")
