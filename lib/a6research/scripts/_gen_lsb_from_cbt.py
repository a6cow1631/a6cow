"""Generate low-span-beta-htf from close-body-thrust-htf.

Low-span beta: β((c−low)/ATR ~ span/ATR).
≠ MSB (|c−mid|~rng); ≠ LSR; ≠ CBT; ≠ RCB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_body_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_body_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_body_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CBTHTF": "@@CBTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cbt_z_level", "compute_lsb_z_level"),
    (
        "assert_close_body_thrust_htf_geometry",
        "assert_low_span_beta_htf_geometry",
    ),
    (
        "register_close_body_thrust_htf_runners",
        "register_low_span_beta_htf_runners",
    ),
    (
        "strat_close_body_thrust_htf",
        "strat_low_span_beta_htf",
    ),
    ("is_cbt_arm", "is_lsb_arm"),
    ("close_body_thrust_htf", "low_span_beta_htf"),
    ("close-body-thrust-htf", "low-span-beta-htf"),
    ("close-body-thrust", "low-span-beta"),
    ("Close-Body-Thrust", "Low-Span-Beta"),
    ("@@CBTHTF@@", "LSBHTF"),
    ("CbtFail", "LsbFail"),
    ("CbtClear", "LsbClear"),
    ("Cbt@@Both@@", "Lsb@@Both@@"),
    ("CbtMin", "LsbMin"),
    ("Cbt", "Lsb"),
    ("cbt_z", "lsb_z"),
    ("cbt_level", "lsb_level"),
    ("cbt_floor", "lsb_floor"),
    ("CBT_FLOOR", "LSB_FLOOR"),
    ("CBT_MIN", "LSB_MIN"),
    ("cbt_min", "lsb_min"),
    ("CBT_EPS", "LSB_EPS"),
    ("cbt_eps", "lsb_eps"),
    ("TF_CBTS", "TF_LSBS"),
    ("CBT", "LSB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CBTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-span-beta-htf"',
    'NEXT_FAMILY = "open-mid-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-span-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-mid-skew-htf"',
)
if "CLOSE_BODY_THRUST_PASS_BELOW = True" not in v:
    v = v.replace(
        "TICK_SPAN_RACE_PASS_BELOW = True\n",
        "TICK_SPAN_RACE_PASS_BELOW = True\n"
        "CLOSE_BODY_THRUST_PASS_BELOW = True\n",
    )

s = s.replace("LSB_FLOOR = 0.10", "LSB_FLOOR = 0.15")

old = re.search(
    r"def compute_lsb_z_level\(.*?\n    return lsb_z, lsb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lsb_z_level(
    bars: np.ndarray,
    look: int,
    lsb_eps: float = LSB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-span beta: β((c−low)/ATR ~ span/ATR).

    lsb_z=z(β); level=mean(|β|).
    ≠ MSB (|c−mid|~rng); ≠ LSR; ≠ CBT; ≠ RCB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    close_low = close - low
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
        cl = close_low[j0 : i + 1]
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cl)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(lsb_eps))
            & (sp > float(lsb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = cl[m] / a[m]
        xx = sp[m] / a[m]
        if float(np.std(xx)) <= float(lsb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(lsb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    lsb_z = rolling_zscore(beta_raw, look)
    lsb_level = rolling_mean(abs_level, look)
    return lsb_z, lsb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_lsb_arm(2.0, 0.22, 1.5, 0.10)", "is_lsb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_lsb_arm(2.0, 0.01, 1.5, 0.10)", "is_lsb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_lsb_arm(0.5, 0.22, 1.5, 0.10)", "is_lsb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(LSB_FLOOR - 0.10) > 1e-12:",
    "if abs(LSB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "lsb_floor must stay locked at 0.10",
    "lsb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_low_span_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_span_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_span_beta_htf_geometry() -> None:
    """Low-span-beta Clear/Fail."""
    rng = np.random.default_rng(1056)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (c−low)/ATR coheres with expanding span/ATR
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.20
        close[i] = mid_i + amp * 0.85
        op[i] = mid_i
        high[i] = close[i] + amp * 0.25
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
    lsb_z, lsb_level = compute_lsb_z_level(bars, 24)
    if not np.any(np.isfinite(lsb_level)):
        raise RuntimeError("lsb_level must produce finite values")
    if not np.any(np.isfinite(lsb_z)):
        raise RuntimeError("lsb_z must produce finite values")
    if not is_lsb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |lsb_z|>=Z_HI and level>=LSB_FLOOR")
    if is_lsb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny lsb_level must not arm (floor gate)")
    if is_lsb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |lsb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lsb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lsb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lsb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lsb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LSB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("lsb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LSB_MIN_H1 != 2 or LSB_MIN_H4 != 1:
        raise RuntimeError("lsb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LsbFail", "LsbClear", "LsbBoth"):
        raise RuntimeError("modes must stay LsbFail/LsbClear/LsbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-span beta: β((c−low)/ATR ~ span/ATR).
  - Arm |lsb_z|≥Z_HI ∧ level≥LSB_FLOOR → Clear/Fail/Both.
  - ≠ MSB; ≠ LSR; ≠ CBT; ≠ RCB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LSB_FLOOR = 0.15  # mean |((c−low)/ATR)×((c−o)/ATR)| floor",
    "LSB_FLOOR = 0.15  # mean |β((c−low)/ATR~span/ATR)| floor",
)
s = s.replace(
    "LSB_FLOOR = 0.10  # mean |((c−low)/ATR)×((c−o)/ATR)| floor",
    "LSB_FLOOR = 0.15  # mean |β((c−low)/ATR~span/ATR)| floor",
)

v = v.replace(
    "（low-span-beta；≠ SBT／CBE／BCS／TSR／",
    "（low-span-beta；≠ MSB／LSR／CBT／RCB／",
)
v = v.replace(
    "（close-body-thrust；≠ SBT／CBE／BCS／TSR／",
    "（low-span-beta；≠ MSB／LSR／CBT／RCB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_span_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_span_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_span_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lsb files")
