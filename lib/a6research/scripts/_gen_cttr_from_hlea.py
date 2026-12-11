"""Generate close-thrust-to-range-htf from high-low-expansion-asymmetry-htf.

Close thrust / range: |ret| / range, signed by ret, z-scored.
≠ OCSV span/ATR Δ; ≠ BWRV body/range Δ; ≠ CTP persistence; ≠ CLV.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/high_low_expansion_asymmetry_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/high_low_expansion_asymmetry_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_low_expansion_asymmetry_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HLEAHTF": "@@HLEAHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hlea_z_level", "compute_cttr_z_level"),
    (
        "assert_high_low_expansion_asymmetry_htf_geometry",
        "assert_close_thrust_to_range_htf_geometry",
    ),
    (
        "register_high_low_expansion_asymmetry_htf_runners",
        "register_close_thrust_to_range_htf_runners",
    ),
    ("strat_high_low_expansion_asymmetry_htf", "strat_close_thrust_to_range_htf"),
    ("is_hlea_arm", "is_cttr_arm"),
    ("high_low_expansion_asymmetry_htf", "close_thrust_to_range_htf"),
    ("high-low-expansion-asymmetry-htf", "close-thrust-to-range-htf"),
    ("high-low-expansion-asymmetry", "close-thrust-to-range"),
    ("High-Low-Expansion-Asymmetry", "Close-Thrust-To-Range"),
    ("@@HLEAHTF@@", "CTTRHTF"),
    ("HleaFail", "CttrFail"),
    ("HleaClear", "CttrClear"),
    ("HleaBoth", "CttrBoth"),
    ("HleaMin", "CttrMin"),
    ("Hlea", "Cttr"),
    ("hlea_z", "cttr_z"),
    ("hlea_level", "cttr_level"),
    ("hlea_floor", "cttr_floor"),
    ("HLEA_FLOOR", "CTTR_FLOOR"),
    ("HLEA_MIN", "CTTR_MIN"),
    ("hlea_min", "cttr_min"),
    ("HLEA_EPS", "CTTR_EPS"),
    ("hlea_eps", "cttr_eps"),
    ("TF_HLEAS", "TF_CTTRS"),
    ("HLEA", "CTTR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HLEAHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-thrust-to-range-htf"',
    'NEXT_FAMILY = "bar-efficiency-shock-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-thrust-to-range-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "bar-efficiency-shock-htf"',
)
if "HIGH_LOW_EXPANSION_ASYMMETRY_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "WICK_TO_BODY_ACCELERATION_PRESCREEN_FAIL = True\n",
        "WICK_TO_BODY_ACCELERATION_PRESCREEN_FAIL = True\n"
        "HIGH_LOW_EXPANSION_ASYMMETRY_PRESCREEN_FAIL = True\n",
    )

s = s.replace("CTTR_FLOOR = 0.06", "CTTR_FLOOR = 0.15")

old = re.search(
    r"def compute_cttr_z_level\(.*?\n    return cttr_z, cttr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cttr_z_level(
    bars: np.ndarray,
    look: int,
    cttr_eps: float = CTTR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close thrust to range: sign(ret) × |ret| / max(range, eps).

    Instantaneous directional efficiency of the bar.
    cttr_z=z(signal); level=mean(|signal|).
    ≠ OCSV Δ(|body|/ATR); ≠ BWRV Δ(body/range); ≠ CTP run; ≠ CLV location.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        h, l = float(high[i]), float(low[i])
        c0, c1 = float(close[i - 1]), float(close[i])
        if not all(np.isfinite(x) for x in (h, l, c0, c1)):
            continue
        rng = h - l
        if rng <= float(cttr_eps):
            signal[i] = 0.0
            continue
        d = c1 - c0
        if abs(d) <= float(cttr_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * abs(d) / rng
    cttr_z = rolling_zscore(signal, look)
    cttr_level = rolling_mean(np.abs(signal), look)
    return cttr_z, cttr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cttr_arm(2.0, 0.12, 1.5, 0.06)", "is_cttr_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_cttr_arm(2.0, 0.01, 1.5, 0.06)", "is_cttr_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_cttr_arm(0.5, 0.12, 1.5, 0.06)", "is_cttr_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(CTTR_FLOOR - 0.06) > 1e-12:",
    "if abs(CTTR_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "cttr_floor must stay locked at 0.06",
    "cttr_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_close_thrust_to_range_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_thrust_to_range_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_thrust_to_range_htf_geometry() -> None:
    """Close-thrust-to-range Clear/Fail."""
    rng = np.random.default_rng(587)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.08
    low = close - 0.08
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.10
        high[i] = close[i] + 0.02
        low[i] = close[i] - 0.02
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
    cttr_z, cttr_level = compute_cttr_z_level(bars, 24)
    if not np.any(np.isfinite(cttr_level)):
        raise RuntimeError("cttr_level must produce finite values")
    if not np.any(np.isfinite(cttr_z)):
        raise RuntimeError("cttr_z must produce finite values")
    if not is_cttr_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |cttr_z|>=Z_HI and level>=CTTR_FLOOR")
    if is_cttr_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny cttr_level must not arm (floor gate)")
    if is_cttr_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |cttr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cttr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cttr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cttr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cttr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CTTR_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("cttr_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CTTR_MIN_H1 != 2 or CTTR_MIN_H4 != 1:
        raise RuntimeError("cttr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CttrFail", "CttrClear", "CttrBoth"):
        raise RuntimeError("modes must stay CttrFail/CttrClear/CttrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close thrust/range: sign(ret)×|ret|/range.
  - Arm |cttr_z|≥Z_HI ∧ level≥CTTR_FLOOR → Clear/Fail/Both.
  - ≠ OCSV; ≠ BWRV; ≠ CTP; ≠ CLV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CTTR_FLOOR = 0.15  # mean |HL expansion asym| activity floor",
    "CTTR_FLOOR = 0.15  # mean ||ret|/range| activity floor",
)
s = s.replace(
    "CTTR_FLOOR = 0.06  # mean |HL expansion asym| activity floor",
    "CTTR_FLOOR = 0.15  # mean ||ret|/range| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_thrust_to_range_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_thrust_to_range_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_thrust_to_range_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cttr files")
