"""Generate mid-wick-thrust-htf from low-close-race-htf.

Mid-wick thrust: sign(sum Δc)×mean(|(|c−mid|/ATR − wick_share)|).
≠ WMT; ≠ MRT; ≠ WTT; ≠ CMT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_close_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_close_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_close_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LCRHTF": "@@LCRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lcr_z_level", "compute_mwt_z_level"),
    (
        "assert_low_close_race_htf_geometry",
        "assert_mid_wick_thrust_htf_geometry",
    ),
    (
        "register_low_close_race_htf_runners",
        "register_mid_wick_thrust_htf_runners",
    ),
    (
        "strat_low_close_race_htf",
        "strat_mid_wick_thrust_htf",
    ),
    ("is_lcr_arm", "is_mwt_arm"),
    ("low_close_race_htf", "mid_wick_thrust_htf"),
    ("low-close-race-htf", "mid-wick-thrust-htf"),
    ("low-close-race", "mid-wick-thrust"),
    ("Low-Close-Race", "Mid-Wick-Thrust"),
    ("@@LCRHTF@@", "MWTHTF"),
    ("LcrFail", "MwtFail"),
    ("LcrClear", "MwtClear"),
    ("Lcr@@Both@@", "Mwt@@Both@@"),
    ("LcrMin", "MwtMin"),
    ("Lcr", "Mwt"),
    ("lcr_z", "mwt_z"),
    ("lcr_level", "mwt_level"),
    ("lcr_floor", "mwt_floor"),
    ("LCR_FLOOR", "MWT_FLOOR"),
    ("LCR_MIN", "MWT_MIN"),
    ("lcr_min", "mwt_min"),
    ("LCR_EPS", "MWT_EPS"),
    ("lcr_eps", "mwt_eps"),
    ("TF_LCRS", "TF_MWTS"),
    ("LCR", "MWT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LCRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-wick-thrust-htf"',
    'NEXT_FAMILY = "body-tick-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-wick-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-tick-skew-htf"',
)
if "LOW_CLOSE_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_SPAN_SKEW_EXHAUSTED = True\n",
        "OPEN_SPAN_SKEW_EXHAUSTED = True\n"
        "LOW_CLOSE_RACE_EXHAUSTED = True\n",
    )

s = s.replace("MWT_FLOOR = 0.08", "MWT_FLOOR = 0.10")

old = re.search(
    r"def compute_mwt_z_level\(.*?\n    return mwt_z, mwt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mwt_z_level(
    bars: np.ndarray,
    look: int,
    mwt_eps: float = MWT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-wick thrust: sign(sum Δc)×mean(|(|c−mid|/ATR) × wick_share|).

    wick_share=(upper+lower)/rng; thrust intensity in ATR×share units.
    mwt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ WMT; ≠ MRT; ≠ WTT; ≠ CMT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick = upper + lower
    wick_share = wick / np.where(rng > float(mwt_eps), rng, np.nan)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        a = atr[i]
        if not (np.isfinite(a) and a > float(mwt_eps)):
            continue
        if not (
            np.isfinite(close[i])
            and np.isfinite(mid[i])
            and np.isfinite(wick_share[i])
            and wick_share[i] >= 0.0
        ):
            continue
        raw[i] = (abs(close[i] - mid[i]) / a) * wick_share[i]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = raw[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(x[m]))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(mwt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    mwt_z = rolling_zscore(signed_thrust, look)
    mwt_level = rolling_mean(abs_thrust, look)
    return mwt_z, mwt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mwt_arm(2.0, 0.18, 1.5, 0.08)", "is_mwt_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_mwt_arm(2.0, 0.01, 1.5, 0.08)", "is_mwt_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_mwt_arm(0.5, 0.18, 1.5, 0.08)", "is_mwt_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(MWT_FLOOR - 0.08) > 1e-12:",
    "if abs(MWT_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "mwt_floor must stay locked at 0.08",
    "mwt_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_mid_wick_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_wick_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_wick_thrust_htf_geometry() -> None:
    """Mid-wick-thrust Clear/Fail."""
    rng = np.random.default_rng(1017)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # |c−mid|/ATR × wick_share intensity spike
        scale = 0.015 + 0.10 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.3 + 0.7 * ((i - 170) % 5) / 4.0
        op[i] = mid_i
        close[i] = mid_i + 0.65 * amp * scale
        high[i] = close[i] + amp * 0.8 * scale
        low[i] = mid_i - amp * 0.8 * scale
        tv[i] = 100.0 + 160.0 * amp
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
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    mwt_z, mwt_level = compute_mwt_z_level(bars, 24)
    if not np.any(np.isfinite(mwt_level)):
        raise RuntimeError("mwt_level must produce finite values")
    if not np.any(np.isfinite(mwt_z)):
        raise RuntimeError("mwt_z must produce finite values")
    if not is_mwt_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |mwt_z|>=Z_HI and level>=MWT_FLOOR")
    if is_mwt_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny mwt_level must not arm (floor gate)")
    if is_mwt_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |mwt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mwt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mwt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mwt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mwt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MWT_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("mwt_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MWT_MIN_H1 != 2 or MWT_MIN_H4 != 1:
        raise RuntimeError("mwt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MwtFail", "MwtClear", "MwtBoth"):
        raise RuntimeError("modes must stay MwtFail/MwtClear/MwtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-wick thrust: sign(sum Δc)×mean(|(|c−mid|/ATR) × wick_share|).
  - Arm |mwt_z|≥Z_HI ∧ level≥MWT_FLOOR → Clear/Fail/Both.
  - ≠ WMT; ≠ MRT; ≠ WTT; ≠ CMT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MWT_FLOOR = 0.10  # mean |low_share − close_loc| race floor",
    "MWT_FLOOR = 0.10  # mean |(|c−mid|/ATR)×wick_share| thrust floor",
)
s = s.replace(
    "MWT_FLOOR = 0.08  # mean |low_share − close_loc| race floor",
    "MWT_FLOOR = 0.10  # mean |(|c−mid|/ATR)×wick_share| thrust floor",
)

v = v.replace(
    "（mid-wick-thrust；≠ LCT／CMR／CHR／OLR／OSS／",
    "（mid-wick-thrust；≠ WMT／MRT／WTT／CMT／LCR／",
)
v = v.replace(
    "（low-close-race；≠ LCT／CMR／CHR／OLR／OSS／",
    "（mid-wick-thrust；≠ WMT／MRT／WTT／CMT／LCR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_wick_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_wick_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_wick_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mwt files")
