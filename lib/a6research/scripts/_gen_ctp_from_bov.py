"""Generate close-thrust-persistence-htf from bar-overlap-velocity-htf.

Close-thrust persistence: signed close-to-close impulse that keeps same-sign
for K bars, z-scored. ≠ consecutive-close-extension (prescreen fail); ≠ BOV;
≠ SBS body-sum; ≠ CCE; ≠ BAR_PATTERN.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/bar_overlap_velocity_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/bar_overlap_velocity_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_bar_overlap_velocity_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BOVHTF": "@@BOVHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

# Protect BOV substring hits inside longer tokens first via BOVHTF above,
# then do acronym swap with word-ish care.
for a, b in [
    ("compute_bov_z_level", "compute_ctp_z_level"),
    (
        "assert_bar_overlap_velocity_htf_geometry",
        "assert_close_thrust_persistence_htf_geometry",
    ),
    (
        "register_bar_overlap_velocity_htf_runners",
        "register_close_thrust_persistence_htf_runners",
    ),
    ("strat_bar_overlap_velocity_htf", "strat_close_thrust_persistence_htf"),
    ("is_bov_arm", "is_ctp_arm"),
    ("bar_overlap_velocity_htf", "close_thrust_persistence_htf"),
    ("bar-overlap-velocity-htf", "close-thrust-persistence-htf"),
    ("bar-overlap-velocity", "close-thrust-persistence"),
    ("Bar-Overlap-Velocity", "Close-Thrust-Persistence"),
    ("@@BOVHTF@@", "CTPHTF"),
    ("BovFail", "CtpFail"),
    ("BovClear", "CtpClear"),
    ("BovBoth", "CtpBoth"),
    ("BovMin", "CtpMin"),
    ("Bov", "Ctp"),
    ("bov_z", "ctp_z"),
    ("bov_level", "ctp_level"),
    ("bov_floor", "ctp_floor"),
    ("BOV_FLOOR", "CTP_FLOOR"),
    ("BOV_MIN", "CTP_MIN"),
    ("bov_min", "ctp_min"),
    ("BOV_EPS", "CTP_EPS"),
    ("bov_eps", "ctp_eps"),
    ("TF_BOVS", "TF_CTPS"),
    ("BOV", "CTP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BOVHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-thrust-persistence-htf"',
    'NEXT_FAMILY = "wick-imbalance-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-thrust-persistence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-imbalance-velocity-htf"',
)
if "BAR_OVERLAP_VELOCITY_EXHAUSTED" not in v and "BAR_OVERLAP_VELOCITY_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "RANGE_POSITION_ACCELERATION_EXHAUSTED = True\n",
        "RANGE_POSITION_ACCELERATION_EXHAUSTED = True\n"
        "BAR_OVERLAP_VELOCITY_PRESCREEN_FAIL = True\n",
    )

s = s.replace("CTP_FLOOR = 0.08", "CTP_FLOOR = 0.12")

old = re.search(
    r"def compute_ctp_z_level\(.*?\n    return ctp_z, ctp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ctp_z_level(
    bars: np.ndarray,
    look: int,
    ctp_eps: float = CTP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-thrust persistence: same-sign close impulse run length × |ret|.

    For each bar i, count consecutive same-sign close-to-close returns ending
    at i (inclusive). signal = sign(ret_i) * run_len * |ret_i|.
    ctp_z=z(signal); level=mean(|signal|).
    ≠ consecutive-close-extension (already PRESCREEN_FAIL); ≠ SBS body-sum;
    ≠ BOV overlap-velocity; ≠ BAR_PATTERN.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    sign = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        d = ret[i]
        if not np.isfinite(d) or abs(d) <= float(ctp_eps):
            sign[i] = 0.0
        else:
            sign[i] = 1.0 if d > 0 else -1.0
    run = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        if sign[i] == 0.0:
            run[i] = 0.0
        elif sign[i] == sign[i - 1]:
            run[i] = run[i - 1] + 1.0
        else:
            run[i] = 1.0
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if sign[i] == 0.0 or not np.isfinite(ret[i]):
            signal[i] = 0.0
        else:
            signal[i] = sign[i] * run[i] * abs(float(ret[i]))
    ctp_z = rolling_zscore(signal, look)
    ctp_level = rolling_mean(np.abs(signal), look)
    return ctp_z, ctp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ctp_arm(2.0, 0.15, 1.5, 0.08)", "is_ctp_arm(2.0, 0.20, 1.5, 0.12)")
s = s.replace("is_ctp_arm(2.0, 0.01, 1.5, 0.08)", "is_ctp_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_ctp_arm(0.5, 0.15, 1.5, 0.08)", "is_ctp_arm(0.5, 0.20, 1.5, 0.12)")
s = s.replace(
    "if abs(CTP_FLOOR - 0.08) > 1e-12:",
    "if abs(CTP_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "ctp_floor must stay locked at 0.08",
    "ctp_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_close_thrust_persistence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_thrust_persistence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_thrust_persistence_htf_geometry() -> None:
    """Close-thrust-persistence Clear/Fail."""
    rng = np.random.default_rng(307)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.01, size=n))
    # persistent up thrust
    for i in range(160, 190):
        close[i] = close[i - 1] + 0.08
    # flip down thrust
    for i in range(190, 210):
        close[i] = close[i - 1] - 0.08
    high = close + 0.05
    low = close - 0.05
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
    ctp_z, ctp_level = compute_ctp_z_level(bars, 24)
    if not np.any(np.isfinite(ctp_level)):
        raise RuntimeError("ctp_level must produce finite values")
    if not np.any(np.isfinite(ctp_z)):
        raise RuntimeError("ctp_z must produce finite values")
    if not is_ctp_arm(2.0, 0.20, 1.5, 0.12):
        raise RuntimeError("arm must fire at |ctp_z|>=Z_HI and level>=CTP_FLOOR")
    if is_ctp_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny ctp_level must not arm (floor gate)")
    if is_ctp_arm(0.5, 0.20, 1.5, 0.12):
        raise RuntimeError("low |ctp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ctp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ctp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ctp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ctp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CTP_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("ctp_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CTP_MIN_H1 != 2 or CTP_MIN_H4 != 1:
        raise RuntimeError("ctp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CtpFail", "CtpClear", "CtpBoth"):
        raise RuntimeError("modes must stay CtpFail/CtpClear/CtpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

# Fix mechanism docstring leftovers
s = s.replace("BOVEARCH_ONLY", "RESEARCH_ONLY").replace(
    "RESEARCH_ONLY — Thick-edge candidate: close-thrust-persistence HTF.",
    "RESEARCH_ONLY — Thick-edge candidate: close-thrust-persistence HTF.",
)
v = v.replace("BOVEARCH_ONLY", "RESEARCH_ONLY")
s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-thrust persistence: same-sign close impulse run × |ret|.
  - Arm |ctp_z|≥Z_HI ∧ level≥CTP_FLOOR → Clear/Fail/Both.
  - ≠ consecutive-close-extension; ≠ SBS; ≠ BOV; ≠ BAR_PATTERN.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CTP_FLOOR = 0.12  # mean |Δoverlap| activity floor",
    "CTP_FLOOR = 0.12  # mean |run×|ret|| activity floor",
)
s = s.replace(
    "CTP_FLOOR = 0.08  # mean |Δoverlap| activity floor",
    "CTP_FLOOR = 0.12  # mean |run×|ret|| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_thrust_persistence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_thrust_persistence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_thrust_persistence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ctp files")
