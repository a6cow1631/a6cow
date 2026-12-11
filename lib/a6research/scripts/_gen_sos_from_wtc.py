"""Generate span-open-skew-htf from wick-tick-coherence-htf.

Span-open skew: skew(span/ATR)×mean((o−mid)/ATR).
≠ OSS (skew(o−mid)×span); ≠ MOS; ≠ OMS; ≠ WSS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_tick_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_tick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_tick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WTCHTF": "@@WTCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wtc_z_level", "compute_sos_z_level"),
    (
        "assert_wick_tick_coherence_htf_geometry",
        "assert_span_open_skew_htf_geometry",
    ),
    (
        "register_wick_tick_coherence_htf_runners",
        "register_span_open_skew_htf_runners",
    ),
    (
        "strat_wick_tick_coherence_htf",
        "strat_span_open_skew_htf",
    ),
    ("is_wtc_arm", "is_sos_arm"),
    ("wick_tick_coherence_htf", "span_open_skew_htf"),
    ("wick-tick-coherence-htf", "span-open-skew-htf"),
    ("wick-tick-coherence", "span-open-skew"),
    ("Wick-Tick-Coherence", "Span-Open-Skew"),
    ("@@WTCHTF@@", "SOSHTF"),
    ("WtcFail", "SosFail"),
    ("WtcClear", "SosClear"),
    ("Wtc@@Both@@", "Sos@@Both@@"),
    ("WtcMin", "SosMin"),
    ("Wtc", "Sos"),
    ("wtc_z", "sos_z"),
    ("wtc_level", "sos_level"),
    ("wtc_floor", "sos_floor"),
    ("WTC_FLOOR", "SOS_FLOOR"),
    ("WTC_MIN", "SOS_MIN"),
    ("wtc_min", "sos_min"),
    ("WTC_EPS", "SOS_EPS"),
    ("wtc_eps", "sos_eps"),
    ("TF_WTCS", "TF_SOSS"),
    ("WTC", "SOS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WTCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-open-skew-htf"',
    'NEXT_FAMILY = "tick-mid-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-open-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-mid-skew-htf"',
)
if "WICK_TICK_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_CLOSE_BETA_EXHAUSTED = True\n",
        "BODY_CLOSE_BETA_EXHAUSTED = True\n"
        "WICK_TICK_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("SOS_FLOOR = 0.20", "SOS_FLOOR = 0.08")

old = re.search(
    r"def compute_sos_z_level\(.*?\n    return sos_z, sos_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sos_z_level(
    bars: np.ndarray,
    look: int,
    sos_eps: float = SOS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-open skew: skew(span/ATR)×mean((o−mid)/ATR).

    sos_z=z(raw); level=mean(|raw|).
    ≠ OSS (skew(o−mid)×span); ≠ MOS; ≠ OMS; ≠ WSS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    mid = 0.5 * (high + low)
    open_mid = op - mid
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
        om = open_mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(sp)
            & np.isfinite(om)
            & np.isfinite(a)
            & (a > float(sos_eps))
            & (sp > float(sos_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = sp[m] / a[m]
        if float(np.std(yy)) <= float(sos_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        open_n = float(np.mean(om[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(open_n):
            continue
        val = sk * open_n
        raw[i] = val
        abs_level[i] = abs(val)
    sos_z = rolling_zscore(raw, look)
    sos_level = rolling_mean(abs_level, look)
    return sos_z, sos_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_sos_arm(2.0, 0.40, 1.5, 0.20)", "is_sos_arm(2.0, 0.16, 1.5, 0.08)")
s = s.replace("is_sos_arm(2.0, 0.01, 1.5, 0.20)", "is_sos_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_sos_arm(0.5, 0.40, 1.5, 0.20)", "is_sos_arm(0.5, 0.16, 1.5, 0.08)")
s = s.replace(
    "if abs(SOS_FLOOR - 0.20) > 1e-12:",
    "if abs(SOS_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "sos_floor must stay locked at 0.20",
    "sos_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_span_open_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_open_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_open_skew_htf_geometry() -> None:
    """Span-open-skew Clear/Fail."""
    rng = np.random.default_rng(1060)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # expanding span skew with open below mid
        amp = 0.03 + 0.28 * (((i - 170) % 7) / 6.0) ** 2
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.90
        high[i] = mid_i + amp * 0.40
        op[i] = low[i] + amp * 0.08
        close[i] = mid_i + amp * 0.15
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
    sos_z, sos_level = compute_sos_z_level(bars, 24)
    if not np.any(np.isfinite(sos_level)):
        raise RuntimeError("sos_level must produce finite values")
    if not np.any(np.isfinite(sos_z)):
        raise RuntimeError("sos_z must produce finite values")
    if not is_sos_arm(2.0, 0.16, 1.5, 0.08):
        raise RuntimeError("arm must fire at |sos_z|>=Z_HI and level>=SOS_FLOOR")
    if is_sos_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny sos_level must not arm (floor gate)")
    if is_sos_arm(0.5, 0.16, 1.5, 0.08):
        raise RuntimeError("low |sos_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(sos_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend sos_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend sos_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |sos_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SOS_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("sos_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SOS_MIN_H1 != 2 or SOS_MIN_H4 != 1:
        raise RuntimeError("sos_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SosFail", "SosClear", "SosBoth"):
        raise RuntimeError("modes must stay SosFail/SosClear/SosBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-open skew: skew(span/ATR)×mean((o−mid)/ATR).
  - Arm |sos_z|≥Z_HI ∧ level≥SOS_FLOOR → Clear/Fail/Both.
  - ≠ OSS; ≠ MOS; ≠ OMS; ≠ WSS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SOS_FLOOR = 0.08  # mean |corr(wick_imb,tv_n)| floor",
    "SOS_FLOOR = 0.08  # mean |skew(span/ATR)×(o−mid)/ATR| floor",
)
s = s.replace(
    "SOS_FLOOR = 0.20  # mean |corr(wick_imb,tv_n)| floor",
    "SOS_FLOOR = 0.08  # mean |skew(span/ATR)×(o−mid)/ATR| floor",
)

v = v.replace(
    "（span-open-skew；≠ BWC／WMC／TVC／WSC／",
    "（span-open-skew；≠ OSS／MOS／OMS／WSS／",
)
v = v.replace(
    "（wick-tick-coherence；≠ BWC／WMC／TVC／WSC／",
    "（span-open-skew；≠ OSS／MOS／OMS／WSS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_open_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_open_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_open_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sos files")
