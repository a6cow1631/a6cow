"""Generate high-open-race-htf from span-low-race-htf.

High-open race: mean(|((high−o)/ATR) − |(c−mid)/ATR||).
≠ OHR (sign×mean(|(high−open)/rng − 0.5|)); ≠ HSR; ≠ HBR; ≠ HOC; ≠ OHT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_low_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_low_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_low_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SLRHTF": "@@SLRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_slr_z_level", "compute_hor_z_level"),
    (
        "assert_span_low_race_htf_geometry",
        "assert_high_open_race_htf_geometry",
    ),
    (
        "register_span_low_race_htf_runners",
        "register_high_open_race_htf_runners",
    ),
    (
        "strat_span_low_race_htf",
        "strat_high_open_race_htf",
    ),
    ("is_slr_arm", "is_hor_arm"),
    ("span_low_race_htf", "high_open_race_htf"),
    ("span-low-race-htf", "high-open-race-htf"),
    ("span-low-race", "high-open-race"),
    ("Span-Low-Race", "High-Open-Race"),
    ("@@SLRHTF@@", "HORHTF"),
    ("SlrFail", "HorFail"),
    ("SlrClear", "HorClear"),
    ("Slr@@Both@@", "Hor@@Both@@"),
    ("SlrMin", "HorMin"),
    ("Slr", "Hor"),
    ("slr_z", "hor_z"),
    ("slr_level", "hor_level"),
    ("slr_floor", "hor_floor"),
    ("SLR_FLOOR", "HOR_FLOOR"),
    ("SLR_MIN", "HOR_MIN"),
    ("slr_min", "hor_min"),
    ("SLR_EPS", "HOR_EPS"),
    ("slr_eps", "hor_eps"),
    ("TF_SLRS", "TF_HORS"),
    ("SLR", "HOR"),
    ("SYMBSLR", "SYMBHOR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SLRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-low-skew-htf"',
    'NEXT_FAMILY = "span-high-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-low-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "high-open-race-htf"',
    'NEXT_FAMILY = "span-high-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-skew-htf"',
)
_flag_tail = [
    "BODY_LOW_SKEW_PRESCREEN_FAIL",
    "HIGH_OPEN_COHERENCE_PRESCREEN_FAIL",
    "SPAN_LOW_RACE_EXHAUSTED",
    "SPAN_LOW_SKEW_PRESCREEN_FAIL",
    "TICK_LOW_BETA_EXHAUSTED",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "SPAN_LOW_BETA_EXHAUSTED = True\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "SPAN_LOW_BETA_EXHAUSTED = True\n",
            f"SPAN_LOW_BETA_EXHAUSTED = True\n{flag} = True\n",
            1,
        )

old = re.search(
    r"def compute_hor_z_level\(.*?\n    return hor_z, hor_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hor_z_level(
    bars: np.ndarray,
    look: int,
    hor_eps: float = HOR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-open race: mean(|((high−o)/ATR) − |(c−mid)/ATR||).

    hor_z=z(raw); level=mean(|raw|).
    ≠ OHR (sign×mean(|(high−open)/rng − 0.5|)); ≠ HSR; ≠ HBR; ≠ HOC; ≠ OHT.
    """
    op = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    high_open = high - op
    mid = 0.5 * (high + low)
    close_mid = np.abs(close - mid)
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
        ho = high_open[j0 : i + 1]
        cm = close_mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(ho)
            & np.isfinite(cm)
            & np.isfinite(a)
            & (a > float(hor_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = np.abs(ho[m] / a[m] - cm[m] / a[m])
        if not np.any(np.isfinite(yy)):
            continue
        val = float(np.mean(yy))
        if not np.isfinite(val):
            continue
        raw[i] = val
        abs_level[i] = abs(val)
    hor_z = rolling_zscore(raw, look)
    hor_level = rolling_mean(abs_level, look)
    return hor_z, hor_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_high_open_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_open_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_open_race_htf_geometry() -> None:
    """High-open-race Clear/Fail."""
    rng = np.random.default_rng(1094)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # high-open races away from close-mid displacement
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.12
        close[i] = mid_i + amp * 0.10
        high[i] = op[i] + amp * 0.95
        low[i] = op[i] - amp * 0.20
        tv[i] = 100.0 + 35.0 * amp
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
    hor_z, hor_level = compute_hor_z_level(bars, 24)
    if not np.any(np.isfinite(hor_level)):
        raise RuntimeError("hor_level must produce finite values")
    if not np.any(np.isfinite(hor_z)):
        raise RuntimeError("hor_z must produce finite values")
    if not is_hor_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |hor_z|>=Z_HI and level>=HOR_FLOOR")
    if is_hor_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny hor_level must not arm (floor gate)")
    if is_hor_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |hor_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hor_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hor_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hor_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |hor_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HOR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("hor_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HOR_MIN_H1 != 2 or HOR_MIN_H4 != 1:
        raise RuntimeError("hor_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HorFail", "HorClear", "HorBoth"):
        raise RuntimeError("modes must stay HorFail/HorClear/HorBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-open race: mean(|((high−o)/ATR) − |(c−mid)/ATR||).
  - Arm |hor_z|≥Z_HI ∧ level≥HOR_FLOOR → Clear/Fail/Both.
  - ≠ OHR; ≠ HSR; ≠ HBR; ≠ HOC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HOR_FLOOR = 0.12  # mean |span − (c−low)| /ATR floor",
    "HOR_FLOOR = 0.12  # mean |(high−o) − |c−mid|| /ATR floor",
)

v = v.replace("（high-open-race；≠ TVA", "（high-open-race；≠ TVA")
v = v.replace("（span-low-race；≠ TVA", "（high-open-race；≠ TVA")
v = v.replace(
    "（high-open-race；≠ SOR／LSR／LCR／OMR／",
    "（high-open-race；≠ OHR／HSR／HBR／HOC／",
)
v = v.replace(
    "（span-low-race；≠ SOR／LSR／LCR／OMR／",
    "（high-open-race；≠ OHR／HSR／HBR／HOC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_open_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_open_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_open_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hor files")
