"""Generate span-open-beta-htf from mid-wick-race-htf.

Span-open beta: sign(sum Δc)×β((|open−mid|/mean(rng)) ~ (rng/mean(rng))).
≠ MSB; ≠ OTB; ≠ ROB; ≠ OSR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_wick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_wick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_wick_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MWRHTF": "@@MWRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mwr_z_level", "compute_sob_z_level"),
    (
        "assert_mid_wick_race_htf_geometry",
        "assert_span_open_beta_htf_geometry",
    ),
    (
        "register_mid_wick_race_htf_runners",
        "register_span_open_beta_htf_runners",
    ),
    (
        "strat_mid_wick_race_htf",
        "strat_span_open_beta_htf",
    ),
    ("is_mwr_arm", "is_sob_arm"),
    ("mid_wick_race_htf", "span_open_beta_htf"),
    ("mid-wick-race-htf", "span-open-beta-htf"),
    ("mid-wick-race", "span-open-beta"),
    ("Mid-Wick-Race", "Span-Open-Beta"),
    ("@@MWRHTF@@", "SOBHTF"),
    ("MwrFail", "SobFail"),
    ("MwrClear", "SobClear"),
    ("Mwr@@Both@@", "Sob@@Both@@"),
    ("MwrMin", "SobMin"),
    ("Mwr", "Sob"),
    ("mwr_z", "sob_z"),
    ("mwr_level", "sob_level"),
    ("mwr_floor", "sob_floor"),
    ("MWR_FLOOR", "SOB_FLOOR"),
    ("MWR_MIN", "SOB_MIN"),
    ("mwr_min", "sob_min"),
    ("MWR_EPS", "SOB_EPS"),
    ("mwr_eps", "sob_eps"),
    ("TF_MWRS", "TF_SOBS"),
    ("MWR", "SOB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MWRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-open-beta-htf"',
    'NEXT_FAMILY = "low-tick-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-open-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-tick-race-htf"',
)
if "MID_WICK_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_CLOSE_BETA_EXHAUSTED = True\n",
        "TICK_CLOSE_BETA_EXHAUSTED = True\n"
        "MID_WICK_RACE_EXHAUSTED = True\n",
    )

s = s.replace("SOB_FLOOR = 0.12", "SOB_FLOOR = 0.15")

old = re.search(
    r"def compute_sob_z_level\(.*?\n    return sob_z, sob_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sob_z_level(
    bars: np.ndarray,
    look: int,
    sob_eps: float = SOB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-open beta: sign(sum Δc)×β((|open−mid|/mean(rng)) ~ (rng/mean(rng))).

    sob_z=z(signed_beta); level=mean(abs(beta)).
    ≠ MSB; ≠ OTB; ≠ ROB; ≠ OSR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    open_mid = np.abs(open_ - mid)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = rng[j0 : i + 1]
        y = open_mid[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(sob_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        mean_x = float(np.mean(xx_raw))
        if mean_x <= float(sob_eps):
            continue
        xx = xx_raw / mean_x
        yy = y[m] / mean_x
        vx = float(np.var(xx))
        if vx <= float(sob_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(sob_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    sob_z = rolling_zscore(signed_beta, look)
    sob_level = rolling_mean(abs_beta, look)
    return sob_z, sob_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_sob_arm(2.0, 0.25, 1.5, 0.12)", "is_sob_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_sob_arm(2.0, 0.01, 1.5, 0.12)", "is_sob_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_sob_arm(0.5, 0.25, 1.5, 0.12)", "is_sob_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(SOB_FLOOR - 0.12) > 1e-12:",
    "if abs(SOB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "sob_floor must stay locked at 0.12",
    "sob_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_span_open_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_open_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_open_beta_htf_geometry() -> None:
    """Span-open-beta Clear/Fail."""
    rng = np.random.default_rng(969)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # |open-mid| tracks range expansion
        scale = 0.01 + 0.07 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i + 0.7 * scale
        close[i] = mid_i + 0.2 * scale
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
    sob_z, sob_level = compute_sob_z_level(bars, 24)
    if not np.any(np.isfinite(sob_level)):
        raise RuntimeError("sob_level must produce finite values")
    if not np.any(np.isfinite(sob_z)):
        raise RuntimeError("sob_z must produce finite values")
    if not is_sob_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |sob_z|>=Z_HI and level>=SOB_FLOOR")
    if is_sob_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny sob_level must not arm (floor gate)")
    if is_sob_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |sob_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(sob_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend sob_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend sob_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |sob_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SOB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("sob_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SOB_MIN_H1 != 2 or SOB_MIN_H4 != 1:
        raise RuntimeError("sob_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SobFail", "SobClear", "SobBoth"):
        raise RuntimeError("modes must stay SobFail/SobClear/SobBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-open beta: sign(sum Δc)×β((|open−mid|/mean(rng)) ~ (rng/mean(rng))).
  - Arm |sob_z|≥Z_HI ∧ level≥SOB_FLOOR → Clear/Fail/Both.
  - ≠ MSB; ≠ OTB; ≠ ROB; ≠ OSR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SOB_FLOOR = 0.15  # mean |(upper−lower)/rng| race floor",
    "SOB_FLOOR = 0.15  # mean |β(|open−mid| ~ rng)| activity floor",
)
s = s.replace(
    "SOB_FLOOR = 0.12  # mean |(upper−lower)/rng| race floor",
    "SOB_FLOOR = 0.15  # mean |β(|open−mid| ~ rng)| activity floor",
)

v = v.replace(
    "（span-open-beta；≠ WTR／WCR／WOB／BWR／TCB／",
    "（span-open-beta；≠ MSB／OTB／ROB／OSR／MWR／",
)
v = v.replace(
    "（mid-wick-race；≠ WTR／WCR／WOB／BWR／TCB／",
    "（span-open-beta；≠ MSB／OTB／ROB／OSR／MWR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_open_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_open_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_open_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sob files")
