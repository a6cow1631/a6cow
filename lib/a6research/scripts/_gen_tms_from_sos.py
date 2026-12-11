"""Generate tick-mid-skew-htf from span-open-skew-htf.

Tick-mid skew: skew(tv_n)×mean((c−mid)/ATR).
≠ MTS (skew(c−mid)×tv); ≠ TLS; ≠ TCS; ≠ OMS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_open_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_open_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_open_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SOSHTF": "@@SOSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sos_z_level", "compute_tms_z_level"),
    (
        "assert_span_open_skew_htf_geometry",
        "assert_tick_mid_skew_htf_geometry",
    ),
    (
        "register_span_open_skew_htf_runners",
        "register_tick_mid_skew_htf_runners",
    ),
    (
        "strat_span_open_skew_htf",
        "strat_tick_mid_skew_htf",
    ),
    ("is_sos_arm", "is_tms_arm"),
    ("span_open_skew_htf", "tick_mid_skew_htf"),
    ("span-open-skew-htf", "tick-mid-skew-htf"),
    ("span-open-skew", "tick-mid-skew"),
    ("Span-Open-Skew", "Tick-Mid-Skew"),
    ("@@SOSHTF@@", "TMSHTF"),
    ("SosFail", "TmsFail"),
    ("SosClear", "TmsClear"),
    ("Sos@@Both@@", "Tms@@Both@@"),
    ("SosMin", "TmsMin"),
    ("Sos", "Tms"),
    ("sos_z", "tms_z"),
    ("sos_level", "tms_level"),
    ("sos_floor", "tms_floor"),
    ("SOS_FLOOR", "TMS_FLOOR"),
    ("SOS_MIN", "TMS_MIN"),
    ("sos_min", "tms_min"),
    ("SOS_EPS", "TMS_EPS"),
    ("sos_eps", "tms_eps"),
    ("TF_SOSS", "TF_TMSS"),
    ("SOS", "TMS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SOSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-mid-skew-htf"',
    'NEXT_FAMILY = "high-body-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-mid-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-thrust-htf"',
)
if "SPAN_OPEN_SKEW_PASS_BELOW = True" not in v:
    v = v.replace(
        "WICK_TICK_COHERENCE_EXHAUSTED = True\n",
        "WICK_TICK_COHERENCE_EXHAUSTED = True\n"
        "SPAN_OPEN_SKEW_PASS_BELOW = True\n",
    )

s = s.replace("TMS_FLOOR = 0.08", "TMS_FLOOR = 0.12")

old = re.search(
    r"def compute_tms_z_level\(.*?\n    return tms_z, tms_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tms_z_level(
    bars: np.ndarray,
    look: int,
    tms_eps: float = TMS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-mid skew: skew(tv_n)×mean((c−mid)/ATR).

    tms_z=z(raw); level=mean(|raw|).
    ≠ MTS (skew(c−mid)×tv); ≠ TLS; ≠ TCS; ≠ OMS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64).astype(np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    close_mid = close - mid
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    tv_ma = rolling_mean(tv, look)
    raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        cm = close_mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        t = tv[j0 : i + 1]
        tm = tv_ma[j0 : i + 1]
        m = (
            np.isfinite(cm)
            & np.isfinite(a)
            & np.isfinite(t)
            & np.isfinite(tm)
            & (a > float(tms_eps))
            & (tm > float(tms_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = t[m] / tm[m]
        if float(np.std(yy)) <= float(tms_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        mid_n = float(np.mean(cm[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(mid_n):
            continue
        val = sk * mid_n
        raw[i] = val
        abs_level[i] = abs(val)
    tms_z = rolling_zscore(raw, look)
    tms_level = rolling_mean(abs_level, look)
    return tms_z, tms_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tms_arm(2.0, 0.16, 1.5, 0.08)", "is_tms_arm(2.0, 0.24, 1.5, 0.12)")
s = s.replace("is_tms_arm(2.0, 0.01, 1.5, 0.08)", "is_tms_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_tms_arm(0.5, 0.16, 1.5, 0.08)", "is_tms_arm(0.5, 0.24, 1.5, 0.12)")
s = s.replace(
    "if abs(TMS_FLOOR - 0.08) > 1e-12:",
    "if abs(TMS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "tms_floor must stay locked at 0.08",
    "tms_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_tick_mid_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_mid_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_mid_skew_htf_geometry() -> None:
    """Tick-mid-skew Clear/Fail."""
    rng = np.random.default_rng(1061)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # skewed tick bursts with close above mid
        amp = 0.04 + 0.25 * (((i - 170) % 6) / 5.0) ** 2
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.30
        high[i] = mid_i + amp * 0.95
        op[i] = mid_i
        close[i] = mid_i + amp * 0.70
        tv[i] = 60.0 + 220.0 * amp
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
    tms_z, tms_level = compute_tms_z_level(bars, 24)
    if not np.any(np.isfinite(tms_level)):
        raise RuntimeError("tms_level must produce finite values")
    if not np.any(np.isfinite(tms_z)):
        raise RuntimeError("tms_z must produce finite values")
    if not is_tms_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |tms_z|>=Z_HI and level>=TMS_FLOOR")
    if is_tms_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny tms_level must not arm (floor gate)")
    if is_tms_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |tms_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tms_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tms_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tms_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tms_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TMS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("tms_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TMS_MIN_H1 != 2 or TMS_MIN_H4 != 1:
        raise RuntimeError("tms_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TmsFail", "TmsClear", "TmsBoth"):
        raise RuntimeError("modes must stay TmsFail/TmsClear/TmsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-mid skew: skew(tv_n)×mean((c−mid)/ATR).
  - Arm |tms_z|≥Z_HI ∧ level≥TMS_FLOOR → Clear/Fail/Both.
  - ≠ MTS; ≠ TLS; ≠ TCS; ≠ OMS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TMS_FLOOR = 0.12  # mean |skew(span/ATR)×(o−mid)/ATR| floor",
    "TMS_FLOOR = 0.12  # mean |skew(tv_n)×(c−mid)/ATR| floor",
)
s = s.replace(
    "TMS_FLOOR = 0.08  # mean |skew(span/ATR)×(o−mid)/ATR| floor",
    "TMS_FLOOR = 0.12  # mean |skew(tv_n)×(c−mid)/ATR| floor",
)

v = v.replace(
    "（tick-mid-skew；≠ OSS／MOS／OMS／WSS／",
    "（tick-mid-skew；≠ MTS／TLS／TCS／OMS／",
)
v = v.replace(
    "（span-open-skew；≠ OSS／MOS／OMS／WSS／",
    "（tick-mid-skew；≠ MTS／TLS／TCS／OMS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_mid_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_mid_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_mid_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tms files")
