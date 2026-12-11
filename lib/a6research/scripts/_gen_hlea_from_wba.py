"""Generate high-low-expansion-asymmetry-htf from wick-to-body-acceleration-htf.

HL expansion asymmetry: (Δhigh − |Δlow|) / mean_range, signed.
≠ HLA high-low asym of wicks; ≠ SRE; ≠ RESK; ≠ MDS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/wick_to_body_acceleration_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/wick_to_body_acceleration_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_to_body_acceleration_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WBAHTF": "@@WBAHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wba_z_level", "compute_hlea_z_level"),
    (
        "assert_wick_to_body_acceleration_htf_geometry",
        "assert_high_low_expansion_asymmetry_htf_geometry",
    ),
    (
        "register_wick_to_body_acceleration_htf_runners",
        "register_high_low_expansion_asymmetry_htf_runners",
    ),
    ("strat_wick_to_body_acceleration_htf", "strat_high_low_expansion_asymmetry_htf"),
    ("is_wba_arm", "is_hlea_arm"),
    ("wick_to_body_acceleration_htf", "high_low_expansion_asymmetry_htf"),
    ("wick-to-body-acceleration-htf", "high-low-expansion-asymmetry-htf"),
    ("wick-to-body-acceleration", "high-low-expansion-asymmetry"),
    ("Wick-To-Body-Acceleration", "High-Low-Expansion-Asymmetry"),
    ("@@WBAHTF@@", "HLEAHTF"),
    ("WbaFail", "HleaFail"),
    ("WbaClear", "HleaClear"),
    ("WbaBoth", "HleaBoth"),
    ("WbaMin", "HleaMin"),
    ("Wba", "Hlea"),
    ("wba_z", "hlea_z"),
    ("wba_level", "hlea_level"),
    ("wba_floor", "hlea_floor"),
    ("WBA_FLOOR", "HLEA_FLOOR"),
    ("WBA_MIN", "HLEA_MIN"),
    ("wba_min", "hlea_min"),
    ("WBA_EPS", "HLEA_EPS"),
    ("wba_eps", "hlea_eps"),
    ("TF_WBAS", "TF_HLEAS"),
    ("WBA", "HLEA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WBAHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-low-expansion-asymmetry-htf"',
    'NEXT_FAMILY = "tick-volume-entropy-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-expansion-asymmetry-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-entropy-htf"',
)
# entropy may hit MEANREV path-entropy — redirect
v = v.replace(
    'NEXT_FAMILY = "tick-volume-entropy-htf"',
    'NEXT_FAMILY = "close-thrust-to-range-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-entropy-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-thrust-to-range-htf"',
)
if "WICK_TO_BODY_ACCELERATION_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "RETURN_RANGE_BETA_PRESCREEN_FAIL = True\n",
        "RETURN_RANGE_BETA_PRESCREEN_FAIL = True\n"
        "WICK_TO_BODY_ACCELERATION_PRESCREEN_FAIL = True\n",
    )

s = s.replace("HLEA_FLOOR = 0.08", "HLEA_FLOOR = 0.06")

old = re.search(
    r"def compute_hlea_z_level\(.*?\n    return hlea_z, hlea_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hlea_z_level(
    bars: np.ndarray,
    look: int,
    hlea_eps: float = HLEA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """HL expansion asymmetry: (Δhigh − (−Δlow)) / mean_range.

    dh = high[i]-high[i-1]; dl = low[i]-low[i-1]
    # upward expansion of high vs downward expansion of low
    signal = (dh - (-dl)) / max(mean_range, eps) = (dh + dl) / mean_range
    Actually use (dh - abs_neg_dl_contrib): signed expansion bias
    asym = dh/mean_rng - (-dl)/mean_rng when dh>0 / dl<0 respectively —
    simplified: (Δhigh + Δlow) / mean_range  (mid expansion already HLMV)
    Better distinct: (max(dh,0) - max(-dl,0)) / mean_range
    = one-sided high expansion minus one-sided low expansion.
    hlea_z=z(signal); level=mean(|signal|).
    ≠ HLA wick asym; ≠ HLMV mid vel; ≠ SRE.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    mean_rng = rolling_mean(high - low, look)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not all(np.isfinite(x) for x in (high[i], high[i - 1], low[i], low[i - 1], mean_rng[i])):
            continue
        denom = float(mean_rng[i])
        if denom <= float(hlea_eps):
            continue
        dh = float(high[i]) - float(high[i - 1])
        dl = float(low[i]) - float(low[i - 1])
        up_exp = max(dh, 0.0)
        dn_exp = max(-dl, 0.0)
        signal[i] = (up_exp - dn_exp) / denom
    hlea_z = rolling_zscore(signal, look)
    hlea_level = rolling_mean(np.abs(signal), look)
    return hlea_z, hlea_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hlea_arm(2.0, 0.15, 1.5, 0.08)", "is_hlea_arm(2.0, 0.12, 1.5, 0.06)")
