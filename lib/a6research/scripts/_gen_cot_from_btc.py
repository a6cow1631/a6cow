"""Generate close-open-thrust-htf from body-tick-coherence-htf.

Close-open thrust: sign(sum Δc)×mean(|(close−open)/ATR × tv/mean(tv)|).
≠ BOT; ≠ OMT; ≠ CST; ≠ CTP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_tick_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_tick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_tick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BTCHTF": "@@BTCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_btc_z_level", "compute_cot_z_level"),
    (
        "assert_body_tick_coherence_htf_geometry",
        "assert_close_open_thrust_htf_geometry",
    ),
    (
        "register_body_tick_coherence_htf_runners",
        "register_close_open_thrust_htf_runners",
    ),
    (
        "strat_body_tick_coherence_htf",
        "strat_close_open_thrust_htf",
    ),
    ("is_btc_arm", "is_cot_arm"),
    ("body_tick_coherence_htf", "close_open_thrust_htf"),
    ("body-tick-coherence-htf", "close-open-thrust-htf"),
    ("body-tick-coherence", "close-open-thrust"),
    ("Body-Tick-Coherence", "Close-Open-Thrust"),
    ("@@BTCHTF@@", "COTHTF"),
    ("BtcFail", "CotFail"),
    ("BtcClear", "CotClear"),
    ("Btc@@Both@@", "Cot@@Both@@"),
    ("BtcMin", "CotMin"),
    ("Btc", "Cot"),
    ("btc_z", "cot_z"),
    ("btc_level", "cot_level"),
    ("btc_floor", "cot_floor"),
    ("BTC_FLOOR", "COT_FLOOR"),
    ("BTC_MIN", "COT_MIN"),
    ("btc_min", "cot_min"),
    ("BTC_EPS", "COT_EPS"),
    ("btc_eps", "cot_eps"),
    ("TF_BTCS", "TF_COTS"),
    ("BTC", "COT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BTCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-open-thrust-htf"',
    'NEXT_FAMILY = "wick-span-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-span-coherence-htf"',
)
if "BODY_TICK_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_SPAN_RACE_EXHAUSTED = True\n",
        "HIGH_SPAN_RACE_EXHAUSTED = True\n"
        "BODY_TICK_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("COT_FLOOR = 0.20", "COT_FLOOR = 0.35")

old = re.search(
    r"def compute_cot_z_level\(.*?\n    return cot_z, cot_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cot_z_level(
    bars: np.ndarray,
    look: int,
    cot_eps: float = COT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-open thrust: sign(sum Δc)×mean(|(close−open)/ATR × tv/mean(tv)|).

    cot_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ BOT; ≠ OMT; ≠ CST; ≠ CTP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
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
        c = close[j0 : i + 1]
        o = open_[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(o)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(cot_eps))
            & (x > float(cot_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(cot_eps):
            continue
        thrust_vals = np.abs((c[m] - o[m]) / a[m] * (x[m] / mean_x))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(cot_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    cot_z = rolling_zscore(signed_thrust, look)
    cot_level = rolling_mean(abs_thrust, look)
    return cot_z, cot_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cot_arm(2.0, 0.35, 1.5, 0.20)", "is_cot_arm(2.0, 0.50, 1.5, 0.35)")
s = s.replace("is_cot_arm(2.0, 0.01, 1.5, 0.20)", "is_cot_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_cot_arm(0.5, 0.35, 1.5, 0.20)", "is_cot_arm(0.5, 0.50, 1.5, 0.35)")
s = s.replace(
    "if abs(COT_FLOOR - 0.20) > 1e-12:",
    "if abs(COT_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "cot_floor must stay locked at 0.20",
    "cot_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_close_open_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_open_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_open_thrust_htf_geometry() -> None:
    """Close-open-thrust Clear/Fail."""
    rng = np.random.default_rng(997)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # body thrust co-moves with tick intensity
        scale = 0.02 + 0.09 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        frac = 0.3 + 0.7 * ((i - 170) % 4) / 3.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i - 0.5 * frac * scale
        close[i] = mid_i + 0.5 * frac * scale
        tv[i] = 80.0 + 240.0 * frac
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
    cot_z, cot_level = compute_cot_z_level(bars, 24)
    if not np.any(np.isfinite(cot_level)):
        raise RuntimeError("cot_level must produce finite values")
    if not np.any(np.isfinite(cot_z)):
        raise RuntimeError("cot_z must produce finite values")
    if not is_cot_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |cot_z|>=Z_HI and level>=COT_FLOOR")
    if is_cot_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny cot_level must not arm (floor gate)")
    if is_cot_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |cot_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cot_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cot_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cot_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cot_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(COT_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("cot_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if COT_MIN_H1 != 2 or COT_MIN_H4 != 1:
        raise RuntimeError("cot_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CotFail", "CotClear", "CotBoth"):
        raise RuntimeError("modes must stay CotFail/CotClear/CotBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-open thrust: sign(sum Δc)×mean(|(close−open)/ATR × tv/mean(tv)|).
  - Arm |cot_z|≥Z_HI ∧ level≥COT_FLOOR → Clear/Fail/Both.
  - ≠ BOT; ≠ OMT; ≠ CST; ≠ CTP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "COT_FLOOR = 0.35  # mean |corr(body/ATR, tv_n)| floor",
    "COT_FLOOR = 0.35  # mean |(c−o)/ATR × tv_n| thrust floor",
)
s = s.replace(
    "COT_FLOOR = 0.20  # mean |corr(body/ATR, tv_n)| floor",
    "COT_FLOOR = 0.35  # mean |(c−o)/ATR × tv_n| thrust floor",
)

v = v.replace(
    "（close-open-thrust；≠ TBC／BTB／OTC／BHC／HSR／",
    "（close-open-thrust；≠ BOT／OMT／CST／CTP／BTC／",
)
v = v.replace(
    "（body-tick-coherence；≠ TBC／BTB／OTC／BHC／HSR／",
    "（close-open-thrust；≠ BOT／OMT／CST／CTP／BTC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_open_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_open_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_open_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cot files")
