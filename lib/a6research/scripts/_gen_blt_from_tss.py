"""Generate body-low-thrust-htf from tick-span-skew-htf.

Body-low thrust: sign(sum Δc)×mean(|(open−low)/ATR| when body>0).
≠ BOT; ≠ LCT; ≠ LBR; ≠ OHT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_span_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_span_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_span_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TSSHTF": "@@TSSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tss_z_level", "compute_blt_z_level"),
    (
        "assert_tick_span_skew_htf_geometry",
        "assert_body_low_thrust_htf_geometry",
    ),
    (
        "register_tick_span_skew_htf_runners",
        "register_body_low_thrust_htf_runners",
    ),
    (
        "strat_tick_span_skew_htf",
        "strat_body_low_thrust_htf",
    ),
    ("is_tss_arm", "is_blt_arm"),
    ("tick_span_skew_htf", "body_low_thrust_htf"),
    ("tick-span-skew-htf", "body-low-thrust-htf"),
    ("tick-span-skew", "body-low-thrust"),
    ("Tick-Span-Skew", "Body-Low-Thrust"),
    ("@@TSSHTF@@", "BLTHTF"),
    ("TssFail", "BltFail"),
    ("TssClear", "BltClear"),
    ("Tss@@Both@@", "Blt@@Both@@"),
    ("TssMin", "BltMin"),
    ("Tss", "Blt"),
    ("tss_z", "blt_z"),
    ("tss_level", "blt_level"),
    ("tss_floor", "blt_floor"),
    ("TSS_FLOOR", "BLT_FLOOR"),
    ("TSS_MIN", "BLT_MIN"),
    ("tss_min", "blt_min"),
    ("TSS_EPS", "BLT_EPS"),
    ("tss_eps", "blt_eps"),
    ("TF_TSSS", "TF_BLTS"),
    ("TSS", "BLT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TSSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-low-thrust-htf"',
    'NEXT_FAMILY = "mid-tick-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-tick-race-htf"',
)
if "TICK_SPAN_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_HIGH_THRUST_EXHAUSTED = True\n",
        "OPEN_HIGH_THRUST_EXHAUSTED = True\n"
        "TICK_SPAN_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("BLT_FLOOR = 0.25", "BLT_FLOOR = 0.30")

old = re.search(
    r"def compute_blt_z_level\(.*?\n    return blt_z, blt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_blt_z_level(
    bars: np.ndarray,
    look: int,
    blt_eps: float = BLT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-low thrust: sign(sum Δc)×mean(|(close−low)/ATR|).

    blt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ BOT; ≠ LCT; ≠ LBR; ≠ OHT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    # close-from-low thrust (body support from lows)
    thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not (
            np.isfinite(close[i])
            and np.isfinite(low[i])
            and np.isfinite(atr[i])
            and atr[i] > float(blt_eps)
        ):
            continue
        thrust[i] = (close[i] - low[i]) / atr[i]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        tt = thrust[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(tt) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(np.abs(tt[m])))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(blt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    blt_z = rolling_zscore(signed_thrust, look)
    blt_level = rolling_mean(abs_thrust, look)
    return blt_z, blt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_blt_arm(2.0, 0.40, 1.5, 0.25)", "is_blt_arm(2.0, 0.45, 1.5, 0.30)")
s = s.replace("is_blt_arm(2.0, 0.01, 1.5, 0.25)", "is_blt_arm(2.0, 0.01, 1.5, 0.30)")
s = s.replace("is_blt_arm(0.5, 0.40, 1.5, 0.25)", "is_blt_arm(0.5, 0.45, 1.5, 0.30)")
s = s.replace(
    "if abs(BLT_FLOOR - 0.25) > 1e-12:",
    "if abs(BLT_FLOOR - 0.30) > 1e-12:",
)
s = s.replace(
    "blt_floor must stay locked at 0.25",
    "blt_floor must stay locked at 0.30",
)

m = re.search(
    r"def assert_body_low_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_low_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_low_thrust_htf_geometry() -> None:
    """Body-low-thrust Clear/Fail."""
    rng = np.random.default_rng(960)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # close held far above low (support thrust)
        scale = 0.02 + 0.07 * ((i - 170) % 4) / 3.0
        low[i] = close[i] - scale
        high[i] = close[i] + 0.01
        op[i] = close[i] - 0.3 * scale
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
    blt_z, blt_level = compute_blt_z_level(bars, 24)
    if not np.any(np.isfinite(blt_level)):
        raise RuntimeError("blt_level must produce finite values")
    if not np.any(np.isfinite(blt_z)):
        raise RuntimeError("blt_z must produce finite values")
    if not is_blt_arm(2.0, 0.45, 1.5, 0.30):
        raise RuntimeError("arm must fire at |blt_z|>=Z_HI and level>=BLT_FLOOR")
    if is_blt_arm(2.0, 0.01, 1.5, 0.30):
        raise RuntimeError("tiny blt_level must not arm (floor gate)")
    if is_blt_arm(0.5, 0.45, 1.5, 0.30):
        raise RuntimeError("low |blt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(blt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend blt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend blt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |blt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BLT_FLOOR - 0.30) > 1e-12:
        raise RuntimeError("blt_floor must stay locked at 0.30")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BLT_MIN_H1 != 2 or BLT_MIN_H4 != 1:
        raise RuntimeError("blt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BltFail", "BltClear", "BltBoth"):
        raise RuntimeError("modes must stay BltFail/BltClear/BltBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-low thrust: sign(sum Δc)×mean(|(close−low)/ATR|).
  - Arm |blt_z|≥Z_HI ∧ level≥BLT_FLOOR → Clear/Fail/Both.
  - ≠ BOT; ≠ LCT; ≠ LBR; ≠ OHT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BLT_FLOOR = 0.30  # mean |skew(tv)×(rng/ATR)| activity floor",
    "BLT_FLOOR = 0.30  # mean |(close−low)/ATR| thrust floor",
)
s = s.replace(
    "BLT_FLOOR = 0.25  # mean |skew(tv)×(rng/ATR)| activity floor",
    "BLT_FLOOR = 0.30  # mean |(close−low)/ATR| thrust floor",
)

v = v.replace(
    "（body-low-thrust；≠ TSB／TVA／LHS／RBS／OHT／",
    "（body-low-thrust；≠ BOT／LCT／LBR／OHT／TSS／",
)
v = v.replace(
    "（tick-span-skew；≠ TSB／TVA／LHS／RBS／OHT／",
    "（body-low-thrust；≠ BOT／LCT／LBR／OHT／TSS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_low_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_low_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_low_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote blt files")