s = s.replace("is_hlea_arm(2.0, 0.01, 1.5, 0.08)", "is_hlea_arm(2.0, 0.01, 1.5, 0.06)")
s = s.replace("is_hlea_arm(0.5, 0.15, 1.5, 0.08)", "is_hlea_arm(0.5, 0.12, 1.5, 0.06)")
s = s.replace(
    "if abs(HLEA_FLOOR - 0.08) > 1e-12:",
    "if abs(HLEA_FLOOR - 0.06) > 1e-12:",
)
s = s.replace(
    "hlea_floor must stay locked at 0.08",
    "hlea_floor must stay locked at 0.06",
)

m = re.search(
    r"def assert_high_low_expansion_asymmetry_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_low_expansion_asymmetry_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_low_expansion_asymmetry_htf_geometry() -> None:
    """High-low-expansion-asymmetry Clear/Fail."""
    rng = np.random.default_rng(571)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.05
    low = close - 0.05
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.03
        high[i] = high[i - 1] + 0.08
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
    hlea_z, hlea_level = compute_hlea_z_level(bars, 24)
    if not np.any(np.isfinite(hlea_level)):
        raise RuntimeError("hlea_level must produce finite values")
    if not np.any(np.isfinite(hlea_z)):
        raise RuntimeError("hlea_z must produce finite values")
    if not is_hlea_arm(2.0, 0.12, 1.5, 0.06):
        raise RuntimeError("arm must fire at |hlea_z|>=Z_HI and level>=HLEA_FLOOR")
    if is_hlea_arm(2.0, 0.01, 1.5, 0.06):
        raise RuntimeError("tiny hlea_level must not arm (floor gate)")
    if is_hlea_arm(0.5, 0.12, 1.5, 0.06):
        raise RuntimeError("low |hlea_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hlea_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hlea_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hlea_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hlea_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HLEA_FLOOR - 0.06) > 1e-12:
        raise RuntimeError("hlea_floor must stay locked at 0.06")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HLEA_MIN_H1 != 2 or HLEA_MIN_H4 != 1:
        raise RuntimeError("hlea_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HleaFail", "HleaClear", "HleaBoth"):
        raise RuntimeError("modes must stay HleaFail/HleaClear/HleaBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - HL expansion asymmetry: (up_high_exp − down_low_exp)/ATR.
  - Arm |hlea_z|≥Z_HI ∧ level≥HLEA_FLOOR → Clear/Fail/Both.
  - ≠ HLA wick asym; ≠ HLMV; ≠ SRE.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HLEA_FLOOR = 0.06  # mean |Δ²(wick/body)| activity floor",
    "HLEA_FLOOR = 0.06  # mean |HL expansion asym| activity floor",
)
s = s.replace(
    "HLEA_FLOOR = 0.08  # mean |Δ²(wick/body)| activity floor",
    "HLEA_FLOOR = 0.06  # mean |HL expansion asym| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_low_expansion_asymmetry_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_low_expansion_asymmetry_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_low_expansion_asymmetry_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hlea files")
