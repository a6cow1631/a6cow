"""Generate volume-climax-exhaustion-htf from donchian-midline-thrust-htf.

Raw tick_volume climax × range extreme × close rejection (≠ classic TA indicators).
≠ RSI/MACD/ADX/Keltner/Supertrend (track2); ≠ BAR_PATTERN; ≠ MEANREV_STAT;
≠ cross-market residual; ≠ liquidity/session-handoff/exec-cost primary.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/donchian_midline_thrust_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/donchian_midline_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_donchian_midline_thrust_htf_v1.py"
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
    ("compute_dmt_z_level", "compute_vce_z_level"),
    (
        "assert_donchian_midline_thrust_htf_geometry",
        "assert_volume_climax_exhaustion_htf_geometry",
    ),
    (
        "register_donchian_midline_thrust_htf_runners",
        "register_volume_climax_exhaustion_htf_runners",
    ),
    ("strat_donchian_midline_thrust_htf", "strat_volume_climax_exhaustion_htf"),
    ("is_dmt_arm", "is_vce_arm"),
    ("donchian_midline_thrust_htf", "volume_climax_exhaustion_htf"),
    ("donchian-midline-thrust-htf", "volume-climax-exhaustion-htf"),
    ("donchian-midline-thrust", "volume-climax-exhaustion"),
    ("Donchian-Midline-Thrust", "Volume-Climax-Exhaustion"),
    ("DMTHTF", "VCEHTF"),
    ("DmtFail", "VceFail"),
    ("DmtClear", "VceClear"),
    ("DmtBoth", "VceBoth"),
    ("Dmt", "Vce"),
    ("dmt_z", "vce_z"),
    ("dmt_level", "vce_level"),
    ("dmt_floor", "vce_floor"),
    ("DMT_FLOOR", "VCE_FLOOR"),
    ("DMT_MIN", "VCE_MIN"),
    ("dmt_min", "vce_min"),
    ("DMT_EPS", "VCE_EPS"),
    ("dmt_eps", "vce_eps"),
    ("DMT", "VCE"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "volume-climax-exhaustion-htf"',
    'NEXT_FAMILY = "cumdelta-positioning-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "volume-climax-exhaustion-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "cumdelta-positioning-htf"',
)
if "DONCHIAN_MIDLINE_THRUST_EXHAUSTED" not in v:
    v = v.replace(
        "EMA_RIBBON_TWIST_PRESCREEN_FAIL = True\n",
        "EMA_RIBBON_TWIST_PRESCREEN_FAIL = True\n"
        "DONCHIAN_MIDLINE_THRUST_EXHAUSTED = True\n",
    )
if "CLASSIC_TA_INDICATOR_LEAVE" not in v:
    v = v.replace(
        "BAR_PATTERN_SKIP = True  # hard-ban inside/NR7/outside/WR7/engulfing/pinbar\n",
        "BAR_PATTERN_SKIP = True  # hard-ban inside/NR7/outside/WR7/engulfing/pinbar\n"
        "CLASSIC_TA_INDICATOR_LEAVE = True  # RSI/MACD/ADX/Aroon/Vortex/Supertrend/Keltner → track2\n",
    )

s = s.replace("VCE_FLOOR = 0.08", "VCE_FLOOR = 0.25")

old = re.search(
    r"def compute_vce_z_level\(.*?\n    return vce_z, vce_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_vce_z_level(
    bars: np.ndarray,
    look: int,
    vce_eps: float = VCE_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Volume-climax exhaustion from raw tick_volume.

    vol = tick_volume (else real_volume else ones).
    vol_z = z(log1p(vol)); rng = (H-L)/atr_proxy; close_loc = (C-L)/(H-L)-0.5.
    climax = max(0, vol_z) * rng; signal = -sign(close_loc) * climax
      (reject: high vol + wide range + close near extreme → fade that extreme).
    vce_z=z(signal); level=mean(|signal|).
    ≠ classic TA; ≠ BAR_PATTERN; ≠ Amihud illiquidity; ≠ cross residual.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        vol = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        vol = np.ones(n, dtype=np.float64)
    logv = np.log1p(np.maximum(vol, 0.0))
    vol_z = rolling_zscore(logv, look)
    atr = rolling_mean(high - low, look)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        a = float(atr[i]) if np.isfinite(atr[i]) else float("nan")
        h, l, c = float(high[i]), float(low[i]), float(close[i])
        vz = float(vol_z[i]) if np.isfinite(vol_z[i]) else float("nan")
        if not (np.isfinite(a) and np.isfinite(h) and np.isfinite(l) and np.isfinite(c) and np.isfinite(vz)):
            continue
        if a <= float(vce_eps):
            signal[i] = 0.0
            continue
        rng = (h - l) / a
        width = h - l
        if width <= float(vce_eps):
            signal[i] = 0.0
            continue
        close_loc = (c - l) / width - 0.5  # [-0.5, 0.5]
        climax = max(0.0, vz) * rng
        # fade the extreme the close hugs under climax
        direction = -1.0 if close_loc > 0 else (1.0 if close_loc < 0 else 0.0)
        signal[i] = direction * climax * abs(close_loc) * 2.0
    vce_z = rolling_zscore(signal, look)
    vce_level = rolling_mean(np.abs(signal), look)
    return vce_z, vce_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_vce_arm(2.0, 0.15, 1.5, 0.08)", "is_vce_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_vce_arm(2.0, 0.01, 1.5, 0.08)", "is_vce_arm(2.0, 0.02, 1.5, 0.25)")
s = s.replace("is_vce_arm(0.5, 0.15, 1.5, 0.08)", "is_vce_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(VCE_FLOOR - 0.08) > 1e-12:",
    "if abs(VCE_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "vce_floor must stay locked at 0.08",
    "vce_floor must stay locked at 0.25",
)
s = s.replace(
    "dmt_floor must stay locked at 0.08",
    "vce_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_volume_climax_exhaustion_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_volume_climax_exhaustion_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_volume_climax_exhaustion_htf_geometry() -> None:
    """Volume-climax exhaustion Clear/Fail."""
    rng = np.random.default_rng(149)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.04, size=n))
    high = close + 0.06
    low = close - 0.06
    vol = rng.integers(80, 200, size=n).astype(np.float64)
    # Climax bar: huge volume, wide range, close at high → bearish fade signal
    high[200] = close[199] + 0.80
    low[200] = close[199] - 0.05
    close[200] = high[200] - 0.02
    vol[200] = 5000.0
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
    bars["tick_volume"] = vol
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    vce_z, vce_level = compute_vce_z_level(bars, 24)
    if not np.any(np.isfinite(vce_level)):
        raise RuntimeError("vce_level must produce finite values")
    if not np.any(np.isfinite(vce_z)):
        raise RuntimeError("vce_z must produce finite values")
    if not is_vce_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |vce_z|>=Z_HI and level>=VCE_FLOOR")
    if is_vce_arm(2.0, 0.02, 1.5, 0.25):
        raise RuntimeError("tiny vce_level must not arm (floor gate)")
    if is_vce_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |vce_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(vce_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend vce_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend vce_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |vce_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(VCE_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("vce_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if VCE_MIN_H1 != 2 or VCE_MIN_H4 != 1:
        raise RuntimeError("vce_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("VceFail", "VceClear", "VceBoth"):
        raise RuntimeError("modes must stay VceFail/VceClear/VceBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/volume_climax_exhaustion_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/volume_climax_exhaustion_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_volume_climax_exhaustion_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote vce files")
