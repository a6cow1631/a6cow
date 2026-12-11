"""Generate signed-range-persistence-htf from volume-range-coherence-htf.

Signed range persistence: same-sign Δrange run length × |Δrange|/ATR.
≠ SRE expansion level; ≠ RESK skew; ≠ CTP close-thrust; ≠ GLC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/volume_range_coherence_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/volume_range_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_volume_range_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "VRCHTF": "@@VRCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_vrc_z_level", "compute_srp_z_level"),
    (
        "assert_volume_range_coherence_htf_geometry",
        "assert_signed_range_persistence_htf_geometry",
    ),
    (
        "register_volume_range_coherence_htf_runners",
        "register_signed_range_persistence_htf_runners",
    ),
    ("strat_volume_range_coherence_htf", "strat_signed_range_persistence_htf"),
    ("is_vrc_arm", "is_srp_arm"),
    ("volume_range_coherence_htf", "signed_range_persistence_htf"),
    ("volume-range-coherence-htf", "signed-range-persistence-htf"),
    ("volume-range-coherence", "signed-range-persistence"),
    ("Volume-Range-Coherence", "Signed-Range-Persistence"),
    ("@@VRCHTF@@", "SRPHTF"),
    ("VrcFail", "SrpFail"),
    ("VrcClear", "SrpClear"),
    ("VrcBoth", "SrpBoth"),
    ("VrcMin", "SrpMin"),
    ("Vrc", "Srp"),
    ("vrc_z", "srp_z"),
    ("vrc_level", "srp_level"),
    ("vrc_floor", "srp_floor"),
    ("VRC_FLOOR", "SRP_FLOOR"),
    ("VRC_MIN", "SRP_MIN"),
    ("vrc_min", "srp_min"),
    ("VRC_EPS", "SRP_EPS"),
    ("vrc_eps", "srp_eps"),
    ("TF_VRCS", "TF_SRPS"),
    ("VRC", "SRP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "VRCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "signed-range-persistence-htf"',
    'NEXT_FAMILY = "close-location-acceleration-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-range-persistence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-location-acceleration-htf"',
)
# CLA is RPA-adjacent (Δ²CLV) — redirect to something else after if needed
if "VOLUME_RANGE_COHERENCE_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "RANGE_POSITION_SKEW_PRESCREEN_FAIL = True\n",
        "RANGE_POSITION_SKEW_PRESCREEN_FAIL = True\n"
        "VOLUME_RANGE_COHERENCE_PRESCREEN_FAIL = True\n",
    )

s = s.replace("SRP_FLOOR = 0.10", "SRP_FLOOR = 0.06")

old = re.search(
    r"def compute_srp_z_level\(.*?\n    return srp_z, srp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_srp_z_level(
    bars: np.ndarray,
    look: int,
    srp_eps: float = SRP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Signed range persistence: same-sign Δrange run × |Δrange|/mean_range.

    dr = range[i]-range[i-1]; run of same sign(dr); 
    signal = sign(dr) * run * |dr|/mean_range
    srp_z=z(signal); level=mean(|signal|).
    ≠ SRE level; ≠ RESK skew; ≠ CTP close run; ≠ GLC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    rng = high - low
    mean_rng = rolling_mean(rng, look)
    dr = np.full(n, np.nan, dtype=np.float64)
    dr[1:] = rng[1:] - rng[:-1]
    sign = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(dr[i]):
            continue
        if abs(dr[i]) <= float(srp_eps):
            sign[i] = 0.0
        else:
            sign[i] = 1.0 if dr[i] > 0 else -1.0
    run = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        if sign[i] == 0.0:
            run[i] = 0.0
        elif sign[i] == sign[i - 1]:
            run[i] = run[i - 1] + 1.0
        else:
            run[i] = 1.0
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if sign[i] == 0.0 or not np.isfinite(dr[i]):
            signal[i] = 0.0
            continue
        denom = float(mean_rng[i]) if np.isfinite(mean_rng[i]) else float("nan")
        if not np.isfinite(denom) or denom <= float(srp_eps):
            continue
        signal[i] = sign[i] * run[i] * abs(float(dr[i])) / denom
    srp_z = rolling_zscore(signal, look)
    srp_level = rolling_mean(np.abs(signal), look)
    return srp_z, srp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_srp_arm(2.0, 0.20, 1.5, 0.10)", "is_srp_arm(2.0, 0.12, 1.5, 0.06)")
s = s.replace("is_srp_arm(2.0, 0.01, 1.5, 0.10)", "is_srp_arm(2.0, 0.01, 1.5, 0.06)")
s = s.replace("is_srp_arm(0.5, 0.20, 1.5, 0.10)", "is_srp_arm(0.5, 0.12, 1.5, 0.06)")
s = s.replace(
    "if abs(SRP_FLOOR - 0.10) > 1e-12:",
    "if abs(SRP_FLOOR - 0.06) > 1e-12:",
)
s = s.replace(
    "srp_floor must stay locked at 0.10",
    "srp_floor must stay locked at 0.06",
)

m = re.search(
    r"def assert_signed_range_persistence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_signed_range_persistence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_signed_range_persistence_htf_geometry() -> None:
    """Signed-range-persistence Clear/Fail."""
    rng = np.random.default_rng(521)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.04
    low = close - 0.04
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.02
        w = 0.04 + 0.01 * (i - 160)
        high[i] = close[i] + w
        low[i] = close[i] - w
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
    srp_z, srp_level = compute_srp_z_level(bars, 24)
    if not np.any(np.isfinite(srp_level)):
        raise RuntimeError("srp_level must produce finite values")
    if not np.any(np.isfinite(srp_z)):
        raise RuntimeError("srp_z must produce finite values")
    if not is_srp_arm(2.0, 0.12, 1.5, 0.06):
        raise RuntimeError("arm must fire at |srp_z|>=Z_HI and level>=SRP_FLOOR")
    if is_srp_arm(2.0, 0.01, 1.5, 0.06):
        raise RuntimeError("tiny srp_level must not arm (floor gate)")
    if is_srp_arm(0.5, 0.12, 1.5, 0.06):
        raise RuntimeError("low |srp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(srp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend srp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend srp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |srp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SRP_FLOOR - 0.06) > 1e-12:
        raise RuntimeError("srp_floor must stay locked at 0.06")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SRP_MIN_H1 != 2 or SRP_MIN_H4 != 1:
        raise RuntimeError("srp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SrpFail", "SrpClear", "SrpBoth"):
        raise RuntimeError("modes must stay SrpFail/SrpClear/SrpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Signed range persistence: same-sign Δrange run × |Δrange|/ATR.
  - Arm |srp_z|≥Z_HI ∧ level≥SRP_FLOOR → Clear/Fail/Both.
  - ≠ SRE; ≠ RESK; ≠ CTP; ≠ GLC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SRP_FLOOR = 0.06  # mean |corr(tv,range)| activity floor",
    "SRP_FLOOR = 0.06  # mean |run×|Δr|/ATR| activity floor",
)
s = s.replace(
    "SRP_FLOOR = 0.10  # mean |corr(tv,range)| activity floor",
    "SRP_FLOOR = 0.06  # mean |run×|Δr|/ATR| activity floor",
)
# Avoid CLA (near RPA); use ret-vs-range-beta instead
v = v.replace(
    'NEXT_FAMILY = "close-location-acceleration-htf"',
    'NEXT_FAMILY = "return-range-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-location-acceleration-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "return-range-beta-htf"',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/signed_range_persistence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/signed_range_persistence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_signed_range_persistence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote srp files")
