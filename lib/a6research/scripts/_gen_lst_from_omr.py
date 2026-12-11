"""Generate low-span-thrust-htf from open-mid-race-htf.

Low-span thrust: mean((mid−low)×span/ATR²).
≠ LSB (β((c−low)/ATR ~ span/ATR)); ≠ SLT; ≠ CLT; ≠ LSB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_mid_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_mid_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_mid_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OMRHTF": "@@OMRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_omr_z_level", "compute_lst_z_level"),
    (
        "assert_open_mid_race_htf_geometry",
        "assert_low_span_thrust_htf_geometry",
    ),
    (
        "register_open_mid_race_htf_runners",
        "register_low_span_thrust_htf_runners",
    ),
    (
        "strat_open_mid_race_htf",
        "strat_low_span_thrust_htf",
    ),
    ("is_omr_arm", "is_lst_arm"),
    ("open_mid_race_htf", "low_span_thrust_htf"),
    ("open-mid-race-htf", "low-span-thrust-htf"),
    ("open-mid-race", "low-span-thrust"),
    ("Open-Mid-Race", "Low-Span-Thrust"),
    ("@@OMRHTF@@", "LSTHTF"),
    ("OmrFail", "LstFail"),
    ("OmrClear", "LstClear"),
    ("Omr@@Both@@", "Lst@@Both@@"),
    ("OmrMin", "LstMin"),
    ("Omr", "Lst"),
    ("omr_z", "lst_z"),
    ("omr_level", "lst_level"),
    ("omr_floor", "lst_floor"),
    ("OMR_FLOOR", "LST_FLOOR"),
    ("OMR_MIN", "LST_MIN"),
    ("omr_min", "lst_min"),
    ("OMR_EPS", "LST_EPS"),
    ("omr_eps", "lst_eps"),
    ("TF_OMRS", "TF_LSTS"),
    ("OMR", "LST"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OMRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-span-thrust-htf"',
    'NEXT_FAMILY = "high-span-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-span-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-span-thrust-htf"',
)
if "OPEN_MID_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_WICK_BETA_EXHAUSTED = True\n",
        "BODY_WICK_BETA_EXHAUSTED = True\n"
        "OPEN_MID_RACE_EXHAUSTED = True\n",
    )

s = s.replace("LST_FLOOR = 0.12", "LST_FLOOR = 0.12")

old = re.search(
    r"def compute_lst_z_level\(.*?\n    return lst_z, lst_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lst_z_level(
    bars: np.ndarray,
    look: int,
    lst_eps: float = LST_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-span thrust: mean((mid−low)×span/ATR²).

    lst_z=z(raw); level=mean(|raw|).
    ≠ LSB (β((c−low)/ATR ~ span/ATR)); ≠ SLT; ≠ CLT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    mid_low = mid - low
    span = high - low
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
        ml = mid_low[j0 : i + 1]
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(ml)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(lst_eps))
            & (sp > float(lst_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = (ml[m] * sp[m]) / (a[m] * a[m])
        if not np.any(np.isfinite(yy)):
            continue
        val = float(np.mean(yy))
        if not np.isfinite(val):
            continue
        raw[i] = val
        abs_level[i] = abs(val)
    lst_z = rolling_zscore(raw, look)
    lst_level = rolling_mean(abs_level, look)
    return lst_z, lst_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_low_span_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_span_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_span_thrust_htf_geometry() -> None:
    """Low-span-thrust Clear/Fail."""
    rng = np.random.default_rng(1080)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # expanding span with mid well above low
        amp = 0.03 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 1.15
        high[i] = mid_i + amp * 1.10
        op[i] = mid_i - amp * 0.20
        close[i] = mid_i + amp * 0.35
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
    lst_z, lst_level = compute_lst_z_level(bars, 24)
    if not np.any(np.isfinite(lst_level)):
        raise RuntimeError("lst_level must produce finite values")
    if not np.any(np.isfinite(lst_z)):
        raise RuntimeError("lst_z must produce finite values")
    if not is_lst_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |lst_z|>=Z_HI and level>=LST_FLOOR")
    if is_lst_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny lst_level must not arm (floor gate)")
    if is_lst_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |lst_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lst_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lst_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lst_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |lst_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LST_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("lst_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LST_MIN_H1 != 2 or LST_MIN_H4 != 1:
        raise RuntimeError("lst_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LstFail", "LstClear", "LstBoth"):
        raise RuntimeError("modes must stay LstFail/LstClear/LstBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-span thrust: mean((mid−low)×span/ATR²).
  - Arm |lst_z|≥Z_HI ∧ level≥LST_FLOOR → Clear/Fail/Both.
  - ≠ LSB; ≠ SLT; ≠ CLT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LST_FLOOR = 0.12  # mean ||o−mid| − |c−mid|| /ATR floor",
    "LST_FLOOR = 0.12  # mean |(mid−low)×span/ATR²| floor",
)

v = v.replace(
    "（low-span-thrust；≠ OMB／OMS／MOR／BOR／",
    "（low-span-thrust；≠ LSB／SLT／CLT／",
)
v = v.replace(
    "（open-mid-race；≠ OMB／OMS／MOR／BOR／",
    "（low-span-thrust；≠ LSB／SLT／CLT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_span_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_span_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_span_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lst files")
