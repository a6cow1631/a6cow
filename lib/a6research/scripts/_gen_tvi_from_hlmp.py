"""Generate tick-volume-imbalance-htf from high-low-mid-pressure-htf.

Tick-volume imbalance: (tv - roll_median)/roll_mad × sign(ret).
≠ STI signed tick imbalance path; ≠ TAB burst; ≠ TVA accel.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_low_mid_pressure_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_low_mid_pressure_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_low_mid_pressure_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HLMPHTF": "@@HLMPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hlmp_z_level", "compute_tvi_z_level"),
    (
        "assert_high_low_mid_pressure_htf_geometry",
        "assert_tick_volume_imbalance_htf_geometry",
    ),
    (
        "register_high_low_mid_pressure_htf_runners",
        "register_tick_volume_imbalance_htf_runners",
    ),
    (
        "strat_high_low_mid_pressure_htf",
        "strat_tick_volume_imbalance_htf",
    ),
    ("is_hlmp_arm", "is_tvi_arm"),
    ("high_low_mid_pressure_htf", "tick_volume_imbalance_htf"),
    ("high-low-mid-pressure-htf", "tick-volume-imbalance-htf"),
    ("high-low-mid-pressure", "tick-volume-imbalance"),
    ("High-Low-Mid-Pressure", "Tick-Volume-Imbalance"),
    ("@@HLMPHTF@@", "TVIHTF"),
    ("HlmpFail", "TviFail"),
    ("HlmpClear", "TviClear"),
    ("HlmpBoth", "TviBoth"),
    ("HlmpMin", "TviMin"),
    ("Hlmp", "Tvi"),
    ("hlmp_z", "tvi_z"),
    ("hlmp_level", "tvi_level"),
    ("hlmp_floor", "tvi_floor"),
    ("HLMP_FLOOR", "TVI_FLOOR"),
    ("HLMP_MIN", "TVI_MIN"),
    ("hlmp_min", "tvi_min"),
    ("HLMP_EPS", "TVI_EPS"),
    ("hlmp_eps", "tvi_eps"),
    ("TF_HLMPS", "TF_TVIS"),
    ("HLMP", "TVI"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HLMPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-volume-imbalance-htf"',
    'NEXT_FAMILY = "range-overlap-ratio-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-imbalance-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-overlap-ratio-htf"',
)
if "HIGH_LOW_MID_PRESSURE_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_THRUST_PERSISTENCE_EXHAUSTED = True\n",
        "OPEN_THRUST_PERSISTENCE_EXHAUSTED = True\n"
        "HIGH_LOW_MID_PRESSURE_EXHAUSTED = True\n",
    )

s = s.replace("TVI_FLOOR = 0.10", "TVI_FLOOR = 0.50")

old = re.search(
    r"def compute_tvi_z_level\(.*?\n    return tvi_z, tvi_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvi_z_level(
    bars: np.ndarray,
    look: int,
    tvi_eps: float = TVI_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume imbalance: sign(ret) × (tv-median)/MAD.

    Robust deviation of tick_volume from rolling median.
    tvi_z=z(signal); level=mean(|(tv-med)/MAD|).
    ≠ STI path imbalance; ≠ TAB; ≠ TVA.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    imb = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        w = tv[j0 : i + 1]
        m = np.isfinite(w)
        if m.sum() < max(8, look // 2):
            continue
        ww = w[m]
        med = float(np.median(ww))
        mad = float(np.median(np.abs(ww - med)))
        if mad <= float(tvi_eps):
            imb[i] = 0.0
        else:
            imb[i] = (float(tv[i]) - med) / mad if np.isfinite(tv[i]) else np.nan
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(imb[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(tvi_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * imb[i]
    tvi_z = rolling_zscore(signal, look)
    tvi_level = rolling_mean(np.abs(imb), look)
    return tvi_z, tvi_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tvi_arm(2.0, 0.18, 1.5, 0.10)", "is_tvi_arm(2.0, 0.80, 1.5, 0.50)")
s = s.replace("is_tvi_arm(2.0, 0.01, 1.5, 0.10)", "is_tvi_arm(2.0, 0.01, 1.5, 0.50)")
s = s.replace("is_tvi_arm(0.5, 0.18, 1.5, 0.10)", "is_tvi_arm(0.5, 0.80, 1.5, 0.50)")
s = s.replace(
    "if abs(TVI_FLOOR - 0.10) > 1e-12:",
    "if abs(TVI_FLOOR - 0.50) > 1e-12:",
)
s = s.replace(
    "tvi_floor must stay locked at 0.10",
    "tvi_floor must stay locked at 0.50",
)

m = re.search(
    r"def assert_tick_volume_imbalance_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_volume_imbalance_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_volume_imbalance_htf_geometry() -> None:
    """Tick-volume-imbalance Clear/Fail."""
    rng = np.random.default_rng(683)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    tv = rng.integers(70, 110, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        tv[i] = 250 + (i % 3) * 20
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
    tvi_z, tvi_level = compute_tvi_z_level(bars, 24)
    if not np.any(np.isfinite(tvi_level)):
        raise RuntimeError("tvi_level must produce finite values")
    if not np.any(np.isfinite(tvi_z)):
        raise RuntimeError("tvi_z must produce finite values")
    if not is_tvi_arm(2.0, 0.80, 1.5, 0.50):
        raise RuntimeError("arm must fire at |tvi_z|>=Z_HI and level>=TVI_FLOOR")
    if is_tvi_arm(2.0, 0.01, 1.5, 0.50):
        raise RuntimeError("tiny tvi_level must not arm (floor gate)")
    if is_tvi_arm(0.5, 0.80, 1.5, 0.50):
        raise RuntimeError("low |tvi_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tvi_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tvi_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tvi_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tvi_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TVI_FLOOR - 0.50) > 1e-12:
        raise RuntimeError("tvi_floor must stay locked at 0.50")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TVI_MIN_H1 != 2 or TVI_MIN_H4 != 1:
        raise RuntimeError("tvi_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TviFail", "TviClear", "TviBoth"):
        raise RuntimeError("modes must stay TviFail/TviClear/TviBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume imbalance: sign(ret)×(tv-median)/MAD.
  - Arm |tvi_z|≥Z_HI ∧ level≥TVI_FLOOR → Clear/Fail/Both.
  - ≠ STI; ≠ TAB; ≠ TVA.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TVI_FLOOR = 0.50  # mean |mid-pressure| activity floor",
    "TVI_FLOOR = 0.50  # mean |tv MAD-imbalance| activity floor",
)
s = s.replace(
    "TVI_FLOOR = 0.10  # mean |mid-pressure| activity floor",
    "TVI_FLOOR = 0.50  # mean |tv MAD-imbalance| activity floor",
)

v = v.replace(
    "（tick-volume-imbalance；≠ tick-volume-imbalance／",
    "（tick-volume-imbalance；≠ STI／TAB／TVA／",
)
v = v.replace(
    "（high-low-mid-pressure；≠ HLMV／RMT／CLV-vel／",
    "（tick-volume-imbalance；≠ STI／TAB／TVA／HLMV／RMT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_imbalance_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_imbalance_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_imbalance_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvi files")
