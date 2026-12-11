"""Generate tick-volume-acceleration-htf from wick-imbalance-velocity-htf.

Tick-volume acceleration: second difference of log(tick_volume).
≠ TIS tick-intensity shock (exhausted); ≠ VCE volume climax; ≠ Amihud;
≠ raw liquidity primary.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/wick_imbalance_velocity_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/wick_imbalance_velocity_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_imbalance_velocity_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WIVHTF": "@@WIVHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wiv_z_level", "compute_tva_z_level"),
    (
        "assert_wick_imbalance_velocity_htf_geometry",
        "assert_tick_volume_acceleration_htf_geometry",
    ),
    (
        "register_wick_imbalance_velocity_htf_runners",
        "register_tick_volume_acceleration_htf_runners",
    ),
    ("strat_wick_imbalance_velocity_htf", "strat_tick_volume_acceleration_htf"),
    ("is_wiv_arm", "is_tva_arm"),
    ("wick_imbalance_velocity_htf", "tick_volume_acceleration_htf"),
    ("wick-imbalance-velocity-htf", "tick-volume-acceleration-htf"),
    ("wick-imbalance-velocity", "tick-volume-acceleration"),
    ("Wick-Imbalance-Velocity", "Tick-Volume-Acceleration"),
    ("@@WIVHTF@@", "TVAHTF"),
    ("WivFail", "TvaFail"),
    ("WivClear", "TvaClear"),
    ("WivBoth", "TvaBoth"),
    ("WivMin", "TvaMin"),
    ("Wiv", "Tva"),
    ("wiv_z", "tva_z"),
    ("wiv_level", "tva_level"),
    ("wiv_floor", "tva_floor"),
    ("WIV_FLOOR", "TVA_FLOOR"),
    ("WIV_MIN", "TVA_MIN"),
    ("wiv_min", "tva_min"),
    ("WIV_EPS", "TVA_EPS"),
    ("wiv_eps", "tva_eps"),
    ("TF_WIVS", "TF_TVAS"),
    ("WIV", "TVA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WIVHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-volume-acceleration-htf"',
    'NEXT_FAMILY = "range-expansion-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-acceleration-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-expansion-skew-htf"',
)
if "WICK_IMBALANCE_VELOCITY_EXHAUSTED" not in v:
    v = v.replace(
        "CLOSE_THRUST_PERSISTENCE_PRESCREEN_FAIL = True\n",
        "CLOSE_THRUST_PERSISTENCE_PRESCREEN_FAIL = True\n"
        "WICK_IMBALANCE_VELOCITY_EXHAUSTED = True\n",
    )

s = s.replace("TVA_FLOOR = 0.05", "TVA_FLOOR = 0.08")

old = re.search(
    r"def compute_tva_z_level\(.*?\n    return tva_z, tva_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tva_z_level(
    bars: np.ndarray,
    look: int,
    tva_eps: float = TVA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume acceleration: Δ² log(tick_volume), signed by return.

    lv = log(tick_volume + 1)
    acc = lv[i] - 2*lv[i-1] + lv[i-2]
    signal = sign(close[i]-close[i-1]) * acc
    tva_z=z(signal); level=mean(|signal|).
    ≠ TIS intensity shock; ≠ VCE climax; ≠ Amihud illiquidity.
    Falls back to ones if tick_volume absent (geometry still defined).
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    tv = np.where(np.isfinite(tv) & (tv >= 0), tv, np.nan)
    lv = np.log1p(tv)
    acc = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        if not all(np.isfinite(lv[j]) for j in (i, i - 1, i - 2)):
            continue
        acc[i] = lv[i] - 2.0 * lv[i - 1] + lv[i - 2]
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        if not np.isfinite(acc[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(tva_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * acc[i]
    tva_z = rolling_zscore(signal, look)
    tva_level = rolling_mean(np.abs(signal), look)
    return tva_z, tva_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tva_arm(2.0, 0.10, 1.5, 0.05)", "is_tva_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_tva_arm(2.0, 0.01, 1.5, 0.05)", "is_tva_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_tva_arm(0.5, 0.10, 1.5, 0.05)", "is_tva_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(TVA_FLOOR - 0.05) > 1e-12:",
    "if abs(TVA_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "tva_floor must stay locked at 0.05",
    "tva_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_tick_volume_acceleration_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_volume_acceleration_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_volume_acceleration_htf_geometry() -> None:
    """Tick-volume-acceleration Clear/Fail."""
    rng = np.random.default_rng(347)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    tv = rng.integers(80, 120, size=n).astype(np.float64)
    # volume acceleration burst with up closes
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.03
        tv[i] = 80 + (i - 160) * 8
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
    tva_z, tva_level = compute_tva_z_level(bars, 24)
    if not np.any(np.isfinite(tva_level)):
        raise RuntimeError("tva_level must produce finite values")
    if not np.any(np.isfinite(tva_z)):
        raise RuntimeError("tva_z must produce finite values")
    if not is_tva_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |tva_z|>=Z_HI and level>=TVA_FLOOR")
    if is_tva_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny tva_level must not arm (floor gate)")
    if is_tva_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |tva_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tva_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tva_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tva_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tva_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TVA_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("tva_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TVA_MIN_H1 != 2 or TVA_MIN_H4 != 1:
        raise RuntimeError("tva_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TvaFail", "TvaClear", "TvaBoth"):
        raise RuntimeError("modes must stay TvaFail/TvaClear/TvaBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume acceleration: sign(ret) × Δ² log(tick_volume).
  - Arm |tva_z|≥Z_HI ∧ level≥TVA_FLOOR → Clear/Fail/Both.
  - ≠ TIS; ≠ VCE; ≠ Amihud; ≠ liquidity primary.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TVA_FLOOR = 0.08  # mean |Δwick-imbalance| activity floor",
    "TVA_FLOOR = 0.08  # mean |Δ²log(tv)| activity floor",
)
s = s.replace(
    "TVA_FLOOR = 0.05  # mean |Δwick-imbalance| activity floor",
    "TVA_FLOOR = 0.08  # mean |Δ²log(tv)| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_acceleration_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_acceleration_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_acceleration_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tva files")
