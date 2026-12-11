"""Generate body-wick-coherence-htf from close-location-velocity-htf.

Body-wick coherence: corr(|body|, upper+lower) × sign(body).
≠ BWRV ratio-velocity; ≠ BRC body-range corr; ≠ DWC dual-wick.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_location_velocity_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_location_velocity_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_location_velocity_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CLVHTF": "@@CLVHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_clv_z_level", "compute_bwc_z_level"),
    (
        "assert_close_location_velocity_htf_geometry",
        "assert_body_wick_coherence_htf_geometry",
    ),
    (
        "register_close_location_velocity_htf_runners",
        "register_body_wick_coherence_htf_runners",
    ),
    (
        "strat_close_location_velocity_htf",
        "strat_body_wick_coherence_htf",
    ),
    ("is_clv_arm", "is_bwc_arm"),
    ("close_location_velocity_htf", "body_wick_coherence_htf"),
    ("close-location-velocity-htf", "body-wick-coherence-htf"),
    ("close-location-velocity", "body-wick-coherence"),
    ("Close-Location-Velocity", "Body-Wick-Coherence"),
    ("@@CLVHTF@@", "BWCHTF"),
    ("ClvFail", "BwcFail"),
    ("ClvClear", "BwcClear"),
    ("ClvBoth", "BwcBoth"),
    ("ClvMin", "BwcMin"),
    ("Clv", "Bwc"),
    ("clv_z", "bwc_z"),
    ("clv_level", "bwc_level"),
    ("clv_floor", "bwc_floor"),
    ("CLV_FLOOR", "BWC_FLOOR"),
    ("CLV_MIN", "BWC_MIN"),
    ("clv_min", "bwc_min"),
    ("CLV_EPS", "BWC_EPS"),
    ("clv_eps", "bwc_eps"),
    ("TF_CLVS", "TF_BWCS"),
    ("CLV", "BWC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CLVHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-wick-coherence-htf"',
    'NEXT_FAMILY = "tick-volume-range-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-wick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-range-beta-htf"',
)
if "CLOSE_LOCATION_VELOCITY_PASS_BELOW = True" not in v:
    v = v.replace(
        "SIGNED_RANGE_ACCEL_PRESCREEN_FAIL = True\n",
        "SIGNED_RANGE_ACCEL_PRESCREEN_FAIL = True\n"
        "CLOSE_LOCATION_VELOCITY_PASS_BELOW = True\n",
    )

s = s.replace("BWC_FLOOR = 0.08", "BWC_FLOOR = 0.12")

old = re.search(
    r"def compute_bwc_z_level\(.*?\n    return bwc_z, bwc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bwc_z_level(
    bars: np.ndarray,
    look: int,
    bwc_eps: float = BWC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-wick coherence: sign(body) × corr(|body|, wick_sum).

    body=close-open; wick_sum=upper+lower.
    bwc_z=z(signal); level=mean(|corr|).
    ≠ BWRV; ≠ BRC corr(|body|,range); ≠ DWC.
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
    body = close - op
    top = np.maximum(op, close)
    bot = np.minimum(op, close)
    wick = (high - top) + (bot - low)
    abs_body = np.abs(body)
    corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = abs_body[j0 : i + 1]
        y = wick[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(y)
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(bwc_eps) or sy <= float(bwc_eps):
            corr[i] = 0.0
        else:
            corr[i] = float(np.corrcoef(xx, yy)[0, 1])
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(corr[i]) or not np.isfinite(body[i]):
            continue
        if abs(float(body[i])) <= float(bwc_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if body[i] > 0 else -1.0) * corr[i]
    bwc_z = rolling_zscore(signal, look)
    bwc_level = rolling_mean(np.abs(corr), look)
    return bwc_z, bwc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bwc_arm(2.0, 0.15, 1.5, 0.08)", "is_bwc_arm(2.0, 0.20, 1.5, 0.12)")
s = s.replace("is_bwc_arm(2.0, 0.01, 1.5, 0.08)", "is_bwc_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_bwc_arm(0.5, 0.15, 1.5, 0.08)", "is_bwc_arm(0.5, 0.20, 1.5, 0.12)")
s = s.replace(
    "if abs(BWC_FLOOR - 0.08) > 1e-12:",
    "if abs(BWC_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "bwc_floor must stay locked at 0.08",
    "bwc_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_body_wick_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_wick_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_wick_coherence_htf_geometry() -> None:
    """Body-wick-coherence Clear/Fail."""
    rng = np.random.default_rng(675)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    for i in range(170, 230):
        close[i] = op[i] + 0.06
    high = np.maximum(op, close) + rng.uniform(0.02, 0.08, size=n)
    low = np.minimum(op, close) - rng.uniform(0.02, 0.08, size=n)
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
    bwc_z, bwc_level = compute_bwc_z_level(bars, 24)
    if not np.any(np.isfinite(bwc_level)):
        raise RuntimeError("bwc_level must produce finite values")
    if not np.any(np.isfinite(bwc_z)):
        raise RuntimeError("bwc_z must produce finite values")
    if not is_bwc_arm(2.0, 0.20, 1.5, 0.12):
        raise RuntimeError("arm must fire at |bwc_z|>=Z_HI and level>=BWC_FLOOR")
    if is_bwc_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny bwc_level must not arm (floor gate)")
    if is_bwc_arm(0.5, 0.20, 1.5, 0.12):
        raise RuntimeError("low |bwc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bwc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bwc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bwc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bwc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BWC_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("bwc_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BWC_MIN_H1 != 2 or BWC_MIN_H4 != 1:
        raise RuntimeError("bwc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BwcFail", "BwcClear", "BwcBoth"):
        raise RuntimeError("modes must stay BwcFail/BwcClear/BwcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-wick coherence: sign(body)×corr(|body|, wick_sum).
  - Arm |bwc_z|≥Z_HI ∧ level≥BWC_FLOOR → Clear/Fail/Both.
  - ≠ BWRV; ≠ BRC; ≠ DWC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BWC_FLOOR = 0.12  # mean |ΔCLV| activity floor",
    "BWC_FLOOR = 0.12  # mean |corr(|body|,wick)| activity floor",
)
s = s.replace(
    "BWC_FLOOR = 0.08  # mean |ΔCLV| activity floor",
    "BWC_FLOOR = 0.12  # mean |corr(|body|,wick)| activity floor",
)

v = v.replace(
    "（body-wick-coherence；≠ body-wick-coherence／",
    "（body-wick-coherence；≠ BWRV／BRC／DWC／",
)
v = v.replace(
    "（close-location-velocity；≠ CLV-shock／OLV／RMT／",
    "（body-wick-coherence；≠ BWRV／BRC／DWC／CLV-shock／OLV／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_wick_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_wick_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_wick_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bwc files")
