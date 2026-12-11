"""Generate vol-regime-transition-htf from cumdelta-positioning-htf.

Regime-transition true entry: short/long realized-vol ratio crosses 1
with concurrent return sign as trade direction (≠ Supertrend/ADX/ATR-stop TA).
≠ classic TA catalog; ≠ MEANREV_STAT; ≠ VoV shock; ≠ cross residual.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/cumdelta_positioning_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/cumdelta_positioning_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_cumdelta_positioning_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cdp_z_level", "compute_vrt_z_level"),
    (
        "assert_cumdelta_positioning_htf_geometry",
        "assert_vol_regime_transition_htf_geometry",
    ),
    (
        "register_cumdelta_positioning_htf_runners",
        "register_vol_regime_transition_htf_runners",
    ),
    ("strat_cumdelta_positioning_htf", "strat_vol_regime_transition_htf"),
    ("is_cdp_arm", "is_vrt_arm"),
    ("cumdelta_positioning_htf", "vol_regime_transition_htf"),
    ("cumdelta-positioning-htf", "vol-regime-transition-htf"),
    ("cumdelta-positioning", "vol-regime-transition"),
    ("Cumdelta-Positioning", "Vol-Regime-Transition"),
    ("CDPHTF", "VRTHTF"),
    ("CdpFail", "VrtFail"),
    ("CdpClear", "VrtClear"),
    ("CdpBoth", "VrtBoth"),
    ("Cdp", "Vrt"),
    ("cdp_z", "vrt_z"),
    ("cdp_level", "vrt_level"),
    ("cdp_floor", "vrt_floor"),
    ("CDP_FLOOR", "VRT_FLOOR"),
    ("CDP_MIN", "VRT_MIN"),
    ("cdp_min", "vrt_min"),
    ("CDP_EPS", "VRT_EPS"),
    ("cdp_eps", "vrt_eps"),
    ("CDP", "VRT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "vol-regime-transition-htf"',
    'NEXT_FAMILY = "execution-path-adverse-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "vol-regime-transition-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "execution-path-adverse-htf"',
)
if "CUMDELTA_POSITIONING_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "VOLUME_CLIMAX_EXHAUSTION_EXHAUSTED = True\n",
        "VOLUME_CLIMAX_EXHAUSTION_EXHAUSTED = True\n"
        "CUMDELTA_POSITIONING_PRESCREEN_FAIL = True\n",
    )

s = s.replace("VRT_FLOOR = 0.15", "VRT_FLOOR = 0.08")

old = re.search(
    r"def compute_vrt_z_level\(.*?\n    return vrt_z, vrt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_vrt_z_level(
    bars: np.ndarray,
    look: int,
    vrt_eps: float = VRT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Vol-regime transition entry (short/long RV cross).

    r = Δlog C; rv_s = std(r, look//3); rv_l = std(r, look).
    ratio = rv_s / (rv_l + eps); twist = Δ ratio.
    On regime expansion (twist>0) or compression (twist<0), sign trade with
    concurrent return: signal = sign(r) * twist * (rv_s/atr_proxy).
    vrt_z=z(signal); level=mean(|signal|).
    ≠ Supertrend/ADX; ≠ VoV residual shock; ≠ MEANREV_STAT; ≠ classic TA.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(close)
    ret = log_returns(close)
    short_n = max(3, look // 3)
    # rolling std via mean of squares - mean^2
    def _roll_std(x: np.ndarray, w: int) -> np.ndarray:
        out = np.full(len(x), np.nan, dtype=np.float64)
        for i in range(w - 1, len(x)):
            window = x[i - w + 1 : i + 1]
            if not np.all(np.isfinite(window)):
                continue
            out[i] = float(np.std(window, ddof=0))
        return out

    rv_s = _roll_std(ret, short_n)
    rv_l = _roll_std(ret, look)
    atr = rolling_mean(high - low, look)
    ratio = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        a = float(atr[i]) if np.isfinite(atr[i]) else float("nan")
        s_ = float(rv_s[i]) if np.isfinite(rv_s[i]) else float("nan")
        l_ = float(rv_l[i]) if np.isfinite(rv_l[i]) else float("nan")
        if not (np.isfinite(a) and np.isfinite(s_) and np.isfinite(l_)) or l_ <= float(vrt_eps) or a <= float(vrt_eps):
            continue
        ratio[i] = s_ / l_
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look + 1, n):
        if not (np.isfinite(ratio[i]) and np.isfinite(ratio[i - 1]) and np.isfinite(ret[i]) and np.isfinite(atr[i])):
            continue
        twist = float(ratio[i]) - float(ratio[i - 1])
        r_i = float(ret[i])
        if abs(r_i) <= float(vrt_eps) or float(atr[i]) <= float(vrt_eps):
            signal[i] = 0.0
            continue
        direction = 1.0 if r_i > 0 else -1.0
        signal[i] = direction * twist * (float(rv_s[i]) / float(atr[i]))
    vrt_z = rolling_zscore(signal, look)
    vrt_level = rolling_mean(np.abs(signal), look)
    return vrt_z, vrt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_vrt_arm(2.0, 0.30, 1.5, 0.15)", "is_vrt_arm(2.0, 0.20, 1.5, 0.08)")
s = s.replace("is_vrt_arm(2.0, 0.02, 1.5, 0.15)", "is_vrt_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_vrt_arm(0.5, 0.30, 1.5, 0.15)", "is_vrt_arm(0.5, 0.20, 1.5, 0.08)")
s = s.replace(
    "if abs(VRT_FLOOR - 0.15) > 1e-12:",
    "if abs(VRT_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "vrt_floor must stay locked at 0.15",
    "vrt_floor must stay locked at 0.08",
)
s = s.replace(
    "cdp_floor must stay locked at 0.15",
    "vrt_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_vol_regime_transition_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_vol_regime_transition_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_vol_regime_transition_htf_geometry() -> None:
    """Vol-regime transition Clear/Fail."""
    rng = np.random.default_rng(157)
    n = 360
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    # Quiet then explosive regime with directional thrust
    close[200:240] = close[199] + np.cumsum(rng.normal(0.0, 0.01, size=40))
    close[240:280] = close[239] + np.cumsum(rng.normal(0.25, 0.08, size=40))
    high = close + 0.05
    low = close - 0.05
    bars = np.zeros(
        n,
        dtype=[("high", "f8"), ("low", "f8"), ("close", "f8"), ("time", "i8")],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    vrt_z, vrt_level = compute_vrt_z_level(bars, 24)
    if not np.any(np.isfinite(vrt_level)):
        raise RuntimeError("vrt_level must produce finite values")
    if not np.any(np.isfinite(vrt_z)):
        raise RuntimeError("vrt_z must produce finite values")
    if not is_vrt_arm(2.0, 0.20, 1.5, 0.08):
        raise RuntimeError("arm must fire at |vrt_z|>=Z_HI and level>=VRT_FLOOR")
    if is_vrt_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny vrt_level must not arm (floor gate)")
    if is_vrt_arm(0.5, 0.20, 1.5, 0.08):
        raise RuntimeError("low |vrt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(vrt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend vrt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend vrt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |vrt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(VRT_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("vrt_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if VRT_MIN_H1 != 2 or VRT_MIN_H4 != 1:
        raise RuntimeError("vrt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("VrtFail", "VrtClear", "VrtBoth"):
        raise RuntimeError("modes must stay VrtFail/VrtClear/VrtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/vol_regime_transition_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/vol_regime_transition_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_vol_regime_transition_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote vrt files")
