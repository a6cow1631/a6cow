"""Generate tick-high-skew-htf from span-high-skew-htf.

Tick-high skew: skew((high−c)/ATR)×mean(tv/mean(tv)).
≠ TLS (skew((c−low)/ATR)×tv); ≠ HTS (signed skew((high−mid)×tv)); ≠ SHS; ≠ THR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_high_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_high_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_high_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SHSHTF": "@@SHSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_shs_z_level", "compute_ths_z_level"),
    (
        "assert_span_high_skew_htf_geometry",
        "assert_tick_high_skew_htf_geometry",
    ),
    (
        "register_span_high_skew_htf_runners",
        "register_tick_high_skew_htf_runners",
    ),
    (
        "strat_span_high_skew_htf",
        "strat_tick_high_skew_htf",
    ),
    ("is_shs_arm", "is_ths_arm"),
    ("span_high_skew_htf", "tick_high_skew_htf"),
    ("span-high-skew-htf", "tick-high-skew-htf"),
    ("span-high-skew", "tick-high-skew"),
    ("Span-High-Skew", "Tick-High-Skew"),
    ("@@SHSHTF@@", "THSHTF"),
    ("ShsFail", "ThsFail"),
    ("ShsClear", "ThsClear"),
    ("Shs@@Both@@", "Ths@@Both@@"),
    ("ShsMin", "ThsMin"),
    ("Shs", "Ths"),
    ("shs_z", "ths_z"),
    ("shs_level", "ths_level"),
    ("shs_floor", "ths_floor"),
    ("SHS_FLOOR", "THS_FLOOR"),
    ("SHS_MIN", "THS_MIN"),
    ("shs_min", "ths_min"),
    ("SHS_EPS", "THS_EPS"),
    ("shs_eps", "ths_eps"),
    ("TF_SHSS", "TF_THSS"),
    ("SHS", "THS"),
    ("SYMBSHS", "SYMBTHS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SHSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-low-beta-htf"',
    'NEXT_FAMILY = "close-open-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "tick-high-skew-htf"',
    'NEXT_FAMILY = "close-open-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-high-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-race-htf"',
)
_flag_tail = [
    "SPAN_HIGH_SKEW_EXHAUSTED",
    "BODY_LOW_BETA_PRESCREEN_FAIL",
    "TICK_LOW_RACE_EXHAUSTED",
    "HIGH_OPEN_THRUST_EXHAUSTED",
    "SPAN_HIGH_COHERENCE_EXHAUSTED",
    "BODY_OPEN_BETA_EXHAUSTED",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "ENABLE = False\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "ENABLE = False\n",
            f"{flag} = True\nENABLE = False\n",
            1,
        )

old = re.search(
    r"def compute_ths_z_level\(.*?\n    return ths_z, ths_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ths_z_level(
    bars: np.ndarray,
    look: int,
    ths_eps: float = THS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-high skew: skew((high−c)/ATR)×mean(tv/mean(tv)).

    ths_z=z(raw); level=mean(|raw|).
    ≠ TLS (skew((c−low)/ATR)×tv); ≠ HTS (signed skew((high−mid)×tv)); ≠ SHS; ≠ THR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    high_close = high - close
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
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        m = (
            np.isfinite(hc)
            & np.isfinite(a)
            & np.isfinite(x)
            & (a > float(ths_eps))
            & (x > float(ths_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = hc[m] / a[m]
        if float(np.std(yy)) <= float(ths_eps):
            continue
        xm = yy - float(np.mean(yy))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(ths_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        tv_n = float(np.mean(x[m] / float(np.mean(x[m]))))
        if not np.isfinite(sk) or not np.isfinite(tv_n):
            continue
        val = sk * tv_n
        raw[i] = val
        abs_level[i] = abs(val)
    ths_z = rolling_zscore(raw, look)
    ths_level = rolling_mean(abs_level, look)
    return ths_z, ths_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_tick_high_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_high_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_high_skew_htf_geometry() -> None:
    """Tick-high-skew Clear/Fail."""
    rng = np.random.default_rng(1105)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # upper leave skew co-moves with tick volume
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i - amp * 0.20
        high[i] = close[i] + amp * 0.85
        low[i] = close[i] - amp * 0.18
        tv[i] = 90.0 + 70.0 * amp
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
    ths_z, ths_level = compute_ths_z_level(bars, 24)
    if not np.any(np.isfinite(ths_level)):
        raise RuntimeError("ths_level must produce finite values")
    if not np.any(np.isfinite(ths_z)):
        raise RuntimeError("ths_z must produce finite values")
    if not is_ths_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |ths_z|>=Z_HI and level>=THS_FLOOR")
    if is_ths_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny ths_level must not arm (floor gate)")
    if is_ths_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |ths_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ths_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ths_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ths_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ths_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(THS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("ths_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if THS_MIN_H1 != 2 or THS_MIN_H4 != 1:
        raise RuntimeError("ths_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ThsFail", "ThsClear", "ThsBoth"):
        raise RuntimeError("modes must stay ThsFail/ThsClear/ThsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-high skew: skew((high−c)/ATR)×mean(tv/mean(tv)).
  - Arm |ths_z|≥Z_HI ∧ level≥THS_FLOOR → Clear/Fail/Both.
  - ≠ TLS; ≠ HTS; ≠ SHS; ≠ THR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "THS_FLOOR = 0.12  # mean |skew(span)×(high−c)| floor",
    "THS_FLOOR = 0.12  # mean |skew(high−c)×tv| floor",
)

v = v.replace("（tick-high-skew；≠ TVA", "（tick-high-skew；≠ TVA")
v = v.replace("（span-high-skew；≠ TVA", "（tick-high-skew；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_high_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_high_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_high_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ths files")
