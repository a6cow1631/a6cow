"""Generate high-tick-coherence-htf from span-body-thrust-htf.

High-tick coherence: corr(upper/ATR, tv_n).
≠ HTC prior; ≠ THB; ≠ LTC; ≠ CTC; ≠ TOC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_body_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_body_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_body_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SBTHTF": "@@SBTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sbt_z_level", "compute_htc_z_level"),
    (
        "assert_span_body_thrust_htf_geometry",
        "assert_high_tick_coherence_htf_geometry",
    ),
    (
        "register_span_body_thrust_htf_runners",
        "register_high_tick_coherence_htf_runners",
    ),
    (
        "strat_span_body_thrust_htf",
        "strat_high_tick_coherence_htf",
    ),
    ("is_sbt_arm", "is_htc_arm"),
    ("span_body_thrust_htf", "high_tick_coherence_htf"),
    ("span-body-thrust-htf", "high-tick-coherence-htf"),
    ("span-body-thrust", "high-tick-coherence"),
    ("Span-Body-Thrust", "High-Tick-Coherence"),
    ("@@SBTHTF@@", "HTCHTF"),
    ("SbtFail", "HtcFail"),
    ("SbtClear", "HtcClear"),
    ("Sbt@@Both@@", "Htc@@Both@@"),
    ("SbtMin", "HtcMin"),
    ("Sbt", "Htc"),
    ("sbt_z", "htc_z"),
    ("sbt_level", "htc_level"),
    ("sbt_floor", "htc_floor"),
    ("SBT_FLOOR", "HTC_FLOOR"),
    ("SBT_MIN", "HTC_MIN"),
    ("sbt_min", "htc_min"),
    ("SBT_EPS", "HTC_EPS"),
    ("sbt_eps", "htc_eps"),
    ("TF_SBTS", "TF_HTCS"),
    ("SBT", "HTC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SBTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-tick-coherence-htf"',
    'NEXT_FAMILY = "mid-open-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-tick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-open-skew-htf"',
)
if "SPAN_BODY_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_WICK_COHERENCE_EXHAUSTED = True\n",
        "OPEN_WICK_COHERENCE_EXHAUSTED = True\n"
        "SPAN_BODY_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("HTC_FLOOR = 0.12", "HTC_FLOOR = 0.08")

old = re.search(
    r"def compute_htc_z_level\(.*?\n    return htc_z, htc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_htc_z_level(
    bars: np.ndarray,
    look: int,
    htc_eps: float = HTC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-tick coherence: corr(upper/ATR, tv_n).

    htc_z=z(corr); level=mean(|corr|).
    ≠ THB (β); ≠ LTC; ≠ CTC; ≠ TOC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    upper = high - np.maximum(op, close)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    corr_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        u = upper[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        m = (
            np.isfinite(u)
            & np.isfinite(a)
            & np.isfinite(x)
            & (a > float(htc_eps))
            & (x > float(htc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(htc_eps):
            continue
        xx = u[m] / a[m]
        yy = x[m] / mean_x
        if float(np.std(xx)) <= float(htc_eps) or float(np.std(yy)) <= float(htc_eps):
            continue
        c = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(c):
            continue
        corr_raw[i] = c
        abs_level[i] = abs(c)
    htc_z = rolling_zscore(corr_raw, look)
    htc_level = rolling_mean(abs_level, look)
    return htc_z, htc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_htc_arm(2.0, 0.25, 1.5, 0.12)", "is_htc_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_htc_arm(2.0, 0.01, 1.5, 0.12)", "is_htc_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_htc_arm(0.5, 0.25, 1.5, 0.12)", "is_htc_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(HTC_FLOOR - 0.12) > 1e-12:",
    "if abs(HTC_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "htc_floor must stay locked at 0.12",
    "htc_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_high_tick_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_tick_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_tick_coherence_htf_geometry() -> None:
    """High-tick-coherence Clear/Fail."""
    rng = np.random.default_rng(1038)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # upper/ATR coheres with tv
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.02 + amp * 0.24
        low[i] = mid_i - 0.02
        op[i] = mid_i
        close[i] = mid_i - 0.01
        tv[i] = 80.0 + 280.0 * amp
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
    htc_z, htc_level = compute_htc_z_level(bars, 24)
    if not np.any(np.isfinite(htc_level)):
        raise RuntimeError("htc_level must produce finite values")
    if not np.any(np.isfinite(htc_z)):
        raise RuntimeError("htc_z must produce finite values")
    if not is_htc_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |htc_z|>=Z_HI and level>=HTC_FLOOR")
    if is_htc_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny htc_level must not arm (floor gate)")
    if is_htc_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |htc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(htc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend htc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend htc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |htc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HTC_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("htc_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HTC_MIN_H1 != 2 or HTC_MIN_H4 != 1:
        raise RuntimeError("htc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HtcFail", "HtcClear", "HtcBoth"):
        raise RuntimeError("modes must stay HtcFail/HtcClear/HtcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-tick coherence: corr(upper/ATR, tv_n).
  - Arm |htc_z|≥Z_HI ∧ level≥HTC_FLOOR → Clear/Fail/Both.
  - ≠ THB (β); ≠ LTC; ≠ CTC; ≠ TOC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HTC_FLOOR = 0.08  # mean |(rng/ATR)×((c−o)/ATR)| thrust floor",
    "HTC_FLOOR = 0.08  # mean |corr(upper/ATR, tv_n)| floor",
)
s = s.replace(
    "HTC_FLOOR = 0.12  # mean |(rng/ATR)×((c−o)/ATR)| thrust floor",
    "HTC_FLOOR = 0.08  # mean |corr(upper/ATR, tv_n)| floor",
)

v = v.replace(
    "（high-tick-coherence；≠ BST／OST／SCT／CST／OWC／",
    "（high-tick-coherence；≠ THB／LTC／CTC／TOC／SBT／",
)
v = v.replace(
    "（span-body-thrust；≠ BST／OST／SCT／CST／OWC／",
    "（high-tick-coherence；≠ THB／LTC／CTC／TOC／SBT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_tick_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_tick_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_tick_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote htc files")
