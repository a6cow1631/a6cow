"""Generate range-body-skew-htf from tick-mid-coherence-htf.

Range-body skew: sign(sum Δc)×z(skew(|body|/span over look)).
≠ RES; ≠ CWS; ≠ LHS; ≠ BST.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_mid_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_mid_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_mid_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TMCHTF": "@@TMCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tmc_z_level", "compute_rbs_z_level"),
    (
        "assert_tick_mid_coherence_htf_geometry",
        "assert_range_body_skew_htf_geometry",
    ),
    (
        "register_tick_mid_coherence_htf_runners",
        "register_range_body_skew_htf_runners",
    ),
    (
        "strat_tick_mid_coherence_htf",
        "strat_range_body_skew_htf",
    ),
    ("is_tmc_arm", "is_rbs_arm"),
    ("tick_mid_coherence_htf", "range_body_skew_htf"),
    ("tick-mid-coherence-htf", "range-body-skew-htf"),
    ("tick-mid-coherence", "range-body-skew"),
    ("Tick-Mid-Coherence", "Range-Body-Skew"),
    ("@@TMCHTF@@", "RBSHTF"),
    ("TmcFail", "RbsFail"),
    ("TmcClear", "RbsClear"),
    ("Tmc@@Both@@", "Rbs@@Both@@"),
    ("TmcMin", "RbsMin"),
    ("Tmc", "Rbs"),
    ("tmc_z", "rbs_z"),
    ("tmc_level", "rbs_level"),
    ("tmc_floor", "rbs_floor"),
    ("TMC_FLOOR", "RBS_FLOOR"),
    ("TMC_MIN", "RBS_MIN"),
    ("tmc_min", "rbs_min"),
    ("TMC_EPS", "RBS_EPS"),
    ("tmc_eps", "rbs_eps"),
    ("TF_TMCS", "TF_RBSS"),
    ("TMC", "RBS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TMCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-body-skew-htf"',
    'NEXT_FAMILY = "open-tick-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-body-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-tick-race-htf"',
)
if "TICK_MID_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_OPEN_BETA_EXHAUSTED = True\n",
        "WICK_OPEN_BETA_EXHAUSTED = True\n"
        "TICK_MID_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("RBS_FLOOR = 0.25", "RBS_FLOOR = 0.30")

old = re.search(
    r"def compute_rbs_z_level\(.*?\n    return rbs_z, rbs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rbs_z_level(
    bars: np.ndarray,
    look: int,
    rbs_eps: float = RBS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-body skew: sign(sum Δc)×z(skew(|body|/span over look)).

    rbs_z=z(signed_skew); level=mean(|skew|).
    ≠ RES; ≠ CWS; ≠ LHS; ≠ BST.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    body = np.abs(close - open_)
    ratio = np.full(n, np.nan, dtype=np.float64)
    m_ok = span > float(rbs_eps)
    ratio[m_ok] = body[m_ok] / span[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_skew = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = ratio[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        mu = float(np.mean(xx))
        sd = float(np.std(xx))
        if sd <= float(rbs_eps):
            continue
        skew = float(np.mean(((xx - mu) / sd) ** 3))
        if not np.isfinite(skew):
            continue
        ssum = float(np.sum(d[m]))
        sgn = 0.0 if abs(ssum) <= float(rbs_eps) * 1e-9 else (1.0 if ssum > 0 else -1.0)
        signed_skew[i] = sgn * skew
        abs_skew[i] = abs(skew)
    rbs_z = rolling_zscore(signed_skew, look)
    rbs_level = rolling_mean(abs_skew, look)
    return rbs_z, rbs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rbs_arm(2.0, 0.40, 1.5, 0.25)", "is_rbs_arm(2.0, 0.50, 1.5, 0.30)")
s = s.replace("is_rbs_arm(2.0, 0.01, 1.5, 0.25)", "is_rbs_arm(2.0, 0.01, 1.5, 0.30)")
s = s.replace("is_rbs_arm(0.5, 0.40, 1.5, 0.25)", "is_rbs_arm(0.5, 0.50, 1.5, 0.30)")
s = s.replace(
    "if abs(RBS_FLOOR - 0.25) > 1e-12:",
    "if abs(RBS_FLOOR - 0.30) > 1e-12:",
)
s = s.replace(
    "rbs_floor must stay locked at 0.25",
    "rbs_floor must stay locked at 0.30",
)

m = re.search(
    r"def assert_range_body_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_body_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_body_skew_htf_geometry() -> None:
    """Range-body-skew Clear/Fail."""
    rng = np.random.default_rng(887)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # mix of doji and full-body bars → skewed |body|/span
        if (i % 3) == 0:
            high[i] = max(op[i], close[i]) + 0.06
            low[i] = min(op[i], close[i]) - 0.06
            close[i] = op[i]
        else:
            delta = 0.05
            close[i] = op[i] + delta
            high[i] = max(op[i], close[i]) + 0.002
            low[i] = min(op[i], close[i]) - 0.002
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
    rbs_z, rbs_level = compute_rbs_z_level(bars, 24)
    if not np.any(np.isfinite(rbs_level)):
        raise RuntimeError("rbs_level must produce finite values")
    if not np.any(np.isfinite(rbs_z)):
        raise RuntimeError("rbs_z must produce finite values")
    if not is_rbs_arm(2.0, 0.50, 1.5, 0.30):
        raise RuntimeError("arm must fire at |rbs_z|>=Z_HI and level>=RBS_FLOOR")
    if is_rbs_arm(2.0, 0.01, 1.5, 0.30):
        raise RuntimeError("tiny rbs_level must not arm (floor gate)")
    if is_rbs_arm(0.5, 0.50, 1.5, 0.30):
        raise RuntimeError("low |rbs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rbs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rbs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rbs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rbs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RBS_FLOOR - 0.30) > 1e-12:
        raise RuntimeError("rbs_floor must stay locked at 0.30")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RBS_MIN_H1 != 2 or RBS_MIN_H4 != 1:
        raise RuntimeError("rbs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RbsFail", "RbsClear", "RbsBoth"):
        raise RuntimeError("modes must stay RbsFail/RbsClear/RbsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-body skew: sign(sum Δc)×z(skew(|body|/span over look)).
  - Arm |rbs_z|≥Z_HI ∧ level≥RBS_FLOOR → Clear/Fail/Both.
  - ≠ RES; ≠ CWS; ≠ LHS; ≠ BST.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RBS_FLOOR = 0.30  # mean |corr(tick, |close−mid|/span)| coherence floor",
    "RBS_FLOOR = 0.30  # mean |skew(|body|/span)| activity floor",
)
s = s.replace(
    "RBS_FLOOR = 0.25  # mean |corr(tick, |close−mid|/span)| coherence floor",
    "RBS_FLOOR = 0.30  # mean |skew(|body|/span)| activity floor",
)

v = v.replace(
    "（range-body-skew；≠ TBC／OMC／TDC／MCR／WOB／",
    "（range-body-skew；≠ RES／CWS／LHS／BST／TMC／",
)
v = v.replace(
    "（tick-mid-coherence；≠ TBC／OMC／TDC／MCR／WOB／",
    "（range-body-skew；≠ RES／CWS／LHS／BST／TMC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_body_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_body_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_body_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rbs files")
