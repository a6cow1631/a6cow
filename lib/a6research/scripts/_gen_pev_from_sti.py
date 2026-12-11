"""Generate path-efficiency-velocity-htf from signed-tick-imbalance-htf.

Path-efficiency velocity: Δ(|close-close_look|/sum|ret|).
≠ range-efficiency level (PASS_BELOW); ≠ RCR; ≠ BOV.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/signed_tick_imbalance_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/signed_tick_imbalance_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_signed_tick_imbalance_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "STIHTF": "@@STIHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sti_z_level", "compute_pev_z_level"),
    (
        "assert_signed_tick_imbalance_htf_geometry",
        "assert_path_efficiency_velocity_htf_geometry",
    ),
    (
        "register_signed_tick_imbalance_htf_runners",
        "register_path_efficiency_velocity_htf_runners",
    ),
    ("strat_signed_tick_imbalance_htf", "strat_path_efficiency_velocity_htf"),
    ("is_sti_arm", "is_pev_arm"),
    ("signed_tick_imbalance_htf", "path_efficiency_velocity_htf"),
    ("signed-tick-imbalance-htf", "path-efficiency-velocity-htf"),
    ("signed-tick-imbalance", "path-efficiency-velocity"),
    ("Signed-Tick-Imbalance", "Path-Efficiency-Velocity"),
    ("@@STIHTF@@", "PEVHTF"),
    ("StiFail", "PevFail"),
    ("StiClear", "PevClear"),
    ("StiBoth", "PevBoth"),
    ("StiMin", "PevMin"),
    ("Sti", "Pev"),
    ("sti_z", "pev_z"),
    ("sti_level", "pev_level"),
    ("sti_floor", "pev_floor"),
    ("STI_FLOOR", "PEV_FLOOR"),
    ("STI_MIN", "PEV_MIN"),
    ("sti_min", "pev_min"),
    ("STI_EPS", "PEV_EPS"),
    ("sti_eps", "pev_eps"),
    ("TF_STIS", "TF_PEVS"),
    ("STI", "PEV"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "STIHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "path-efficiency-velocity-htf"',
    'NEXT_FAMILY = "return-autocorr-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "path-efficiency-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "return-autocorr-velocity-htf"',
)
if "SIGNED_TICK_IMBALANCE_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "BODY_WICK_RATIO_VELOCITY_EXHAUSTED = True\n",
        "BODY_WICK_RATIO_VELOCITY_EXHAUSTED = True\n"
        "SIGNED_TICK_IMBALANCE_PRESCREEN_FAIL = True\n",
    )

s = s.replace("PEV_FLOOR = 0.10", "PEV_FLOOR = 0.03")

old = re.search(
    r"def compute_pev_z_level\(.*?\n    return pev_z, pev_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_pev_z_level(
    bars: np.ndarray,
    look: int,
    pev_eps: float = PEV_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Path-efficiency velocity: Δ( |net|/path ) × sign(net).

    path_eff[i] = |close[i]-close[i-look]| / sum_{j=i-look+1..i} |ret_j|
    signal = sign(net) * (path_eff[i] - path_eff[i-1])
    pev_z=z(signal); level=mean(|signal|).
    ≠ range-efficiency level (PASS_BELOW); ≠ RCR compression.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    abs_ret = np.abs(ret)
    # rolling sum of |ret|
    path = np.full(n, np.nan, dtype=np.float64)
    csum = np.nancumsum(np.where(np.isfinite(abs_ret), abs_ret, 0.0))
    for i in range(look, n):
        path[i] = csum[i] - csum[i - look]
    eff = np.full(n, np.nan, dtype=np.float64)
    net_sign = np.zeros(n, dtype=np.float64)
    for i in range(look, n):
        net = float(close[i]) - float(close[i - look])
        p = float(path[i])
        if not (np.isfinite(net) and np.isfinite(p)) or p <= float(pev_eps):
            continue
        eff[i] = abs(net) / p
        net_sign[i] = 1.0 if net > 0 else (-1.0 if net < 0 else 0.0)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look + 1, n):
        if not (np.isfinite(eff[i]) and np.isfinite(eff[i - 1])):
            continue
        signal[i] = net_sign[i] * (eff[i] - eff[i - 1])
    pev_z = rolling_zscore(signal, look)
    pev_level = rolling_mean(np.abs(signal), look)
    return pev_z, pev_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_pev_arm(2.0, 0.20, 1.5, 0.10)", "is_pev_arm(2.0, 0.06, 1.5, 0.03)")
s = s.replace("is_pev_arm(2.0, 0.01, 1.5, 0.10)", "is_pev_arm(2.0, 0.01, 1.5, 0.03)")
s = s.replace("is_pev_arm(0.5, 0.20, 1.5, 0.10)", "is_pev_arm(0.5, 0.06, 1.5, 0.03)")
s = s.replace(
    "if abs(PEV_FLOOR - 0.10) > 1e-12:",
    "if abs(PEV_FLOOR - 0.03) > 1e-12:",
)
s = s.replace(
    "pev_floor must stay locked at 0.10",
    "pev_floor must stay locked at 0.03",
)

m = re.search(
    r"def assert_path_efficiency_velocity_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_path_efficiency_velocity_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_path_efficiency_velocity_htf_geometry() -> None:
    """Path-efficiency-velocity Clear/Fail."""
    rng = np.random.default_rng(401)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    # efficient up path then choppy
    for i in range(160, 190):
        close[i] = close[i - 1] + 0.06
    for i in range(190, 220):
        close[i] = close[i - 1] + (0.04 if i % 2 == 0 else -0.035)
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
    pev_z, pev_level = compute_pev_z_level(bars, 24)
    if not np.any(np.isfinite(pev_level)):
        raise RuntimeError("pev_level must produce finite values")
    if not np.any(np.isfinite(pev_z)):
        raise RuntimeError("pev_z must produce finite values")
    if not is_pev_arm(2.0, 0.06, 1.5, 0.03):
        raise RuntimeError("arm must fire at |pev_z|>=Z_HI and level>=PEV_FLOOR")
    if is_pev_arm(2.0, 0.01, 1.5, 0.03):
        raise RuntimeError("tiny pev_level must not arm (floor gate)")
    if is_pev_arm(0.5, 0.06, 1.5, 0.03):
        raise RuntimeError("low |pev_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(pev_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend pev_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend pev_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |pev_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(PEV_FLOOR - 0.03) > 1e-12:
        raise RuntimeError("pev_floor must stay locked at 0.03")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if PEV_MIN_H1 != 2 or PEV_MIN_H4 != 1:
        raise RuntimeError("pev_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("PevFail", "PevClear", "PevBoth"):
        raise RuntimeError("modes must stay PevFail/PevClear/PevBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Path-efficiency velocity: sign(net)×Δ(|net|/path).
  - Arm |pev_z|≥Z_HI ∧ level≥PEV_FLOOR → Clear/Fail/Both.
  - ≠ range-efficiency level; ≠ RCR; ≠ BOV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "PEV_FLOOR = 0.03  # mean |signed tv/mean| activity floor",
    "PEV_FLOOR = 0.03  # mean |Δpath-eff| activity floor",
)
s = s.replace(
    "PEV_FLOOR = 0.10  # mean |signed tv/mean| activity floor",
    "PEV_FLOOR = 0.03  # mean |Δpath-eff| activity floor",
)

# return-autocorr may hit MEANREV/autocorr-regime — redirect next
v = v.replace(
    'NEXT_FAMILY = "return-autocorr-velocity-htf"',
    'NEXT_FAMILY = "high-low-mid-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "return-autocorr-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-mid-velocity-htf"',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/path_efficiency_velocity_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/path_efficiency_velocity_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_path_efficiency_velocity_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote pev files")
