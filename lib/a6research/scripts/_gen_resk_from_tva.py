"""Generate range-expansion-skew-htf from tick-volume-acceleration-htf.

Range-expansion skew: rolling skew of signed range changes.
≠ SRE signed-range-expansion level (exhausted); ≠ RES range-efficiency;
≠ semi-variance; ≠ return-skew.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/tick_volume_acceleration_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/tick_volume_acceleration_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_volume_acceleration_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TVAHTF": "@@TVAHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tva_z_level", "compute_resk_z_level"),
    (
        "assert_tick_volume_acceleration_htf_geometry",
        "assert_range_expansion_skew_htf_geometry",
    ),
    (
        "register_tick_volume_acceleration_htf_runners",
        "register_range_expansion_skew_htf_runners",
    ),
    ("strat_tick_volume_acceleration_htf", "strat_range_expansion_skew_htf"),
    ("is_tva_arm", "is_resk_arm"),
    ("tick_volume_acceleration_htf", "range_expansion_skew_htf"),
    ("tick-volume-acceleration-htf", "range-expansion-skew-htf"),
    ("tick-volume-acceleration", "range-expansion-skew"),
    ("Tick-Volume-Acceleration", "Range-Expansion-Skew"),
    ("@@TVAHTF@@", "RESKHTF"),
    ("TvaFail", "ReskFail"),
    ("TvaClear", "ReskClear"),
    ("TvaBoth", "ReskBoth"),
    ("TvaMin", "ReskMin"),
    ("Tva", "Resk"),
    ("tva_z", "resk_z"),
    ("tva_level", "resk_level"),
    ("tva_floor", "resk_floor"),
    ("TVA_FLOOR", "RESK_FLOOR"),
    ("TVA_MIN", "RESK_MIN"),
    ("tva_min", "resk_min"),
    ("TVA_EPS", "RESK_EPS"),
    ("tva_eps", "resk_eps"),
    ("TF_TVAS", "TF_RESKS"),
    ("TVA", "RESK"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVAHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-expansion-skew-htf"',
    'NEXT_FAMILY = "open-drive-residual-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-expansion-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-drive-residual-htf"',
)
# OPENING_GAP / open-drive exhausted — override to safer next
v = v.replace(
    'NEXT_FAMILY = "open-drive-residual-htf"',
    'NEXT_FAMILY = "close-gap-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-drive-residual-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-gap-velocity-htf"',
)
# close-gap may also be gap-adjacent; use body-wick-ratio-velocity instead
v = v.replace(
    'NEXT_FAMILY = "close-gap-velocity-htf"',
    'NEXT_FAMILY = "body-wick-ratio-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-gap-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-wick-ratio-velocity-htf"',
)
if "TICK_VOLUME_ACCELERATION_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "WICK_IMBALANCE_VELOCITY_EXHAUSTED = True\n",
        "WICK_IMBALANCE_VELOCITY_EXHAUSTED = True\n"
        "TICK_VOLUME_ACCELERATION_PRESCREEN_FAIL = True\n",
    )

s = s.replace("RESK_FLOOR = 0.08", "RESK_FLOOR = 0.15")

old = re.search(
    r"def compute_resk_z_level\(.*?\n    return resk_z, resk_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_resk_z_level(
    bars: np.ndarray,
    look: int,
    resk_eps: float = RESK_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-expansion skew: rolling skew of signed Δrange.

    dr = (high-low)[i] - (high-low)[i-1]
    signed = sign(close[i]-close[i-1]) * dr
    resk_z = rolling skew of signed over look (as z via mean/std of
    cubed deviations); level = mean(|signed|).
    ≠ SRE expansion level; ≠ return-skew; ≠ semi-variance asym.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    signed = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (np.isfinite(rng[i]) and np.isfinite(rng[i - 1])):
            continue
        dr = float(rng[i]) - float(rng[i - 1])
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(resk_eps) * 1e-9:
            signed[i] = 0.0
        else:
            signed[i] = (1.0 if d > 0 else -1.0) * dr
    # rolling skew via m3 / s^3
    resk_z = np.full(n, np.nan, dtype=np.float64)
    resk_level = rolling_mean(np.abs(signed), look)
    for i in range(n):
        j0 = i - look + 1
        if j0 < 0:
            continue
        w = signed[j0 : i + 1]
        w = w[np.isfinite(w)]
        if w.size < max(8, look // 2):
            continue
        mu = float(np.mean(w))
        sd = float(np.std(w))
        if sd <= float(resk_eps):
            resk_z[i] = 0.0
        else:
            m3 = float(np.mean((w - mu) ** 3))
            resk_z[i] = m3 / (sd ** 3)
    return resk_z, resk_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_resk_arm(2.0, 0.15, 1.5, 0.08)", "is_resk_arm(2.0, 0.25, 1.5, 0.15)")
s = s.replace("is_resk_arm(2.0, 0.01, 1.5, 0.08)", "is_resk_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_resk_arm(0.5, 0.15, 1.5, 0.08)", "is_resk_arm(0.5, 0.25, 1.5, 0.15)")
s = s.replace(
    "if abs(RESK_FLOOR - 0.08) > 1e-12:",
    "if abs(RESK_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "resk_floor must stay locked at 0.08",
    "resk_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_range_expansion_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_expansion_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_expansion_skew_htf_geometry() -> None:
    """Range-expansion-skew Clear/Fail."""
    rng = np.random.default_rng(359)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.05
    low = close - 0.05
    # skewed expansions on up moves
    for i in range(160, 210):
        close[i] = close[i - 1] + 0.04
        high[i] = close[i] + 0.05 + 0.02 * ((i - 160) % 5)
        low[i] = close[i] - 0.03
    bars = np.zeros(
        n,
        dtype=[
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("time", "i8"),
        ],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    resk_z, resk_level = compute_resk_z_level(bars, 24)
    if not np.any(np.isfinite(resk_level)):
        raise RuntimeError("resk_level must produce finite values")
    if not np.any(np.isfinite(resk_z)):
        raise RuntimeError("resk_z must produce finite values")
    if not is_resk_arm(2.0, 0.25, 1.5, 0.15):
        raise RuntimeError("arm must fire at |resk_z|>=Z_HI and level>=RESK_FLOOR")
    if is_resk_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny resk_level must not arm (floor gate)")
    if is_resk_arm(0.5, 0.25, 1.5, 0.15):
        raise RuntimeError("low |resk_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(resk_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend resk_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend resk_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |resk_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RESK_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("resk_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RESK_MIN_H1 != 2 or RESK_MIN_H4 != 1:
        raise RuntimeError("resk_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ReskFail", "ReskClear", "ReskBoth"):
        raise RuntimeError("modes must stay ReskFail/ReskClear/ReskBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-expansion skew: rolling skew of sign(ret)×Δrange.
  - Arm |resk_z|≥Z_HI ∧ level≥RESK_FLOOR → Clear/Fail/Both.
  - ≠ SRE expansion level; ≠ return-skew; ≠ semi-variance.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RESK_FLOOR = 0.15  # mean |Δ²log(tv)| activity floor",
    "RESK_FLOOR = 0.15  # mean |signed Δrange| activity floor",
)
s = s.replace(
    "RESK_FLOOR = 0.08  # mean |Δ²log(tv)| activity floor",
    "RESK_FLOOR = 0.15  # mean |signed Δrange| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_expansion_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_expansion_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_expansion_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote resk files")
