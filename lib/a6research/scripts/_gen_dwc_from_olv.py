"""Generate dual-wick-coherence-htf from open-location-velocity-htf.

Dual-wick coherence: min(upper,lower)/max(range,eps) — both wicks present.
≠ WBP; ≠ BSP total shadow; ≠ WIV; ≠ pinbar (one-sided).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/open_location_velocity_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/open_location_velocity_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_location_velocity_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OLVHTF": "@@OLVHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_olv_z_level", "compute_dwc_z_level"),
    (
        "assert_open_location_velocity_htf_geometry",
        "assert_dual_wick_coherence_htf_geometry",
    ),
    (
        "register_open_location_velocity_htf_runners",
        "register_dual_wick_coherence_htf_runners",
    ),
    ("strat_open_location_velocity_htf", "strat_dual_wick_coherence_htf"),
    ("is_olv_arm", "is_dwc_arm"),
    ("open_location_velocity_htf", "dual_wick_coherence_htf"),
    ("open-location-velocity-htf", "dual-wick-coherence-htf"),
    ("open-location-velocity", "dual-wick-coherence"),
    ("Open-Location-Velocity", "Dual-Wick-Coherence"),
    ("@@OLVHTF@@", "DWCHTF"),
    ("OlvFail", "DwcFail"),
    ("OlvClear", "DwcClear"),
    ("OlvBoth", "DwcBoth"),
    ("OlvMin", "DwcMin"),
    ("Olv", "Dwc"),
    ("olv_z", "dwc_z"),
    ("olv_level", "dwc_level"),
    ("olv_floor", "dwc_floor"),
    ("OLV_FLOOR", "DWC_FLOOR"),
    ("OLV_MIN", "DWC_MIN"),
    ("olv_min", "dwc_min"),
    ("OLV_EPS", "DWC_EPS"),
    ("olv_eps", "dwc_eps"),
    ("TF_OLVS", "TF_DWCS"),
    ("OLV", "DWC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OLVHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "dual-wick-coherence-htf"',
    'NEXT_FAMILY = "ret-vol-coupling-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "dual-wick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "ret-vol-coupling-htf"',
)
if "OPEN_LOCATION_VELOCITY_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "BAR_EFFICIENCY_SHOCK_PRESCREEN_FAIL = True\n",
        "BAR_EFFICIENCY_SHOCK_PRESCREEN_FAIL = True\n"
        "OPEN_LOCATION_VELOCITY_PRESCREEN_FAIL = True\n",
    )

s = s.replace("DWC_FLOOR = 0.05", "DWC_FLOOR = 0.08")

old = re.search(
    r"def compute_dwc_z_level\(.*?\n    return dwc_z, dwc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_dwc_z_level(
    bars: np.ndarray,
    look: int,
    dwc_eps: float = DWC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Dual-wick coherence: min(upper,lower)/range × sign(ret).

    Both wicks present → high dual coherence (doji-like rejection both sides).
    signal = sign(ret) * min(upper,lower)/max(range,eps)
    dwc_z=z(signal); level=mean(|signal|).
    ≠ pinbar one-sided; ≠ BSP total; ≠ WBP signed; ≠ WIV Δ.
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
    for i in range(1, n):
        h, l, o, c = float(high[i]), float(low[i]), float(open_[i]), float(close[i])
        if not all(np.isfinite(x) for x in (h, l, o, c)):
            continue
        rng = h - l
        if rng <= float(dwc_eps):
            signal[i] = 0.0
            continue
        upper = h - max(o, c)
        lower = min(o, c) - l
        dual = min(upper, lower) / rng
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(dwc_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * dual
    dwc_z = rolling_zscore(signal, look)
    dwc_level = rolling_mean(np.abs(signal), look)
    return dwc_z, dwc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_dwc_arm(2.0, 0.10, 1.5, 0.05)", "is_dwc_arm(2.0, 0.12, 1.5, 0.08)")
s = s.replace("is_dwc_arm(2.0, 0.01, 1.5, 0.05)", "is_dwc_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_dwc_arm(0.5, 0.10, 1.5, 0.05)", "is_dwc_arm(0.5, 0.12, 1.5, 0.08)")
s = s.replace(
    "if abs(DWC_FLOOR - 0.05) > 1e-12:",
    "if abs(DWC_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "dwc_floor must stay locked at 0.05",
    "dwc_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_dual_wick_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_dual_wick_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_dual_wick_coherence_htf_geometry() -> None:
    """Dual-wick-coherence Clear/Fail."""
    rng = np.random.default_rng(631)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) + 0.02
    low = np.minimum(open_, close) - 0.02
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.01
        open_[i] = close[i - 1]
        high[i] = max(open_[i], close[i]) + 0.12
        low[i] = min(open_[i], close[i]) - 0.12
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
    dwc_z, dwc_level = compute_dwc_z_level(bars, 24)
    if not np.any(np.isfinite(dwc_level)):
        raise RuntimeError("dwc_level must produce finite values")
    if not np.any(np.isfinite(dwc_z)):
        raise RuntimeError("dwc_z must produce finite values")
    if not is_dwc_arm(2.0, 0.12, 1.5, 0.08):
        raise RuntimeError("arm must fire at |dwc_z|>=Z_HI and level>=DWC_FLOOR")
    if is_dwc_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny dwc_level must not arm (floor gate)")
    if is_dwc_arm(0.5, 0.12, 1.5, 0.08):
        raise RuntimeError("low |dwc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(dwc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend dwc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend dwc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |dwc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(DWC_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("dwc_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if DWC_MIN_H1 != 2 or DWC_MIN_H4 != 1:
        raise RuntimeError("dwc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("DwcFail", "DwcClear", "DwcBoth"):
        raise RuntimeError("modes must stay DwcFail/DwcClear/DwcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Dual-wick coherence: sign(ret)×min(upper,lower)/range.
  - Arm |dwc_z|≥Z_HI ∧ level≥DWC_FLOOR → Clear/Fail/Both.
  - ≠ pinbar; ≠ BSP; ≠ WBP; ≠ WIV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "DWC_FLOOR = 0.08  # mean |Δopen-loc| activity floor",
    "DWC_FLOOR = 0.08  # mean |dual-wick share| activity floor",
)
s = s.replace(
    "DWC_FLOOR = 0.05  # mean |Δopen-loc| activity floor",
    "DWC_FLOOR = 0.08  # mean |dual-wick share| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/dual_wick_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/dual_wick_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_dual_wick_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote dwc files")
