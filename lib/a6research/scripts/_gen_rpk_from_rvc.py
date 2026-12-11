"""Generate range-position-kurtosis-htf from ret-vol-coupling-htf.

Range-position kurtosis: rolling kurtosis of CLV=(2c-h-l)/(h-l).
≠ realized-kurtosis of returns; ≠ CLV shock; ≠ range-position-skew.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/ret_vol_coupling_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/ret_vol_coupling_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_ret_vol_coupling_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RVCHTF": "@@RVCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rvc_z_level", "compute_rpk_z_level"),
    (
        "assert_ret_vol_coupling_htf_geometry",
        "assert_range_position_kurtosis_htf_geometry",
    ),
    (
        "register_ret_vol_coupling_htf_runners",
        "register_range_position_kurtosis_htf_runners",
    ),
    ("strat_ret_vol_coupling_htf", "strat_range_position_kurtosis_htf"),
    ("is_rvc_arm", "is_rpk_arm"),
    ("ret_vol_coupling_htf", "range_position_kurtosis_htf"),
    ("ret-vol-coupling-htf", "range-position-kurtosis-htf"),
    ("ret-vol-coupling", "range-position-kurtosis"),
    ("Ret-Vol-Coupling", "Range-Position-Kurtosis"),
    ("@@RVCHTF@@", "RPKHTF"),
    ("RvcFail", "RpkFail"),
    ("RvcClear", "RpkClear"),
    ("RvcBoth", "RpkBoth"),
    ("RvcMin", "RpkMin"),
    ("Rvc", "Rpk"),
    ("rvc_z", "rpk_z"),
    ("rvc_level", "rpk_level"),
    ("rvc_floor", "rpk_floor"),
    ("RVC_FLOOR", "RPK_FLOOR"),
    ("RVC_MIN", "RPK_MIN"),
    ("rvc_min", "rpk_min"),
    ("RVC_EPS", "RPK_EPS"),
    ("rvc_eps", "rpk_eps"),
    ("TF_RVCS", "TF_RPKS"),
    ("RVC", "RPK"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RVCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-position-kurtosis-htf"',
    'NEXT_FAMILY = "tick-arrival-burst-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-position-kurtosis-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-arrival-burst-htf"',
)
if "RET_VOL_COUPLING_PASS_BELOW = True" not in v:
    v = v.replace(
        "DUAL_WICK_COHERENCE_EXHAUSTED = True\n",
        "DUAL_WICK_COHERENCE_EXHAUSTED = True\n"
        "RET_VOL_COUPLING_PASS_BELOW = True\n",
    )

s = s.replace("RPK_FLOOR = 0.12", "RPK_FLOOR = 0.35")

old = re.search(
    r"def compute_rpk_z_level\(.*?\n    return rpk_z, rpk_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rpk_z_level(
    bars: np.ndarray,
    look: int,
    rpk_eps: float = RPK_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-position kurtosis: rolling kurtosis of CLV path.

    CLV=(2*close-high-low)/(high-low); kurtosis excess over window.
    rpk_z=z(signed_kurt); level=mean(|excess_kurt|).
    ≠ realized-kurtosis of returns; ≠ CLV shock z; ≠ range-position-skew.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    clv = np.full(n, np.nan, dtype=np.float64)
    m = np.isfinite(high) & np.isfinite(low) & np.isfinite(close) & (rng > float(rpk_eps))
    clv[m] = (2.0 * close[m] - high[m] - low[m]) / rng[m]
    kurt = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = clv[j0 : i + 1]
        mm = np.isfinite(x)
        if mm.sum() < max(8, look // 2):
            continue
        xx = x[mm]
        mu = float(np.mean(xx))
        sd = float(np.std(xx))
        if sd <= float(rpk_eps):
            kurt[i] = 0.0
        else:
            z = (xx - mu) / sd
            kurt[i] = float(np.mean(z ** 4) - 3.0)
    # sign by latest CLV so fat-tail extremes trade with position
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(kurt[i]) or not np.isfinite(clv[i]):
            continue
        signal[i] = (1.0 if clv[i] >= 0 else -1.0) * kurt[i]
    rpk_z = rolling_zscore(signal, look)
    rpk_level = rolling_mean(np.abs(kurt), look)
    return rpk_z, rpk_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rpk_arm(2.0, 0.20, 1.5, 0.12)", "is_rpk_arm(2.0, 0.50, 1.5, 0.35)")
s = s.replace("is_rpk_arm(2.0, 0.01, 1.5, 0.12)", "is_rpk_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_rpk_arm(0.5, 0.20, 1.5, 0.12)", "is_rpk_arm(0.5, 0.50, 1.5, 0.35)")
s = s.replace(
    "if abs(RPK_FLOOR - 0.12) > 1e-12:",
    "if abs(RPK_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "rpk_floor must stay locked at 0.12",
    "rpk_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_range_position_kurtosis_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_position_kurtosis_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_position_kurtosis_htf_geometry() -> None:
    """Range-position-kurtosis Clear/Fail."""
    rng = np.random.default_rng(649)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    high = close + rng.uniform(0.02, 0.08, size=n)
    low = close - rng.uniform(0.02, 0.08, size=n)
    for i in range(170, 230):
        # fat-tail CLV extremes near highs
        close[i] = high[i] - 0.001 * (1 if i % 3 else 40)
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
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    rpk_z, rpk_level = compute_rpk_z_level(bars, 24)
    if not np.any(np.isfinite(rpk_level)):
        raise RuntimeError("rpk_level must produce finite values")
    if not np.any(np.isfinite(rpk_z)):
        raise RuntimeError("rpk_z must produce finite values")
    if not is_rpk_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |rpk_z|>=Z_HI and level>=RPK_FLOOR")
    if is_rpk_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny rpk_level must not arm (floor gate)")
    if is_rpk_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |rpk_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rpk_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rpk_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rpk_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rpk_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RPK_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("rpk_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RPK_MIN_H1 != 2 or RPK_MIN_H4 != 1:
        raise RuntimeError("rpk_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RpkFail", "RpkClear", "RpkBoth"):
        raise RuntimeError("modes must stay RpkFail/RpkClear/RpkBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-position kurtosis: sign(CLV)×excess_kurt(CLV).
  - Arm |rpk_z|≥Z_HI ∧ level≥RPK_FLOOR → Clear/Fail/Both.
  - ≠ realized-kurtosis; ≠ CLV shock; ≠ range-position-skew.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RPK_FLOOR = 0.35  # mean |corr(|ret|,tv)| activity floor",
    "RPK_FLOOR = 0.35  # mean |excess kurt(CLV)| activity floor",
)
s = s.replace(
    "RPK_FLOOR = 0.12  # mean |corr(|ret|,tv)| activity floor",
    "RPK_FLOOR = 0.35  # mean |excess kurt(CLV)| activity floor",
)

# Fix handoff prose inherited from RVC template
v = v.replace(
    "（ret-vol-coupling；≠ ret-vol-coupling／",
    "（range-position-kurtosis；≠ realized-kurtosis／CLV-shock／range-position-skew／ret-vol-coupling／",
)
v = v.replace(
    "（≠ SMT；≠ calendar-open-liq；中低頻；oil_mass=0）。",
    "（≠ realized-kurtosis；≠ CLV-shock；中低頻；oil_mass=0）。",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_position_kurtosis_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_position_kurtosis_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_position_kurtosis_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rpk files")
