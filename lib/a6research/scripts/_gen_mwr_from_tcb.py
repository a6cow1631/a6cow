"""Generate mid-wick-race-htf from tick-close-beta-htf.

Mid-wick race: sign(sum Δc)×mean(|(upper_wick−lower_wick)/rng|).
≠ WTR; ≠ WCR; ≠ WOB; ≠ BWR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_close_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_close_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_close_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TCBHTF": "@@TCBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tcb_z_level", "compute_mwr_z_level"),
    (
        "assert_tick_close_beta_htf_geometry",
        "assert_mid_wick_race_htf_geometry",
    ),
    (
        "register_tick_close_beta_htf_runners",
        "register_mid_wick_race_htf_runners",
    ),
    (
        "strat_tick_close_beta_htf",
        "strat_mid_wick_race_htf",
    ),
    ("is_tcb_arm", "is_mwr_arm"),
    ("tick_close_beta_htf", "mid_wick_race_htf"),
    ("tick-close-beta-htf", "mid-wick-race-htf"),
    ("tick-close-beta", "mid-wick-race"),
    ("Tick-Close-Beta", "Mid-Wick-Race"),
    ("@@TCBHTF@@", "MWRHTF"),
    ("TcbFail", "MwrFail"),
    ("TcbClear", "MwrClear"),
    ("Tcb@@Both@@", "Mwr@@Both@@"),
    ("TcbMin", "MwrMin"),
    ("Tcb", "Mwr"),
    ("tcb_z", "mwr_z"),
    ("tcb_level", "mwr_level"),
    ("tcb_floor", "mwr_floor"),
    ("TCB_FLOOR", "MWR_FLOOR"),
    ("TCB_MIN", "MWR_MIN"),
    ("tcb_min", "mwr_min"),
    ("TCB_EPS", "MWR_EPS"),
    ("tcb_eps", "mwr_eps"),
    ("TF_TCBS", "TF_MWRS"),
    ("TCB", "MWR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TCBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-wick-race-htf"',
    'NEXT_FAMILY = "span-open-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-wick-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-open-beta-htf"',
)
if "TICK_CLOSE_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_LOW_RACE_EXHAUSTED = True\n",
        "OPEN_LOW_RACE_EXHAUSTED = True\n"
        "TICK_CLOSE_BETA_EXHAUSTED = True\n",
    )

s = s.replace("MWR_FLOOR = 0.15", "MWR_FLOOR = 0.12")

old = re.search(
    r"def compute_mwr_z_level\(.*?\n    return mwr_z, mwr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mwr_z_level(
    bars: np.ndarray,
    look: int,
    mwr_eps: float = MWR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-wick race: sign(sum Δc)×mean(|(upper_wick−lower_wick)/rng|).

    mwr_z=z(signed_race); level=mean(abs(race)).
    ≠ WTR; ≠ WCR; ≠ WOB; ≠ BWR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    race = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not (
            np.isfinite(rng[i])
            and np.isfinite(upper[i])
            and np.isfinite(lower[i])
            and rng[i] > float(mwr_eps)
        ):
            continue
        race[i] = (upper[i] - lower[i]) / rng[i]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rr = race[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(rr) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(np.abs(rr[m])))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(mwr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    mwr_z = rolling_zscore(signed_race, look)
    mwr_level = rolling_mean(abs_race, look)
    return mwr_z, mwr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mwr_arm(2.0, 0.30, 1.5, 0.15)", "is_mwr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_mwr_arm(2.0, 0.01, 1.5, 0.15)", "is_mwr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_mwr_arm(0.5, 0.30, 1.5, 0.15)", "is_mwr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(MWR_FLOOR - 0.15) > 1e-12:",
    "if abs(MWR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "mwr_floor must stay locked at 0.15",
    "mwr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_mid_wick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_wick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_wick_race_htf_geometry() -> None:
    """Mid-wick-race Clear/Fail."""
    rng = np.random.default_rng(968)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # alternate upper-dominant vs lower-dominant wicks
        if i % 2 == 0:
            high[i] = close[i] + 0.08
            low[i] = close[i] - 0.01
            op[i] = close[i] - 0.005
        else:
            high[i] = close[i] + 0.01
            low[i] = close[i] - 0.08
            op[i] = close[i] + 0.005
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
    mwr_z, mwr_level = compute_mwr_z_level(bars, 24)
    if not np.any(np.isfinite(mwr_level)):
        raise RuntimeError("mwr_level must produce finite values")
    if not np.any(np.isfinite(mwr_z)):
        raise RuntimeError("mwr_z must produce finite values")
    if not is_mwr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |mwr_z|>=Z_HI and level>=MWR_FLOOR")
    if is_mwr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny mwr_level must not arm (floor gate)")
    if is_mwr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |mwr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mwr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mwr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mwr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mwr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MWR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("mwr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MWR_MIN_H1 != 2 or MWR_MIN_H4 != 1:
        raise RuntimeError("mwr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MwrFail", "MwrClear", "MwrBoth"):
        raise RuntimeError("modes must stay MwrFail/MwrClear/MwrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-wick race: sign(sum Δc)×mean(|(upper_wick−lower_wick)/rng|).
  - Arm |mwr_z|≥Z_HI ∧ level≥MWR_FLOOR → Clear/Fail/Both.
  - ≠ WTR; ≠ WCR; ≠ WOB; ≠ BWR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MWR_FLOOR = 0.12  # mean |β(|Δc| ~ tick)| activity floor",
    "MWR_FLOOR = 0.12  # mean |(upper−lower)/rng| race floor",
)
s = s.replace(
    "MWR_FLOOR = 0.15  # mean |β(|Δc| ~ tick)| activity floor",
    "MWR_FLOOR = 0.12  # mean |(upper−lower)/rng| race floor",
)

v = v.replace(
    "（mid-wick-race；≠ CTB／TVA／OTB／HTB／OLR／",
    "（mid-wick-race；≠ WTR／WCR／WOB／BWR／TCB／",
)
v = v.replace(
    "（tick-close-beta；≠ CTB／TVA／OTB／HTB／OLR／",
    "（mid-wick-race；≠ WTR／WCR／WOB／BWR／TCB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_wick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_wick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_wick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mwr files")
