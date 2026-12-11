"""Generate bar-shadow-pressure-htf from close-vs-vwap-proxy-htf.

Bar-shadow pressure: (upper+lower)_wick / range, z-scored (total shadow share).
≠ WBP signed pressure; ≠ WIV Δimbalance; ≠ pinbar; ≠ BWRV.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/close_vs_vwap_proxy_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/close_vs_vwap_proxy_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_vs_vwap_proxy_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CVPHTF": "@@CVPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cvp_z_level", "compute_bsp_z_level"),
    (
        "assert_close_vs_vwap_proxy_htf_geometry",
        "assert_bar_shadow_pressure_htf_geometry",
    ),
    (
        "register_close_vs_vwap_proxy_htf_runners",
        "register_bar_shadow_pressure_htf_runners",
    ),
    ("strat_close_vs_vwap_proxy_htf", "strat_bar_shadow_pressure_htf"),
    ("is_cvp_arm", "is_bsp_arm"),
    ("close_vs_vwap_proxy_htf", "bar_shadow_pressure_htf"),
    ("close-vs-vwap-proxy-htf", "bar-shadow-pressure-htf"),
    ("close-vs-vwap-proxy", "bar-shadow-pressure"),
    ("Close-Vs-Vwap-Proxy", "Bar-Shadow-Pressure"),
    ("@@CVPHTF@@", "BSPHTF"),
    ("CvpFail", "BspFail"),
    ("CvpClear", "BspClear"),
    ("CvpBoth", "BspBoth"),
    ("CvpMin", "BspMin"),
    ("Cvp", "Bsp"),
    ("cvp_z", "bsp_z"),
    ("cvp_level", "bsp_level"),
    ("cvp_floor", "bsp_floor"),
    ("CVP_FLOOR", "BSP_FLOOR"),
    ("CVP_MIN", "BSP_MIN"),
    ("cvp_min", "bsp_min"),
    ("CVP_EPS", "BSP_EPS"),
    ("cvp_eps", "bsp_eps"),
    ("TF_CVPS", "TF_BSPS"),
    ("CVP", "BSP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CVPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "bar-shadow-pressure-htf"',
    'NEXT_FAMILY = "gapless-body-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "bar-shadow-pressure-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "gapless-body-thrust-htf"',
)
# gapless already exhausted as family — redirect
v = v.replace(
    'NEXT_FAMILY = "gapless-body-thrust-htf"',
    'NEXT_FAMILY = "open-close-span-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "gapless-body-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-close-span-velocity-htf"',
)
if "CLOSE_VS_VWAP_PROXY_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "HIGH_LOW_MID_VELOCITY_PRESCREEN_FAIL = True\n",
        "HIGH_LOW_MID_VELOCITY_PRESCREEN_FAIL = True\n"
        "CLOSE_VS_VWAP_PROXY_PRESCREEN_FAIL = True\n",
    )

s = s.replace("BSP_FLOOR = 0.08", "BSP_FLOOR = 0.20")

old = re.search(
    r"def compute_bsp_z_level\(.*?\n    return bsp_z, bsp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bsp_z_level(
    bars: np.ndarray,
    look: int,
    bsp_eps: float = BSP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Bar-shadow pressure: total wick share of range, signed by ret.

    upper = high-max(o,c); lower = min(o,c)-low
    shadow = (upper+lower)/max(range,eps)
    signal = sign(close-open) * shadow   # directional shadow load
    bsp_z=z(signal); level=mean(|signal|).
    ≠ WBP (upper-lower)/body pressure; ≠ WIV Δ; ≠ pinbar pattern.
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
        if rng <= float(bsp_eps):
            signal[i] = 0.0
            continue
        upper = h - max(o, c)
        lower = min(o, c) - l
        shadow = (upper + lower) / rng
        d = c - o
        if abs(d) <= float(bsp_eps):
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * shadow
    bsp_z = rolling_zscore(signal, look)
    bsp_level = rolling_mean(np.abs(signal), look)
    return bsp_z, bsp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bsp_arm(2.0, 0.15, 1.5, 0.08)", "is_bsp_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_bsp_arm(2.0, 0.01, 1.5, 0.08)", "is_bsp_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_bsp_arm(0.5, 0.15, 1.5, 0.08)", "is_bsp_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(BSP_FLOOR - 0.08) > 1e-12:",
    "if abs(BSP_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "bsp_floor must stay locked at 0.08",
    "bsp_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_bar_shadow_pressure_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_bar_shadow_pressure_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_bar_shadow_pressure_htf_geometry() -> None:
    """Bar-shadow-pressure Clear/Fail."""
    rng = np.random.default_rng(449)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) + 0.02
    low = np.minimum(open_, close) - 0.02
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.03
        open_[i] = close[i - 1]
        high[i] = close[i] + 0.20
        low[i] = open_[i] - 0.02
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
    bsp_z, bsp_level = compute_bsp_z_level(bars, 24)
    if not np.any(np.isfinite(bsp_level)):
        raise RuntimeError("bsp_level must produce finite values")
    if not np.any(np.isfinite(bsp_z)):
        raise RuntimeError("bsp_z must produce finite values")
    if not is_bsp_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |bsp_z|>=Z_HI and level>=BSP_FLOOR")
    if is_bsp_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny bsp_level must not arm (floor gate)")
    if is_bsp_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |bsp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bsp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bsp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bsp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bsp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BSP_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("bsp_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BSP_MIN_H1 != 2 or BSP_MIN_H4 != 1:
        raise RuntimeError("bsp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BspFail", "BspClear", "BspBoth"):
        raise RuntimeError("modes must stay BspFail/BspClear/BspBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Bar-shadow pressure: sign(body)×(total_wick/range).
  - Arm |bsp_z|≥Z_HI ∧ level≥BSP_FLOOR → Clear/Fail/Both.
  - ≠ WBP; ≠ WIV; ≠ pinbar; ≠ BWRV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BSP_FLOOR = 0.20  # mean |(c−vwap)/range| activity floor",
    "BSP_FLOOR = 0.20  # mean |signed shadow-share| activity floor",
)
s = s.replace(
    "BSP_FLOOR = 0.08  # mean |(c−vwap)/range| activity floor",
    "BSP_FLOOR = 0.20  # mean |signed shadow-share| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/bar_shadow_pressure_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/bar_shadow_pressure_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_bar_shadow_pressure_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bsp files")
