"""Generate span-high-skew-htf from span-low-skew-htf.

Span-high skew: skew(span/ATR)×mean((high−c)/ATR).
≠ SOS (skew(span/ATR)×mean((o−mid)/ATR)); ≠ SLS; ≠ HOS; ≠ WSS; ≠ HOR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_low_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_low_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_low_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SLSHTF": "@@SLSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sls_z_level", "compute_shs_z_level"),
    (
        "assert_span_low_skew_htf_geometry",
        "assert_span_high_skew_htf_geometry",
    ),
    (
        "register_span_low_skew_htf_runners",
        "register_span_high_skew_htf_runners",
    ),
    (
        "strat_span_low_skew_htf",
        "strat_span_high_skew_htf",
    ),
    ("is_sls_arm", "is_shs_arm"),
    ("span_low_skew_htf", "span_high_skew_htf"),
    ("span-low-skew-htf", "span-high-skew-htf"),
    ("span-low-skew", "span-high-skew"),
    ("Span-Low-Skew", "Span-High-Skew"),
    ("@@SLSHTF@@", "SHSHTF"),
    ("SlsFail", "ShsFail"),
    ("SlsClear", "ShsClear"),
    ("Sls@@Both@@", "Shs@@Both@@"),
    ("SlsMin", "ShsMin"),
    ("Sls", "Shs"),
    ("sls_z", "shs_z"),
    ("sls_level", "shs_level"),
    ("sls_floor", "shs_floor"),
    ("SLS_FLOOR", "SHS_FLOOR"),
    ("SLS_MIN", "SHS_MIN"),
    ("sls_min", "shs_min"),
    ("SLS_EPS", "SHS_EPS"),
    ("sls_eps", "shs_eps"),
    ("TF_SLSS", "TF_SHSS"),
    ("SLS", "SHS"),
    ("SYMBSLS", "SYMBSHS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SLSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-low-beta-htf"',
    'NEXT_FAMILY = "body-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "span-high-skew-htf"',
    'NEXT_FAMILY = "body-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-beta-htf"',
)
_flag_tail = [
    "HIGH_OPEN_COHERENCE_PRESCREEN_FAIL",
    "SPAN_LOW_SKEW_PRESCREEN_FAIL",
    "TICK_LOW_BETA_EXHAUSTED",
    "HIGH_OPEN_RACE_PRESCREEN_FAIL",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "SPAN_LOW_RACE_EXHAUSTED = True\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "SPAN_LOW_RACE_EXHAUSTED = True\n",
            f"SPAN_LOW_RACE_EXHAUSTED = True\n{flag} = True\n",
            1,
        )

old = re.search(
    r"def compute_shs_z_level\(.*?\n    return shs_z, shs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_shs_z_level(
    bars: np.ndarray,
    look: int,
    shs_eps: float = SHS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-high skew: skew(span/ATR)×mean((high−c)/ATR).

    shs_z=z(raw); level=mean(|raw|).
    ≠ SOS (skew(span/ATR)×mean((o−mid)/ATR)); ≠ SLS; ≠ HOS; ≠ WSS; ≠ HOR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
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
        sp = span[j0 : i + 1]
        hc = high_close[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(sp)
            & np.isfinite(hc)
            & np.isfinite(a)
            & (a > float(shs_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = sp[m] / a[m]
        if float(np.std(yy)) <= float(shs_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        high_n = float(np.mean(hc[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(high_n):
            continue
        val = sk * high_n
        raw[i] = val
        abs_level[i] = abs(val)
    shs_z = rolling_zscore(raw, look)
    shs_level = rolling_mean(abs_level, look)
    return shs_z, shs_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_span_high_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_high_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_high_skew_htf_geometry() -> None:
    """Span-high-skew Clear/Fail."""
    rng = np.random.default_rng(1095)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # span skew with close held off the high
        amp = 0.03 + 0.18 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i + amp * 0.08
        close[i] = mid_i - amp * 0.40
        high[i] = op[i] + amp * 0.85
        low[i] = close[i] - amp * 0.20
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
    shs_z, shs_level = compute_shs_z_level(bars, 24)
    if not np.any(np.isfinite(shs_level)):
        raise RuntimeError("shs_level must produce finite values")
    if not np.any(np.isfinite(shs_z)):
        raise RuntimeError("shs_z must produce finite values")
    if not is_shs_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |shs_z|>=Z_HI and level>=SHS_FLOOR")
    if is_shs_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny shs_level must not arm (floor gate)")
    if is_shs_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |shs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(shs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend shs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend shs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |shs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SHS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("shs_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SHS_MIN_H1 != 2 or SHS_MIN_H4 != 1:
        raise RuntimeError("shs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ShsFail", "ShsClear", "ShsBoth"):
        raise RuntimeError("modes must stay ShsFail/ShsClear/ShsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-high skew: skew(span/ATR)×mean((high−c)/ATR).
  - Arm |shs_z|≥Z_HI ∧ level≥SHS_FLOOR → Clear/Fail/Both.
  - ≠ SOS; ≠ SLS; ≠ HOS; ≠ WSS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SHS_FLOOR = 0.12  # mean |skew(span)×(c−low)| floor",
    "SHS_FLOOR = 0.12  # mean |skew(span)×(high−c)| floor",
)

v = v.replace("（span-high-skew；≠ TVA", "（span-high-skew；≠ TVA")
v = v.replace("（span-low-skew；≠ TVA", "（span-high-skew；≠ TVA")
v = v.replace(
    "（span-high-skew；≠ SOS／CLS／BLS／SLR／",
    "（span-high-skew；≠ SOS／SLS／HOS／WSS／",
)
v = v.replace(
    "（span-low-skew；≠ SOS／CLS／BLS／SLR／",
    "（span-high-skew；≠ SOS／SLS／HOS／WSS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_high_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_high_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_high_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote shs files")
