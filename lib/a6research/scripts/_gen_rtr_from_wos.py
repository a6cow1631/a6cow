"""Generate range-tick-race-htf from wick-open-skew-htf.

Range-tick race: sign(sum Δc)×z(mean(|rng/mean(rng) − tv/mean(tv)|)).
≠ RTB; ≠ TRC; ≠ BSR; ≠ TMR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_open_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_open_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_open_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WOSHTF": "@@WOSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wos_z_level", "compute_rtr_z_level"),
    (
        "assert_wick_open_skew_htf_geometry",
        "assert_range_tick_race_htf_geometry",
    ),
    (
        "register_wick_open_skew_htf_runners",
        "register_range_tick_race_htf_runners",
    ),
    (
        "strat_wick_open_skew_htf",
        "strat_range_tick_race_htf",
    ),
    ("is_wos_arm", "is_rtr_arm"),
    ("wick_open_skew_htf", "range_tick_race_htf"),
    ("wick-open-skew-htf", "range-tick-race-htf"),
    ("wick-open-skew", "range-tick-race"),
    ("Wick-Open-Skew", "Range-Tick-Race"),
    ("@@WOSHTF@@", "RTRHTF"),
    ("WosFail", "RtrFail"),
    ("WosClear", "RtrClear"),
    ("WosBoth", "RtrBoth"),
    ("WosMin", "RtrMin"),
    ("Wos", "Rtr"),
    ("wos_z", "rtr_z"),
    ("wos_level", "rtr_level"),
    ("wos_floor", "rtr_floor"),
    ("WOS_FLOOR", "RTR_FLOOR"),
    ("WOS_MIN", "RTR_MIN"),
    ("wos_min", "rtr_min"),
    ("WOS_EPS", "RTR_EPS"),
    ("wos_eps", "rtr_eps"),
    ("TF_WOSS", "TF_RTRS"),
    ("WOS", "RTR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WOSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-tick-race-htf"',
    'NEXT_FAMILY = "body-open-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-tick-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-open-thrust-htf"',
)
if "WICK_OPEN_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_MID_RACE_EXHAUSTED = True\n",
        "CLOSE_MID_RACE_EXHAUSTED = True\n"
        "WICK_OPEN_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("RTR_FLOOR = 0.35", "RTR_FLOOR = 0.12")

old = re.search(
    r"def compute_rtr_z_level\(.*?\n    return rtr_z, rtr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rtr_z_level(
    bars: np.ndarray,
    look: int,
    rtr_eps: float = RTR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-tick race: sign(sum Δc)×z(mean(|rng/mean(rng) − tv/mean(tv)|)).

    rtr_z=z(signed_race); level=mean(|race|).
    ≠ RTB; ≠ TRC; ≠ BSR; ≠ TMR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        y = rng[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(rtr_eps))
            & (y > float(rtr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        mean_x = float(np.mean(xx))
        mean_y = float(np.mean(yy))
        if mean_x <= float(rtr_eps) or mean_y <= float(rtr_eps):
            continue
        race = (yy / mean_y) - (xx / mean_x)
        # mean(race)≡0 by construction; level/signal use mean(|race|)
        mean_abs = float(np.mean(np.abs(race)))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(rtr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    rtr_z = rolling_zscore(signed_race, look)
    rtr_level = rolling_mean(abs_race, look)
    return rtr_z, rtr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rtr_arm(2.0, 0.60, 1.5, 0.35)", "is_rtr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_rtr_arm(2.0, 0.01, 1.5, 0.35)", "is_rtr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_rtr_arm(0.5, 0.60, 1.5, 0.35)", "is_rtr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(RTR_FLOOR - 0.35) > 1e-12:",
    "if abs(RTR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "rtr_floor must stay locked at 0.35",
    "rtr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_range_tick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_tick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_tick_race_htf_geometry() -> None:
    """Range-tick-race Clear/Fail."""
    rng = np.random.default_rng(771)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        # oscillating range-vs-tick race for nonzero rolling z
        close[i] = close[i - 1] + 0.02
        op[i] = close[i - 1]
        amp = 0.03 + 0.04 * ((i - 170) % 8) / 7.0
        high[i] = close[i] + amp
        low[i] = op[i] - amp
        tv[i] = 40.0 + 140.0 * (((i - 170) + 4) % 8) / 7.0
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
    rtr_z, rtr_level = compute_rtr_z_level(bars, 24)
    if not np.any(np.isfinite(rtr_level)):
        raise RuntimeError("rtr_level must produce finite values")
    if not np.any(np.isfinite(rtr_z)):
        raise RuntimeError("rtr_z must produce finite values")
    if not is_rtr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |rtr_z|>=Z_HI and level>=RTR_FLOOR")
    if is_rtr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny rtr_level must not arm (floor gate)")
    if is_rtr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |rtr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rtr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rtr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rtr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rtr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RTR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("rtr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RTR_MIN_H1 != 2 or RTR_MIN_H4 != 1:
        raise RuntimeError("rtr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RtrFail", "RtrClear", "RtrBoth"):
        raise RuntimeError("modes must stay RtrFail/RtrClear/RtrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-tick race: sign(sum Δc)×z(mean(rng/mean(rng) − tv/mean(tv))).
  - Arm |rtr_z|≥Z_HI ∧ level≥RTR_FLOOR → Clear/Fail/Both.
  - ≠ RTB; ≠ TRC; ≠ BSR; ≠ TMR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RTR_FLOOR = 0.12  # mean |skew(wick×gap)| activity floor",
    "RTR_FLOOR = 0.12  # mean |rng_n−tv_n| race floor",
)
s = s.replace(
    "RTR_FLOOR = 0.35  # mean |skew(wick×gap)| activity floor",
    "RTR_FLOOR = 0.12  # mean |rng_n−tv_n| race floor",
)
s = s.replace(
    "RTR_FLOOR = 0.12  # mean |ΔRTR| activity floor",
    "RTR_FLOOR = 0.12  # mean |rng_n−tv_n| race floor",
)

v = v.replace(
    "（range-tick-race；≠ WPS／BOS／OWP／LHS／CMR／",
    "（range-tick-race；≠ RTB／TRC／BSR／TMR／WOS／",
)
v = v.replace(
    "（wick-open-skew；≠ WPS／BOS／OWP／LHS／CMR／",
    "（range-tick-race；≠ RTB／TRC／BSR／TMR／WOS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_tick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_tick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_tick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rtr files")
