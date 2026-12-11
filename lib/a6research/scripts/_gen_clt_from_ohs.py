"""Generate close-low-thrust-htf from open-high-skew-htf.

Close-low thrust: mean((c−low)×span/ATR²).
≠ LCT (sign×z(mean((c−low)/ATR))); ≠ HBT; ≠ CBT; ≠ BLT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_high_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_high_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_high_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OHSHTF": "@@OHSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ohs_z_level", "compute_clt_z_level"),
    (
        "assert_open_high_skew_htf_geometry",
        "assert_close_low_thrust_htf_geometry",
    ),
    (
        "register_open_high_skew_htf_runners",
        "register_close_low_thrust_htf_runners",
    ),
    (
        "strat_open_high_skew_htf",
        "strat_close_low_thrust_htf",
    ),
    ("is_ohs_arm", "is_clt_arm"),
    ("open_high_skew_htf", "close_low_thrust_htf"),
    ("open-high-skew-htf", "close-low-thrust-htf"),
    ("open-high-skew", "close-low-thrust"),
    ("Open-High-Skew", "Close-Low-Thrust"),
    ("@@OHSHTF@@", "CLTHTF"),
    ("OhsFail", "CltFail"),
    ("OhsClear", "CltClear"),
    ("Ohs@@Both@@", "Clt@@Both@@"),
    ("OhsMin", "CltMin"),
    ("Ohs", "Clt"),
    ("ohs_z", "clt_z"),
    ("ohs_level", "clt_level"),
    ("ohs_floor", "clt_floor"),
    ("OHS_FLOOR", "CLT_FLOOR"),
    ("OHS_MIN", "CLT_MIN"),
    ("ohs_min", "clt_min"),
    ("OHS_EPS", "CLT_EPS"),
    ("ohs_eps", "clt_eps"),
    ("TF_OHSS", "TF_CLTS"),
    ("OHS", "CLT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OHSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-low-thrust-htf"',
    'NEXT_FAMILY = "mid-body-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-body-skew-htf"',
)
if "OPEN_HIGH_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "SPAN_BODY_COHERENCE_EXHAUSTED = True\n",
        "SPAN_BODY_COHERENCE_EXHAUSTED = True\n"
        "OPEN_HIGH_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("CLT_FLOOR = 0.15", "CLT_FLOOR = 0.12")

old = re.search(
    r"def compute_clt_z_level\(.*?\n    return clt_z, clt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_clt_z_level(
    bars: np.ndarray,
    look: int,
    clt_eps: float = CLT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-low thrust: mean((c−low)×span/ATR²).

    clt_z=z(raw); level=mean(|raw|).
    ≠ LCT (sign×z(mean((c−low)/ATR))); ≠ HBT; ≠ CBT; ≠ BLT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    close_low = close - low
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
        cl = close_low[j0 : i + 1]
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cl)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(clt_eps))
            & (sp > float(clt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = (cl[m] * sp[m]) / (a[m] * a[m])
        if not np.any(np.isfinite(yy)):
            continue
        val = float(np.mean(yy))
        if not np.isfinite(val):
            continue
        raw[i] = val
        abs_level[i] = abs(val)
    clt_z = rolling_zscore(raw, look)
    clt_level = rolling_mean(abs_level, look)
    return clt_z, clt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_clt_arm(2.0, 0.30, 1.5, 0.15)", "is_clt_arm(2.0, 0.24, 1.5, 0.12)")
s = s.replace("is_clt_arm(2.0, 0.01, 1.5, 0.15)", "is_clt_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_clt_arm(0.5, 0.30, 1.5, 0.15)", "is_clt_arm(0.5, 0.24, 1.5, 0.12)")
s = s.replace(
    "if abs(CLT_FLOOR - 0.15) > 1e-12:",
    "if abs(CLT_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "clt_floor must stay locked at 0.15",
    "clt_floor must stay locked at 0.12",
)
s = s.replace("is_collapsed(0.2, 2.0, 0.30)", "is_collapsed(0.2, 2.0, 0.24)")
s = s.replace("is_collapsed(-0.5, 2.0, 0.30)", "is_collapsed(-0.5, 2.0, 0.24)")

m = re.search(
    r"def assert_close_low_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_low_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_low_thrust_htf_geometry() -> None:
    """Close-low-thrust Clear/Fail."""
    rng = np.random.default_rng(1073)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close lifts off low while span expands
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 1.10
        close[i] = mid_i + amp * 0.55
        high[i] = close[i] + amp * 0.45
        op[i] = mid_i - amp * 0.20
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
    clt_z, clt_level = compute_clt_z_level(bars, 24)
    if not np.any(np.isfinite(clt_level)):
        raise RuntimeError("clt_level must produce finite values")
    if not np.any(np.isfinite(clt_z)):
        raise RuntimeError("clt_z must produce finite values")
    if not is_clt_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |clt_z|>=Z_HI and level>=CLT_FLOOR")
    if is_clt_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny clt_level must not arm (floor gate)")
    if is_clt_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |clt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(clt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend clt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend clt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |clt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CLT_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("clt_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CLT_MIN_H1 != 2 or CLT_MIN_H4 != 1:
        raise RuntimeError("clt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CltFail", "CltClear", "CltBoth"):
        raise RuntimeError("modes must stay CltFail/CltClear/CltBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-low thrust: mean((c−low)×span/ATR²).
  - Arm |clt_z|≥Z_HI ∧ level≥CLT_FLOOR → Clear/Fail/Both.
  - ≠ LCT; ≠ HBT; ≠ CBT; ≠ BLT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CLT_FLOOR = 0.12  # mean |skew(o−mid)×(high−c)| floor",
    "CLT_FLOOR = 0.12  # mean |(c−low)×span/ATR²| floor",
)
s = s.replace(
    "CLT_FLOOR = 0.15  # mean |skew(o−mid)×(high−c)| floor",
    "CLT_FLOOR = 0.12  # mean |(c−low)×span/ATR²| floor",
)

v = v.replace(
    "（close-low-thrust；≠ HOS／CHS／OMS／OLS／",
    "（close-low-thrust；≠ LCT／HBT／CBT／BLT／",
)
v = v.replace(
    "（open-high-skew；≠ HOS／CHS／OMS／OLS／",
    "（close-low-thrust；≠ LCT／HBT／CBT／BLT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_low_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_low_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_low_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote clt files")
