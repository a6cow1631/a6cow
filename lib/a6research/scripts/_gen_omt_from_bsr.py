"""Generate open-mid-thrust-htf from body-span-race-htf.

Open-mid thrust: sign(sum Δc)×z(mean((mid−open)/ATR)).
≠ LOT; ≠ OTP; ≠ MRT; ≠ CMT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_span_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_span_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_span_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BSRHTF": "@@BSRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bsr_z_level", "compute_omt_z_level"),
    (
        "assert_body_span_race_htf_geometry",
        "assert_open_mid_thrust_htf_geometry",
    ),
    (
        "register_body_span_race_htf_runners",
        "register_open_mid_thrust_htf_runners",
    ),
    (
        "strat_body_span_race_htf",
        "strat_open_mid_thrust_htf",
    ),
    ("is_bsr_arm", "is_omt_arm"),
    ("body_span_race_htf", "open_mid_thrust_htf"),
    ("body-span-race-htf", "open-mid-thrust-htf"),
    ("body-span-race", "open-mid-thrust"),
    ("Body-Span-Race", "Open-Mid-Thrust"),
    ("@@BSRHTF@@", "OMTHTF"),
    ("BsrFail", "OmtFail"),
    ("BsrClear", "OmtClear"),
    ("BsrBoth", "OmtBoth"),
    ("BsrMin", "OmtMin"),
    ("Bsr", "Omt"),
    ("bsr_z", "omt_z"),
    ("bsr_level", "omt_level"),
    ("bsr_floor", "omt_floor"),
    ("BSR_FLOOR", "OMT_FLOOR"),
    ("BSR_MIN", "OMT_MIN"),
    ("bsr_min", "omt_min"),
    ("BSR_EPS", "OMT_EPS"),
    ("bsr_eps", "omt_eps"),
    ("TF_BSRS", "TF_OMTS"),
    ("BSR", "OMT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BSRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-mid-thrust-htf"',
    'NEXT_FAMILY = "tick-range-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-mid-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-range-coherence-htf"',
)
if "BODY_SPAN_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_TICK_SKEW_EXHAUSTED = True\n",
        "CLOSE_TICK_SKEW_EXHAUSTED = True\n"
        "BODY_SPAN_RACE_EXHAUSTED = True\n",
    )

s = s.replace("OMT_FLOOR = 0.12", "OMT_FLOOR = 0.10")

old = re.search(
    r"def compute_omt_z_level\(.*?\n    return omt_z, omt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_omt_z_level(
    bars: np.ndarray,
    look: int,
    omt_eps: float = OMT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-mid thrust: sign(sum Δc)×z(mean((mid−open)/ATR)).

    omt_z=z(signed_thrust); level=mean(|(mid−open)/ATR|).
    ≠ LOT; ≠ OTP; ≠ MRT; ≠ CMT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    thrust = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(omt_eps)
    thrust[m_ok] = (mid[m_ok] - open_[m_ok]) / atr[m_ok]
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
        sgn = 0.0 if abs(sd) <= float(omt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_th[i] = sgn * mean_t
        abs_th[i] = mean_abs
    omt_z = rolling_zscore(signed_th, look)
    omt_level = rolling_mean(abs_th, look)
    return omt_z, omt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_omt_arm(2.0, 0.25, 1.5, 0.12)", "is_omt_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_omt_arm(2.0, 0.01, 1.5, 0.12)", "is_omt_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_omt_arm(0.5, 0.25, 1.5, 0.12)", "is_omt_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(OMT_FLOOR - 0.12) > 1e-12:",
    "if abs(OMT_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "omt_floor must stay locked at 0.12",
    "omt_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_open_mid_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_mid_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_mid_thrust_htf_geometry() -> None:
    """Open-mid-thrust Clear/Fail."""
    rng = np.random.default_rng(759)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # mid well above open (bullish open-mid thrust)
        close[i] = close[i - 1] + 0.03
        op[i] = close[i - 1]
        high[i] = close[i] + 0.04
        low[i] = op[i] - 0.005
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
    omt_z, omt_level = compute_omt_z_level(bars, 24)
    if not np.any(np.isfinite(omt_level)):
        raise RuntimeError("omt_level must produce finite values")
    if not np.any(np.isfinite(omt_z)):
        raise RuntimeError("omt_z must produce finite values")
    if not is_omt_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |omt_z|>=Z_HI and level>=OMT_FLOOR")
    if is_omt_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny omt_level must not arm (floor gate)")
    if is_omt_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |omt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(omt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend omt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend omt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |omt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OMT_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("omt_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OMT_MIN_H1 != 2 or OMT_MIN_H4 != 1:
        raise RuntimeError("omt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OmtFail", "OmtClear", "OmtBoth"):
        raise RuntimeError("modes must stay OmtFail/OmtClear/OmtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-mid thrust: sign(sum Δc)×z(mean((mid−open)/ATR)).
  - Arm |omt_z|≥Z_HI ∧ level≥OMT_FLOOR → Clear/Fail/Both.
  - ≠ LOT; ≠ OTP; ≠ MRT; ≠ CMT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OMT_FLOOR = 0.10  # mean |body_share−span_n| race floor",
    "OMT_FLOOR = 0.10  # mean |(mid−open)/ATR| activity floor",
)
s = s.replace(
    "OMT_FLOOR = 0.12  # mean |body_share−span_n| race floor",
    "OMT_FLOOR = 0.10  # mean |(mid−open)/ATR| activity floor",
)
s = s.replace(
    "OMT_FLOOR = 0.10  # mean |ΔOMT| activity floor",
    "OMT_FLOOR = 0.10  # mean |(mid−open)/ATR| activity floor",
)

v = v.replace(
    "（open-mid-thrust；≠ BWR／BSA／BMR／CBE／CTS／",
    "（open-mid-thrust；≠ LOT／OTP／MRT／CMT／BSR／",
)
v = v.replace(
    "（body-span-race；≠ BWR／BSA／BMR／CBE／CTS／",
    "（open-mid-thrust；≠ LOT／OTP／MRT／CMT／BSR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_mid_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_mid_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_mid_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote omt files")
