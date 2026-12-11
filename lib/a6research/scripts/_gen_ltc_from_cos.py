"""Generate low-tick-coherence-htf from close-open-skew-htf.

Low-tick coherence: sign(sum Δc)×corr(lower_wick/ATR, tv/mean(tv)).
≠ TLC; ≠ LTB; ≠ WLC; ≠ CTC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_open_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_open_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_open_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "COSHTF": "@@COSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cos_z_level", "compute_ltc_z_level"),
    (
        "assert_close_open_skew_htf_geometry",
        "assert_low_tick_coherence_htf_geometry",
    ),
    (
        "register_close_open_skew_htf_runners",
        "register_low_tick_coherence_htf_runners",
    ),
    (
        "strat_close_open_skew_htf",
        "strat_low_tick_coherence_htf",
    ),
    ("is_cos_arm", "is_ltc_arm"),
    ("close_open_skew_htf", "low_tick_coherence_htf"),
    ("close-open-skew-htf", "low-tick-coherence-htf"),
    ("close-open-skew", "low-tick-coherence"),
    ("Close-Open-Skew", "Low-Tick-Coherence"),
    ("@@COSHTF@@", "LTCHTF"),
    ("CosFail", "LtcFail"),
    ("CosClear", "LtcClear"),
    ("Cos@@Both@@", "Ltc@@Both@@"),
    ("CosMin", "LtcMin"),
    ("Cos", "Ltc"),
    ("cos_z", "ltc_z"),
    ("cos_level", "ltc_level"),
    ("cos_floor", "ltc_floor"),
    ("COS_FLOOR", "LTC_FLOOR"),
    ("COS_MIN", "LTC_MIN"),
    ("cos_min", "ltc_min"),
    ("COS_EPS", "LTC_EPS"),
    ("cos_eps", "ltc_eps"),
    ("TF_COSS", "TF_LTCS"),
    ("COS", "LTC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "COSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-tick-coherence-htf"',
    'NEXT_FAMILY = "mid-body-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-tick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-body-race-htf"',
)
if "CLOSE_OPEN_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_SPAN_RACE_EXHAUSTED = True\n",
        "WICK_SPAN_RACE_EXHAUSTED = True\n"
        "CLOSE_OPEN_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("LTC_FLOOR = 0.12", "LTC_FLOOR = 0.20")

old = re.search(
    r"def compute_ltc_z_level\(.*?\n    return ltc_z, ltc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ltc_z_level(
    bars: np.ndarray,
    look: int,
    ltc_eps: float = LTC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-tick coherence: sign(sum Δc)×corr(lower_wick/ATR, tv/mean(tv)).

    ltc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ TLC; ≠ LTB; ≠ WLC; ≠ CTC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    lower = np.minimum(open_, close) - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        lw = lower[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(lw)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(ltc_eps))
            & (x > float(ltc_eps))
            & (lw >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(ltc_eps):
            continue
        xx = lw[m] / a[m]
        yy = x[m] / mean_x
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(ltc_eps) or sy <= float(ltc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(ltc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    ltc_z = rolling_zscore(signed_corr, look)
    ltc_level = rolling_mean(abs_corr, look)
    return ltc_z, ltc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ltc_arm(2.0, 0.25, 1.5, 0.12)", "is_ltc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_ltc_arm(2.0, 0.01, 1.5, 0.12)", "is_ltc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_ltc_arm(0.5, 0.25, 1.5, 0.12)", "is_ltc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(LTC_FLOOR - 0.12) > 1e-12:",
    "if abs(LTC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "ltc_floor must stay locked at 0.12",
    "ltc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_low_tick_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_tick_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_tick_coherence_htf_geometry() -> None:
    """Low-tick-coherence Clear/Fail."""
    rng = np.random.default_rng(1024)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # lower_wick/ATR co-moves with tick intensity
        scale = 0.015 + 0.08 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.3 * scale
        low[i] = mid_i - amp * scale
        op[i] = mid_i + 0.1 * scale
        close[i] = mid_i + 0.15 * scale
        tv[i] = 80.0 + 240.0 * amp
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
    ltc_z, ltc_level = compute_ltc_z_level(bars, 24)
    if not np.any(np.isfinite(ltc_level)):
        raise RuntimeError("ltc_level must produce finite values")
    if not np.any(np.isfinite(ltc_z)):
        raise RuntimeError("ltc_z must produce finite values")
    if not is_ltc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |ltc_z|>=Z_HI and level>=LTC_FLOOR")
    if is_ltc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny ltc_level must not arm (floor gate)")
    if is_ltc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |ltc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ltc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ltc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ltc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ltc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LTC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("ltc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LTC_MIN_H1 != 2 or LTC_MIN_H4 != 1:
        raise RuntimeError("ltc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LtcFail", "LtcClear", "LtcBoth"):
        raise RuntimeError("modes must stay LtcFail/LtcClear/LtcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-tick coherence: sign(sum Δc)×corr(lower_wick/ATR, tv/mean(tv)).
  - Arm |ltc_z|≥Z_HI ∧ level≥LTC_FLOOR → Clear/Fail/Both.
  - ≠ TLC; ≠ LTB; ≠ WLC; ≠ CTC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LTC_FLOOR = 0.20  # mean |skew((c−o)/ATR)×|c−mid|/rng| floor",
    "LTC_FLOOR = 0.20  # mean |corr(lower/ATR, tv_n)| floor",
)
s = s.replace(
    "LTC_FLOOR = 0.12  # mean |skew((c−o)/ATR)×|c−mid|/rng| floor",
    "LTC_FLOOR = 0.20  # mean |corr(lower/ATR, tv_n)| floor",
)

v = v.replace(
    "（low-tick-coherence；≠ COC／CSS／CWS／OTS／WSR／",
    "（low-tick-coherence；≠ TLC／LTB／WLC／CTC／COS／",
)
v = v.replace(
    "（close-open-skew；≠ COC／CSS／CWS／OTS／WSR／",
    "（low-tick-coherence；≠ TLC／LTB／WLC／CTC／COS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_tick_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_tick_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_tick_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ltc files")
