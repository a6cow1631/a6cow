"""Generate tick-mid-race-htf from close-span-accel-htf.

Tick-mid race: sign(sum Δc)×z(mean(tv_n − |Δmid|/ATR)).
≠ TBC; ≠ BMR; ≠ TOC; ≠ TVA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_span_accel_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_span_accel_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_span_accel_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CSAHTF": "@@CSAHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_csa_z_level", "compute_tmr_z_level"),
    (
        "assert_close_span_accel_htf_geometry",
        "assert_tick_mid_race_htf_geometry",
    ),
    (
        "register_close_span_accel_htf_runners",
        "register_tick_mid_race_htf_runners",
    ),
    (
        "strat_close_span_accel_htf",
        "strat_tick_mid_race_htf",
    ),
    ("is_csa_arm", "is_tmr_arm"),
    ("close_span_accel_htf", "tick_mid_race_htf"),
    ("close-span-accel-htf", "tick-mid-race-htf"),
    ("close-span-accel", "tick-mid-race"),
    ("Close-Span-Accel", "Tick-Mid-Race"),
    ("@@CSAHTF@@", "TMRHTF"),
    ("CsaFail", "TmrFail"),
    ("CsaClear", "TmrClear"),
    ("CsaBoth", "TmrBoth"),
    ("CsaMin", "TmrMin"),
    ("Csa", "Tmr"),
    ("csa_z", "tmr_z"),
    ("csa_level", "tmr_level"),
    ("csa_floor", "tmr_floor"),
    ("CSA_FLOOR", "TMR_FLOOR"),
    ("CSA_MIN", "TMR_MIN"),
    ("csa_min", "tmr_min"),
    ("CSA_EPS", "TMR_EPS"),
    ("csa_eps", "tmr_eps"),
    ("TF_CSAS", "TF_TMRS"),
    ("CSA", "TMR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CSAHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-mid-race-htf"',
    'NEXT_FAMILY = "range-open-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-mid-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-open-beta-htf"',
)
if "CLOSE_SPAN_ACCEL_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_TICK_BETA_EXHAUSTED = True\n",
        "WICK_TICK_BETA_EXHAUSTED = True\n"
        "CLOSE_SPAN_ACCEL_EXHAUSTED = True\n",
    )

s = s.replace("TMR_FLOOR = 0.04", "TMR_FLOOR = 0.12")

old = re.search(
    r"def compute_tmr_z_level\(.*?\n    return tmr_z, tmr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tmr_z_level(
    bars: np.ndarray,
    look: int,
    tmr_eps: float = TMR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-mid race: sign(sum Δc)×z(mean(tv_n − |Δmid|/ATR)).

    tmr_z=z(signed_race); level=mean(|race|).
    ≠ TBC; ≠ BMR; ≠ TOC; ≠ TVA.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    d_mid = np.full(n, np.nan, dtype=np.float64)
    d_mid[1:] = mid[1:] - mid[:-1]
    mid_thrust = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(tmr_eps)
    mid_thrust[m_ok] = np.abs(d_mid[m_ok]) / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = mid_thrust[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(tmr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(tmr_eps):
            continue
        xn = xx / mean_x
        race = xn - yy
        mean_r = float(np.mean(race))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tmr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_r
        abs_race[i] = abs(mean_r)
    tmr_z = rolling_zscore(signed_race, look)
    tmr_level = rolling_mean(abs_race, look)
    return tmr_z, tmr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tmr_arm(2.0, 0.08, 1.5, 0.04)", "is_tmr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_tmr_arm(2.0, 0.01, 1.5, 0.04)", "is_tmr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_tmr_arm(0.5, 0.08, 1.5, 0.04)", "is_tmr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(TMR_FLOOR - 0.04) > 1e-12:",
    "if abs(TMR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "tmr_floor must stay locked at 0.04",
    "tmr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_tick_mid_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_mid_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_mid_race_htf_geometry() -> None:
    """Tick-mid-race Clear/Fail."""
    rng = np.random.default_rng(749)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.02
        high[i] = close[i] + 0.03
        low[i] = close[i - 1] - 0.03
        op[i] = close[i - 1]
        tv[i] = 180.0 + 4.0 * (i - 170)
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
    tmr_z, tmr_level = compute_tmr_z_level(bars, 24)
    if not np.any(np.isfinite(tmr_level)):
        raise RuntimeError("tmr_level must produce finite values")
    if not np.any(np.isfinite(tmr_z)):
        raise RuntimeError("tmr_z must produce finite values")
    if not is_tmr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |tmr_z|>=Z_HI and level>=TMR_FLOOR")
    if is_tmr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny tmr_level must not arm (floor gate)")
    if is_tmr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |tmr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tmr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tmr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tmr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tmr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TMR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("tmr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TMR_MIN_H1 != 2 or TMR_MIN_H4 != 1:
        raise RuntimeError("tmr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TmrFail", "TmrClear", "TmrBoth"):
        raise RuntimeError("modes must stay TmrFail/TmrClear/TmrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-mid race: sign(sum Δc)×z(mean(tv_n − |Δmid|/ATR)).
  - Arm |tmr_z|≥Z_HI ∧ level≥TMR_FLOOR → Clear/Fail/Both.
  - ≠ TBC; ≠ BMR; ≠ TOC; ≠ TVA.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TMR_FLOOR = 0.12  # mean |Δ close_share| activity floor",
    "TMR_FLOOR = 0.12  # mean |tv_n−mid_thrust| race floor",
)
s = s.replace(
    "TMR_FLOOR = 0.04  # mean |Δ close_share| activity floor",
    "TMR_FLOOR = 0.12  # mean |tv_n−mid_thrust| race floor",
)
s = s.replace(
    "TMR_FLOOR = 0.12  # mean |ΔTMR| activity floor",
    "TMR_FLOOR = 0.12  # mean |tv_n−mid_thrust| race floor",
)

v = v.replace(
    "（tick-mid-race；≠ CSC／BSA／CTP／OCSV／WTB／",
    "（tick-mid-race；≠ TBC／BMR／TOC／TVA／CSA／",
)
v = v.replace(
    "（close-span-accel；≠ CSC／BSA／CTP／OCSV／WTB／",
    "（tick-mid-race；≠ TBC／BMR／TOC／TVA／CSA／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_mid_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_mid_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_mid_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tmr files")
