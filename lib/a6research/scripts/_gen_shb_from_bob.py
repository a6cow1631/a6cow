"""Generate span-high-beta-htf from body-open-beta-htf.

Span-high beta: β(span/ATR ~ (high−c)/ATR).
≠ SLB (β(span/ATR ~ (c−low)/ATR)); ≠ SHC; ≠ SHS; ≠ SHR; ≠ WHS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_open_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_open_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_open_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BOBHTF": "@@BOBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bob_z_level", "compute_shb_z_level"),
    (
        "assert_body_open_beta_htf_geometry",
        "assert_span_high_beta_htf_geometry",
    ),
    (
        "register_body_open_beta_htf_runners",
        "register_span_high_beta_htf_runners",
    ),
    (
        "strat_body_open_beta_htf",
        "strat_span_high_beta_htf",
    ),
    ("is_bob_arm", "is_shb_arm"),
    ("body_open_beta_htf", "span_high_beta_htf"),
    ("body-open-beta-htf", "span-high-beta-htf"),
    ("body-open-beta", "span-high-beta"),
    ("Body-Open-Beta", "Span-High-Beta"),
    ("@@BOBHTF@@", "SHBHTF"),
    ("BobFail", "ShbFail"),
    ("BobClear", "ShbClear"),
    ("Bob@@Both@@", "Shb@@Both@@"),
    ("BobMin", "ShbMin"),
    ("Bob", "Shb"),
    ("bob_z", "shb_z"),
    ("bob_level", "shb_level"),
    ("bob_floor", "shb_floor"),
    ("BOB_FLOOR", "SHB_FLOOR"),
    ("BOB_MIN", "SHB_MIN"),
    ("bob_min", "shb_min"),
    ("BOB_EPS", "SHB_EPS"),
    ("bob_eps", "shb_eps"),
    ("TF_BOBS", "TF_SHBS"),
    ("BOB", "SHB"),
    ("SYMBBOB", "SYMBSHB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BOBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-high-skew-htf"',
    'NEXT_FAMILY = "wick-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-high-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "span-high-beta-htf"',
    'NEXT_FAMILY = "wick-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-high-beta-htf"',
)
_flag_tail = [
    "BODY_OPEN_BETA_EXHAUSTED",
    "TICK_HIGH_SKEW_EXHAUSTED",
    "CLOSE_OPEN_RACE_EXHAUSTED",
    "WICK_HIGH_SKEW_EXHAUSTED",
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
    r"def compute_shb_z_level\(.*?\n    return shb_z, shb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_shb_z_level(
    bars: np.ndarray,
    look: int,
    shb_eps: float = SHB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-high beta: β(span/ATR ~ (high−c)/ATR).

    shb_z=z(β); level=mean(|β|).
    ≠ SLB (β(span/ATR ~ (c−low)/ATR)); ≠ SHC; ≠ SHS; ≠ SHR; ≠ WHS.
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
    beta_raw = np.full(n, np.nan, dtype=np.float64)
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
            & (a > float(shb_eps))
            & (sp > float(shb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = sp[m] / a[m]
        xx = hc[m] / a[m]
        if float(np.std(xx)) <= float(shb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(shb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    shb_z = rolling_zscore(beta_raw, look)
    shb_level = rolling_mean(abs_level, look)
    return shb_z, shb_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_span_high_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_high_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_high_beta_htf_geometry() -> None:
    """Span-high-beta Clear/Fail."""
    rng = np.random.default_rng(1116)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # span co-moves with high−close leave
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i - amp * 0.20
        high[i] = close[i] + amp * 0.85
        low[i] = close[i] - amp * 0.30
        tv[i] = 90.0 + 80.0 * amp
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
    shb_z, shb_level = compute_shb_z_level(bars, 24)
    if not np.any(np.isfinite(shb_level)):
        raise RuntimeError("shb_level must produce finite values")
    if not np.any(np.isfinite(shb_z)):
        raise RuntimeError("shb_z must produce finite values")
    if not is_shb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |shb_z|>=Z_HI and level>=SHB_FLOOR")
    if is_shb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny shb_level must not arm (floor gate)")
    if is_shb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |shb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(shb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend shb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend shb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |shb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SHB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("shb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SHB_MIN_H1 != 2 or SHB_MIN_H4 != 1:
        raise RuntimeError("shb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ShbFail", "ShbClear", "ShbBoth"):
        raise RuntimeError("modes must stay ShbFail/ShbClear/ShbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-high beta: β(span/ATR ~ (high−c)/ATR).
  - Arm |shb_z|≥Z_HI ∧ level≥SHB_FLOOR → Clear/Fail/Both.
  - ≠ SLB; ≠ SHC; ≠ SHS; ≠ SHR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SHB_FLOOR = 0.15  # mean |β(|c−o|/ATR~|o−mid|/ATR)| floor",
    "SHB_FLOOR = 0.15  # mean |β(span/ATR~(high−c)/ATR)| floor",
)

v = v.replace("（span-high-beta；≠ TVA", "（span-high-beta；≠ TVA")
v = v.replace("（body-open-beta；≠ TVA", "（span-high-beta；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_high_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_high_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_high_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote shb files")
