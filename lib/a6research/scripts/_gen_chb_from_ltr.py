"""Generate close-high-beta-htf from low-tick-race-htf.

Close-high beta: sign(sum Δc)×β((|close−high|/mean(rng)) ~ (rng/mean(rng))).
≠ CHR; ≠ CTB; ≠ HCS; ≠ MSB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_tick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_tick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_tick_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LTRHTF": "@@LTRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ltr_z_level", "compute_chb_z_level"),
    (
        "assert_low_tick_race_htf_geometry",
        "assert_close_high_beta_htf_geometry",
    ),
    (
        "register_low_tick_race_htf_runners",
        "register_close_high_beta_htf_runners",
    ),
    (
        "strat_low_tick_race_htf",
        "strat_close_high_beta_htf",
    ),
    ("is_ltr_arm", "is_chb_arm"),
    ("low_tick_race_htf", "close_high_beta_htf"),
    ("low-tick-race-htf", "close-high-beta-htf"),
    ("low-tick-race", "close-high-beta"),
    ("Low-Tick-Race", "Close-High-Beta"),
    ("@@LTRHTF@@", "CHBHTF"),
    ("LtrFail", "ChbFail"),
    ("LtrClear", "ChbClear"),
    ("Ltr@@Both@@", "Chb@@Both@@"),
    ("LtrMin", "ChbMin"),
    ("Ltr", "Chb"),
    ("ltr_z", "chb_z"),
    ("ltr_level", "chb_level"),
    ("ltr_floor", "chb_floor"),
    ("LTR_FLOOR", "CHB_FLOOR"),
    ("LTR_MIN", "CHB_MIN"),
    ("ltr_min", "chb_min"),
    ("LTR_EPS", "CHB_EPS"),
    ("ltr_eps", "chb_eps"),
    ("TF_LTRS", "TF_CHBS"),
    ("LTR", "CHB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LTRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-high-beta-htf"',
    'NEXT_FAMILY = "body-span-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-high-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-span-skew-htf"',
)
if "LOW_TICK_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "SPAN_OPEN_BETA_EXHAUSTED = True\n",
        "SPAN_OPEN_BETA_EXHAUSTED = True\n"
        "LOW_TICK_RACE_EXHAUSTED = True\n",
    )

s = s.replace("CHB_FLOOR = 0.12", "CHB_FLOOR = 0.15")

old = re.search(
    r"def compute_chb_z_level\(.*?\n    return chb_z, chb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_chb_z_level(
    bars: np.ndarray,
    look: int,
    chb_eps: float = CHB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-high beta: sign(sum Δc)×β((|high−close|/mean(rng)) ~ (rng/mean(rng))).

    chb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ CHR; ≠ CTB; ≠ HCS; ≠ MSB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    high_close = np.abs(high - close)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = rng[j0 : i + 1]
        y = high_close[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(chb_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        mean_x = float(np.mean(xx_raw))
        if mean_x <= float(chb_eps):
            continue
        xx = xx_raw / mean_x
        yy = y[m] / mean_x
        vx = float(np.var(xx))
        if vx <= float(chb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(chb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    chb_z = rolling_zscore(signed_beta, look)
    chb_level = rolling_mean(abs_beta, look)
    return chb_z, chb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_chb_arm(2.0, 0.25, 1.5, 0.12)", "is_chb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_chb_arm(2.0, 0.01, 1.5, 0.12)", "is_chb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_chb_arm(0.5, 0.25, 1.5, 0.12)", "is_chb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(CHB_FLOOR - 0.12) > 1e-12:",
    "if abs(CHB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "chb_floor must stay locked at 0.12",
    "chb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_close_high_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_high_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_high_beta_htf_geometry() -> None:
    """Close-high-beta Clear/Fail."""
    rng = np.random.default_rng(971)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # |high-close| tracks range expansion
        scale = 0.01 + 0.07 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        close[i] = mid_i - 0.3 * scale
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
    chb_z, chb_level = compute_chb_z_level(bars, 24)
    if not np.any(np.isfinite(chb_level)):
        raise RuntimeError("chb_level must produce finite values")
    if not np.any(np.isfinite(chb_z)):
        raise RuntimeError("chb_z must produce finite values")
    if not is_chb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |chb_z|>=Z_HI and level>=CHB_FLOOR")
    if is_chb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny chb_level must not arm (floor gate)")
    if is_chb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |chb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(chb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend chb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend chb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |chb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CHB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("chb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CHB_MIN_H1 != 2 or CHB_MIN_H4 != 1:
        raise RuntimeError("chb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ChbFail", "ChbClear", "ChbBoth"):
        raise RuntimeError("modes must stay ChbFail/ChbClear/ChbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-high beta: sign(sum Δc)×β((|high−close|/mean(rng)) ~ (rng/mean(rng))).
  - Arm |chb_z|≥Z_HI ∧ level≥CHB_FLOOR → Clear/Fail/Both.
  - ≠ CHR; ≠ CTB; ≠ HCS; ≠ MSB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CHB_FLOOR = 0.15  # mean |lower_wick/rng − tv/mean(tv)| race floor",
    "CHB_FLOOR = 0.15  # mean |β(|high−close| ~ rng)| activity floor",
)
s = s.replace(
    "CHB_FLOOR = 0.12  # mean |lower_wick/rng − tv/mean(tv)| race floor",
    "CHB_FLOOR = 0.15  # mean |β(|high−close| ~ rng)| activity floor",
)

v = v.replace(
    "（close-high-beta；≠ LTB／TLC／TMR／MTR／SOB／",
    "（close-high-beta；≠ CHR／CTB／HCS／MSB／LTR／",
)
v = v.replace(
    "（low-tick-race；≠ LTB／TLC／TMR／MTR／SOB／",
    "（close-high-beta；≠ CHR／CTB／HCS／MSB／LTR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_high_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_high_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_high_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote chb files")
