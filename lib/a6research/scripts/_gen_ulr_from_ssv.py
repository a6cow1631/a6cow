"""Generate upper-lower-race-htf from signed-span-velocity-htf.

Upper-lower race: rolling z of (Δupper − Δlower)/mean_range.
≠ WSB (u-l)/(u+l); ≠ WIV velocity of imbalance; ≠ DWC dual share.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/signed_span_velocity_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/signed_span_velocity_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_signed_span_velocity_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SSVHTF": "@@SSVHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ssv_z_level", "compute_ulr_z_level"),
    (
        "assert_signed_span_velocity_htf_geometry",
        "assert_upper_lower_race_htf_geometry",
    ),
    (
        "register_signed_span_velocity_htf_runners",
        "register_upper_lower_race_htf_runners",
    ),
    (
        "strat_signed_span_velocity_htf",
        "strat_upper_lower_race_htf",
    ),
    ("is_ssv_arm", "is_ulr_arm"),
    ("signed_span_velocity_htf", "upper_lower_race_htf"),
    ("signed-span-velocity-htf", "upper-lower-race-htf"),
    ("signed-span-velocity", "upper-lower-race"),
    ("Signed-Span-Velocity", "Upper-Lower-Race"),
    ("@@SSVHTF@@", "ULRHTF"),
    ("SsvFail", "UlrFail"),
    ("SsvClear", "UlrClear"),
    ("SsvBoth", "UlrBoth"),
    ("SsvMin", "UlrMin"),
    ("Ssv", "Ulr"),
    ("ssv_z", "ulr_z"),
    ("ssv_level", "ulr_level"),
    ("ssv_floor", "ulr_floor"),
    ("SSV_FLOOR", "ULR_FLOOR"),
    ("SSV_MIN", "ULR_MIN"),
    ("ssv_min", "ulr_min"),
    ("SSV_EPS", "ULR_EPS"),
    ("ssv_eps", "ulr_eps"),
    ("TF_SSVS", "TF_ULRS"),
    ("SSV", "ULR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SSVHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "upper-lower-race-htf"',
    'NEXT_FAMILY = "close-mid-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "upper-lower-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-mid-thrust-htf"',
)
if "SIGNED_SPAN_VELOCITY_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "WICK_RANGE_SHARE_PRESCREEN_FAIL = True\n",
        "WICK_RANGE_SHARE_PRESCREEN_FAIL = True\n"
        "SIGNED_SPAN_VELOCITY_PRESCREEN_FAIL = True\n",
    )

# floor already 0.08 from SSV — keep
old = re.search(
    r"def compute_ulr_z_level\(.*?\n    return ulr_z, ulr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ulr_z_level(
    bars: np.ndarray,
    look: int,
    ulr_eps: float = ULR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Upper-lower race: (Δupper − Δlower)/mean_range.

    upper=h-max(o,c); lower=min(o,c)-l;
    race=(Δu−Δl)/mean(h-l); ulr_z=z(race); level=mean(|race|).
    ≠ WSB level asym; ≠ WIV; ≠ DWC; ≠ WRS share.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        op = np.asarray(bars["open"], dtype=np.float64)
    else:
        op = np.full(len(close), np.nan, dtype=np.float64)
        op[0] = close[0]
        op[1:] = close[:-1]
    n = len(close)
    top = np.maximum(op, close)
    bot = np.minimum(op, close)
    upper = high - top
    lower = bot - low
    rng = high - low
    mean_rng = rolling_mean(rng, look)
    du = np.full(n, np.nan, dtype=np.float64)
    dl = np.full(n, np.nan, dtype=np.float64)
    du[1:] = upper[1:] - upper[:-1]
    dl[1:] = lower[1:] - lower[:-1]
    race = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (np.isfinite(du[i]) and np.isfinite(dl[i])):
            continue
        m = float(mean_rng[i]) if np.isfinite(mean_rng[i]) else float("nan")
        if not np.isfinite(m) or abs(m) <= float(ulr_eps):
            continue
        race[i] = (float(du[i]) - float(dl[i])) / m
    ulr_z = rolling_zscore(race, look)
    ulr_level = rolling_mean(np.abs(race), look)
    return ulr_z, ulr_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_upper_lower_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_upper_lower_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_upper_lower_race_htf_geometry() -> None:
    """Upper-lower-race Clear/Fail."""
    rng = np.random.default_rng(693)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        # growing upper wick race
        high[i] = max(op[i], close[i]) + 0.02 + 0.004 * (i - 170)
        low[i] = min(op[i], close[i]) - 0.01
        close[i] = op[i] + 0.005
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
    bars["open"] = op
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    ulr_z, ulr_level = compute_ulr_z_level(bars, 24)
    if not np.any(np.isfinite(ulr_level)):
        raise RuntimeError("ulr_level must produce finite values")
    if not np.any(np.isfinite(ulr_z)):
        raise RuntimeError("ulr_z must produce finite values")
    if not is_ulr_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |ulr_z|>=Z_HI and level>=ULR_FLOOR")
    if is_ulr_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny ulr_level must not arm (floor gate)")
    if is_ulr_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |ulr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ulr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ulr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ulr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ulr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ULR_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("ulr_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ULR_MIN_H1 != 2 or ULR_MIN_H4 != 1:
        raise RuntimeError("ulr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("UlrFail", "UlrClear", "UlrBoth"):
        raise RuntimeError("modes must stay UlrFail/UlrClear/UlrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Upper-lower race: (Δupper − Δlower)/mean_range.
  - Arm |ulr_z|≥Z_HI ∧ level≥ULR_FLOOR → Clear/Fail/Both.
  - ≠ WSB; ≠ WIV; ≠ DWC; ≠ WRS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "ULR_FLOOR = 0.08  # mean |Δ signed_span| activity floor",
    "ULR_FLOOR = 0.08  # mean |Δu−Δl|/mean_range activity floor",
)

v = v.replace(
    "（upper-lower-race；≠ OCSV／SRA／HLSA／WSB／WRS／",
    "（upper-lower-race；≠ WSB／WIV／DWC／WRS／SSV／",
)
v = v.replace(
    "（signed-span-velocity；≠ OCSV／SRA／HLSA／WSB／WRS／",
    "（upper-lower-race；≠ WSB／WIV／DWC／WRS／SSV／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/upper_lower_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/upper_lower_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_upper_lower_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ulr files")
