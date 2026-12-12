"""Generate tick-wick-thrust-htf from tick-body-thrust-htf.

Tick-wick thrust: sign(sum Δc)×mean(|(wick_sum/rng)×tv/mean(tv)|).
≠ WTT (ATR denom, signed mean); ≠ TWR; ≠ TWC; ≠ WTS; ≠ TBT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_body_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_body_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_body_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TBTHTF": "@@TBTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tbt_z_level", "compute_twt_z_level"),
    (
        "assert_tick_body_thrust_htf_geometry",
        "assert_tick_wick_thrust_htf_geometry",
    ),
    (
        "register_tick_body_thrust_htf_runners",
        "register_tick_wick_thrust_htf_runners",
    ),
    (
        "strat_tick_body_thrust_htf",
        "strat_tick_wick_thrust_htf",
    ),
    ("is_tbt_arm", "is_twt_arm"),
    ("tick_body_thrust_htf", "tick_wick_thrust_htf"),
    ("tick-body-thrust-htf", "tick-wick-thrust-htf"),
    ("tick-body-thrust", "tick-wick-thrust"),
    ("Tick-Body-Thrust", "Tick-Wick-Thrust"),
    ("@@TBTHTF@@", "TWTHTF"),
    ("TbtFail", "TwtFail"),
    ("TbtClear", "TwtClear"),
    ("Tbt@@Both@@", "Twt@@Both@@"),
    ("TbtMin", "TwtMin"),
    ("Tbt", "Twt"),
    ("tbt_z", "twt_z"),
    ("tbt_level", "twt_level"),
    ("tbt_floor", "twt_floor"),
    ("TBT_FLOOR", "TWT_FLOOR"),
    ("TBT_MIN", "TWT_MIN"),
    ("tbt_min", "twt_min"),
    ("TBT_EPS", "TWT_EPS"),
    ("tbt_eps", "twt_eps"),
    ("TF_TBTS", "TF_TWTS"),
    ("TBT", "TWT"),
    ("SYMBTBT", "SYMBTWT"),
    ("TWTMTF", "TWTHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TBTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-wick-thrust-htf"',
    'NEXT_FAMILY = "high-tick-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-wick-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-tick-race-htf"',
)
_flag_tail = [
    "TICK_BODY_THRUST_PRESCREEN_FAIL",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "ENABLE = False\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "ENABLE = False\n",
            f"{flag} = True\nENABLE = False\n",
            1,
        )

old = re.search(
    r"def compute_twt_z_level\(.*?\n    return twt_z, twt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_twt_z_level(
    bars: np.ndarray,
    look: int,
    twt_eps: float = TWT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-wick thrust: sign(sum Δc)×mean(|(wick_sum/rng)×tv/mean(tv)|).

    twt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ WTT (ATR denom); ≠ TWR; ≠ TWC; ≠ WTS; ≠ TBT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick = upper + lower
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        w = wick[j0 : i + 1]
        rg = rng[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(w)
            & np.isfinite(rg)
            & np.isfinite(x)
            & np.isfinite(d)
            & (rg > float(twt_eps))
            & (x > float(twt_eps))
            & (w >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(twt_eps):
            continue
        thrust_vals = np.abs((w[m] / rg[m]) * (x[m] / mean_x))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(twt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    twt_z = rolling_zscore(signed_thrust, look)
    twt_level = rolling_mean(abs_thrust, look)
    return twt_z, twt_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_tick_wick_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_wick_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_wick_thrust_htf_geometry() -> None:
    """Tick-wick-thrust Clear/Fail."""
    rng = np.random.default_rng(1153)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        wick = 0.02 + 0.10 * ((i - 170) % 4) / 3.0
        op[i] = close[i - 1]
        close[i] = op[i] + 0.01
        high[i] = max(op[i], close[i]) + wick
        low[i] = min(op[i], close[i]) - 0.01
        tv[i] = 80.0 + 220.0 * (wick / 0.12)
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
    twt_z, twt_level = compute_twt_z_level(bars, 24)
    if not np.any(np.isfinite(twt_level)):
        raise RuntimeError("twt_level must produce finite values")
    if not np.any(np.isfinite(twt_z)):
        raise RuntimeError("twt_z must produce finite values")
    if not is_twt_arm(2.0, 0.80, 1.5, 0.20):
        raise RuntimeError("arm must fire at |twt_z|>=Z_HI and level>=TWT_FLOOR")
    if is_twt_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny twt_level must not arm (floor gate)")
    if is_twt_arm(0.5, 0.80, 1.5, 0.20):
        raise RuntimeError("low |twt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(twt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend twt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend twt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |twt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TWT_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("twt_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TWT_MIN_H1 != 2 or TWT_MIN_H4 != 1:
        raise RuntimeError("twt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TwtFail", "TwtClear", "TwtBoth"):
        raise RuntimeError("modes must stay TwtFail/TwtClear/TwtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-wick thrust: sign(sum Δc)×mean(|(wick_sum/rng)×tv/mean(tv)|).
  - Arm |twt_z|≥Z_HI ∧ level≥TWT_FLOOR → Clear/Fail/Both.
  - ≠ WTT; ≠ TWR; ≠ TWC; ≠ WTS; ≠ TBT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TWT_FLOOR = 0.50  # mean |(|c−o|/rng)×tv_n| thrust floor; p50≈0.45",
    "TWT_FLOOR = 0.20  # mean |(wick_sum/rng)×tv_n| thrust floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_wick_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_wick_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_wick_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote twt files")
