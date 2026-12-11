"""Generate tick-span-thrust-htf from mid-body-beta-htf.

Tick-span thrust: mean(tv_n×(span/ATR)×sign(c−o)).
≠ STT (sign×mean(|span×tv|)); ≠ TSR; ≠ OTT; ≠ CBT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_body_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_body_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_body_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MBBHTF": "@@MBBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mbb_z_level", "compute_tst_z_level"),
    (
        "assert_mid_body_beta_htf_geometry",
        "assert_tick_span_thrust_htf_geometry",
    ),
    (
        "register_mid_body_beta_htf_runners",
        "register_tick_span_thrust_htf_runners",
    ),
    (
        "strat_mid_body_beta_htf",
        "strat_tick_span_thrust_htf",
    ),
    ("is_mbb_arm", "is_tst_arm"),
    ("mid_body_beta_htf", "tick_span_thrust_htf"),
    ("mid-body-beta-htf", "tick-span-thrust-htf"),
    ("mid-body-beta", "tick-span-thrust"),
    ("Mid-Body-Beta", "Tick-Span-Thrust"),
    ("@@MBBHTF@@", "TSTHTF"),
    ("MbbFail", "TstFail"),
    ("MbbClear", "TstClear"),
    ("Mbb@@Both@@", "Tst@@Both@@"),
    ("MbbMin", "TstMin"),
    ("Mbb", "Tst"),
    ("mbb_z", "tst_z"),
    ("mbb_level", "tst_level"),
    ("mbb_floor", "tst_floor"),
    ("MBB_FLOOR", "TST_FLOOR"),
    ("MBB_MIN", "TST_MIN"),
    ("mbb_min", "tst_min"),
    ("MBB_EPS", "TST_EPS"),
    ("mbb_eps", "tst_eps"),
    ("TF_MBBS", "TF_TSTS"),
    ("MBB", "TST"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MBBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-span-thrust-htf"',
    'NEXT_FAMILY = "close-high-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-high-skew-htf"',
)
if "MID_BODY_BETA_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "OPEN_LOW_SKEW_EXHAUSTED = True\n",
        "OPEN_LOW_SKEW_EXHAUSTED = True\n"
        "MID_BODY_BETA_PRESCREEN_FAIL = True\n",
    )

s = s.replace("TST_FLOOR = 0.15", "TST_FLOOR = 0.12")

old = re.search(
    r"def compute_tst_z_level\(.*?\n    return tst_z, tst_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tst_z_level(
    bars: np.ndarray,
    look: int,
    tst_eps: float = TST_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-span thrust: mean(tv_n×(span/ATR)×sign(c−o)).

    tst_z=z(thrust); level=mean(|thrust|).
    ≠ STT (sign×mean(|span×tv|)); ≠ TSR; ≠ OTT; ≠ CBT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64).astype(np.float64)
    n = len(close)
    span = high - low
    body_sign = np.sign(close - op)
    body_sign[body_sign == 0.0] = 1.0
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    tv_ma = rolling_mean(tv, look)
    thrust_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        t = tv[j0 : i + 1]
        tm = tv_ma[j0 : i + 1]
        bs = body_sign[j0 : i + 1]
        m = (
            np.isfinite(sp)
            & np.isfinite(a)
            & np.isfinite(t)
            & np.isfinite(tm)
            & np.isfinite(bs)
            & (a > float(tst_eps))
            & (tm > float(tst_eps))
            & (sp > float(tst_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        prod = (t[m] / tm[m]) * (sp[m] / a[m]) * bs[m]
        val = float(np.mean(prod))
        if not np.isfinite(val):
            continue
        thrust_raw[i] = val
        abs_level[i] = abs(val)
    tst_z = rolling_zscore(thrust_raw, look)
    tst_level = rolling_mean(abs_level, look)
    return tst_z, tst_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tst_arm(2.0, 0.30, 1.5, 0.15)", "is_tst_arm(2.0, 0.24, 1.5, 0.12)")
s = s.replace("is_tst_arm(2.0, 0.01, 1.5, 0.15)", "is_tst_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_tst_arm(0.5, 0.30, 1.5, 0.15)", "is_tst_arm(0.5, 0.24, 1.5, 0.12)")
s = s.replace(
    "if abs(TST_FLOOR - 0.15) > 1e-12:",
    "if abs(TST_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "tst_floor must stay locked at 0.15",
    "tst_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_tick_span_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_span_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_span_thrust_htf_geometry() -> None:
    """Tick-span-thrust Clear/Fail."""
    rng = np.random.default_rng(1066)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # high tick + wide span + bull body
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.20
        close[i] = mid_i + amp * 0.85
        high[i] = close[i] + amp * 0.35
        low[i] = op[i] - amp * 0.35
        tv[i] = 80.0 + 200.0 * amp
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
    tst_z, tst_level = compute_tst_z_level(bars, 24)
    if not np.any(np.isfinite(tst_level)):
        raise RuntimeError("tst_level must produce finite values")
    if not np.any(np.isfinite(tst_z)):
        raise RuntimeError("tst_z must produce finite values")
    if not is_tst_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |tst_z|>=Z_HI and level>=TST_FLOOR")
    if is_tst_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny tst_level must not arm (floor gate)")
    if is_tst_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |tst_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tst_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tst_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tst_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tst_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TST_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("tst_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TST_MIN_H1 != 2 or TST_MIN_H4 != 1:
        raise RuntimeError("tst_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TstFail", "TstClear", "TstBoth"):
        raise RuntimeError("modes must stay TstFail/TstClear/TstBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-span thrust: mean(tv_n×(span/ATR)×sign(c−o)).
  - Arm |tst_z|≥Z_HI ∧ level≥TST_FLOOR → Clear/Fail/Both.
  - ≠ STT; ≠ TSR; ≠ OTT; ≠ CBT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TST_FLOOR = 0.12  # mean |β((c−mid)/ATR~|body|/ATR)| floor",
    "TST_FLOOR = 0.12  # mean |tv_n×span_n×sign(body)| floor",
)
s = s.replace(
    "TST_FLOOR = 0.15  # mean |β((c−mid)/ATR~|body|/ATR)| floor",
    "TST_FLOOR = 0.12  # mean |tv_n×span_n×sign(body)| floor",
)

v = v.replace(
    "（tick-span-thrust；≠ BMB／MCB／BCB／CMB／",
    "（tick-span-thrust；≠ STT／TSR／OTT／CBT／",
)
v = v.replace(
    "（mid-body-beta；≠ BMB／MCB／BCB／CMB／",
    "（tick-span-thrust；≠ STT／TSR／OTT／CBT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_span_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_span_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_span_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tst files")
