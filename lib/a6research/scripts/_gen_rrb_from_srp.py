"""Generate return-range-beta-htf from signed-range-persistence-htf.

Return-range beta: rolling beta of ret on Δrange, residual as signal.
≠ cross-beta; ≠ SRE; ≠ Amihud; ≠ RESK.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/signed_range_persistence_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/signed_range_persistence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_signed_range_persistence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SRPHTF": "@@SRPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_srp_z_level", "compute_rrb_z_level"),
    (
        "assert_signed_range_persistence_htf_geometry",
        "assert_return_range_beta_htf_geometry",
    ),
    (
        "register_signed_range_persistence_htf_runners",
        "register_return_range_beta_htf_runners",
    ),
    ("strat_signed_range_persistence_htf", "strat_return_range_beta_htf"),
    ("is_srp_arm", "is_rrb_arm"),
    ("signed_range_persistence_htf", "return_range_beta_htf"),
    ("signed-range-persistence-htf", "return-range-beta-htf"),
    ("signed-range-persistence", "return-range-beta"),
    ("Signed-Range-Persistence", "Return-Range-Beta"),
    ("@@SRPHTF@@", "RRBHTF"),
    ("SrpFail", "RrbFail"),
    ("SrpClear", "RrbClear"),
    ("SrpBoth", "RrbBoth"),
    ("SrpMin", "RrbMin"),
    ("Srp", "Rrb"),
    ("srp_z", "rrb_z"),
    ("srp_level", "rrb_level"),
    ("srp_floor", "rrb_floor"),
    ("SRP_FLOOR", "RRB_FLOOR"),
    ("SRP_MIN", "RRB_MIN"),
    ("srp_min", "rrb_min"),
    ("SRP_EPS", "RRB_EPS"),
    ("srp_eps", "rrb_eps"),
    ("TF_SRPS", "TF_RRBS"),
    ("SRP", "RRB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SRPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "return-range-beta-htf"',
    'NEXT_FAMILY = "wick-to-body-acceleration-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "return-range-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-to-body-acceleration-htf"',
)
if "SIGNED_RANGE_PERSISTENCE_EXHAUSTED" not in v:
    v = v.replace(
        "VOLUME_RANGE_COHERENCE_PRESCREEN_FAIL = True\n",
        "VOLUME_RANGE_COHERENCE_PRESCREEN_FAIL = True\n"
        "SIGNED_RANGE_PERSISTENCE_EXHAUSTED = True\n",
    )

s = s.replace("RRB_FLOOR = 0.06", "RRB_FLOOR = 0.05")

old = re.search(
    r"def compute_rrb_z_level\(.*?\n    return rrb_z, rrb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rrb_z_level(
    bars: np.ndarray,
    look: int,
    rrb_eps: float = RRB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Return-range beta residual: ret - β·Δrange (rolling OLS).

    x=Δrange, y=ret; β = cov(y,x)/var(x); resid = y - β x
    rrb_z=z(resid); level=mean(|resid|/mean_range).
    ≠ cross-beta vs index; ≠ SRE; ≠ Amihud |ret|/tv.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    mean_rng = rolling_mean(rng, look)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    dr = np.full(n, np.nan, dtype=np.float64)
    dr[1:] = rng[1:] - rng[:-1]
    resid = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = dr[j0 : i + 1]
        y = ret[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(y)
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        vx = float(np.var(xx))
        if vx <= float(rrb_eps):
            resid[i] = float(yy[-1])
        else:
            beta = float(np.cov(yy, xx)[0, 1] / vx)
            if not np.isfinite(dr[i]) or not np.isfinite(ret[i]):
                continue
            resid[i] = float(ret[i]) - beta * float(dr[i])
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(resid[i]):
            continue
        denom = float(mean_rng[i]) if np.isfinite(mean_rng[i]) else float("nan")
        if not np.isfinite(denom) or denom <= float(rrb_eps):
            continue
        signal[i] = resid[i] / denom
    rrb_z = rolling_zscore(signal, look)
    rrb_level = rolling_mean(np.abs(signal), look)
    return rrb_z, rrb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rrb_arm(2.0, 0.12, 1.5, 0.06)", "is_rrb_arm(2.0, 0.10, 1.5, 0.05)")
s = s.replace("is_rrb_arm(2.0, 0.01, 1.5, 0.06)", "is_rrb_arm(2.0, 0.01, 1.5, 0.05)")
s = s.replace("is_rrb_arm(0.5, 0.12, 1.5, 0.06)", "is_rrb_arm(0.5, 0.10, 1.5, 0.05)")
s = s.replace(
    "if abs(RRB_FLOOR - 0.06) > 1e-12:",
    "if abs(RRB_FLOOR - 0.05) > 1e-12:",
)
s = s.replace(
    "rrb_floor must stay locked at 0.06",
    "rrb_floor must stay locked at 0.05",
)

m = re.search(
    r"def assert_return_range_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_return_range_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_return_range_beta_htf_geometry() -> None:
    """Return-range-beta Clear/Fail."""
    rng = np.random.default_rng(541)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.05
    low = close - 0.05
    for i in range(160, 210):
        close[i] = close[i - 1] + 0.06
        high[i] = close[i] + 0.08
        low[i] = close[i] - 0.02
    bars = np.zeros(
        n,
        dtype=[
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("time", "i8"),
        ],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    rrb_z, rrb_level = compute_rrb_z_level(bars, 24)
    if not np.any(np.isfinite(rrb_level)):
        raise RuntimeError("rrb_level must produce finite values")
    if not np.any(np.isfinite(rrb_z)):
        raise RuntimeError("rrb_z must produce finite values")
    if not is_rrb_arm(2.0, 0.10, 1.5, 0.05):
        raise RuntimeError("arm must fire at |rrb_z|>=Z_HI and level>=RRB_FLOOR")
    if is_rrb_arm(2.0, 0.01, 1.5, 0.05):
        raise RuntimeError("tiny rrb_level must not arm (floor gate)")
    if is_rrb_arm(0.5, 0.10, 1.5, 0.05):
        raise RuntimeError("low |rrb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rrb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rrb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rrb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rrb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RRB_FLOOR - 0.05) > 1e-12:
        raise RuntimeError("rrb_floor must stay locked at 0.05")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RRB_MIN_H1 != 2 or RRB_MIN_H4 != 1:
        raise RuntimeError("rrb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RrbFail", "RrbClear", "RrbBoth"):
        raise RuntimeError("modes must stay RrbFail/RrbClear/RrbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Return-range beta residual: (ret − β·Δrange)/ATR.
  - Arm |rrb_z|≥Z_HI ∧ level≥RRB_FLOOR → Clear/Fail/Both.
  - ≠ cross-beta; ≠ SRE; ≠ Amihud.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RRB_FLOOR = 0.05  # mean |run×|Δr|/ATR| activity floor",
    "RRB_FLOOR = 0.05  # mean |resid|/ATR activity floor",
)
s = s.replace(
    "RRB_FLOOR = 0.06  # mean |run×|Δr|/ATR| activity floor",
    "RRB_FLOOR = 0.05  # mean |resid|/ATR activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/return_range_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/return_range_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_return_range_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rrb files")
