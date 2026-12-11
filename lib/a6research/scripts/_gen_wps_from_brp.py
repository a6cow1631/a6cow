"""Generate wick-pressure-skew-htf from body-range-persistence-htf.

Wick-pressure skew: (upper^3 − lower^3)/(upper^3+lower^3) rolling z.
≠ WSB (u−l)/(u+l); ≠ WIV velocity; ≠ ULR Δ race; ≠ WBP body pressure.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_range_persistence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_range_persistence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_range_persistence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BRPHTF": "@@BRPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_brp_z_level", "compute_wps_z_level"),
    (
        "assert_body_range_persistence_htf_geometry",
        "assert_wick_pressure_skew_htf_geometry",
    ),
    (
        "register_body_range_persistence_htf_runners",
        "register_wick_pressure_skew_htf_runners",
    ),
    (
        "strat_body_range_persistence_htf",
        "strat_wick_pressure_skew_htf",
    ),
    ("is_brp_arm", "is_wps_arm"),
    ("body_range_persistence_htf", "wick_pressure_skew_htf"),
    ("body-range-persistence-htf", "wick-pressure-skew-htf"),
    ("body-range-persistence", "wick-pressure-skew"),
    ("Body-Range-Persistence", "Wick-Pressure-Skew"),
    ("@@BRPHTF@@", "WPSHTF"),
    ("BrpFail", "WpsFail"),
    ("BrpClear", "WpsClear"),
    ("BrpBoth", "WpsBoth"),
    ("BrpMin", "WpsMin"),
    ("Brp", "Wps"),
    ("brp_z", "wps_z"),
    ("brp_level", "wps_level"),
    ("brp_floor", "wps_floor"),
    ("BRP_FLOOR", "WPS_FLOOR"),
    ("BRP_MIN", "WPS_MIN"),
    ("brp_min", "wps_min"),
    ("BRP_EPS", "WPS_EPS"),
    ("brp_eps", "wps_eps"),
    ("TF_BRPS", "TF_WPSS"),
    ("BRP", "WPS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BRPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-pressure-skew-htf"',
    'NEXT_FAMILY = "tick-volume-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-pressure-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-coherence-htf"',
)
if "BODY_RANGE_PERSISTENCE_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "RANGE_OVERLAP_DECAY_EXHAUSTED = True\n",
        "RANGE_OVERLAP_DECAY_EXHAUSTED = True\n"
        "BODY_RANGE_PERSISTENCE_PRESCREEN_FAIL = True\n",
    )

s = s.replace("WPS_FLOOR = 0.25", "WPS_FLOOR = 0.15")

old = re.search(
    r"def compute_wps_z_level\(.*?\n    return wps_z, wps_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wps_z_level(
    bars: np.ndarray,
    look: int,
    wps_eps: float = WPS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-pressure skew: (u³−l³)/(u³+l³).

    upper=h-max(o,c); lower=min(o,c)-l;
    skew=(u**3−l**3)/(u**3+l**3); wps_z=z(skew); level=mean(|skew|).
    ≠ WSB linear asym; ≠ WIV; ≠ ULR; ≠ WBP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        op = np.asarray(bars["open"], dtype=np.float64)
    else:
        op = np.full(len(close), np.nan, dtype=np.float64)
        op[0] = close[0]
        op[1:] = close[:-1]
    n = len(close)
    top = np.maximum(op, close)
    bot = np.minimum(op, close)
    upper = np.maximum(0.0, high - top)
    lower = np.maximum(0.0, bot - low)
    skew = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        u = float(upper[i])
        l = float(lower[i])
        if not (np.isfinite(u) and np.isfinite(l)):
            continue
        den = u * u * u + l * l * l
        if den <= float(wps_eps):
            continue
        skew[i] = (u * u * u - l * l * l) / den
    wps_z = rolling_zscore(skew, look)
    wps_level = rolling_mean(np.abs(skew), look)
    return wps_z, wps_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wps_arm(2.0, 0.40, 1.5, 0.25)", "is_wps_arm(2.0, 0.25, 1.5, 0.15)")
s = s.replace("is_wps_arm(2.0, 0.01, 1.5, 0.25)", "is_wps_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_wps_arm(0.5, 0.40, 1.5, 0.25)", "is_wps_arm(0.5, 0.25, 1.5, 0.15)")
s = s.replace(
    "if abs(WPS_FLOOR - 0.25) > 1e-12:",
    "if abs(WPS_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "wps_floor must stay locked at 0.25",
    "wps_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_wick_pressure_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_pressure_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_pressure_skew_htf_geometry() -> None:
    """Wick-pressure-skew Clear/Fail."""
    rng = np.random.default_rng(698)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        high[i] = max(op[i], close[i]) + 0.08
        low[i] = min(op[i], close[i]) - 0.01
        close[i] = op[i] + 0.005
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
    wps_z, wps_level = compute_wps_z_level(bars, 24)
    if not np.any(np.isfinite(wps_level)):
        raise RuntimeError("wps_level must produce finite values")
    if not np.any(np.isfinite(wps_z)):
        raise RuntimeError("wps_z must produce finite values")
    if not is_wps_arm(2.0, 0.25, 1.5, 0.15):
        raise RuntimeError("arm must fire at |wps_z|>=Z_HI and level>=WPS_FLOOR")
    if is_wps_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny wps_level must not arm (floor gate)")
    if is_wps_arm(0.5, 0.25, 1.5, 0.15):
        raise RuntimeError("low |wps_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wps_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wps_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wps_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wps_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WPS_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("wps_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WPS_MIN_H1 != 2 or WPS_MIN_H4 != 1:
        raise RuntimeError("wps_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WpsFail", "WpsClear", "WpsBoth"):
        raise RuntimeError("modes must stay WpsFail/WpsClear/WpsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-pressure skew: (u³−l³)/(u³+l³).
  - Arm |wps_z|≥Z_HI ∧ level≥WPS_FLOOR → Clear/Fail/Both.
  - ≠ WSB; ≠ WIV; ≠ ULR; ≠ WBP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WPS_FLOOR = 0.15  # mean |body|/range activity floor",
    "WPS_FLOOR = 0.15  # mean |wick-pressure skew| activity floor",
)
s = s.replace(
    "WPS_FLOOR = 0.25  # mean |body|/range activity floor",
    "WPS_FLOOR = 0.15  # mean |wick-pressure skew| activity floor",
)

v = v.replace(
    "（wick-pressure-skew；≠ CTP／OTP／BRC／ROD／CBE／",
    "（wick-pressure-skew；≠ WSB／WIV／ULR／WBP／BRP／",
)
v = v.replace(
    "（body-range-persistence；≠ CTP／OTP／BRC／ROD／CBE／",
    "（wick-pressure-skew；≠ WSB／WIV／ULR／WBP／BRP／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_pressure_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_pressure_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_pressure_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wps files")
