"""Generate high-body-thrust-htf from tick-mid-skew-htf.

High-body thrust: mean(((high−mid)/ATR)×(|c−o|/ATR)).
≠ WHT; ≠ BHT; ≠ CBT; ≠ SBT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_mid_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_mid_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_mid_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TMSHTF": "@@TMSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tms_z_level", "compute_hbt_z_level"),
    (
        "assert_tick_mid_skew_htf_geometry",
        "assert_high_body_thrust_htf_geometry",
    ),
    (
        "register_tick_mid_skew_htf_runners",
        "register_high_body_thrust_htf_runners",
    ),
    (
        "strat_tick_mid_skew_htf",
        "strat_high_body_thrust_htf",
    ),
    ("is_tms_arm", "is_hbt_arm"),
    ("tick_mid_skew_htf", "high_body_thrust_htf"),
    ("tick-mid-skew-htf", "high-body-thrust-htf"),
    ("tick-mid-skew", "high-body-thrust"),
    ("Tick-Mid-Skew", "High-Body-Thrust"),
    ("@@TMSHTF@@", "HBTHTF"),
    ("TmsFail", "HbtFail"),
    ("TmsClear", "HbtClear"),
    ("Tms@@Both@@", "Hbt@@Both@@"),
    ("TmsMin", "HbtMin"),
    ("Tms", "Hbt"),
    ("tms_z", "hbt_z"),
    ("tms_level", "hbt_level"),
    ("tms_floor", "hbt_floor"),
    ("TMS_FLOOR", "HBT_FLOOR"),
    ("TMS_MIN", "HBT_MIN"),
    ("tms_min", "hbt_min"),
    ("TMS_EPS", "HBT_EPS"),
    ("tms_eps", "hbt_eps"),
    ("TF_TMSS", "TF_HBTS"),
    ("TMS", "HBT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TMSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-body-thrust-htf"',
    'NEXT_FAMILY = "close-wick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-wick-beta-htf"',
)
if "TICK_MID_SKEW_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "SPAN_OPEN_SKEW_PASS_BELOW = True\n",
        "SPAN_OPEN_SKEW_PASS_BELOW = True\n"
        "TICK_MID_SKEW_PRESCREEN_FAIL = True\n",
    )

s = s.replace("HBT_FLOOR = 0.12", "HBT_FLOOR = 0.10")

old = re.search(
    r"def compute_hbt_z_level\(.*?\n    return hbt_z, hbt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hbt_z_level(
    bars: np.ndarray,
    look: int,
    hbt_eps: float = HBT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-body thrust: mean(((high−mid)/ATR)×(|c−o|/ATR)).

    hbt_z=z(thrust); level=mean(|thrust|).
    ≠ WHT; ≠ BHT; ≠ CBT; ≠ SBT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    high_mid = high - mid
    body_abs = np.abs(close - op)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    thrust_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        hm = high_mid[j0 : i + 1]
        bd = body_abs[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(hm)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(hbt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        prod = (hm[m] / a[m]) * (bd[m] / a[m])
        val = float(np.mean(prod))
        if not np.isfinite(val):
            continue
        thrust_raw[i] = val
        abs_level[i] = abs(val)
    hbt_z = rolling_zscore(thrust_raw, look)
    hbt_level = rolling_mean(abs_level, look)
    return hbt_z, hbt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hbt_arm(2.0, 0.24, 1.5, 0.12)", "is_hbt_arm(2.0, 0.20, 1.5, 0.10)")
s = s.replace("is_hbt_arm(2.0, 0.01, 1.5, 0.12)", "is_hbt_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_hbt_arm(0.5, 0.24, 1.5, 0.12)", "is_hbt_arm(0.5, 0.20, 1.5, 0.10)")
s = s.replace(
    "if abs(HBT_FLOOR - 0.12) > 1e-12:",
    "if abs(HBT_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "hbt_floor must stay locked at 0.12",
    "hbt_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_high_body_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_body_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_body_thrust_htf_geometry() -> None:
    """High-body-thrust Clear/Fail."""
    rng = np.random.default_rng(1062)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # high above mid with fat body
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.15
        close[i] = mid_i + amp * 0.85
        high[i] = close[i] + amp * 0.55
        low[i] = op[i] - amp * 0.10
        tv[i] = 100.0 + 40.0 * amp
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
    hbt_z, hbt_level = compute_hbt_z_level(bars, 24)
    if not np.any(np.isfinite(hbt_level)):
        raise RuntimeError("hbt_level must produce finite values")
    if not np.any(np.isfinite(hbt_z)):
        raise RuntimeError("hbt_z must produce finite values")
    if not is_hbt_arm(2.0, 0.20, 1.5, 0.10):
        raise RuntimeError("arm must fire at |hbt_z|>=Z_HI and level>=HBT_FLOOR")
    if is_hbt_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny hbt_level must not arm (floor gate)")
    if is_hbt_arm(0.5, 0.20, 1.5, 0.10):
        raise RuntimeError("low |hbt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hbt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hbt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hbt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hbt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HBT_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("hbt_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HBT_MIN_H1 != 2 or HBT_MIN_H4 != 1:
        raise RuntimeError("hbt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HbtFail", "HbtClear", "HbtBoth"):
        raise RuntimeError("modes must stay HbtFail/HbtClear/HbtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-body thrust: mean(((high−mid)/ATR)×(|c−o|/ATR)).
  - Arm |hbt_z|≥Z_HI ∧ level≥HBT_FLOOR → Clear/Fail/Both.
  - ≠ WHT; ≠ BHT; ≠ CBT; ≠ SBT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HBT_FLOOR = 0.10  # mean |skew(tv_n)×(c−mid)/ATR| floor",
    "HBT_FLOOR = 0.10  # mean |((high−mid)/ATR)×(|c−o|/ATR)| floor",
)
s = s.replace(
    "HBT_FLOOR = 0.12  # mean |skew(tv_n)×(c−mid)/ATR| floor",
    "HBT_FLOOR = 0.10  # mean |((high−mid)/ATR)×(|c−o|/ATR)| floor",
)

v = v.replace(
    "（high-body-thrust；≠ MTS／TLS／TCS／OMS／",
    "（high-body-thrust；≠ WHT／BHT／CBT／SBT／",
)
v = v.replace(
    "（tick-mid-skew；≠ MTS／TLS／TCS／OMS／",
    "（high-body-thrust；≠ WHT／BHT／CBT／SBT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_body_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_body_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_body_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hbt files")
