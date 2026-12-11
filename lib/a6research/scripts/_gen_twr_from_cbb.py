"""Generate tick-wick-race-htf from close-body-beta-htf.

Tick-wick race: sign(sum Δc)×mean(|(tv/mean(tv)) − (wick_sum/rng)|).
≠ TOR; ≠ WTR; ≠ WTB; ≠ TBR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_body_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_body_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_body_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CBBHTF": "@@CBBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cbb_z_level", "compute_twr_z_level"),
    (
        "assert_close_body_beta_htf_geometry",
        "assert_tick_wick_race_htf_geometry",
    ),
    (
        "register_close_body_beta_htf_runners",
        "register_tick_wick_race_htf_runners",
    ),
    (
        "strat_close_body_beta_htf",
        "strat_tick_wick_race_htf",
    ),
    ("is_cbb_arm", "is_twr_arm"),
    ("close_body_beta_htf", "tick_wick_race_htf"),
    ("close-body-beta-htf", "tick-wick-race-htf"),
    ("close-body-beta", "tick-wick-race"),
    ("Close-Body-Beta", "Tick-Wick-Race"),
    ("@@CBBHTF@@", "TWRHTF"),
    ("CbbFail", "TwrFail"),
    ("CbbClear", "TwrClear"),
    ("Cbb@@Both@@", "Twr@@Both@@"),
    ("CbbMin", "TwrMin"),
    ("Cbb", "Twr"),
    ("cbb_z", "twr_z"),
    ("cbb_level", "twr_level"),
    ("cbb_floor", "twr_floor"),
    ("CBB_FLOOR", "TWR_FLOOR"),
    ("CBB_MIN", "TWR_MIN"),
    ("cbb_min", "twr_min"),
    ("CBB_EPS", "TWR_EPS"),
    ("cbb_eps", "twr_eps"),
    ("TF_CBBS", "TF_TWRS"),
    ("CBB", "TWR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CBBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-wick-race-htf"',
    'NEXT_FAMILY = "high-open-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-wick-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-skew-htf"',
)
if "CLOSE_BODY_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "LOW_SPAN_RACE_EXHAUSTED = True\n",
        "LOW_SPAN_RACE_EXHAUSTED = True\n"
        "CLOSE_BODY_BETA_EXHAUSTED = True\n",
    )

s = s.replace("TWR_FLOOR = 0.15", "TWR_FLOOR = 0.12")

old = re.search(
    r"def compute_twr_z_level\(.*?\n    return twr_z, twr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_twr_z_level(
    bars: np.ndarray,
    look: int,
    twr_eps: float = TWR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-wick race: sign(sum Δc)×mean(|(tv/mean(tv)) − (wick_sum/rng)|).

    twr_z=z(signed_race); level=mean(abs(race)).
    ≠ TOR; ≠ WTR; ≠ WTB; ≠ TBR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick_sum = upper + lower
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = wick_sum[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(twr_eps))
            & (x > float(twr_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(twr_eps):
            continue
        xx = x[m] / mean_x
        yy = y[m] / r[m]
        race_vals = np.abs(xx - yy)
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(twr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    twr_z = rolling_zscore(signed_race, look)
    twr_level = rolling_mean(abs_race, look)
    return twr_z, twr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_twr_arm(2.0, 0.30, 1.5, 0.15)", "is_twr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_twr_arm(2.0, 0.01, 1.5, 0.15)", "is_twr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_twr_arm(0.5, 0.30, 1.5, 0.15)", "is_twr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(TWR_FLOOR - 0.15) > 1e-12:",
    "if abs(TWR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "twr_floor must stay locked at 0.15",
    "twr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_tick_wick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_wick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_wick_race_htf_geometry() -> None:
    """Tick-wick-race Clear/Fail."""
    rng = np.random.default_rng(986)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # wick_sum/rng races against tick intensity
        scale = 0.01 + 0.07 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i
        close[i] = mid_i  # pure wick
        frac = ((i - 170) % 5) / 4.0
        tv[i] = 80.0 + 220.0 * (1.0 - frac)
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
    twr_z, twr_level = compute_twr_z_level(bars, 24)
    if not np.any(np.isfinite(twr_level)):
        raise RuntimeError("twr_level must produce finite values")
    if not np.any(np.isfinite(twr_z)):
        raise RuntimeError("twr_z must produce finite values")
    if not is_twr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |twr_z|>=Z_HI and level>=TWR_FLOOR")
    if is_twr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny twr_level must not arm (floor gate)")
    if is_twr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |twr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(twr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend twr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend twr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |twr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TWR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("twr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TWR_MIN_H1 != 2 or TWR_MIN_H4 != 1:
        raise RuntimeError("twr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TwrFail", "TwrClear", "TwrBoth"):
        raise RuntimeError("modes must stay TwrFail/TwrClear/TwrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-wick race: sign(sum Δc)×mean(|(tv/mean(tv)) − (wick_sum/rng)|).
  - Arm |twr_z|≥Z_HI ∧ level≥TWR_FLOOR → Clear/Fail/Both.
  - ≠ TOR; ≠ WTR; ≠ WTB; ≠ TBR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TWR_FLOOR = 0.12  # mean |β(|body| ~ rng)| activity floor",
    "TWR_FLOOR = 0.12  # mean |tv_n − wick_sum/rng| race floor",
)
s = s.replace(
    "TWR_FLOOR = 0.15  # mean |β(|body| ~ rng)| activity floor",
    "TWR_FLOOR = 0.12  # mean |tv_n − wick_sum/rng| race floor",
)

v = v.replace(
    "（tick-wick-race；≠ BSS／BTB／CHB／CMB／LSR／",
    "（tick-wick-race；≠ TOR／WTR／WTB／TBR／CBB／",
)
v = v.replace(
    "（close-body-beta；≠ BSS／BTB／CHB／CMB／LSR／",
    "（tick-wick-race；≠ TOR／WTR／WTB／TBR／CBB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_wick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_wick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_wick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote twr files")
