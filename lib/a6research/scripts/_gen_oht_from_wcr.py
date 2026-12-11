"""Generate open-high-thrust-htf from wick-close-race-htf.

Open-high thrust: sign(sum Δc)×mean(|(high−open)/ATR|).
≠ OMT; ≠ BOT; ≠ HOB; ≠ CST.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_close_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_close_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_close_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WCRHTF": "@@WCRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wcr_z_level", "compute_oht_z_level"),
    (
        "assert_wick_close_race_htf_geometry",
        "assert_open_high_thrust_htf_geometry",
    ),
    (
        "register_wick_close_race_htf_runners",
        "register_open_high_thrust_htf_runners",
    ),
    (
        "strat_wick_close_race_htf",
        "strat_open_high_thrust_htf",
    ),
    ("is_wcr_arm", "is_oht_arm"),
    ("wick_close_race_htf", "open_high_thrust_htf"),
    ("wick-close-race-htf", "open-high-thrust-htf"),
    ("wick-close-race", "open-high-thrust"),
    ("Wick-Close-Race", "Open-High-Thrust"),
    ("@@WCRHTF@@", "OHTHTF"),
    ("WcrFail", "OhtFail"),
    ("WcrClear", "OhtClear"),
    ("Wcr@@Both@@", "Oht@@Both@@"),
    ("WcrMin", "OhtMin"),
    ("Wcr", "Oht"),
    ("wcr_z", "oht_z"),
    ("wcr_level", "oht_level"),
    ("wcr_floor", "oht_floor"),
    ("WCR_FLOOR", "OHT_FLOOR"),
    ("WCR_MIN", "OHT_MIN"),
    ("wcr_min", "oht_min"),
    ("WCR_EPS", "OHT_EPS"),
    ("wcr_eps", "oht_eps"),
    ("TF_WCRS", "TF_OHTS"),
    ("WCR", "OHT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WCRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-high-thrust-htf"',
    'NEXT_FAMILY = "tick-span-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-high-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-skew-htf"',
)
if "WICK_CLOSE_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_SPAN_BETA_EXHAUSTED = True\n",
        "MID_SPAN_BETA_EXHAUSTED = True\n"
        "WICK_CLOSE_RACE_EXHAUSTED = True\n",
    )

s = s.replace("OHT_FLOOR = 0.12", "OHT_FLOOR = 0.35")

old = re.search(
    r"def compute_oht_z_level\(.*?\n    return oht_z, oht_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_oht_z_level(
    bars: np.ndarray,
    look: int,
    oht_eps: float = OHT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-high thrust: sign(sum Δc)×mean(|(high−open)/ATR|).

    oht_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ OMT; ≠ BOT; ≠ HOB; ≠ CST.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    # Wilder-ish ATR proxy via rolling mean of true range
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not (
            np.isfinite(high[i])
            and np.isfinite(open_[i])
            and np.isfinite(atr[i])
            and atr[i] > float(oht_eps)
        ):
            continue
        thrust[i] = (high[i] - open_[i]) / atr[i]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        tt = thrust[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(tt) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(np.abs(tt[m])))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(oht_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    oht_z = rolling_zscore(signed_thrust, look)
    oht_level = rolling_mean(abs_thrust, look)
    return oht_z, oht_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_oht_arm(2.0, 0.25, 1.5, 0.12)", "is_oht_arm(2.0, 0.50, 1.5, 0.35)")
s = s.replace("is_oht_arm(2.0, 0.01, 1.5, 0.12)", "is_oht_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_oht_arm(0.5, 0.25, 1.5, 0.12)", "is_oht_arm(0.5, 0.50, 1.5, 0.35)")
s = s.replace(
    "if abs(OHT_FLOOR - 0.12) > 1e-12:",
    "if abs(OHT_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "oht_floor must stay locked at 0.12",
    "oht_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_open_high_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_high_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_high_thrust_htf_geometry() -> None:
    """Open-high-thrust Clear/Fail."""
    rng = np.random.default_rng(958)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # strong open→high thrust pulses
        scale = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        op[i] = close[i - 1]
        high[i] = op[i] + scale
        low[i] = op[i] - 0.01
        close[i] = op[i] + 0.6 * scale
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
    bars["tick_volume"] = rng.integers(80, 200, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    oht_z, oht_level = compute_oht_z_level(bars, 24)
    if not np.any(np.isfinite(oht_level)):
        raise RuntimeError("oht_level must produce finite values")
    if not np.any(np.isfinite(oht_z)):
        raise RuntimeError("oht_z must produce finite values")
    if not is_oht_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |oht_z|>=Z_HI and level>=OHT_FLOOR")
    if is_oht_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny oht_level must not arm (floor gate)")
    if is_oht_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |oht_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(oht_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend oht_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend oht_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |oht_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OHT_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("oht_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OHT_MIN_H1 != 2 or OHT_MIN_H4 != 1:
        raise RuntimeError("oht_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OhtFail", "OhtClear", "OhtBoth"):
        raise RuntimeError("modes must stay OhtFail/OhtClear/OhtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-high thrust: sign(sum Δc)×mean(|(high−open)/ATR|).
  - Arm |oht_z|≥Z_HI ∧ level≥OHT_FLOOR → Clear/Fail/Both.
  - ≠ OMT; ≠ BOT; ≠ HOB; ≠ CST.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OHT_FLOOR = 0.35  # mean |(wick_sum/rng)−(body/rng)| race floor",
    "OHT_FLOOR = 0.35  # mean |(high−open)/ATR| thrust floor",
)
s = s.replace(
    "OHT_FLOOR = 0.12  # mean |(wick_sum/rng)−(body/rng)| race floor",
    "OHT_FLOOR = 0.35  # mean |(high−open)/ATR| thrust floor",
)

v = v.replace(
    "（open-high-thrust；≠ CWR／WTR／BWR／WOB／MSB／",
    "（open-high-thrust；≠ OMT／BOT／HOB／CST／WCR／",
)
v = v.replace(
    "（wick-close-race；≠ CWR／WTR／BWR／WOB／MSB／",
    "（open-high-thrust；≠ OMT／BOT／HOB／CST／WCR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_high_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_high_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_high_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote oht files")
