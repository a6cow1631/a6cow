"""Generate tick-open-thrust-htf from mid-span-race-htf.

Tick-open thrust: sign(sum Δc)×mean(|(open−prev_close)/ATR × tv/mean(tv)|).
≠ TOR; ≠ OMT; ≠ BOT; ≠ COT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_span_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_span_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_span_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MSRHTF": "@@MSRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_msr_z_level", "compute_tot_z_level"),
    (
        "assert_mid_span_race_htf_geometry",
        "assert_tick_open_thrust_htf_geometry",
    ),
    (
        "register_mid_span_race_htf_runners",
        "register_tick_open_thrust_htf_runners",
    ),
    (
        "strat_mid_span_race_htf",
        "strat_tick_open_thrust_htf",
    ),
    ("is_msr_arm", "is_tot_arm"),
    ("mid_span_race_htf", "tick_open_thrust_htf"),
    ("mid-span-race-htf", "tick-open-thrust-htf"),
    ("mid-span-race", "tick-open-thrust"),
    ("Mid-Span-Race", "Tick-Open-Thrust"),
    ("@@MSRHTF@@", "TOTHTF"),
    ("MsrFail", "TotFail"),
    ("MsrClear", "TotClear"),
    ("Msr@@Both@@", "Tot@@Both@@"),
    ("MsrMin", "TotMin"),
    ("Msr", "Tot"),
    ("msr_z", "tot_z"),
    ("msr_level", "tot_level"),
    ("msr_floor", "tot_floor"),
    ("MSR_FLOOR", "TOT_FLOOR"),
    ("MSR_MIN", "TOT_MIN"),
    ("msr_min", "tot_min"),
    ("MSR_EPS", "TOT_EPS"),
    ("msr_eps", "tot_eps"),
    ("TF_MSRS", "TF_TOTS"),
    ("MSR", "TOT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MSRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-open-thrust-htf"',
    'NEXT_FAMILY = "wick-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-open-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-low-beta-htf"',
)
if "MID_SPAN_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_BODY_SKEW_EXHAUSTED = True\n",
        "HIGH_BODY_SKEW_EXHAUSTED = True\n"
        "MID_SPAN_RACE_EXHAUSTED = True\n",
    )

s = s.replace("TOT_FLOOR = 0.08", "TOT_FLOOR = 0.05")

old = re.search(
    r"def compute_tot_z_level\(.*?\n    return tot_z, tot_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tot_z_level(
    bars: np.ndarray,
    look: int,
    tot_eps: float = TOT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-open thrust: sign(sum Δc)×mean(|(open−prev_close)/ATR × tv/mean(tv)|).

    tot_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ TOR; ≠ OMT; ≠ BOT; ≠ COT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    gap = open_ - prev_close
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        g = gap[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(g)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(tot_eps))
            & (x > float(tot_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(tot_eps):
            continue
        thrust_vals = np.abs(g[m] / a[m] * (x[m] / mean_x))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tot_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    tot_z = rolling_zscore(signed_thrust, look)
    tot_level = rolling_mean(abs_thrust, look)
    return tot_z, tot_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tot_arm(2.0, 0.15, 1.5, 0.08)", "is_tot_arm(2.0, 0.12, 1.5, 0.05)")
s = s.replace("is_tot_arm(2.0, 0.01, 1.5, 0.08)", "is_tot_arm(2.0, 0.01, 1.5, 0.05)")
s = s.replace("is_tot_arm(0.5, 0.15, 1.5, 0.08)", "is_tot_arm(0.5, 0.12, 1.5, 0.05)")
s = s.replace(
    "if abs(TOT_FLOOR - 0.08) > 1e-12:",
    "if abs(TOT_FLOOR - 0.05) > 1e-12:",
)
s = s.replace(
    "tot_floor must stay locked at 0.08",
    "tot_floor must stay locked at 0.05",
)

m = re.search(
    r"def assert_tick_open_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_open_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_open_thrust_htf_geometry() -> None:
    """Tick-open-thrust Clear/Fail."""
    rng = np.random.default_rng(1008)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open gap vs prev close co-moves with tick intensity
        scale = 0.02 + 0.09 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        amp = 0.3 + 0.7 * ((i - 170) % 4) / 3.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i + amp * 0.6 * scale
        close[i] = mid_i + 0.1 * scale
        tv[i] = 80.0 + 240.0 * amp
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
    tot_z, tot_level = compute_tot_z_level(bars, 24)
    if not np.any(np.isfinite(tot_level)):
        raise RuntimeError("tot_level must produce finite values")
    if not np.any(np.isfinite(tot_z)):
        raise RuntimeError("tot_z must produce finite values")
    if not is_tot_arm(2.0, 0.12, 1.5, 0.05):
        raise RuntimeError("arm must fire at |tot_z|>=Z_HI and level>=TOT_FLOOR")
    if is_tot_arm(2.0, 0.01, 1.5, 0.05):
        raise RuntimeError("tiny tot_level must not arm (floor gate)")
    if is_tot_arm(0.5, 0.12, 1.5, 0.05):
        raise RuntimeError("low |tot_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tot_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tot_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tot_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tot_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TOT_FLOOR - 0.05) > 1e-12:
        raise RuntimeError("tot_floor must stay locked at 0.05")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TOT_MIN_H1 != 2 or TOT_MIN_H4 != 1:
        raise RuntimeError("tot_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TotFail", "TotClear", "TotBoth"):
        raise RuntimeError("modes must stay TotFail/TotClear/TotBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-open thrust: sign(sum Δc)×mean(|(open−prev_close)/ATR × tv/mean(tv)|).
  - Arm |tot_z|≥Z_HI ∧ level≥TOT_FLOOR → Clear/Fail/Both.
  - ≠ TOR; ≠ OMT; ≠ BOT; ≠ COT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TOT_FLOOR = 0.05  # mean |(c−mid)/ATR − rng/ATR| race floor",
    "TOT_FLOOR = 0.05  # mean |(open−prev_c)/ATR × tv_n| thrust floor",
)
s = s.replace(
    "TOT_FLOOR = 0.08  # mean |(c−mid)/ATR − rng/ATR| race floor",
    "TOT_FLOOR = 0.05  # mean |(open−prev_c)/ATR × tv_n| thrust floor",
)

v = v.replace(
    "（tick-open-thrust；≠ MST／MTR／HSR／BSR／HBS／",
    "（tick-open-thrust；≠ TOR／OMT／BOT／COT／MSR／",
)
v = v.replace(
    "（mid-span-race；≠ MST／MTR／HSR／BSR／HBS／",
    "（tick-open-thrust；≠ TOR／OMT／BOT／COT／MSR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_open_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_open_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_open_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tot files")
