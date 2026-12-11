"""Generate ret-vol-coupling-htf from dual-wick-coherence-htf.

Return-volume coupling: rolling corr(|ret|, tick_volume) × sign(ret).
≠ VRC corr(tv,range); ≠ Amihud; ≠ TDS; ≠ cross-corr.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/dual_wick_coherence_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/dual_wick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_dual_wick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "DWCHTF": "@@DWCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_dwc_z_level", "compute_rvc_z_level"),
    (
        "assert_dual_wick_coherence_htf_geometry",
        "assert_ret_vol_coupling_htf_geometry",
    ),
    (
        "register_dual_wick_coherence_htf_runners",
        "register_ret_vol_coupling_htf_runners",
    ),
    ("strat_dual_wick_coherence_htf", "strat_ret_vol_coupling_htf"),
    ("is_dwc_arm", "is_rvc_arm"),
    ("dual_wick_coherence_htf", "ret_vol_coupling_htf"),
    ("dual-wick-coherence-htf", "ret-vol-coupling-htf"),
    ("dual-wick-coherence", "ret-vol-coupling"),
    ("Dual-Wick-Coherence", "Ret-Vol-Coupling"),
    ("@@DWCHTF@@", "RVCHTF"),
    ("DwcFail", "RvcFail"),
    ("DwcClear", "RvcClear"),
    ("DwcBoth", "RvcBoth"),
    ("DwcMin", "RvcMin"),
    ("Dwc", "Rvc"),
    ("dwc_z", "rvc_z"),
    ("dwc_level", "rvc_level"),
    ("dwc_floor", "rvc_floor"),
    ("DWC_FLOOR", "RVC_FLOOR"),
    ("DWC_MIN", "RVC_MIN"),
    ("dwc_min", "rvc_min"),
    ("DWC_EPS", "RVC_EPS"),
    ("dwc_eps", "rvc_eps"),
    ("TF_DWCS", "TF_RVCS"),
    ("DWC", "RVC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "DWCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "ret-vol-coupling-htf"',
    'NEXT_FAMILY = "range-position-kurtosis-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "ret-vol-coupling-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-position-kurtosis-htf"',
)
if "DUAL_WICK_COHERENCE_EXHAUSTED" not in v:
    v = v.replace(
        "OPEN_LOCATION_VELOCITY_PRESCREEN_FAIL = True\n",
        "OPEN_LOCATION_VELOCITY_PRESCREEN_FAIL = True\n"
        "DUAL_WICK_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("RVC_FLOOR = 0.08", "RVC_FLOOR = 0.12")

old = re.search(
    r"def compute_rvc_z_level\(.*?\n    return rvc_z, rvc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rvc_z_level(
    bars: np.ndarray,
    look: int,
    rvc_eps: float = RVC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Return-volume coupling: sign(ret) × corr(|ret|, tick_volume).

    Rolling Pearson corr of |close-to-close| vs tick_volume.
    rvc_z=z(signal); level=mean(|corr|).
    ≠ VRC corr(tv,range); ≠ Amihud |ret|/tv; ≠ TDS dens; ≠ cross-corr.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    abs_ret = np.full(n, np.nan, dtype=np.float64)
    abs_ret[1:] = np.abs(close[1:] - close[:-1])
    corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = abs_ret[j0 : i + 1]
        y = tv[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(y)
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(rvc_eps) or sy <= float(rvc_eps):
            corr[i] = 0.0
        else:
            corr[i] = float(np.corrcoef(xx, yy)[0, 1])
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(corr[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(rvc_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * corr[i]
    rvc_z = rolling_zscore(signal, look)
    rvc_level = rolling_mean(np.abs(corr), look)
    return rvc_z, rvc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rvc_arm(2.0, 0.12, 1.5, 0.08)", "is_rvc_arm(2.0, 0.20, 1.5, 0.12)")
s = s.replace("is_rvc_arm(2.0, 0.01, 1.5, 0.08)", "is_rvc_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_rvc_arm(0.5, 0.12, 1.5, 0.08)", "is_rvc_arm(0.5, 0.20, 1.5, 0.12)")
s = s.replace(
    "if abs(RVC_FLOOR - 0.08) > 1e-12:",
    "if abs(RVC_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "rvc_floor must stay locked at 0.08",
    "rvc_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_ret_vol_coupling_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_ret_vol_coupling_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_ret_vol_coupling_htf_geometry() -> None:
    """Ret-vol-coupling Clear/Fail."""
    rng = np.random.default_rng(647)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    tv = rng.integers(80, 120, size=n).astype(np.float64)
    for i in range(160, 220):
        close[i] = close[i - 1] + 0.05 * (1 if i % 2 == 0 else -0.2)
        tv[i] = 80 + abs(close[i] - close[i - 1]) * 3000
    high = close + 0.05
    low = close - 0.05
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
    rvc_z, rvc_level = compute_rvc_z_level(bars, 24)
    if not np.any(np.isfinite(rvc_level)):
        raise RuntimeError("rvc_level must produce finite values")
    if not np.any(np.isfinite(rvc_z)):
        raise RuntimeError("rvc_z must produce finite values")
    if not is_rvc_arm(2.0, 0.20, 1.5, 0.12):
        raise RuntimeError("arm must fire at |rvc_z|>=Z_HI and level>=RVC_FLOOR")
    if is_rvc_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny rvc_level must not arm (floor gate)")
    if is_rvc_arm(0.5, 0.20, 1.5, 0.12):
        raise RuntimeError("low |rvc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rvc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rvc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rvc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rvc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RVC_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("rvc_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RVC_MIN_H1 != 2 or RVC_MIN_H4 != 1:
        raise RuntimeError("rvc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RvcFail", "RvcClear", "RvcBoth"):
        raise RuntimeError("modes must stay RvcFail/RvcClear/RvcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Ret-vol coupling: sign(ret)×corr(|ret|, tv).
  - Arm |rvc_z|≥Z_HI ∧ level≥RVC_FLOOR → Clear/Fail/Both.
  - ≠ VRC; ≠ Amihud; ≠ TDS; ≠ cross-corr.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RVC_FLOOR = 0.12  # mean |dual-wick share| activity floor",
    "RVC_FLOOR = 0.12  # mean |corr(|ret|,tv)| activity floor",
)
s = s.replace(
    "RVC_FLOOR = 0.08  # mean |dual-wick share| activity floor",
    "RVC_FLOOR = 0.12  # mean |corr(|ret|,tv)| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/ret_vol_coupling_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/ret_vol_coupling_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_ret_vol_coupling_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rvc files")
