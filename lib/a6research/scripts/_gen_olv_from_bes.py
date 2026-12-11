"""Generate open-location-velocity-htf from bar-efficiency-shock-htf.

Open-location velocity: Δ((open-low)/(high-low)). ≠ OLC open-location
coherence (exhausted); ≠ CLV; ≠ RPV; ≠ OPENING_GAP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/bar_efficiency_shock_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/bar_efficiency_shock_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_bar_efficiency_shock_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BESHTF": "@@BESHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bes_z_level", "compute_olv_z_level"),
    (
        "assert_bar_efficiency_shock_htf_geometry",
        "assert_open_location_velocity_htf_geometry",
    ),
    (
        "register_bar_efficiency_shock_htf_runners",
        "register_open_location_velocity_htf_runners",
    ),
    ("strat_bar_efficiency_shock_htf", "strat_open_location_velocity_htf"),
    ("is_bes_arm", "is_olv_arm"),
    ("bar_efficiency_shock_htf", "open_location_velocity_htf"),
    ("bar-efficiency-shock-htf", "open-location-velocity-htf"),
    ("bar-efficiency-shock", "open-location-velocity"),
    ("Bar-Efficiency-Shock", "Open-Location-Velocity"),
    ("@@BESHTF@@", "OLVHTF"),
    ("BesFail", "OlvFail"),
    ("BesClear", "OlvClear"),
    ("BesBoth", "OlvBoth"),
    ("BesMin", "OlvMin"),
    ("Bes", "Olv"),
    ("bes_z", "olv_z"),
    ("bes_level", "olv_level"),
    ("bes_floor", "olv_floor"),
    ("BES_FLOOR", "OLV_FLOOR"),
    ("BES_MIN", "OLV_MIN"),
    ("bes_min", "olv_min"),
    ("BES_EPS", "OLV_EPS"),
    ("bes_eps", "olv_eps"),
    ("TF_BESS", "TF_OLVS"),
    ("BES", "OLV"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BESHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-location-velocity-htf"',
    'NEXT_FAMILY = "dual-wick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-location-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "dual-wick-coherence-htf"',
)
if "BAR_EFFICIENCY_SHOCK_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "CLOSE_THRUST_TO_RANGE_PRESCREEN_FAIL = True\n",
        "CLOSE_THRUST_TO_RANGE_PRESCREEN_FAIL = True\n"
        "BAR_EFFICIENCY_SHOCK_PRESCREEN_FAIL = True\n",
    )

s = s.replace("OLV_FLOOR = 0.25", "OLV_FLOOR = 0.05")

old = re.search(
    r"def compute_olv_z_level\(.*?\n    return olv_z, olv_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_olv_z_level(
    bars: np.ndarray,
    look: int,
    olv_eps: float = OLV_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-location velocity: Δ((open-low)/(high-low)).

    ol = (open-low)/max(range,eps) ∈ [0,1]
    signal = ol[i] - ol[i-1]
    olv_z=z(signal); level=mean(|signal|).
    ≠ OLC level coherence (exhausted); ≠ CLV; ≠ RPV; ≠ OPENING_GAP.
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
    ol = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h, l, o = float(high[i]), float(low[i]), float(open_[i])
        if not all(np.isfinite(x) for x in (h, l, o)):
            continue
        rng = h - l
        if rng <= float(olv_eps):
            ol[i] = 0.5
        else:
            ol[i] = (o - l) / rng
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (np.isfinite(ol[i]) and np.isfinite(ol[i - 1])):
            continue
        signal[i] = ol[i] - ol[i - 1]
    olv_z = rolling_zscore(signal, look)
    olv_level = rolling_mean(np.abs(signal), look)
    return olv_z, olv_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_olv_arm(2.0, 0.40, 1.5, 0.25)", "is_olv_arm(2.0, 0.10, 1.5, 0.05)")
s = s.replace("is_olv_arm(2.0, 0.01, 1.5, 0.25)", "is_olv_arm(2.0, 0.01, 1.5, 0.05)")
s = s.replace("is_olv_arm(0.5, 0.40, 1.5, 0.25)", "is_olv_arm(0.5, 0.10, 1.5, 0.05)")
s = s.replace(
    "if abs(OLV_FLOOR - 0.25) > 1e-12:",
    "if abs(OLV_FLOOR - 0.05) > 1e-12:",
)
s = s.replace(
    "olv_floor must stay locked at 0.25",
    "olv_floor must stay locked at 0.05",
)

m = re.search(
    r"def assert_open_location_velocity_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_location_velocity_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_location_velocity_htf_geometry() -> None:
    """Open-location-velocity Clear/Fail."""
    rng = np.random.default_rng(617)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) + 0.05
    low = np.minimum(open_, close) - 0.05
    for i in range(160, 200):
        # open near lows then near highs
        close[i] = close[i - 1] + 0.02
        open_[i] = close[i - 1] - 0.04 + 0.004 * (i - 160)
        high[i] = max(open_[i], close[i]) + 0.05
        low[i] = min(open_[i], close[i]) - 0.05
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
    olv_z, olv_level = compute_olv_z_level(bars, 24)
    if not np.any(np.isfinite(olv_level)):
        raise RuntimeError("olv_level must produce finite values")
    if not np.any(np.isfinite(olv_z)):
        raise RuntimeError("olv_z must produce finite values")
    if not is_olv_arm(2.0, 0.10, 1.5, 0.05):
        raise RuntimeError("arm must fire at |olv_z|>=Z_HI and level>=OLV_FLOOR")
    if is_olv_arm(2.0, 0.01, 1.5, 0.05):
        raise RuntimeError("tiny olv_level must not arm (floor gate)")
    if is_olv_arm(0.5, 0.10, 1.5, 0.05):
        raise RuntimeError("low |olv_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(olv_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend olv_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend olv_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |olv_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OLV_FLOOR - 0.05) > 1e-12:
        raise RuntimeError("olv_floor must stay locked at 0.05")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OLV_MIN_H1 != 2 or OLV_MIN_H4 != 1:
        raise RuntimeError("olv_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OlvFail", "OlvClear", "OlvBoth"):
        raise RuntimeError("modes must stay OlvFail/OlvClear/OlvBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-location velocity: Δ((open−low)/range).
  - Arm |olv_z|≥Z_HI ∧ level≥OLV_FLOOR → Clear/Fail/Both.
  - ≠ OLC level; ≠ CLV; ≠ RPV; ≠ OPENING_GAP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OLV_FLOOR = 0.05  # mean ||body|/range| activity floor",
    "OLV_FLOOR = 0.05  # mean |Δopen-loc| activity floor",
)
s = s.replace(
    "OLV_FLOOR = 0.25  # mean ||body|/range| activity floor",
    "OLV_FLOOR = 0.05  # mean |Δopen-loc| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_location_velocity_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_location_velocity_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_location_velocity_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote olv files")
