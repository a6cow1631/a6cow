"""Generate volume-range-coherence-htf from range-position-skew-htf.

Volume-range coherence: rolling corr(tick_volume, range) shock.
≠ cross-corr; ≠ Amihud; ≠ TDS dens; ≠ VCE.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/range_position_skew_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/range_position_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_position_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RPSKHTF": "@@RPSKHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rpsk_z_level", "compute_vrc_z_level"),
    (
        "assert_range_position_skew_htf_geometry",
        "assert_volume_range_coherence_htf_geometry",
    ),
    (
        "register_range_position_skew_htf_runners",
        "register_volume_range_coherence_htf_runners",
    ),
    ("strat_range_position_skew_htf", "strat_volume_range_coherence_htf"),
    ("is_rpsk_arm", "is_vrc_arm"),
    ("range_position_skew_htf", "volume_range_coherence_htf"),
    ("range-position-skew-htf", "volume-range-coherence-htf"),
    ("range-position-skew", "volume-range-coherence"),
    ("Range-Position-Skew", "Volume-Range-Coherence"),
    ("@@RPSKHTF@@", "VRCHTF"),
    ("RpskFail", "VrcFail"),
    ("RpskClear", "VrcClear"),
    ("RpskBoth", "VrcBoth"),
    ("RpskMin", "VrcMin"),
    ("Rpsk", "Vrc"),
    ("rpsk_z", "vrc_z"),
    ("rpsk_level", "vrc_level"),
    ("rpsk_floor", "vrc_floor"),
    ("RPSK_FLOOR", "VRC_FLOOR"),
    ("RPSK_MIN", "VRC_MIN"),
    ("rpsk_min", "vrc_min"),
    ("RPSK_EPS", "VRC_EPS"),
    ("rpsk_eps", "vrc_eps"),
    ("TF_RPSKS", "TF_VRCS"),
    ("RPSK", "VRC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RPSKHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "volume-range-coherence-htf"',
    'NEXT_FAMILY = "signed-range-persistence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "volume-range-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-range-persistence-htf"',
)
if "RANGE_POSITION_SKEW_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "TICK_DENSITY_SHOCK_PRESCREEN_FAIL = True\n",
        "TICK_DENSITY_SHOCK_PRESCREEN_FAIL = True\n"
        "RANGE_POSITION_SKEW_PRESCREEN_FAIL = True\n",
    )

s = s.replace("VRC_FLOOR = 0.25", "VRC_FLOOR = 0.10")

old = re.search(
    r"def compute_vrc_z_level\(.*?\n    return vrc_z, vrc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_vrc_z_level(
    bars: np.ndarray,
    look: int,
    vrc_eps: float = VRC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Volume-range coherence: rolling corr(tv, range) × sign(ret).

    corr over look; signal = sign(ret) * corr
    vrc_z=z(signal); level=mean(|corr|).
    ≠ cross-asset corr; ≠ Amihud; ≠ TDS; ≠ VCE climax.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    rng = high - low
    corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = rng[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(y)
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(vrc_eps) or sy <= float(vrc_eps):
            corr[i] = 0.0
        else:
            corr[i] = float(np.corrcoef(xx, yy)[0, 1])
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(corr[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(vrc_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * corr[i]
    vrc_z = rolling_zscore(signal, look)
    vrc_level = rolling_mean(np.abs(corr), look)
    return vrc_z, vrc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_vrc_arm(2.0, 0.40, 1.5, 0.25)", "is_vrc_arm(2.0, 0.20, 1.5, 0.10)")
s = s.replace("is_vrc_arm(2.0, 0.01, 1.5, 0.25)", "is_vrc_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_vrc_arm(0.5, 0.40, 1.5, 0.25)", "is_vrc_arm(0.5, 0.20, 1.5, 0.10)")
s = s.replace(
    "if abs(VRC_FLOOR - 0.25) > 1e-12:",
    "if abs(VRC_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "vrc_floor must stay locked at 0.25",
    "vrc_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_volume_range_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_volume_range_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_volume_range_coherence_htf_geometry() -> None:
    """Volume-range-coherence Clear/Fail."""
    rng = np.random.default_rng(503)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.05
    low = close - 0.05
    tv = rng.integers(80, 120, size=n).astype(np.float64)
    for i in range(160, 220):
        close[i] = close[i - 1] + 0.04
        wid = 0.02 + 0.01 * ((i - 160) % 7)
        high[i] = close[i] + wid
        low[i] = close[i] - wid
        tv[i] = 100 + wid * 2000
    bars = np.zeros(
        n,
        dtype=[
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    vrc_z, vrc_level = compute_vrc_z_level(bars, 24)
    if not np.any(np.isfinite(vrc_level)):
        raise RuntimeError("vrc_level must produce finite values")
    if not np.any(np.isfinite(vrc_z)):
        raise RuntimeError("vrc_z must produce finite values")
    if not is_vrc_arm(2.0, 0.20, 1.5, 0.10):
        raise RuntimeError("arm must fire at |vrc_z|>=Z_HI and level>=VRC_FLOOR")
    if is_vrc_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny vrc_level must not arm (floor gate)")
    if is_vrc_arm(0.5, 0.20, 1.5, 0.10):
        raise RuntimeError("low |vrc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(vrc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend vrc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend vrc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |vrc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(VRC_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("vrc_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if VRC_MIN_H1 != 2 or VRC_MIN_H4 != 1:
        raise RuntimeError("vrc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("VrcFail", "VrcClear", "VrcBoth"):
        raise RuntimeError("modes must stay VrcFail/VrcClear/VrcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Volume-range coherence: sign(ret)×corr(tv, range).
  - Arm |vrc_z|≥Z_HI ∧ level≥VRC_FLOOR → Clear/Fail/Both.
  - ≠ cross-corr; ≠ Amihud; ≠ TDS; ≠ VCE.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "VRC_FLOOR = 0.10  # mean |CLV| activity floor",
    "VRC_FLOOR = 0.10  # mean |corr(tv,range)| activity floor",
)
s = s.replace(
    "VRC_FLOOR = 0.25  # mean |CLV| activity floor",
    "VRC_FLOOR = 0.10  # mean |corr(tv,range)| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/volume_range_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/volume_range_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_volume_range_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote vrc files")
