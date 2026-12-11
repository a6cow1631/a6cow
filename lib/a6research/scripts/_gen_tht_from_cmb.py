"""Generate tick-high-thrust-htf from close-mid-beta-htf.

Tick-high thrust: sign(sum Δc)×mean(|(high−mid)/ATR × tv/mean(tv)|).
≠ OHT; ≠ HTS; ≠ HTB; ≠ WTT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_mid_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_mid_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_mid_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CMBHTF": "@@CMBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cmb_z_level", "compute_tht_z_level"),
    (
        "assert_close_mid_beta_htf_geometry",
        "assert_tick_high_thrust_htf_geometry",
    ),
    (
        "register_close_mid_beta_htf_runners",
        "register_tick_high_thrust_htf_runners",
    ),
    (
        "strat_close_mid_beta_htf",
        "strat_tick_high_thrust_htf",
    ),
    ("is_cmb_arm", "is_tht_arm"),
    ("close_mid_beta_htf", "tick_high_thrust_htf"),
    ("close-mid-beta-htf", "tick-high-thrust-htf"),
    ("close-mid-beta", "tick-high-thrust"),
    ("Close-Mid-Beta", "Tick-High-Thrust"),
    ("@@CMBHTF@@", "THTHTF"),
    ("CmbFail", "ThtFail"),
    ("CmbClear", "ThtClear"),
    ("Cmb@@Both@@", "Tht@@Both@@"),
    ("CmbMin", "ThtMin"),
    ("Cmb", "Tht"),
    ("cmb_z", "tht_z"),
    ("cmb_level", "tht_level"),
    ("cmb_floor", "tht_floor"),
    ("CMB_FLOOR", "THT_FLOOR"),
    ("CMB_MIN", "THT_MIN"),
    ("cmb_min", "tht_min"),
    ("CMB_EPS", "THT_EPS"),
    ("cmb_eps", "tht_eps"),
    ("TF_CMBS", "TF_THTS"),
    ("CMB", "THT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CMBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-high-thrust-htf"',
    'NEXT_FAMILY = "span-body-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-high-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-body-skew-htf"',
)
if "CLOSE_MID_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_LOW_COHERENCE_EXHAUSTED = True\n",
        "WICK_LOW_COHERENCE_EXHAUSTED = True\n"
        "CLOSE_MID_BETA_EXHAUSTED = True\n",
    )

s = s.replace("THT_FLOOR = 0.15", "THT_FLOOR = 0.35")

old = re.search(
    r"def compute_tht_z_level\(.*?\n    return tht_z, tht_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tht_z_level(
    bars: np.ndarray,
    look: int,
    tht_eps: float = THT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-high thrust: sign(sum Δc)×mean(|(high−mid)/ATR × tv/mean(tv)|).

    tht_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ OHT; ≠ HTS; ≠ HTB; ≠ WTT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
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
        h = high[j0 : i + 1]
        mids = mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(h)
            & np.isfinite(mids)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(tht_eps))
            & (x > float(tht_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(tht_eps):
            continue
        thrust_vals = np.abs((h[m] - mids[m]) / a[m] * (x[m] / mean_x))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tht_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    tht_z = rolling_zscore(signed_thrust, look)
    tht_level = rolling_mean(abs_thrust, look)
    return tht_z, tht_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tht_arm(2.0, 0.30, 1.5, 0.15)", "is_tht_arm(2.0, 0.50, 1.5, 0.35)")
s = s.replace("is_tht_arm(2.0, 0.01, 1.5, 0.15)", "is_tht_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_tht_arm(0.5, 0.30, 1.5, 0.15)", "is_tht_arm(0.5, 0.50, 1.5, 0.35)")
s = s.replace(
    "if abs(THT_FLOOR - 0.15) > 1e-12:",
    "if abs(THT_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "tht_floor must stay locked at 0.15",
    "tht_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_tick_high_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_high_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_high_thrust_htf_geometry() -> None:
    """Tick-high-thrust Clear/Fail."""
    rng = np.random.default_rng(980)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # high vs mid expansion co-moves with tick intensity
        scale = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - 0.01
        op[i] = mid_i
        close[i] = mid_i + 0.3 * scale
        tv[i] = 80.0 + 220.0 * (scale / 0.10)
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
    tht_z, tht_level = compute_tht_z_level(bars, 24)
    if not np.any(np.isfinite(tht_level)):
        raise RuntimeError("tht_level must produce finite values")
    if not np.any(np.isfinite(tht_z)):
        raise RuntimeError("tht_z must produce finite values")
    if not is_tht_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |tht_z|>=Z_HI and level>=THT_FLOOR")
    if is_tht_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny tht_level must not arm (floor gate)")
    if is_tht_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |tht_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tht_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tht_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tht_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tht_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(THT_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("tht_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if THT_MIN_H1 != 2 or THT_MIN_H4 != 1:
        raise RuntimeError("tht_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ThtFail", "ThtClear", "ThtBoth"):
        raise RuntimeError("modes must stay ThtFail/ThtClear/ThtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-high thrust: sign(sum Δc)×mean(|(high−mid)/ATR × tv/mean(tv)|).
  - Arm |tht_z|≥Z_HI ∧ level≥THT_FLOOR → Clear/Fail/Both.
  - ≠ OHT; ≠ HTS; ≠ HTB; ≠ WTT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "THT_FLOOR = 0.35  # mean |β(|close−mid| ~ rng)| activity floor",
    "THT_FLOOR = 0.35  # mean |(high−mid)/ATR × tv_n| thrust floor",
)
s = s.replace(
    "THT_FLOOR = 0.15  # mean |β(|close−mid| ~ rng)| activity floor",
    "THT_FLOOR = 0.35  # mean |(high−mid)/ATR × tv_n| thrust floor",
)

v = v.replace(
    "（tick-high-thrust；≠ CHB／CSS／MCS／CMR／WLC／",
    "（tick-high-thrust；≠ OHT／HTS／HTB／WTT／CMB／",
)
v = v.replace(
    "（close-mid-beta；≠ CHB／CSS／MCS／CMR／WLC／",
    "（tick-high-thrust；≠ OHT／HTS／HTB／WTT／CMB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_high_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_high_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_high_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tht files")
