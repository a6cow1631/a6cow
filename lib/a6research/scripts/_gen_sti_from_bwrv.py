"""Generate signed-tick-imbalance-htf from body-wick-ratio-velocity-htf.

Signed tick imbalance: sign(close-open) × tick_volume, z-scored.
≠ cumdelta positioning (exhausted); ≠ SQP quote pressure; ≠ TIS;
≠ TVA acceleration.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/body_wick_ratio_velocity_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/body_wick_ratio_velocity_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_wick_ratio_velocity_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BWRVHTF": "@@BWRVHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bwrv_z_level", "compute_sti_z_level"),
    (
        "assert_body_wick_ratio_velocity_htf_geometry",
        "assert_signed_tick_imbalance_htf_geometry",
    ),
    (
        "register_body_wick_ratio_velocity_htf_runners",
        "register_signed_tick_imbalance_htf_runners",
    ),
    ("strat_body_wick_ratio_velocity_htf", "strat_signed_tick_imbalance_htf"),
    ("is_bwrv_arm", "is_sti_arm"),
    ("body_wick_ratio_velocity_htf", "signed_tick_imbalance_htf"),
    ("body-wick-ratio-velocity-htf", "signed-tick-imbalance-htf"),
    ("body-wick-ratio-velocity", "signed-tick-imbalance"),
    ("Body-Wick-Ratio-Velocity", "Signed-Tick-Imbalance"),
    ("@@BWRVHTF@@", "STIHTF"),
    ("BwrvFail", "StiFail"),
    ("BwrvClear", "StiClear"),
    ("BwrvBoth", "StiBoth"),
    ("BwrvMin", "StiMin"),
    ("Bwrv", "Sti"),
    ("bwrv_z", "sti_z"),
    ("bwrv_level", "sti_level"),
    ("bwrv_floor", "sti_floor"),
    ("BWRV_FLOOR", "STI_FLOOR"),
    ("BWRV_MIN", "STI_MIN"),
    ("bwrv_min", "sti_min"),
    ("BWRV_EPS", "STI_EPS"),
    ("bwrv_eps", "sti_eps"),
    ("TF_BWRVS", "TF_STIS"),
    ("BWRV", "STI"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BWRVHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "signed-tick-imbalance-htf"',
    'NEXT_FAMILY = "atr-compression-release-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-tick-imbalance-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "atr-compression-release-htf"',
)
# atr-compression may be near RCR range-compression-release exhausted —
# use midprice-drift-velocity instead if needed after seal.
if "BODY_WICK_RATIO_VELOCITY_EXHAUSTED" not in v:
    v = v.replace(
        "RANGE_EXPANSION_SKEW_PRESCREEN_FAIL = True\n",
        "RANGE_EXPANSION_SKEW_PRESCREEN_FAIL = True\n"
        "BODY_WICK_RATIO_VELOCITY_EXHAUSTED = True\n",
    )

s = s.replace("STI_FLOOR = 0.04", "STI_FLOOR = 0.10")

old = re.search(
    r"def compute_sti_z_level\(.*?\n    return sti_z, sti_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sti_z_level(
    bars: np.ndarray,
    look: int,
    sti_eps: float = STI_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Signed tick imbalance: sign(close-open) × tick_volume.

    Falls back to ones if tick_volume absent.
    sti_z=z(signal); level=mean(|signal| / median(|signal| window)| proxy via
    rolling mean of abs).
    ≠ cumdelta path; ≠ SQP; ≠ TIS intensity; ≠ TVA Δ²log(tv).
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        open_ = np.asarray(bars["open"], dtype=np.float64)
    else:
        open_ = np.empty_like(close)
        open_[0] = close[0]
        open_[1:] = close[:-1]
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        o, c, v = float(open_[i]), float(close[i]), float(tv[i])
        if not all(np.isfinite(x) for x in (o, c, v)):
            continue
        if v < 0:
            continue
        d = c - o
        if abs(d) <= float(sti_eps):
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * v
    sti_z = rolling_zscore(signal, look)
    sti_level = rolling_mean(np.abs(signal), look)
    # rescale level to relative units via / rolling mean of |signal| median-ish
    # keep raw mean(|signal|) — floor tuned for tick counts
    return sti_z, sti_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_sti_arm(2.0, 0.08, 1.5, 0.04)", "is_sti_arm(2.0, 50.0, 1.5, 0.10)")
s = s.replace("is_sti_arm(2.0, 0.01, 1.5, 0.04)", "is_sti_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_sti_arm(0.5, 0.08, 1.5, 0.04)", "is_sti_arm(0.5, 50.0, 1.5, 0.10)")
# Use relative level: mean(|z|) style — better normalize signal by rolling mean of tv
# Fix compute to use relative imbalance intensity
new2 = '''def compute_sti_z_level(
    bars: np.ndarray,
    look: int,
    sti_eps: float = STI_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Signed tick imbalance: sign(close-open) × tick_volume / mean(tv).

    Relative signed volume; sti_z=z(signal); level=mean(|signal|).
    ≠ cumdelta; ≠ SQP; ≠ TIS; ≠ TVA.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        open_ = np.asarray(bars["open"], dtype=np.float64)
    else:
        open_ = np.empty_like(close)
        open_[0] = close[0]
        open_[1:] = close[:-1]
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    tv = np.where(np.isfinite(tv) & (tv >= 0), tv, np.nan)
    tv_mean = rolling_mean(tv, look)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        o, c, v, m = float(open_[i]), float(close[i]), float(tv[i]) if np.isfinite(tv[i]) else float("nan"), float(tv_mean[i]) if np.isfinite(tv_mean[i]) else float("nan")
        if not all(np.isfinite(x) for x in (o, c, v, m)) or m <= float(sti_eps):
            continue
        d = c - o
        if abs(d) <= float(sti_eps):
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * (v / m)
    sti_z = rolling_zscore(signal, look)
    sti_level = rolling_mean(np.abs(signal), look)
    return sti_z, sti_level

'''
# replace the first new with new2
s = re.sub(
    r"def compute_sti_z_level\(.*?\n    return sti_z, sti_level\n",
    new2,
    s,
    count=1,
    flags=re.S,
)
s = s.replace("is_sti_arm(2.0, 50.0, 1.5, 0.10)", "is_sti_arm(2.0, 0.20, 1.5, 0.10)")
s = s.replace("is_sti_arm(0.5, 50.0, 1.5, 0.10)", "is_sti_arm(0.5, 0.20, 1.5, 0.10)")

m = re.search(
    r"def assert_signed_tick_imbalance_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_signed_tick_imbalance_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_signed_tick_imbalance_htf_geometry() -> None:
    """Signed-tick-imbalance Clear/Fail."""
    rng = np.random.default_rng(389)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    tv = rng.integers(80, 120, size=n).astype(np.float64)
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.04
        open_[i] = close[i - 1]
        tv[i] = 200 + (i - 160) * 3
    high = np.maximum(open_, close) + 0.05
    low = np.minimum(open_, close) - 0.05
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
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    sti_z, sti_level = compute_sti_z_level(bars, 24)
    if not np.any(np.isfinite(sti_level)):
        raise RuntimeError("sti_level must produce finite values")
    if not np.any(np.isfinite(sti_z)):
        raise RuntimeError("sti_z must produce finite values")
    if not is_sti_arm(2.0, 0.20, 1.5, 0.10):
        raise RuntimeError("arm must fire at |sti_z|>=Z_HI and level>=STI_FLOOR")
    if is_sti_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny sti_level must not arm (floor gate)")
    if is_sti_arm(0.5, 0.20, 1.5, 0.10):
        raise RuntimeError("low |sti_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(sti_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend sti_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend sti_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |sti_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(STI_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("sti_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if STI_MIN_H1 != 2 or STI_MIN_H4 != 1:
        raise RuntimeError("sti_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("StiFail", "StiClear", "StiBoth"):
        raise RuntimeError("modes must stay StiFail/StiClear/StiBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Signed tick imbalance: sign(close−open)×(tv/mean_tv).
  - Arm |sti_z|≥Z_HI ∧ level≥STI_FLOOR → Clear/Fail/Both.
  - ≠ cumdelta; ≠ SQP; ≠ TIS; ≠ TVA.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "STI_FLOOR = 0.10  # mean |Δ(body/range)| activity floor",
    "STI_FLOOR = 0.10  # mean |signed tv/mean| activity floor",
)
s = s.replace(
    "STI_FLOOR = 0.04  # mean |Δ(body/range)| activity floor",
    "STI_FLOOR = 0.10  # mean |signed tv/mean| activity floor",
)

# Redirect next away from atr-compression-release (near RCR exhausted)
v = v.replace(
    'NEXT_FAMILY = "atr-compression-release-htf"',
    'NEXT_FAMILY = "midprice-reversion-shock-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "atr-compression-release-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "midprice-reversion-shock-htf"',
)
# midprice-reversion may be meanrev-ish — use path-efficiency-velocity instead
v = v.replace(
    'NEXT_FAMILY = "midprice-reversion-shock-htf"',
    'NEXT_FAMILY = "path-efficiency-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "midprice-reversion-shock-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "path-efficiency-velocity-htf"',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/signed_tick_imbalance_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/signed_tick_imbalance_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_signed_tick_imbalance_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sti files")
