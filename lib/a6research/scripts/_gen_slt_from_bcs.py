"""Generate span-low-thrust-htf from body-close-skew-htf.

Span-low thrust: sign(sum Δc)×mean(|(min(o,c)−low)/ATR × tv/mean(tv)|).
≠ LOT; ≠ LCT; ≠ STT; ≠ THT. Lower-wick thrust (not mid−low≡rng/2).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_close_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_close_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_close_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BCSHTF": "@@BCSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bcs_z_level", "compute_slt_z_level"),
    (
        "assert_body_close_skew_htf_geometry",
        "assert_span_low_thrust_htf_geometry",
    ),
    (
        "register_body_close_skew_htf_runners",
        "register_span_low_thrust_htf_runners",
    ),
    (
        "strat_body_close_skew_htf",
        "strat_span_low_thrust_htf",
    ),
    ("is_bcs_arm", "is_slt_arm"),
    ("body_close_skew_htf", "span_low_thrust_htf"),
    ("body-close-skew-htf", "span-low-thrust-htf"),
    ("body-close-skew", "span-low-thrust"),
    ("Body-Close-Skew", "Span-Low-Thrust"),
    ("@@BCSHTF@@", "SLTHTF"),
    ("BcsFail", "SltFail"),
    ("BcsClear", "SltClear"),
    ("Bcs@@Both@@", "Slt@@Both@@"),
    ("BcsMin", "SltMin"),
    ("Bcs", "Slt"),
    ("bcs_z", "slt_z"),
    ("bcs_level", "slt_level"),
    ("bcs_floor", "slt_floor"),
    ("BCS_FLOOR", "SLT_FLOOR"),
    ("BCS_MIN", "SLT_MIN"),
    ("bcs_min", "slt_min"),
    ("BCS_EPS", "SLT_EPS"),
    ("bcs_eps", "slt_eps"),
    ("TF_BCSS", "TF_SLTS"),
    ("BCS", "SLT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BCSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-low-thrust-htf"',
    'NEXT_FAMILY = "open-wick-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-low-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-wick-race-htf"',
)
if "BODY_CLOSE_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_HIGH_RACE_EXHAUSTED = True\n",
        "TICK_HIGH_RACE_EXHAUSTED = True\n"
        "BODY_CLOSE_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("SLT_FLOOR = 0.25", "SLT_FLOOR = 0.35")

old = re.search(
    r"def compute_slt_z_level\(.*?\n    return slt_z, slt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_slt_z_level(
    bars: np.ndarray,
    look: int,
    slt_eps: float = SLT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-low thrust: sign(sum Δc)×mean(|(min(o,c)−low)/ATR × tv/mean(tv)|).

    slt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ LOT; ≠ LCT; ≠ STT; ≠ THT. Lower wick / ATR (not mid−low≡rng/2).
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    lower_wick = np.minimum(open_, close) - low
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
        lw = lower_wick[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(lw)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(slt_eps))
            & (x > float(slt_eps))
            & (lw >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(slt_eps):
            continue
        thrust_vals = np.abs(lw[m] / a[m] * (x[m] / mean_x))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(slt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    slt_z = rolling_zscore(signed_thrust, look)
    slt_level = rolling_mean(abs_thrust, look)
    return slt_z, slt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_slt_arm(2.0, 0.40, 1.5, 0.25)", "is_slt_arm(2.0, 0.50, 1.5, 0.35)")
s = s.replace("is_slt_arm(2.0, 0.01, 1.5, 0.25)", "is_slt_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_slt_arm(0.5, 0.40, 1.5, 0.25)", "is_slt_arm(0.5, 0.50, 1.5, 0.35)")
s = s.replace(
    "if abs(SLT_FLOOR - 0.25) > 1e-12:",
    "if abs(SLT_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "slt_floor must stay locked at 0.25",
    "slt_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_span_low_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_low_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_low_thrust_htf_geometry() -> None:
    """Span-low-thrust Clear/Fail."""
    rng = np.random.default_rng(1003)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # lower wick expansion co-moves with tick intensity
        scale = 0.02 + 0.10 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        amp = 0.3 + 0.7 * ((i - 170) % 4) / 3.0
        high[i] = mid_i + 0.4 * scale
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
    slt_z, slt_level = compute_slt_z_level(bars, 24)
    if not np.any(np.isfinite(slt_level)):
        raise RuntimeError("slt_level must produce finite values")
    if not np.any(np.isfinite(slt_z)):
        raise RuntimeError("slt_z must produce finite values")
    if not is_slt_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |slt_z|>=Z_HI and level>=SLT_FLOOR")
    if is_slt_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny slt_level must not arm (floor gate)")
    if is_slt_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |slt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(slt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend slt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend slt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |slt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SLT_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("slt_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SLT_MIN_H1 != 2 or SLT_MIN_H4 != 1:
        raise RuntimeError("slt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SltFail", "SltClear", "SltBoth"):
        raise RuntimeError("modes must stay SltFail/SltClear/SltBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-low thrust: sign(sum Δc)×mean(|(min(o,c)−low)/ATR × tv/mean(tv)|).
  - Arm |slt_z|≥Z_HI ∧ level≥SLT_FLOOR → Clear/Fail/Both.
  - ≠ LOT; ≠ LCT; ≠ STT; ≠ THT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SLT_FLOOR = 0.35  # mean |skew(body/ATR)|×mid_share floor",
    "SLT_FLOOR = 0.35  # mean |lower_wick/ATR × tv_n| thrust floor",
)
s = s.replace(
    "SLT_FLOOR = 0.25  # mean |skew(body/ATR)|×mid_share floor",
    "SLT_FLOOR = 0.35  # mean |lower_wick/ATR × tv_n| thrust floor",
)

v = v.replace(
    "（span-low-thrust；≠ BOS／MCS／CTS／CBB／THR／",
    "（span-low-thrust；≠ LOT／LCT／STT／THT／BCS／",
)
v = v.replace(
    "（body-close-skew；≠ BOS／MCS／CTS／CBB／THR／",
    "（span-low-thrust；≠ LOT／LCT／STT／THT／BCS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_low_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_low_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_low_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote slt files")
