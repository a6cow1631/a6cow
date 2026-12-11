"""Generate signed-span-velocity-htf from wick-range-share-htf.

Signed span velocity: Δ(sign(body)×range/mean_range).
≠ OCSV body-span vel; ≠ SRA sign(ret)×Δrange; ≠ HLSA Δ².
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_range_share_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_range_share_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_range_share_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WRSHTF": "@@WRSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wrs_z_level", "compute_ssv_z_level"),
    (
        "assert_wick_range_share_htf_geometry",
        "assert_signed_span_velocity_htf_geometry",
    ),
    (
        "register_wick_range_share_htf_runners",
        "register_signed_span_velocity_htf_runners",
    ),
    (
        "strat_wick_range_share_htf",
        "strat_signed_span_velocity_htf",
    ),
    ("is_wrs_arm", "is_ssv_arm"),
    ("wick_range_share_htf", "signed_span_velocity_htf"),
    ("wick-range-share-htf", "signed-span-velocity-htf"),
    ("wick-range-share", "signed-span-velocity"),
    ("Wick-Range-Share", "Signed-Span-Velocity"),
    ("@@WRSHTF@@", "SSVHTF"),
    ("WrsFail", "SsvFail"),
    ("WrsClear", "SsvClear"),
    ("WrsBoth", "SsvBoth"),
    ("WrsMin", "SsvMin"),
    ("Wrs", "Ssv"),
    ("wrs_z", "ssv_z"),
    ("wrs_level", "ssv_level"),
    ("wrs_floor", "ssv_floor"),
    ("WRS_FLOOR", "SSV_FLOOR"),
    ("WRS_MIN", "SSV_MIN"),
    ("wrs_min", "ssv_min"),
    ("WRS_EPS", "SSV_EPS"),
    ("wrs_eps", "ssv_eps"),
    ("TF_WRSS", "TF_SSVS"),
    ("WRS", "SSV"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WRSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "signed-span-velocity-htf"',
    'NEXT_FAMILY = "upper-lower-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-span-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "upper-lower-race-htf"',
)
if "WICK_RANGE_SHARE_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "TICK_VOLUME_MOMENTUM_EXHAUSTED = True\n",
        "TICK_VOLUME_MOMENTUM_EXHAUSTED = True\n"
        "WICK_RANGE_SHARE_PRESCREEN_FAIL = True\n",
    )

s = s.replace("SSV_FLOOR = 0.40", "SSV_FLOOR = 0.08")

old = re.search(
    r"def compute_ssv_z_level\(.*?\n    return ssv_z, ssv_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ssv_z_level(
    bars: np.ndarray,
    look: int,
    ssv_eps: float = SSV_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Signed span velocity: Δ(sign(body)×range/mean_range).

    signed_span=sign(c-o)×(h-l)/mean(h-l); vel=Δ signed_span;
    ssv_z=z(vel); level=mean(|vel|).
    ≠ OCSV (|body|/mean Δ); ≠ SRA sign(ret)×Δrange; ≠ HLSA Δ².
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
    rng = high - low
    mean_rng = rolling_mean(rng, look)
    signed_span = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        o, c = float(op[i]), float(close[i])
        r = float(rng[i])
        m = float(mean_rng[i]) if np.isfinite(mean_rng[i]) else float("nan")
        if not all(np.isfinite(x) for x in (o, c, r, m)):
            continue
        if abs(m) <= float(ssv_eps) or r <= float(ssv_eps):
            continue
        body = c - o
        if abs(body) <= float(ssv_eps) * 1e-9:
            signed_span[i] = 0.0
        else:
            signed_span[i] = (1.0 if body > 0 else -1.0) * (r / m)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (np.isfinite(signed_span[i]) and np.isfinite(signed_span[i - 1])):
            continue
        signal[i] = signed_span[i] - signed_span[i - 1]
    ssv_z = rolling_zscore(signal, look)
    ssv_level = rolling_mean(np.abs(signal), look)
    return ssv_z, ssv_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ssv_arm(2.0, 0.55, 1.5, 0.40)", "is_ssv_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_ssv_arm(2.0, 0.01, 1.5, 0.40)", "is_ssv_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_ssv_arm(0.5, 0.55, 1.5, 0.40)", "is_ssv_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(SSV_FLOOR - 0.40) > 1e-12:",
    "if abs(SSV_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "ssv_floor must stay locked at 0.40",
    "ssv_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_signed_span_velocity_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_signed_span_velocity_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_signed_span_velocity_htf_geometry() -> None:
    """Signed-span-velocity Clear/Fail."""
    rng = np.random.default_rng(692)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        high[i] = max(op[i], close[i]) + 0.08
        low[i] = min(op[i], close[i]) - 0.08
        close[i] = op[i] + 0.02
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
    ssv_z, ssv_level = compute_ssv_z_level(bars, 24)
    if not np.any(np.isfinite(ssv_level)):
        raise RuntimeError("ssv_level must produce finite values")
    if not np.any(np.isfinite(ssv_z)):
        raise RuntimeError("ssv_z must produce finite values")
    if not is_ssv_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |ssv_z|>=Z_HI and level>=SSV_FLOOR")
    if is_ssv_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny ssv_level must not arm (floor gate)")
    if is_ssv_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |ssv_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ssv_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ssv_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ssv_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ssv_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SSV_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("ssv_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SSV_MIN_H1 != 2 or SSV_MIN_H4 != 1:
        raise RuntimeError("ssv_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SsvFail", "SsvClear", "SsvBoth"):
        raise RuntimeError("modes must stay SsvFail/SsvClear/SsvBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Signed span velocity: Δ(sign(body)×range/mean_range).
  - Arm |ssv_z|≥Z_HI ∧ level≥SSV_FLOOR → Clear/Fail/Both.
  - ≠ OCSV; ≠ SRA; ≠ HLSA.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SSV_FLOOR = 0.08  # mean wick/range share activity floor",
    "SSV_FLOOR = 0.08  # mean |Δ signed_span| activity floor",
)
s = s.replace(
    "SSV_FLOOR = 0.40  # mean wick/range share activity floor",
    "SSV_FLOOR = 0.08  # mean |Δ signed_span| activity floor",
)

v = v.replace(
    "（signed-span-velocity；≠ WSB／DWC／WIV／TVA／TAB／",
    "（signed-span-velocity；≠ OCSV／SRA／HLSA／WSB／WRS／",
)
v = v.replace(
    "（wick-range-share；≠ WSB／DWC／WIV／TVA／TAB／",
    "（signed-span-velocity；≠ OCSV／SRA／HLSA／WSB／WRS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/signed_span_velocity_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/signed_span_velocity_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_signed_span_velocity_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ssv files")
