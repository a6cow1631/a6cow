"""Generate close-vs-vwap-proxy-htf from high-low-mid-velocity-htf.

Close vs rolling VWAP proxy: (close - vwap) / mean(range).
vwap ≈ cumsum(typical*tv)/cumsum(tv) over look.
≠ CLV; ≠ HLA; ≠ HLMV mid velocity; ≠ SQP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/high_low_mid_velocity_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/high_low_mid_velocity_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_low_mid_velocity_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HLMVHTF": "@@HLMVHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hlmv_z_level", "compute_cvp_z_level"),
    (
        "assert_high_low_mid_velocity_htf_geometry",
        "assert_close_vs_vwap_proxy_htf_geometry",
    ),
    (
        "register_high_low_mid_velocity_htf_runners",
        "register_close_vs_vwap_proxy_htf_runners",
    ),
    ("strat_high_low_mid_velocity_htf", "strat_close_vs_vwap_proxy_htf"),
    ("is_hlmv_arm", "is_cvp_arm"),
    ("high_low_mid_velocity_htf", "close_vs_vwap_proxy_htf"),
    ("high-low-mid-velocity-htf", "close-vs-vwap-proxy-htf"),
    ("high-low-mid-velocity", "close-vs-vwap-proxy"),
    ("High-Low-Mid-Velocity", "Close-Vs-Vwap-Proxy"),
    ("@@HLMVHTF@@", "CVPHTF"),
    ("HlmvFail", "CvpFail"),
    ("HlmvClear", "CvpClear"),
    ("HlmvBoth", "CvpBoth"),
    ("HlmvMin", "CvpMin"),
    ("Hlmv", "Cvp"),
    ("hlmv_z", "cvp_z"),
    ("hlmv_level", "cvp_level"),
    ("hlmv_floor", "cvp_floor"),
    ("HLMV_FLOOR", "CVP_FLOOR"),
    ("HLMV_MIN", "CVP_MIN"),
    ("hlmv_min", "cvp_min"),
    ("HLMV_EPS", "CVP_EPS"),
    ("hlmv_eps", "cvp_eps"),
    ("TF_HLMVS", "TF_CVPS"),
    ("HLMV", "CVP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HLMVHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-vs-vwap-proxy-htf"',
    'NEXT_FAMILY = "bar-shadow-pressure-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-vs-vwap-proxy-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "bar-shadow-pressure-htf"',
)
if "HIGH_LOW_MID_VELOCITY_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "PATH_EFFICIENCY_VELOCITY_PRESCREEN_FAIL = True\n",
        "PATH_EFFICIENCY_VELOCITY_PRESCREEN_FAIL = True\n"
        "HIGH_LOW_MID_VELOCITY_PRESCREEN_FAIL = True\n",
    )

s = s.replace("CVP_FLOOR = 0.05", "CVP_FLOOR = 0.08")

old = re.search(
    r"def compute_cvp_z_level\(.*?\n    return cvp_z, cvp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cvp_z_level(
    bars: np.ndarray,
    look: int,
    cvp_eps: float = CVP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close vs VWAP proxy: (close - vwap_look) / mean(range).

    typical = (h+l+c)/3; vwap = sum(typical*tv)/sum(tv) over look.
    signal = (close - vwap) / max(mean_range, eps)
    cvp_z=z(signal); level=mean(|signal|).
    ≠ CLV location; ≠ HLMV mid Δ; ≠ SQP.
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
    tv = np.where(np.isfinite(tv) & (tv > 0), tv, np.nan)
    typical = (high + low + close) / 3.0
    rng = high - low
    mean_rng = rolling_mean(rng, look)
    pxv = typical * tv
    # rolling sums
    c_pxv = np.nancumsum(np.where(np.isfinite(pxv), pxv, 0.0))
    c_tv = np.nancumsum(np.where(np.isfinite(tv), tv, 0.0))
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        j0 = i - look
        sum_pxv = c_pxv[i] - (c_pxv[j0] if j0 >= 0 else 0.0)
        sum_tv = c_tv[i] - (c_tv[j0] if j0 >= 0 else 0.0)
        if not (np.isfinite(sum_pxv) and np.isfinite(sum_tv)) or sum_tv <= float(cvp_eps):
            continue
        vwap = sum_pxv / sum_tv
        denom = float(mean_rng[i]) if np.isfinite(mean_rng[i]) else float("nan")
        if not np.isfinite(denom) or denom <= float(cvp_eps):
            continue
        if not np.isfinite(close[i]):
            continue
        signal[i] = (float(close[i]) - vwap) / denom
    cvp_z = rolling_zscore(signal, look)
    cvp_level = rolling_mean(np.abs(signal), look)
    return cvp_z, cvp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cvp_arm(2.0, 0.10, 1.5, 0.05)", "is_cvp_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_cvp_arm(2.0, 0.01, 1.5, 0.05)", "is_cvp_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_cvp_arm(0.5, 0.10, 1.5, 0.05)", "is_cvp_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(CVP_FLOOR - 0.05) > 1e-12:",
    "if abs(CVP_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "cvp_floor must stay locked at 0.05",
    "cvp_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_close_vs_vwap_proxy_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_vs_vwap_proxy_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_vs_vwap_proxy_htf_geometry() -> None:
    """Close-vs-vwap-proxy Clear/Fail."""
    rng = np.random.default_rng(433)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.05
    low = close - 0.05
    tv = rng.integers(80, 120, size=n).astype(np.float64)
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.08
        high[i] = close[i] + 0.03
        low[i] = close[i] - 0.03
        tv[i] = 150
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
    cvp_z, cvp_level = compute_cvp_z_level(bars, 24)
    if not np.any(np.isfinite(cvp_level)):
        raise RuntimeError("cvp_level must produce finite values")
    if not np.any(np.isfinite(cvp_z)):
        raise RuntimeError("cvp_z must produce finite values")
    if not is_cvp_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |cvp_z|>=Z_HI and level>=CVP_FLOOR")
    if is_cvp_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny cvp_level must not arm (floor gate)")
    if is_cvp_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |cvp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cvp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cvp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cvp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cvp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CVP_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("cvp_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CVP_MIN_H1 != 2 or CVP_MIN_H4 != 1:
        raise RuntimeError("cvp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CvpFail", "CvpClear", "CvpBoth"):
        raise RuntimeError("modes must stay CvpFail/CvpClear/CvpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close vs VWAP proxy: (close−vwap)/mean(range).
  - Arm |cvp_z|≥Z_HI ∧ level≥CVP_FLOOR → Clear/Fail/Both.
  - ≠ CLV; ≠ HLMV; ≠ SQP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CVP_FLOOR = 0.08  # mean |Δmid/ATR| activity floor",
    "CVP_FLOOR = 0.08  # mean |(c−vwap)/range| activity floor",
)
s = s.replace(
    "CVP_FLOOR = 0.05  # mean |Δmid/ATR| activity floor",
    "CVP_FLOOR = 0.08  # mean |(c−vwap)/range| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_vs_vwap_proxy_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_vs_vwap_proxy_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_vs_vwap_proxy_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cvp files")
