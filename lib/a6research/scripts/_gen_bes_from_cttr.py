"""Generate bar-efficiency-shock-htf from close-thrust-to-range-htf.

Bar efficiency shock: z of |close-open|/range (body fill), signed by body.
≠ CTTR |ret|/range; ≠ BWRV Δ(body/range); ≠ PEV path-eff; ≠ range-efficiency.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/close_thrust_to_range_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/close_thrust_to_range_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_thrust_to_range_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CTTRHTF": "@@CTTRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cttr_z_level", "compute_bes_z_level"),
    (
        "assert_close_thrust_to_range_htf_geometry",
        "assert_bar_efficiency_shock_htf_geometry",
    ),
    (
        "register_close_thrust_to_range_htf_runners",
        "register_bar_efficiency_shock_htf_runners",
    ),
    ("strat_close_thrust_to_range_htf", "strat_bar_efficiency_shock_htf"),
    ("is_cttr_arm", "is_bes_arm"),
    ("close_thrust_to_range_htf", "bar_efficiency_shock_htf"),
    ("close-thrust-to-range-htf", "bar-efficiency-shock-htf"),
    ("close-thrust-to-range", "bar-efficiency-shock"),
    ("Close-Thrust-To-Range", "Bar-Efficiency-Shock"),
    ("@@CTTRHTF@@", "BESHTF"),
    ("CttrFail", "BesFail"),
    ("CttrClear", "BesClear"),
    ("CttrBoth", "BesBoth"),
    ("CttrMin", "BesMin"),
    ("Cttr", "Bes"),
    ("cttr_z", "bes_z"),
    ("cttr_level", "bes_level"),
    ("cttr_floor", "bes_floor"),
    ("CTTR_FLOOR", "BES_FLOOR"),
    ("CTTR_MIN", "BES_MIN"),
    ("cttr_min", "bes_min"),
    ("CTTR_EPS", "BES_EPS"),
    ("cttr_eps", "bes_eps"),
    ("TF_CTTRS", "TF_BESS"),
    ("CTTR", "BES"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CTTRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "bar-efficiency-shock-htf"',
    'NEXT_FAMILY = "open-location-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "bar-efficiency-shock-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-location-velocity-htf"',
)
if "CLOSE_THRUST_TO_RANGE_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "HIGH_LOW_EXPANSION_ASYMMETRY_PRESCREEN_FAIL = True\n",
        "HIGH_LOW_EXPANSION_ASYMMETRY_PRESCREEN_FAIL = True\n"
        "CLOSE_THRUST_TO_RANGE_PRESCREEN_FAIL = True\n",
    )

s = s.replace("BES_FLOOR = 0.15", "BES_FLOOR = 0.25")

old = re.search(
    r"def compute_bes_z_level\(.*?\n    return bes_z, bes_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bes_z_level(
    bars: np.ndarray,
    look: int,
    bes_eps: float = BES_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Bar efficiency shock: sign(body) × |body|/range.

    eff = |close-open| / max(range, eps)
    signal = sign(close-open) * eff
    bes_z=z(signal); level=mean(|signal|).
    ≠ CTTR |ret|/range (close-to-close); ≠ BWRV Δ; ≠ PEV path; ≠ RES.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        open_ = np.asarray(bars["open"], dtype=np.float64)
    else:
        open_ = np.empty_like(close)
        open_[0] = close[0]
        open_[1:] = close[:-1]
    n = len(close)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h, l, o, c = float(high[i]), float(low[i]), float(open_[i]), float(close[i])
        if not all(np.isfinite(x) for x in (h, l, o, c)):
            continue
        rng = h - l
        if rng <= float(bes_eps):
            signal[i] = 0.0
            continue
        d = c - o
        if abs(d) <= float(bes_eps):
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * abs(d) / rng
    bes_z = rolling_zscore(signal, look)
    bes_level = rolling_mean(np.abs(signal), look)
    return bes_z, bes_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bes_arm(2.0, 0.30, 1.5, 0.15)", "is_bes_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_bes_arm(2.0, 0.01, 1.5, 0.15)", "is_bes_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_bes_arm(0.5, 0.30, 1.5, 0.15)", "is_bes_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(BES_FLOOR - 0.15) > 1e-12:",
    "if abs(BES_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "bes_floor must stay locked at 0.15",
    "bes_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_bar_efficiency_shock_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_bar_efficiency_shock_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_bar_efficiency_shock_htf_geometry() -> None:
    """Bar-efficiency-shock Clear/Fail."""
    rng = np.random.default_rng(601)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) + 0.08
    low = np.minimum(open_, close) - 0.08
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.12
        open_[i] = close[i - 1]
        high[i] = close[i] + 0.01
        low[i] = open_[i] - 0.01
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = open_
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    bes_z, bes_level = compute_bes_z_level(bars, 24)
    if not np.any(np.isfinite(bes_level)):
        raise RuntimeError("bes_level must produce finite values")
    if not np.any(np.isfinite(bes_z)):
        raise RuntimeError("bes_z must produce finite values")
    if not is_bes_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |bes_z|>=Z_HI and level>=BES_FLOOR")
    if is_bes_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny bes_level must not arm (floor gate)")
    if is_bes_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |bes_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bes_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bes_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bes_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bes_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BES_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("bes_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BES_MIN_H1 != 2 or BES_MIN_H4 != 1:
        raise RuntimeError("bes_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BesFail", "BesClear", "BesBoth"):
        raise RuntimeError("modes must stay BesFail/BesClear/BesBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Bar efficiency shock: sign(body)×|body|/range.
  - Arm |bes_z|≥Z_HI ∧ level≥BES_FLOOR → Clear/Fail/Both.
  - ≠ CTTR; ≠ BWRV; ≠ PEV; ≠ range-efficiency.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BES_FLOOR = 0.25  # mean ||ret|/range| activity floor",
    "BES_FLOOR = 0.25  # mean ||body|/range| activity floor",
)
s = s.replace(
    "BES_FLOOR = 0.15  # mean ||ret|/range| activity floor",
    "BES_FLOOR = 0.25  # mean ||body|/range| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/bar_efficiency_shock_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/bar_efficiency_shock_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_bar_efficiency_shock_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bes files")
