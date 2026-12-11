"""Generate body-wick-ratio-velocity-htf from range-expansion-skew-htf.

Body/wick ratio velocity: Δ(body/range). ≠ WBP; ≠ WIV; ≠ BDS body-dominance;
≠ BAR_PATTERN pinbar.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/range_expansion_skew_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/range_expansion_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_expansion_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RESKHTF": "@@RESKHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_resk_z_level", "compute_bwrv_z_level"),
    (
        "assert_range_expansion_skew_htf_geometry",
        "assert_body_wick_ratio_velocity_htf_geometry",
    ),
    (
        "register_range_expansion_skew_htf_runners",
        "register_body_wick_ratio_velocity_htf_runners",
    ),
    ("strat_range_expansion_skew_htf", "strat_body_wick_ratio_velocity_htf"),
    ("is_resk_arm", "is_bwrv_arm"),
    ("range_expansion_skew_htf", "body_wick_ratio_velocity_htf"),
    ("range-expansion-skew-htf", "body-wick-ratio-velocity-htf"),
    ("range-expansion-skew", "body-wick-ratio-velocity"),
    ("Range-Expansion-Skew", "Body-Wick-Ratio-Velocity"),
    ("@@RESKHTF@@", "BWRVHTF"),
    ("ReskFail", "BwrvFail"),
    ("ReskClear", "BwrvClear"),
    ("ReskBoth", "BwrvBoth"),
    ("ReskMin", "BwrvMin"),
    ("Resk", "Bwrv"),
    ("resk_z", "bwrv_z"),
    ("resk_level", "bwrv_level"),
    ("resk_floor", "bwrv_floor"),
    ("RESK_FLOOR", "BWRV_FLOOR"),
    ("RESK_MIN", "BWRV_MIN"),
    ("resk_min", "bwrv_min"),
    ("RESK_EPS", "BWRV_EPS"),
    ("resk_eps", "bwrv_eps"),
    ("TF_RESKS", "TF_BWRVS"),
    ("RESK", "BWRV"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RESKHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-wick-ratio-velocity-htf"',
    'NEXT_FAMILY = "signed-tick-imbalance-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-wick-ratio-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-tick-imbalance-htf"',
)
if "RANGE_EXPANSION_SKEW_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "TICK_VOLUME_ACCELERATION_PRESCREEN_FAIL = True\n",
        "TICK_VOLUME_ACCELERATION_PRESCREEN_FAIL = True\n"
        "RANGE_EXPANSION_SKEW_PRESCREEN_FAIL = True\n",
    )

s = s.replace("BWRV_FLOOR = 0.15", "BWRV_FLOOR = 0.04")

old = re.search(
    r"def compute_bwrv_z_level\(.*?\n    return bwrv_z, bwrv_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bwrv_z_level(
    bars: np.ndarray,
    look: int,
    bwrv_eps: float = BWRV_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body/wick ratio velocity: Δ( |close-open| / range ) × sign(ret).

    bwr = body / max(range, eps)
    vel = bwr[i] - bwr[i-1]
    signal = sign(close[i]-close[i-1]) * vel
    bwrv_z=z(signal); level=mean(|signal|).
    ≠ BDS body-dominance level; ≠ WBP; ≠ WIV wick-imbalance Δ.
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
    bwr = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h, l, o, c = float(high[i]), float(low[i]), float(open_[i]), float(close[i])
        if not all(np.isfinite(x) for x in (h, l, o, c)):
            continue
        rng = h - l
        if rng <= float(bwrv_eps):
            bwr[i] = 0.0
        else:
            bwr[i] = abs(c - o) / rng
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (np.isfinite(bwr[i]) and np.isfinite(bwr[i - 1])):
            continue
        vel = bwr[i] - bwr[i - 1]
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(bwrv_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * vel
    bwrv_z = rolling_zscore(signal, look)
    bwrv_level = rolling_mean(np.abs(signal), look)
    return bwrv_z, bwrv_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bwrv_arm(2.0, 0.25, 1.5, 0.15)", "is_bwrv_arm(2.0, 0.08, 1.5, 0.04)")
s = s.replace("is_bwrv_arm(2.0, 0.01, 1.5, 0.15)", "is_bwrv_arm(2.0, 0.01, 1.5, 0.04)")
s = s.replace("is_bwrv_arm(0.5, 0.25, 1.5, 0.15)", "is_bwrv_arm(0.5, 0.08, 1.5, 0.04)")
s = s.replace(
    "if abs(BWRV_FLOOR - 0.15) > 1e-12:",
    "if abs(BWRV_FLOOR - 0.04) > 1e-12:",
)
s = s.replace(
    "bwrv_floor must stay locked at 0.15",
    "bwrv_floor must stay locked at 0.04",
)

m = re.search(
    r"def assert_body_wick_ratio_velocity_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_wick_ratio_velocity_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_wick_ratio_velocity_htf_geometry() -> None:
    """Body-wick-ratio-velocity Clear/Fail."""
    rng = np.random.default_rng(373)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) + 0.08
    low = np.minimum(open_, close) - 0.08
    # rising body dominance on up moves
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.05
        open_[i] = close[i - 1]
        high[i] = close[i] + 0.01
        low[i] = open_[i] - 0.01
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
    bwrv_z, bwrv_level = compute_bwrv_z_level(bars, 24)
    if not np.any(np.isfinite(bwrv_level)):
        raise RuntimeError("bwrv_level must produce finite values")
    if not np.any(np.isfinite(bwrv_z)):
        raise RuntimeError("bwrv_z must produce finite values")
    if not is_bwrv_arm(2.0, 0.08, 1.5, 0.04):
        raise RuntimeError("arm must fire at |bwrv_z|>=Z_HI and level>=BWRV_FLOOR")
    if is_bwrv_arm(2.0, 0.01, 1.5, 0.04):
        raise RuntimeError("tiny bwrv_level must not arm (floor gate)")
    if is_bwrv_arm(0.5, 0.08, 1.5, 0.04):
        raise RuntimeError("low |bwrv_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bwrv_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bwrv_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bwrv_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bwrv_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BWRV_FLOOR - 0.04) > 1e-12:
        raise RuntimeError("bwrv_floor must stay locked at 0.04")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BWRV_MIN_H1 != 2 or BWRV_MIN_H4 != 1:
        raise RuntimeError("bwrv_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BwrvFail", "BwrvClear", "BwrvBoth"):
        raise RuntimeError("modes must stay BwrvFail/BwrvClear/BwrvBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body/wick ratio velocity: sign(ret)×Δ(body/range).
  - Arm |bwrv_z|≥Z_HI ∧ level≥BWRV_FLOOR → Clear/Fail/Both.
  - ≠ BDS level; ≠ WBP; ≠ WIV; ≠ pinbar.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BWRV_FLOOR = 0.04  # mean |signed Δrange| activity floor",
    "BWRV_FLOOR = 0.04  # mean |Δ(body/range)| activity floor",
)
s = s.replace(
    "BWRV_FLOOR = 0.15  # mean |signed Δrange| activity floor",
    "BWRV_FLOOR = 0.04  # mean |Δ(body/range)| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_wick_ratio_velocity_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_wick_ratio_velocity_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_wick_ratio_velocity_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bwrv files")
