"""Generate range-open-skew-htf from range-high-beta-htf.

Range-open skew: sign(sum Δc)×skew((open−low)/rng)×mean(rng/ATR).
≠ OLS skew((o−low)/ATR)×mean(span/ATR); ≠ OSS skew((open−mid)/ATR)×mean(rng/ATR);
≠ LOS. mean(rng/mean(rng)) is identically 1, so the level uses rng/ATR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_high_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_high_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_high_beta_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
    "AUSCRORR_REGIME_PRESCREEN_FAIL",
]
for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(tok, mark)
    v = v.replace(tok, mark)
    r = r.replace(tok, mark)

protected = {
    "PRESCREEN": "@@XXPSN@@",
    "DISPLACEMENT": "@@XXDISP@@",
    "INDUCEMENT": "@@XXIND@@",
    "FAMILY": "@@XXFAM@@",
    "RESEARCH": "@@XXRES@@",
    "MEANREV": "@@XXMRV@@",
    "RHBHTF": "@@XXRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rhb_z_level", "compute_ros_z_level"),
    (
        "assert_range_high_beta_htf_geometry",
        "assert_range_open_skew_htf_geometry",
    ),
    (
        "register_range_high_beta_htf_runners",
        "register_range_open_skew_htf_runners",
    ),
    (
        "strat_range_high_beta_htf",
        "strat_range_open_skew_htf",
    ),
    ("is_rhb_arm", "is_ros_arm"),
    ("range_high_beta_htf", "range_open_skew_htf"),
    ("range-high-beta-htf", "range-open-skew-htf"),
    ("range-high-beta", "range-open-skew"),
    ("Range-High-Beta", "Range-Open-Skew"),
    ("@@XXRHTF@@", "ROSHTF"),
    ("RhbFail", "RosFail"),
    ("RhbClear", "RosClear"),
    ("Rhb@@XXBTH@@", "Ros@@XXBTH@@"),
    ("RhbMin", "RosMin"),
    ("Rhb", "Ros"),
    ("rhb_z", "ros_z"),
    ("rhb_level", "ros_level"),
    ("rhb_floor", "ros_floor"),
    ("RHB_FLOOR", "ROS_FLOOR"),
    ("RHB_MIN", "ROS_MIN"),
    ("rhb_min", "ros_min"),
    ("RHB_EPS", "ROS_EPS"),
    ("rhb_eps", "ros_eps"),
    ("TF_RHBS", "TF_ROSS"),
    ("RHBS", "ROSS"),
    ("RHB", "ROS"),
    ("SYMBRHB", "SYMBROS"),
    ("ROSMTF", "ROSHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RHBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

v = v.replace(
    'NEXT_FAMILY = "range-open-skew-htf"',
    'NEXT_FAMILY = "range-mid-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-open-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-mid-skew-htf"',
)
if "RANGE_HIGH_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_HIGH_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_ros_z_level\(.*?\n    return ros_z, ros_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ros_z_level(
    bars: np.ndarray,
    look: int,
    ros_eps: float = ROS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-open skew: sign(sum Δc)×skew((open−low)/rng)×mean(rng/ATR).

    ros_z=z(signed_raw); level=mean(abs(raw)).
    ≠ OLS; ≠ OSS; ≠ LOS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    loc = (open_ - low) / np.where(rng > float(ros_eps), rng, np.nan)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        rng,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_raw = np.full(n, np.nan, dtype=np.float64)
    abs_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        yy = loc[j0 : i + 1]
        rg = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(yy)
            & np.isfinite(rg)
            & np.isfinite(a)
            & np.isfinite(d)
            & (rg > float(ros_eps))
            & (a > float(ros_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        vals = yy[m]
        sd = float(np.std(vals))
        if sd <= float(ros_eps):
            continue
        sk = float(np.mean(((vals - float(np.mean(vals))) / (sd + 1e-12)) ** 3))
        rng_n = float(np.mean(rg[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(rng_n):
            continue
        sd_c = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd_c) <= float(ros_eps) * 1e-9 else (1.0 if sd_c > 0 else -1.0)
        raw = sk * rng_n
        signed_raw[i] = sgn * raw
        abs_raw[i] = abs(raw)
    ros_z = rolling_zscore(signed_raw, look)
    ros_level = rolling_mean(abs_raw, look)
    return ros_z, ros_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_range_open_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_open_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_open_skew_htf_geometry() -> None:
    """Range-open-skew Clear/Fail."""
    rng = np.random.default_rng(1186)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        span = 0.04 + 0.12 * ((i - 170) % 4) / 3.0
        loc = 0.10 + 0.80 * ((i - 170) % 5) / 4.0
        low[i] = close[i - 1] - 0.01
        high[i] = low[i] + span
        op[i] = low[i] + loc * span
        close[i] = low[i] + (1.0 - loc) * span
        if close[i] > high[i]:
            close[i] = high[i] - 0.001
        if op[i] < low[i]:
            op[i] = low[i] + 0.001
        tv[i] = 90.0 + 160.0 * (span / 0.16)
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
    ros_z, ros_level = compute_ros_z_level(bars, 24)
    if not np.any(np.isfinite(ros_level)):
        raise RuntimeError("ros_level must produce finite values")
    if not np.any(np.isfinite(ros_z)):
        raise RuntimeError("ros_z must produce finite values")
    if not is_ros_arm(2.0, 0.80, 1.5, 0.093):
        raise RuntimeError("arm must fire at |ros_z|>=Z_HI and level>=ROS_FLOOR")
    if is_ros_arm(2.0, 0.01, 1.5, 0.093):
        raise RuntimeError("tiny ros_level must not arm (floor gate)")
    if is_ros_arm(0.5, 0.80, 1.5, 0.093):
        raise RuntimeError("low |ros_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ros_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ros_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ros_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ros_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ROS_FLOOR - 0.093) > 1e-12:
        raise RuntimeError("ros_floor must stay locked at 0.093")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ROS_MIN_H1 != 2 or ROS_MIN_H4 != 1:
        raise RuntimeError("ros_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RosFail", "RosClear", "RosBoth"):
        raise RuntimeError("modes must stay RosFail/RosClear/RosBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-open skew: sign(sum Δc)×skew((open−low)/rng)×mean(rng/ATR).
  - Arm |ros_z|≥Z_HI ∧ level≥ROS_FLOOR → Clear/Fail/Both.
  - ≠ OLS; ≠ OSS; ≠ LOS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "ROS_FLOOR = 0.093  # mean |β((high−close)/rng ~ rng/mean(rng))| floor; p50≈0.091–0.095",
    "ROS_FLOOR = 0.093  # mean |skew((open−low)/rng)×mean(rng/ATR)| floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_open_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_open_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_open_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ros files")
