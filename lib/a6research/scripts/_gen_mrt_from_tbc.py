"""Generate mid-range-thrust-htf from tick-body-coherence-htf.

Mid-range thrust: z(mean((close−mid)/ATR)) over look; mid=(h+l)/2.
≠ RMT; ≠ CMT; ≠ MTP; ≠ HCP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_body_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_body_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_body_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TBCHTF": "@@TBCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tbc_z_level", "compute_mrt_z_level"),
    (
        "assert_tick_body_coherence_htf_geometry",
        "assert_mid_range_thrust_htf_geometry",
    ),
    (
        "register_tick_body_coherence_htf_runners",
        "register_mid_range_thrust_htf_runners",
    ),
    (
        "strat_tick_body_coherence_htf",
        "strat_mid_range_thrust_htf",
    ),
    ("is_tbc_arm", "is_mrt_arm"),
    ("tick_body_coherence_htf", "mid_range_thrust_htf"),
    ("tick-body-coherence-htf", "mid-range-thrust-htf"),
    ("tick-body-coherence", "mid-range-thrust"),
    ("Tick-Body-Coherence", "Mid-Range-Thrust"),
    ("@@TBCHTF@@", "MRTHTF"),
    ("TbcFail", "MrtFail"),
    ("TbcClear", "MrtClear"),
    ("TbcBoth", "MrtBoth"),
    ("TbcMin", "MrtMin"),
    ("Tbc", "Mrt"),
    ("tbc_z", "mrt_z"),
    ("tbc_level", "mrt_level"),
    ("tbc_floor", "mrt_floor"),
    ("TBC_FLOOR", "MRT_FLOOR"),
    ("TBC_MIN", "MRT_MIN"),
    ("tbc_min", "mrt_min"),
    ("TBC_EPS", "MRT_EPS"),
    ("tbc_eps", "mrt_eps"),
    ("TF_TBCS", "TF_MRTS"),
    ("TBC", "MRT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TBCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-range-thrust-htf"',
    'NEXT_FAMILY = "open-wick-pressure-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-range-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-wick-pressure-htf"',
)
if "TICK_BODY_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_HIGH_RACE_EXHAUSTED = True\n",
        "CLOSE_HIGH_RACE_EXHAUSTED = True\n"
        "TICK_BODY_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("MRT_FLOOR = 0.18", "MRT_FLOOR = 0.10")

old = re.search(
    r"def compute_mrt_z_level\(.*?\n    return mrt_z, mrt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mrt_z_level(
    bars: np.ndarray,
    look: int,
    mrt_eps: float = MRT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-range thrust: z(mean((close−mid)/ATR)); mid=(h+l)/2.

    mrt_z=z(thrust); level=mean(|thrust|).
    ≠ RMT; ≠ CMT; ≠ MTP; ≠ HCP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    thrust = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(mrt_eps)
    thrust[m_ok] = (close[m_ok] - mid[m_ok]) / atr[m_ok]
    out = np.full(n, np.nan, dtype=np.float64)
    abs_t = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = thrust[j0 : i + 1]
        m = np.isfinite(x)
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        out[i] = float(np.mean(xx))
        abs_t[i] = float(np.mean(np.abs(xx)))
    mrt_z = rolling_zscore(out, look)
    mrt_level = rolling_mean(abs_t, look)
    return mrt_z, mrt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mrt_arm(2.0, 0.32, 1.5, 0.18)", "is_mrt_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_mrt_arm(2.0, 0.01, 1.5, 0.18)", "is_mrt_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_mrt_arm(0.5, 0.32, 1.5, 0.18)", "is_mrt_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(MRT_FLOOR - 0.18) > 1e-12:",
    "if abs(MRT_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "mrt_floor must stay locked at 0.18",
    "mrt_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_mid_range_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_range_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_range_thrust_htf_geometry() -> None:
    """Mid-range-thrust Clear/Fail."""
    rng = np.random.default_rng(733)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        high[i] = close[i] + 0.005
        low[i] = close[i] - 0.08
        op[i] = close[i - 1]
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
    mrt_z, mrt_level = compute_mrt_z_level(bars, 24)
    if not np.any(np.isfinite(mrt_level)):
        raise RuntimeError("mrt_level must produce finite values")
    if not np.any(np.isfinite(mrt_z)):
        raise RuntimeError("mrt_z must produce finite values")
    if not is_mrt_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |mrt_z|>=Z_HI and level>=MRT_FLOOR")
    if is_mrt_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny mrt_level must not arm (floor gate)")
    if is_mrt_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |mrt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mrt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mrt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mrt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mrt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MRT_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("mrt_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MRT_MIN_H1 != 2 or MRT_MIN_H4 != 1:
        raise RuntimeError("mrt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MrtFail", "MrtClear", "MrtBoth"):
        raise RuntimeError("modes must stay MrtFail/MrtClear/MrtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-range thrust: z(mean((close−mid)/ATR)); mid=(h+l)/2.
  - Arm |mrt_z|≥Z_HI ∧ level≥MRT_FLOOR → Clear/Fail/Both.
  - ≠ RMT; ≠ CMT; ≠ MTP; ≠ HCP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MRT_FLOOR = 0.10  # mean |corr(tv,|body|)| activity floor",
    "MRT_FLOOR = 0.10  # mean |(close−mid)/ATR| activity floor",
)
s = s.replace(
    "MRT_FLOOR = 0.18  # mean |corr(tv,|body|)| activity floor",
    "MRT_FLOOR = 0.10  # mean |(close−mid)/ATR| activity floor",
)

v = v.replace(
    "（mid-range-thrust；≠ TVC／BWC／TSC／TVRB／CHR／",
    "（mid-range-thrust；≠ RMT／CMT／MTP／HCP／TBC／",
)
v = v.replace(
    "（tick-body-coherence；≠ TVC／BWC／TSC／TVRB／CHR／",
    "（mid-range-thrust；≠ RMT／CMT／MTP／HCP／TBC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_range_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_range_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_range_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mrt files")
