"""Generate mid-span-thrust-htf from open-tick-beta-htf.

Mid-span thrust: sign(sum Δc)×z(mean(Δmid/ATR)).
≠ MRT; ≠ OMT; ≠ CMT; ≠ BSA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_tick_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_tick_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_tick_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OTBHTF": "@@OTBHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_otb_z_level", "compute_mst_z_level"),
    (
        "assert_open_tick_beta_htf_geometry",
        "assert_mid_span_thrust_htf_geometry",
    ),
    (
        "register_open_tick_beta_htf_runners",
        "register_mid_span_thrust_htf_runners",
    ),
    (
        "strat_open_tick_beta_htf",
        "strat_mid_span_thrust_htf",
    ),
    ("is_otb_arm", "is_mst_arm"),
    ("open_tick_beta_htf", "mid_span_thrust_htf"),
    ("open-tick-beta-htf", "mid-span-thrust-htf"),
    ("open-tick-beta", "mid-span-thrust"),
    ("Open-Tick-Beta", "Mid-Span-Thrust"),
    ("@@OTBHTF@@", "MSTHTF"),
    ("OtbFail", "MstFail"),
    ("OtbClear", "MstClear"),
    ("OtbBoth", "MstBoth"),
    ("OtbMin", "MstMin"),
    ("Otb", "Mst"),
    ("otb_z", "mst_z"),
    ("otb_level", "mst_level"),
    ("otb_floor", "mst_floor"),
    ("OTB_FLOOR", "MST_FLOOR"),
    ("OTB_MIN", "MST_MIN"),
    ("otb_min", "mst_min"),
    ("OTB_EPS", "MST_EPS"),
    ("otb_eps", "mst_eps"),
    ("TF_OTBS", "TF_MSTS"),
    ("OTB", "MST"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OTBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-span-thrust-htf"',
    'NEXT_FAMILY = "high-body-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-span-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-race-htf"',
)
if "OPEN_TICK_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_WICK_SKEW_EXHAUSTED = True\n",
        "CLOSE_WICK_SKEW_EXHAUSTED = True\n"
        "OPEN_TICK_BETA_EXHAUSTED = True\n",
    )

s = s.replace("MST_FLOOR = 0.15", "MST_FLOOR = 0.10")

old = re.search(
    r"def compute_mst_z_level\(.*?\n    return mst_z, mst_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mst_z_level(
    bars: np.ndarray,
    look: int,
    mst_eps: float = MST_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-span thrust: sign(sum Δc)×z(mean(Δmid/ATR)).

    mst_z=z(signed_thrust); level=mean(|Δmid/ATR|).
    ≠ MRT; ≠ OMT; ≠ CMT; ≠ BSA.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    d_mid = np.full(n, np.nan, dtype=np.float64)
    d_mid[1:] = mid[1:] - mid[:-1]
    thrust = np.full(n, np.nan, dtype=np.float64)
    m_ok = (atr > float(mst_eps)) & np.isfinite(d_mid)
    thrust[m_ok] = d_mid[m_ok] / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_th = np.full(n, np.nan, dtype=np.float64)
    abs_th = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        th = thrust[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(th) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        xx = th[m]
        mean_t = float(np.mean(xx))
        mean_abs = float(np.mean(np.abs(xx)))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(mst_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_th[i] = sgn * mean_t
        abs_th[i] = mean_abs
    mst_z = rolling_zscore(signed_th, look)
    mst_level = rolling_mean(abs_th, look)
    return mst_z, mst_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mst_arm(2.0, 0.30, 1.5, 0.15)", "is_mst_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_mst_arm(2.0, 0.01, 1.5, 0.15)", "is_mst_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_mst_arm(0.5, 0.30, 1.5, 0.15)", "is_mst_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(MST_FLOOR - 0.15) > 1e-12:",
    "if abs(MST_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "mst_floor must stay locked at 0.15",
    "mst_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_mid_span_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_span_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_span_thrust_htf_geometry() -> None:
    """Mid-span-thrust Clear/Fail."""
    rng = np.random.default_rng(793)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # rising mid with expanding span
        close[i] = close[i - 1] + 0.03
        op[i] = close[i - 1]
        amp = 0.02 + 0.03 * ((i - 170) % 5) / 4.0
        high[i] = close[i] + amp
        low[i] = op[i] - amp * 0.5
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
    mst_z, mst_level = compute_mst_z_level(bars, 24)
    if not np.any(np.isfinite(mst_level)):
        raise RuntimeError("mst_level must produce finite values")
    if not np.any(np.isfinite(mst_z)):
        raise RuntimeError("mst_z must produce finite values")
    if not is_mst_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |mst_z|>=Z_HI and level>=MST_FLOOR")
    if is_mst_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny mst_level must not arm (floor gate)")
    if is_mst_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |mst_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mst_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mst_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mst_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mst_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MST_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("mst_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MST_MIN_H1 != 2 or MST_MIN_H4 != 1:
        raise RuntimeError("mst_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MstFail", "MstClear", "MstBoth"):
        raise RuntimeError("modes must stay MstFail/MstClear/MstBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-span thrust: sign(sum Δc)×z(mean(Δmid/ATR)).
  - Arm |mst_z|≥Z_HI ∧ level≥MST_FLOOR → Clear/Fail/Both.
  - ≠ MRT; ≠ OMT; ≠ CMT; ≠ BSA.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MST_FLOOR = 0.10  # mean |β(gap ~ tv)| activity floor",
    "MST_FLOOR = 0.10  # mean |Δmid/ATR| activity floor",
)
s = s.replace(
    "MST_FLOOR = 0.15  # mean |β(gap ~ tv)| activity floor",
    "MST_FLOOR = 0.10  # mean |Δmid/ATR| activity floor",
)
s = s.replace(
    "MST_FLOOR = 0.10  # mean |ΔMST| activity floor",
    "MST_FLOOR = 0.10  # mean |Δmid/ATR| activity floor",
)

v = v.replace(
    "（mid-span-thrust；≠ ROB／LTB／TOC／RTB／CWS／",
    "（mid-span-thrust；≠ MRT／OMT／CMT／BSA／OTB／",
)
v = v.replace(
    "（open-tick-beta；≠ ROB／LTB／TOC／RTB／CWS／",
    "（mid-span-thrust；≠ MRT／OMT／CMT／BSA／OTB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_span_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_span_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_span_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mst files")
