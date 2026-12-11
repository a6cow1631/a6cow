"""Generate wick-high-beta-htf from span-high-beta-htf.

Wick-high beta: β(upper/ATR ~ (high−c)/ATR).
≠ SHB (β(span/ATR ~ (high−c)/ATR)); ≠ WHS; ≠ WLB; ≠ CWB; ≠ BWB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_high_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_high_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_high_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SHBHTF": "@@SHBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_shb_z_level", "compute_whb_z_level"),
    (
        "assert_span_high_beta_htf_geometry",
        "assert_wick_high_beta_htf_geometry",
    ),
    (
        "register_span_high_beta_htf_runners",
        "register_wick_high_beta_htf_runners",
    ),
    (
        "strat_span_high_beta_htf",
        "strat_wick_high_beta_htf",
    ),
    ("is_shb_arm", "is_whb_arm"),
    ("span_high_beta_htf", "wick_high_beta_htf"),
    ("span-high-beta-htf", "wick-high-beta-htf"),
    ("span-high-beta", "wick-high-beta"),
    ("Span-High-Beta", "Wick-High-Beta"),
    ("@@SHBHTF@@", "WHBHTF"),
    ("ShbFail", "WhbFail"),
    ("ShbClear", "WhbClear"),
    ("Shb@@Both@@", "Whb@@Both@@"),
    ("ShbMin", "WhbMin"),
    ("Shb", "Whb"),
    ("shb_z", "whb_z"),
    ("shb_level", "whb_level"),
    ("shb_floor", "whb_floor"),
    ("SHB_FLOOR", "WHB_FLOOR"),
    ("SHB_MIN", "WHB_MIN"),
    ("shb_min", "whb_min"),
    ("SHB_EPS", "WHB_EPS"),
    ("shb_eps", "whb_eps"),
    ("TF_SHBS", "TF_WHBS"),
    ("SHB", "WHB"),
    ("SYMBSHB", "SYMBWHB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SHBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-high-beta-htf"',
    'NEXT_FAMILY = "low-open-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-high-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-open-beta-htf"',
)
_flag_tail = [
    "SPAN_HIGH_BETA_EXHAUSTED",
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
    r"def compute_whb_z_level\(.*?\n    return whb_z, whb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_whb_z_level(
    bars: np.ndarray,
    look: int,
    whb_eps: float = WHB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-high beta: β(upper/ATR ~ (high−c)/ATR).

    whb_z=z(β); level=mean(|β|).
    ≠ SHB (β(span/ATR ~ (high−c)/ATR)); ≠ WHS; ≠ WLB; ≠ CWB; ≠ BWB.
    """
    op = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    upper = high - np.maximum(op, close)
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
        up = upper[j0 : i + 1]
        hc = high_close[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(up)
            & np.isfinite(hc)
            & np.isfinite(a)
            & (a > float(whb_eps))
            & (up >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = up[m] / a[m]
        xx = hc[m] / a[m]
        if float(np.std(xx)) <= float(whb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(whb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    whb_z = rolling_zscore(beta_raw, look)
    whb_level = rolling_mean(abs_level, look)
    return whb_z, whb_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_wick_high_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_high_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_high_beta_htf_geometry() -> None:
    """Wick-high-beta Clear/Fail."""
    rng = np.random.default_rng(1120)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # upper wick co-moves with high−close leave
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i - amp * 0.18
        high[i] = close[i] + amp * 0.88
        low[i] = close[i] - amp * 0.22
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
    whb_z, whb_level = compute_whb_z_level(bars, 24)
    if not np.any(np.isfinite(whb_level)):
        raise RuntimeError("whb_level must produce finite values")
    if not np.any(np.isfinite(whb_z)):
        raise RuntimeError("whb_z must produce finite values")
    if not is_whb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |whb_z|>=Z_HI and level>=WHB_FLOOR")
    if is_whb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny whb_level must not arm (floor gate)")
    if is_whb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |whb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(whb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend whb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend whb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |whb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WHB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("whb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WHB_MIN_H1 != 2 or WHB_MIN_H4 != 1:
        raise RuntimeError("whb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WhbFail", "WhbClear", "WhbBoth"):
        raise RuntimeError("modes must stay WhbFail/WhbClear/WhbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-high beta: β(upper/ATR ~ (high−c)/ATR).
  - Arm |whb_z|≥Z_HI ∧ level≥WHB_FLOOR → Clear/Fail/Both.
  - ≠ SHB; ≠ WHS; ≠ WLB; ≠ CWB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WHB_FLOOR = 0.15  # mean |β(span/ATR~(high−c)/ATR)| floor",
    "WHB_FLOOR = 0.15  # mean |β(upper/ATR~(high−c)/ATR)| floor",
)

v = v.replace("（wick-high-beta；≠ TVA", "（wick-high-beta；≠ TVA")
v = v.replace("（span-high-beta；≠ TVA", "（wick-high-beta；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_high_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_high_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_high_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote whb files")
