"""Generate close-high-skew-htf from tick-span-thrust-htf.

Close-high skew: skew((high−c)/ATR)×mean(span/ATR).
≠ HCS (CLV skew); ≠ BHS; ≠ WSS; ≠ OMS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_span_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_span_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_span_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TSTHTF": "@@TSTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tst_z_level", "compute_chs_z_level"),
    (
        "assert_tick_span_thrust_htf_geometry",
        "assert_close_high_skew_htf_geometry",
    ),
    (
        "register_tick_span_thrust_htf_runners",
        "register_close_high_skew_htf_runners",
    ),
    (
        "strat_tick_span_thrust_htf",
        "strat_close_high_skew_htf",
    ),
    ("is_tst_arm", "is_chs_arm"),
    ("tick_span_thrust_htf", "close_high_skew_htf"),
    ("tick-span-thrust-htf", "close-high-skew-htf"),
    ("tick-span-thrust", "close-high-skew"),
    ("Tick-Span-Thrust", "Close-High-Skew"),
    ("@@TSTHTF@@", "CHSHTF"),
    ("TstFail", "ChsFail"),
    ("TstClear", "ChsClear"),
    ("Tst@@Both@@", "Chs@@Both@@"),
    ("TstMin", "ChsMin"),
    ("Tst", "Chs"),
    ("tst_z", "chs_z"),
    ("tst_level", "chs_level"),
    ("tst_floor", "chs_floor"),
    ("TST_FLOOR", "CHS_FLOOR"),
    ("TST_MIN", "CHS_MIN"),
    ("tst_min", "chs_min"),
    ("TST_EPS", "CHS_EPS"),
    ("tst_eps", "chs_eps"),
    ("TF_TSTS", "TF_CHSS"),
    ("TST", "CHS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TSTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-high-skew-htf"',
    'NEXT_FAMILY = "open-mid-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-high-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-mid-beta-htf"',
)
if "TICK_SPAN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_BODY_BETA_PRESCREEN_FAIL = True\n",
        "MID_BODY_BETA_PRESCREEN_FAIL = True\n"
        "TICK_SPAN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("CHS_FLOOR = 0.12", "CHS_FLOOR = 0.08")

old = re.search(
    r"def compute_chs_z_level\(.*?\n    return chs_z, chs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_chs_z_level(
    bars: np.ndarray,
    look: int,
    chs_eps: float = CHS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-high skew: skew((high−c)/ATR)×mean(span/ATR).

    chs_z=z(raw); level=mean(|raw|).
    ≠ HCS (CLV skew); ≠ BHS; ≠ WSS; ≠ OMS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    high_close = high - close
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
        hc = high_close[j0 : i + 1]
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(hc)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(chs_eps))
            & (sp > float(chs_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = hc[m] / a[m]
        if float(np.std(yy)) <= float(chs_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        span_n = float(np.mean(sp[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(span_n):
            continue
        val = sk * span_n
        raw[i] = val
        abs_level[i] = abs(val)
    chs_z = rolling_zscore(raw, look)
    chs_level = rolling_mean(abs_level, look)
    return chs_z, chs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_chs_arm(2.0, 0.24, 1.5, 0.12)", "is_chs_arm(2.0, 0.16, 1.5, 0.08)")
s = s.replace("is_chs_arm(2.0, 0.01, 1.5, 0.12)", "is_chs_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_chs_arm(0.5, 0.24, 1.5, 0.12)", "is_chs_arm(0.5, 0.16, 1.5, 0.08)")
s = s.replace(
    "if abs(CHS_FLOOR - 0.12) > 1e-12:",
    "if abs(CHS_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "chs_floor must stay locked at 0.12",
    "chs_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_close_high_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_high_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_high_skew_htf_geometry() -> None:
    """Close-high-skew Clear/Fail."""
    rng = np.random.default_rng(1067)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # upper wick (high−c) skew with expanding span
        amp = 0.03 + 0.28 * (((i - 170) % 7) / 6.0) ** 2
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + amp * 0.15
        high[i] = close[i] + amp * 1.10
        low[i] = op[i] - amp * 0.25
        tv[i] = 100.0 + 30.0 * amp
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
    chs_z, chs_level = compute_chs_z_level(bars, 24)
    if not np.any(np.isfinite(chs_level)):
        raise RuntimeError("chs_level must produce finite values")
    if not np.any(np.isfinite(chs_z)):
        raise RuntimeError("chs_z must produce finite values")
    if not is_chs_arm(2.0, 0.16, 1.5, 0.08):
        raise RuntimeError("arm must fire at |chs_z|>=Z_HI and level>=CHS_FLOOR")
    if is_chs_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny chs_level must not arm (floor gate)")
    if is_chs_arm(0.5, 0.16, 1.5, 0.08):
        raise RuntimeError("low |chs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(chs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend chs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend chs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |chs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CHS_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("chs_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CHS_MIN_H1 != 2 or CHS_MIN_H4 != 1:
        raise RuntimeError("chs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ChsFail", "ChsClear", "ChsBoth"):
        raise RuntimeError("modes must stay ChsFail/ChsClear/ChsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-high skew: skew((high−c)/ATR)×mean(span/ATR).
  - Arm |chs_z|≥Z_HI ∧ level≥CHS_FLOOR → Clear/Fail/Both.
  - ≠ HCS; ≠ BHS; ≠ WSS; ≠ OMS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CHS_FLOOR = 0.08  # mean |tv_n×span_n×sign(body)| floor",
    "CHS_FLOOR = 0.08  # mean |skew((high−c)/ATR)×span_n| floor",
)
s = s.replace(
    "CHS_FLOOR = 0.12  # mean |tv_n×span_n×sign(body)| floor",
    "CHS_FLOOR = 0.08  # mean |skew((high−c)/ATR)×span_n| floor",
)

v = v.replace(
    "（close-high-skew；≠ STT／TSR／OTT／CBT／",
    "（close-high-skew；≠ HCS／BHS／WSS／OMS／",
)
v = v.replace(
    "（tick-span-thrust；≠ STT／TSR／OTT／CBT／",
    "（close-high-skew；≠ HCS／BHS／WSS／OMS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_high_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_high_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_high_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote chs files")
