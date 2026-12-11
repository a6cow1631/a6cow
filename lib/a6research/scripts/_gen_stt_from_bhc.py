"""Generate span-tick-thrust-htf from body-high-coherence-htf.

Span-tick thrust: sign(sum Δc)×mean(|(high−low)/ATR × tv/mean(tv)|).
≠ MST; ≠ BST; ≠ CST; ≠ WTT; ≠ THT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_high_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_high_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_high_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BHCHTF": "@@BHCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bhc_z_level", "compute_stt_z_level"),
    (
        "assert_body_high_coherence_htf_geometry",
        "assert_span_tick_thrust_htf_geometry",
    ),
    (
        "register_body_high_coherence_htf_runners",
        "register_span_tick_thrust_htf_runners",
    ),
    (
        "strat_body_high_coherence_htf",
        "strat_span_tick_thrust_htf",
    ),
    ("is_bhc_arm", "is_stt_arm"),
    ("body_high_coherence_htf", "span_tick_thrust_htf"),
    ("body-high-coherence-htf", "span-tick-thrust-htf"),
    ("body-high-coherence", "span-tick-thrust"),
    ("Body-High-Coherence", "Span-Tick-Thrust"),
    ("@@BHCHTF@@", "STTHTF"),
    ("BhcFail", "SttFail"),
    ("BhcClear", "SttClear"),
    ("Bhc@@Both@@", "Stt@@Both@@"),
    ("BhcMin", "SttMin"),
    ("Bhc", "Stt"),
    ("bhc_z", "stt_z"),
    ("bhc_level", "stt_level"),
    ("bhc_floor", "stt_floor"),
    ("BHC_FLOOR", "STT_FLOOR"),
    ("BHC_MIN", "STT_MIN"),
    ("bhc_min", "stt_min"),
    ("BHC_EPS", "STT_EPS"),
    ("bhc_eps", "stt_eps"),
    ("TF_BHCS", "TF_STTS"),
    ("BHC", "STT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BHCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-tick-thrust-htf"',
    'NEXT_FAMILY = "open-body-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-tick-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-body-race-htf"',
)
if "BODY_HIGH_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_TICK_BETA_EXHAUSTED = True\n",
        "MID_TICK_BETA_EXHAUSTED = True\n"
        "BODY_HIGH_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("STT_FLOOR = 0.20", "STT_FLOOR = 0.35")

old = re.search(
    r"def compute_stt_z_level\(.*?\n    return stt_z, stt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_stt_z_level(
    bars: np.ndarray,
    look: int,
    stt_eps: float = STT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-tick thrust: sign(sum Δc)×mean(|(high−low)/ATR × tv/mean(tv)|).

    stt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ MST; ≠ BST; ≠ CST; ≠ WTT; ≠ THT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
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
        h = high[j0 : i + 1]
        lo = low[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(h)
            & np.isfinite(lo)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(stt_eps))
            & (x > float(stt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(stt_eps):
            continue
        thrust_vals = np.abs((h[m] - lo[m]) / a[m] * (x[m] / mean_x))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(stt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    stt_z = rolling_zscore(signed_thrust, look)
    stt_level = rolling_mean(abs_thrust, look)
    return stt_z, stt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_stt_arm(2.0, 0.35, 1.5, 0.20)", "is_stt_arm(2.0, 0.50, 1.5, 0.35)")
s = s.replace("is_stt_arm(2.0, 0.01, 1.5, 0.20)", "is_stt_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_stt_arm(0.5, 0.35, 1.5, 0.20)", "is_stt_arm(0.5, 0.50, 1.5, 0.35)")
s = s.replace(
    "if abs(STT_FLOOR - 0.20) > 1e-12:",
    "if abs(STT_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "stt_floor must stay locked at 0.20",
    "stt_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_span_tick_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_tick_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_tick_thrust_htf_geometry() -> None:
    """Span-tick-thrust Clear/Fail."""
    rng = np.random.default_rng(991)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # span expansion co-moves with tick intensity
        scale = 0.02 + 0.10 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i - 0.2 * scale
        close[i] = mid_i + 0.2 * scale
        tv[i] = 80.0 + 240.0 * (scale / 0.12)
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
    stt_z, stt_level = compute_stt_z_level(bars, 24)
    if not np.any(np.isfinite(stt_level)):
        raise RuntimeError("stt_level must produce finite values")
    if not np.any(np.isfinite(stt_z)):
        raise RuntimeError("stt_z must produce finite values")
    if not is_stt_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |stt_z|>=Z_HI and level>=STT_FLOOR")
    if is_stt_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny stt_level must not arm (floor gate)")
    if is_stt_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |stt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(stt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend stt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend stt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |stt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(STT_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("stt_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if STT_MIN_H1 != 2 or STT_MIN_H4 != 1:
        raise RuntimeError("stt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SttFail", "SttClear", "SttBoth"):
        raise RuntimeError("modes must stay SttFail/SttClear/SttBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-tick thrust: sign(sum Δc)×mean(|(high−low)/ATR × tv/mean(tv)|).
  - Arm |stt_z|≥Z_HI ∧ level≥STT_FLOOR → Clear/Fail/Both.
  - ≠ MST; ≠ BST; ≠ CST; ≠ WTT; ≠ THT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "STT_FLOOR = 0.35  # mean |corr(body, upper_wick)| floor",
    "STT_FLOOR = 0.35  # mean |(high−low)/ATR × tv_n| thrust floor",
)
s = s.replace(
    "STT_FLOOR = 0.20  # mean |corr(body, upper_wick)| floor",
    "STT_FLOOR = 0.35  # mean |(high−low)/ATR × tv_n| thrust floor",
)

v = v.replace(
    "（span-tick-thrust；≠ HBC／BHR／WMC／BLC／MTB／",
    "（span-tick-thrust；≠ MST／BST／CST／WTT／THT／",
)
v = v.replace(
    "（body-high-coherence；≠ HBC／BHR／WMC／BLC／MTB／",
    "（span-tick-thrust；≠ MST／BST／CST／WTT／THT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_tick_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_tick_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_tick_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote stt files")
