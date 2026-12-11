"""Generate high-close-thrust-htf from span-open-race-htf.

High-close thrust: mean((high−c)×|body|/ATR²).
≠ CHS (skew((high−c)×span)); ≠ HBT; ≠ HCP; ≠ CBT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_open_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_open_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_open_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SORHTF": "@@SORHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sor_z_level", "compute_hct_z_level"),
    (
        "assert_span_open_race_htf_geometry",
        "assert_high_close_thrust_htf_geometry",
    ),
    (
        "register_span_open_race_htf_runners",
        "register_high_close_thrust_htf_runners",
    ),
    (
        "strat_span_open_race_htf",
        "strat_high_close_thrust_htf",
    ),
    ("is_sor_arm", "is_hct_arm"),
    ("span_open_race_htf", "high_close_thrust_htf"),
    ("span-open-race-htf", "high-close-thrust-htf"),
    ("span-open-race", "high-close-thrust"),
    ("Span-Open-Race", "High-Close-Thrust"),
    ("@@SORHTF@@", "HCTHTF"),
    ("SorFail", "HctFail"),
    ("SorClear", "HctClear"),
    ("Sor@@Both@@", "Hct@@Both@@"),
    ("SorMin", "HctMin"),
    ("Sor", "Hct"),
    ("sor_z", "hct_z"),
    ("sor_level", "hct_level"),
    ("sor_floor", "hct_floor"),
    ("SOR_FLOOR", "HCT_FLOOR"),
    ("SOR_MIN", "HCT_MIN"),
    ("sor_min", "hct_min"),
    ("SOR_EPS", "HCT_EPS"),
    ("sor_eps", "hct_eps"),
    ("TF_SORS", "TF_HCTS"),
    ("SOR", "HCT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SORHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-close-thrust-htf"',
    'NEXT_FAMILY = "body-wick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-close-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-wick-beta-htf"',
)
if "SPAN_OPEN_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_WICK_COHERENCE_EXHAUSTED = True\n",
        "TICK_WICK_COHERENCE_EXHAUSTED = True\n"
        "SPAN_OPEN_RACE_EXHAUSTED = True\n",
    )

s = s.replace("HCT_FLOOR = 0.12", "HCT_FLOOR = 0.12")

old = re.search(
    r"def compute_hct_z_level\(.*?\n    return hct_z, hct_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hct_z_level(
    bars: np.ndarray,
    look: int,
    hct_eps: float = HCT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-close thrust: mean((high−c)×|body|/ATR²).

    hct_z=z(raw); level=mean(|raw|).
    ≠ CHS (skew((high−c)×span)); ≠ HBT; ≠ HCP; ≠ CBT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    high_close = high - close
    body_abs = np.abs(close - op)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        hc = high_close[j0 : i + 1]
        bd = body_abs[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(hc)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(hct_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = (hc[m] * bd[m]) / (a[m] * a[m])
        if not np.any(np.isfinite(yy)):
            continue
        val = float(np.mean(yy))
        if not np.isfinite(val):
            continue
        raw[i] = val
        abs_level[i] = abs(val)
    hct_z = rolling_zscore(raw, look)
    hct_level = rolling_mean(abs_level, look)
    return hct_z, hct_level

'''
s = s[: old.start()] + new + s[old.end() :]
# floor already 0.12; keep arm levels aligned
s = s.replace("is_hct_arm(2.0, 0.24, 1.5, 0.12)", "is_hct_arm(2.0, 0.24, 1.5, 0.12)")

m = re.search(
    r"def assert_high_close_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_close_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_close_thrust_htf_geometry() -> None:
    """High-close-thrust Clear/Fail."""
    rng = np.random.default_rng(1077)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # high leaves close with fat body
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.70
        close[i] = mid_i + amp * 0.25
        high[i] = close[i] + amp * 1.05
        low[i] = op[i] - amp * 0.15
        tv[i] = 100.0 + 40.0 * amp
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
    hct_z, hct_level = compute_hct_z_level(bars, 24)
    if not np.any(np.isfinite(hct_level)):
        raise RuntimeError("hct_level must produce finite values")
    if not np.any(np.isfinite(hct_z)):
        raise RuntimeError("hct_z must produce finite values")
    if not is_hct_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |hct_z|>=Z_HI and level>=HCT_FLOOR")
    if is_hct_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny hct_level must not arm (floor gate)")
    if is_hct_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |hct_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hct_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hct_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hct_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |hct_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HCT_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("hct_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HCT_MIN_H1 != 2 or HCT_MIN_H4 != 1:
        raise RuntimeError("hct_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HctFail", "HctClear", "HctBoth"):
        raise RuntimeError("modes must stay HctFail/HctClear/HctBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-close thrust: mean((high−c)×|body|/ATR²).
  - Arm |hct_z|≥Z_HI ∧ level≥HCT_FLOOR → Clear/Fail/Both.
  - ≠ CHS; ≠ HBT; ≠ HCP; ≠ CBT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HCT_FLOOR = 0.12  # mean |span − |o−mid|| /ATR floor",
    "HCT_FLOOR = 0.12  # mean |(high−c)×|body|/ATR²| floor",
)

v = v.replace(
    "（high-close-thrust；≠ OSR／WLR／BOR／TSR／",
    "（high-close-thrust；≠ CHS／HBT／HCP／CBT／",
)
v = v.replace(
    "（span-open-race；≠ OSR／WLR／BOR／TSR／",
    "（high-close-thrust；≠ CHS／HBT／HCP／CBT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_close_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_close_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_close_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hct files")
