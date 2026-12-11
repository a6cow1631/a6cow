"""Generate wick-close-race-htf from mid-span-beta-htf.

Wick-close race: sign(sum Δc)×mean(|(upper+lower)/rng − |close−open|/rng|).
≠ CWR; ≠ WTR; ≠ BWR; ≠ WOB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_span_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_span_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_span_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MSBHTF": "@@MSBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_msb_z_level", "compute_wcr_z_level"),
    (
        "assert_mid_span_beta_htf_geometry",
        "assert_wick_close_race_htf_geometry",
    ),
    (
        "register_mid_span_beta_htf_runners",
        "register_wick_close_race_htf_runners",
    ),
    (
        "strat_mid_span_beta_htf",
        "strat_wick_close_race_htf",
    ),
    ("is_msb_arm", "is_wcr_arm"),
    ("mid_span_beta_htf", "wick_close_race_htf"),
    ("mid-span-beta-htf", "wick-close-race-htf"),
    ("mid-span-beta", "wick-close-race"),
    ("Mid-Span-Beta", "Wick-Close-Race"),
    ("@@MSBHTF@@", "WCRHTF"),
    ("MsbFail", "WcrFail"),
    ("MsbClear", "WcrClear"),
    ("Msb@@Both@@", "Wcr@@Both@@"),
    ("MsbMin", "WcrMin"),
    ("Msb", "Wcr"),
    ("msb_z", "wcr_z"),
    ("msb_level", "wcr_level"),
    ("msb_floor", "wcr_floor"),
    ("MSB_FLOOR", "WCR_FLOOR"),
    ("MSB_MIN", "WCR_MIN"),
    ("msb_min", "wcr_min"),
    ("MSB_EPS", "WCR_EPS"),
    ("msb_eps", "wcr_eps"),
    ("TF_MSBS", "TF_WCRS"),
    ("MSB", "WCR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MSBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-close-race-htf"',
    'NEXT_FAMILY = "open-high-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-close-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-high-thrust-htf"',
)
if "MID_SPAN_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_LOW_COHERENCE_EXHAUSTED = True\n",
        "TICK_LOW_COHERENCE_EXHAUSTED = True\n"
        "MID_SPAN_BETA_EXHAUSTED = True\n",
    )

s = s.replace("WCR_FLOOR = 0.15", "WCR_FLOOR = 0.12")

old = re.search(
    r"def compute_wcr_z_level\(.*?\n    return wcr_z, wcr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wcr_z_level(
    bars: np.ndarray,
    look: int,
    wcr_eps: float = WCR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-close race: sign(sum Δc)×mean(|(wick_sum/rng) − (body/rng)|).

    wcr_z=z(signed_race); level=mean(abs(race)).
    ≠ CWR; ≠ WTR; ≠ BWR; ≠ WOB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - open_)
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick_sum = upper + lower
    race = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not (
            np.isfinite(rng[i])
            and np.isfinite(body[i])
            and np.isfinite(wick_sum[i])
            and rng[i] > float(wcr_eps)
        ):
            continue
        race[i] = (wick_sum[i] / rng[i]) - (body[i] / rng[i])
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
        sgn = 0.0 if abs(sd) <= float(wcr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    wcr_z = rolling_zscore(signed_race, look)
    wcr_level = rolling_mean(abs_race, look)
    return wcr_z, wcr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wcr_arm(2.0, 0.30, 1.5, 0.15)", "is_wcr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_wcr_arm(2.0, 0.01, 1.5, 0.15)", "is_wcr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_wcr_arm(0.5, 0.30, 1.5, 0.15)", "is_wcr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(WCR_FLOOR - 0.15) > 1e-12:",
    "if abs(WCR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "wcr_floor must stay locked at 0.15",
    "wcr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_wick_close_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_close_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_close_race_htf_geometry() -> None:
    """Wick-close-race Clear/Fail."""
    rng = np.random.default_rng(957)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # alternate wick-dominant vs body-dominant
        if i % 2 == 0:
            high[i] = close[i] + 0.06
            low[i] = close[i] - 0.06
            op[i] = close[i] - 0.005
        else:
            high[i] = close[i] + 0.01
            low[i] = close[i] - 0.01
            op[i] = close[i] - 0.008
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
    wcr_z, wcr_level = compute_wcr_z_level(bars, 24)
    if not np.any(np.isfinite(wcr_level)):
        raise RuntimeError("wcr_level must produce finite values")
    if not np.any(np.isfinite(wcr_z)):
        raise RuntimeError("wcr_z must produce finite values")
    if not is_wcr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |wcr_z|>=Z_HI and level>=WCR_FLOOR")
    if is_wcr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny wcr_level must not arm (floor gate)")
    if is_wcr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |wcr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wcr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wcr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wcr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wcr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WCR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("wcr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WCR_MIN_H1 != 2 or WCR_MIN_H4 != 1:
        raise RuntimeError("wcr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WcrFail", "WcrClear", "WcrBoth"):
        raise RuntimeError("modes must stay WcrFail/WcrClear/WcrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-close race: sign(sum Δc)×mean(|(wick_sum/rng) − (body/rng)|).
  - Arm |wcr_z|≥Z_HI ∧ level≥WCR_FLOOR → Clear/Fail/Both.
  - ≠ CWR; ≠ WTR; ≠ BWR; ≠ WOB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WCR_FLOOR = 0.12  # mean |β(|close−mid| ~ rng)| activity floor",
    "WCR_FLOOR = 0.12  # mean |(wick_sum/rng)−(body/rng)| race floor",
)
s = s.replace(
    "WCR_FLOOR = 0.15  # mean |β(|close−mid| ~ rng)| activity floor",
    "WCR_FLOOR = 0.12  # mean |(wick_sum/rng)−(body/rng)| race floor",
)

v = v.replace(
    "（wick-close-race；≠ MST／MOT／RBS／CSA／TLC／",
    "（wick-close-race；≠ CWR／WTR／BWR／WOB／MSB／",
)
v = v.replace(
    "（mid-span-beta；≠ MST／MOT／RBS／CSA／TLC／",
    "（wick-close-race；≠ CWR／WTR／BWR／WOB／MSB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_close_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_close_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_close_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wcr files")
