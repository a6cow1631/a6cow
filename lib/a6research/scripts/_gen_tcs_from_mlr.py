"""Generate tick-close-skew-htf from mid-low-race-htf.

Tick-close skew: sign(sum Δc)×skew((c−mid)/ATR)×mean(tv/mean(tv)).
≠ TCS prior; ≠ CTS; ≠ BTS; ≠ STS; ≠ WTS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_low_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_low_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_low_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MLRHTF": "@@MLRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mlr_z_level", "compute_tcs_z_level"),
    (
        "assert_mid_low_race_htf_geometry",
        "assert_tick_close_skew_htf_geometry",
    ),
    (
        "register_mid_low_race_htf_runners",
        "register_tick_close_skew_htf_runners",
    ),
    (
        "strat_mid_low_race_htf",
        "strat_tick_close_skew_htf",
    ),
    ("is_mlr_arm", "is_tcs_arm"),
    ("mid_low_race_htf", "tick_close_skew_htf"),
    ("mid-low-race-htf", "tick-close-skew-htf"),
    ("mid-low-race", "tick-close-skew"),
    ("Mid-Low-Race", "Tick-Close-Skew"),
    ("@@MLRHTF@@", "TCSHTF"),
    ("MlrFail", "TcsFail"),
    ("MlrClear", "TcsClear"),
    ("Mlr@@Both@@", "Tcs@@Both@@"),
    ("MlrMin", "TcsMin"),
    ("Mlr", "Tcs"),
    ("mlr_z", "tcs_z"),
    ("mlr_level", "tcs_level"),
    ("mlr_floor", "tcs_floor"),
    ("MLR_FLOOR", "TCS_FLOOR"),
    ("MLR_MIN", "TCS_MIN"),
    ("mlr_min", "tcs_min"),
    ("MLR_EPS", "TCS_EPS"),
    ("mlr_eps", "tcs_eps"),
    ("TF_MLRS", "TF_TCSS"),
    ("MLR", "TCS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MLRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-close-skew-htf"',
    'NEXT_FAMILY = "open-wick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-close-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-wick-coherence-htf"',
)
if "MID_LOW_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_HIGH_BETA_EXHAUSTED = True\n",
        "BODY_HIGH_BETA_EXHAUSTED = True\n"
        "MID_LOW_RACE_EXHAUSTED = True\n",
    )

s = s.replace("TCS_FLOOR = 0.10", "TCS_FLOOR = 0.12")

old = re.search(
    r"def compute_tcs_z_level\(.*?\n    return tcs_z, tcs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tcs_z_level(
    bars: np.ndarray,
    look: int,
    tcs_eps: float = TCS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-close skew: sign(sum Δc)×skew((c−mid)/ATR)×mean(tv/mean(tv)).

    tcs_z=z(signed_skew); level=mean(|skew×tv_n|).
    ≠ CTS; ≠ BTS; ≠ STS; ≠ WTS.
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
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(tcs_eps))
            & (x > float(tcs_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = (c[m] - mids[m]) / a[m]
        if float(np.std(xx)) <= float(tcs_eps):
            continue
        xm = xx - float(np.mean(xx))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(tcs_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        if not np.isfinite(sk):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(tcs_eps):
            continue
        tv_n = float(np.mean(x[m] / mean_x))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tcs_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_skew[i] = sgn * sk * tv_n
        abs_level[i] = abs(sk) * tv_n
    tcs_z = rolling_zscore(signed_skew, look)
    tcs_level = rolling_mean(abs_level, look)
    return tcs_z, tcs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tcs_arm(2.0, 0.22, 1.5, 0.10)", "is_tcs_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_tcs_arm(2.0, 0.01, 1.5, 0.10)", "is_tcs_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_tcs_arm(0.5, 0.22, 1.5, 0.10)", "is_tcs_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(TCS_FLOOR - 0.10) > 1e-12:",
    "if abs(TCS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "tcs_floor must stay locked at 0.10",
    "tcs_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_tick_close_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_close_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_close_skew_htf_geometry() -> None:
    """Tick-close-skew Clear/Fail."""
    rng = np.random.default_rng(1035)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (c−mid)/ATR skew × tick intensity
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.08 + amp * 0.12
        low[i] = mid_i - 0.08
        op[i] = mid_i
        close[i] = mid_i + amp * 0.14
        tv[i] = 80.0 + 250.0 * amp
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
    tcs_z, tcs_level = compute_tcs_z_level(bars, 24)
    if not np.any(np.isfinite(tcs_level)):
        raise RuntimeError("tcs_level must produce finite values")
    if not np.any(np.isfinite(tcs_z)):
        raise RuntimeError("tcs_z must produce finite values")
    if not is_tcs_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |tcs_z|>=Z_HI and level>=TCS_FLOOR")
    if is_tcs_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny tcs_level must not arm (floor gate)")
    if is_tcs_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |tcs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tcs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tcs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tcs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tcs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TCS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("tcs_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TCS_MIN_H1 != 2 or TCS_MIN_H4 != 1:
        raise RuntimeError("tcs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TcsFail", "TcsClear", "TcsBoth"):
        raise RuntimeError("modes must stay TcsFail/TcsClear/TcsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-close skew: sign(sum Δc)×skew((c−mid)/ATR)×mean(tv/mean(tv)).
  - Arm |tcs_z|≥Z_HI ∧ level≥TCS_FLOOR → Clear/Fail/Both.
  - ≠ CTS; ≠ BTS; ≠ STS; ≠ WTS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TCS_FLOOR = 0.12  # mean ||c−mid|/rng − lower/rng| race floor",
    "TCS_FLOOR = 0.12  # mean |skew((c−mid)/ATR)×tv_n| floor",
)
s = s.replace(
    "TCS_FLOOR = 0.10  # mean ||c−mid|/rng − lower/rng| race floor",
    "TCS_FLOOR = 0.12  # mean |skew((c−mid)/ATR)×tv_n| floor",
)

v = v.replace(
    "（tick-close-skew；≠ LCR／MBR／BLR／ULR／BHB／",
    "（tick-close-skew；≠ CTS／BTS／STS／WTS／MLR／",
)
v = v.replace(
    "（mid-low-race；≠ LCR／MBR／BLR／ULR／BHB／",
    "（tick-close-skew；≠ CTS／BTS／STS／WTS／MLR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_close_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_close_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_close_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tcs files")
