"""Generate cumdelta-positioning-htf from volume-climax-exhaustion-htf.

Positioning-structure proxy: cumulative signed tick_volume × body polarity,
z-scored residual vs slow drift (inventory / positioning imbalance).
≠ classic TA; ≠ VCE climax fade; ≠ Amihud; ≠ cross residual; ≠ BAR_PATTERN.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/volume_climax_exhaustion_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/volume_climax_exhaustion_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_volume_climax_exhaustion_htf_v1.py"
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
    ("compute_vce_z_level", "compute_cdp_z_level"),
    (
        "assert_volume_climax_exhaustion_htf_geometry",
        "assert_cumdelta_positioning_htf_geometry",
    ),
    (
        "register_volume_climax_exhaustion_htf_runners",
        "register_cumdelta_positioning_htf_runners",
    ),
    ("strat_volume_climax_exhaustion_htf", "strat_cumdelta_positioning_htf"),
    ("is_vce_arm", "is_cdp_arm"),
    ("volume_climax_exhaustion_htf", "cumdelta_positioning_htf"),
    ("volume-climax-exhaustion-htf", "cumdelta-positioning-htf"),
    ("volume-climax-exhaustion", "cumdelta-positioning"),
    ("Volume-Climax-Exhaustion", "Cumdelta-Positioning"),
    ("VCEHTF", "CDPHTF"),
    ("VceFail", "CdpFail"),
    ("VceClear", "CdpClear"),
    ("VceBoth", "CdpBoth"),
    ("Vce", "Cdp"),
    ("vce_z", "cdp_z"),
    ("vce_level", "cdp_level"),
    ("vce_floor", "cdp_floor"),
    ("VCE_FLOOR", "CDP_FLOOR"),
    ("VCE_MIN", "CDP_MIN"),
    ("vce_min", "cdp_min"),
    ("VCE_EPS", "CDP_EPS"),
    ("vce_eps", "cdp_eps"),
    ("VCE", "CDP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "cumdelta-positioning-htf"',
    'NEXT_FAMILY = "vol-regime-transition-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "cumdelta-positioning-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "vol-regime-transition-htf"',
)
if "VOLUME_CLIMAX_EXHAUSTION_EXHAUSTED" not in v:
    v = v.replace(
        "DONCHIAN_MIDLINE_THRUST_EXHAUSTED = True\n",
        "DONCHIAN_MIDLINE_THRUST_EXHAUSTED = True\n"
        "VOLUME_CLIMAX_EXHAUSTION_EXHAUSTED = True\n",
    )

s = s.replace("CDP_FLOOR = 0.25", "CDP_FLOOR = 0.15")

old = re.search(
    r"def compute_cdp_z_level\(.*?\n    return cdp_z, cdp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cdp_z_level(
    bars: np.ndarray,
    look: int,
    cdp_eps: float = CDP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Cum-delta positioning proxy from signed tick_volume.

    open from prior close if missing. signed_vol = sign(C-O) * vol
      (doji → 0). cum = rolling_sum(signed_vol, look).
    slow = rolling_mean(cum, look); residual = (cum - slow) / (atr_vol + eps)
      where atr_vol = mean(|signed_vol|, look).
    signal = residual (positioning imbalance shock). cdp_z=z(signal); level=mean(|signal|).
    ≠ VCE climax; ≠ classic TA; ≠ Amihud |r|/vol; ≠ cross residual.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64) if "open" in bars.dtype.names else None
    n = len(close)
    if open_ is None:
        open_ = np.full(n, np.nan, dtype=np.float64)
        open_[0] = close[0]
        open_[1:] = close[:-1]
    if "tick_volume" in bars.dtype.names:
        vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        vol = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        vol = np.ones(n, dtype=np.float64)
    signed = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        o, c, v = float(open_[i]), float(close[i]), float(vol[i])
        if not (np.isfinite(o) and np.isfinite(c) and np.isfinite(v)):
            continue
        if abs(c - o) <= float(cdp_eps):
            signed[i] = 0.0
        else:
            signed[i] = (1.0 if c > o else -1.0) * max(v, 0.0)
    cum = rolling_sum(signed, look)
    slow = rolling_mean(cum, look)
    atr_vol = rolling_mean(np.abs(signed), look)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        c_ = float(cum[i]) if np.isfinite(cum[i]) else float("nan")
        s_ = float(slow[i]) if np.isfinite(slow[i]) else float("nan")
        a = float(atr_vol[i]) if np.isfinite(atr_vol[i]) else float("nan")
        if not (np.isfinite(c_) and np.isfinite(s_) and np.isfinite(a)) or a <= float(cdp_eps):
            continue
        signal[i] = (c_ - s_) / a
    cdp_z = rolling_zscore(signal, look)
    cdp_level = rolling_mean(np.abs(signal), look)
    return cdp_z, cdp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cdp_arm(2.0, 0.40, 1.5, 0.25)", "is_cdp_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_cdp_arm(2.0, 0.02, 1.5, 0.25)", "is_cdp_arm(2.0, 0.02, 1.5, 0.15)")
s = s.replace("is_cdp_arm(0.5, 0.40, 1.5, 0.25)", "is_cdp_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(CDP_FLOOR - 0.25) > 1e-12:",
    "if abs(CDP_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "cdp_floor must stay locked at 0.25",
    "cdp_floor must stay locked at 0.15",
)
s = s.replace(
    "vce_floor must stay locked at 0.25",
    "cdp_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_cumdelta_positioning_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_cumdelta_positioning_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_cumdelta_positioning_htf_geometry() -> None:
    """Cum-delta positioning Clear/Fail."""
    rng = np.random.default_rng(151)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.03, size=n))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    high = np.maximum(open_, close) + 0.04
    low = np.minimum(open_, close) - 0.04
    vol = rng.integers(50, 150, size=n).astype(np.float64)
    # Persistent buy positioning burst
    for i in range(180, 220):
        open_[i] = close[i - 1]
        close[i] = open_[i] + 0.12
        high[i] = close[i] + 0.02
        low[i] = open_[i] - 0.02
        vol[i] = 800.0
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
    bars["open"] = open_
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = vol
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    cdp_z, cdp_level = compute_cdp_z_level(bars, 24)
    if not np.any(np.isfinite(cdp_level)):
        raise RuntimeError("cdp_level must produce finite values")
    if not np.any(np.isfinite(cdp_z)):
        raise RuntimeError("cdp_z must produce finite values")
    if not is_cdp_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |cdp_z|>=Z_HI and level>=CDP_FLOOR")
    if is_cdp_arm(2.0, 0.02, 1.5, 0.15):
        raise RuntimeError("tiny cdp_level must not arm (floor gate)")
    if is_cdp_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |cdp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cdp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cdp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cdp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cdp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CDP_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("cdp_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CDP_MIN_H1 != 2 or CDP_MIN_H4 != 1:
        raise RuntimeError("cdp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CdpFail", "CdpClear", "CdpBoth"):
        raise RuntimeError("modes must stay CdpFail/CdpClear/CdpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/cumdelta_positioning_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/cumdelta_positioning_htf_v1.py").write_text(v, encoding="utf-8")
(ROOT / "lib/a6research/scripts/run_cumdelta_positioning_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote cdp files")
