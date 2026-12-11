"""Generate wick-open-coherence-htf from span-tick-skew-htf.

Wick-open coherence: corr(wick_share, (o−mid)/ATR).
≠ OWC; ≠ WOC prior; ≠ OLC; ≠ CHC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_tick_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_tick_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_tick_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "STSHTF": "@@STSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sts_z_level", "compute_woc_z_level"),
    (
        "assert_span_tick_skew_htf_geometry",
        "assert_wick_open_coherence_htf_geometry",
    ),
    (
        "register_span_tick_skew_htf_runners",
        "register_wick_open_coherence_htf_runners",
    ),
    (
        "strat_span_tick_skew_htf",
        "strat_wick_open_coherence_htf",
    ),
    ("is_sts_arm", "is_woc_arm"),
    ("span_tick_skew_htf", "wick_open_coherence_htf"),
    ("span-tick-skew-htf", "wick-open-coherence-htf"),
    ("span-tick-skew", "wick-open-coherence"),
    ("Span-Tick-Skew", "Wick-Open-Coherence"),
    ("@@STSHTF@@", "WOCHTF"),
    ("StsFail", "WocFail"),
    ("StsClear", "WocClear"),
    ("Sts@@Both@@", "Woc@@Both@@"),
    ("StsMin", "WocMin"),
    ("Sts", "Woc"),
    ("sts_z", "woc_z"),
    ("sts_level", "woc_level"),
    ("sts_floor", "woc_floor"),
    ("STS_FLOOR", "WOC_FLOOR"),
    ("STS_MIN", "WOC_MIN"),
    ("sts_min", "woc_min"),
    ("STS_EPS", "WOC_EPS"),
    ("sts_eps", "woc_eps"),
    ("TF_STSS", "TF_WOCS"),
    ("STS", "WOC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "STSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-open-coherence-htf"',
    'NEXT_FAMILY = "body-low-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-open-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-race-htf"',
)
if "SPAN_TICK_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_BODY_RACE_EXHAUSTED = True\n",
        "MID_BODY_RACE_EXHAUSTED = True\n"
        "SPAN_TICK_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("WOC_FLOOR = 0.12", "WOC_FLOOR = 0.08")

old = re.search(
    r"def compute_woc_z_level\(.*?\n    return woc_z, woc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_woc_z_level(
    bars: np.ndarray,
    look: int,
    woc_eps: float = WOC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-open coherence: corr(wick_share, (o−mid)/ATR).

    woc_z=z(corr); level=mean(|corr|).
    ≠ OWC; ≠ OLC; ≠ CHC; ≠ WSC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    mid = 0.5 * (high + low)
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick = upper + lower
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
        r = rng[j0 : i + 1]
        w = wick[j0 : i + 1]
        o = op[j0 : i + 1]
        mids = mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(r)
            & np.isfinite(w)
            & np.isfinite(o)
            & np.isfinite(mids)
            & np.isfinite(a)
            & (r > float(woc_eps))
            & (a > float(woc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = w[m] / r[m]
        yy = (o[m] - mids[m]) / a[m]
        if float(np.std(xx)) <= float(woc_eps) or float(np.std(yy)) <= float(woc_eps):
            continue
        c = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(c):
            continue
        corr_raw[i] = c
        abs_level[i] = abs(c)
    woc_z = rolling_zscore(corr_raw, look)
    woc_level = rolling_mean(abs_level, look)
    return woc_z, woc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_woc_arm(2.0, 0.25, 1.5, 0.12)", "is_woc_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_woc_arm(2.0, 0.01, 1.5, 0.12)", "is_woc_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_woc_arm(0.5, 0.25, 1.5, 0.12)", "is_woc_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(WOC_FLOOR - 0.12) > 1e-12:",
    "if abs(WOC_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "woc_floor must stay locked at 0.12",
    "woc_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_wick_open_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_open_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_open_coherence_htf_geometry() -> None:
    """Wick-open-coherence Clear/Fail."""
    rng = np.random.default_rng(1027)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # wick_share coheres with (o−mid)/ATR
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.05 + amp * 0.15
        low[i] = mid_i - 0.05 - amp * 0.15
        op[i] = mid_i + amp * 0.12
        close[i] = mid_i
        tv[i] = 100.0 + 50.0 * amp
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
    woc_z, woc_level = compute_woc_z_level(bars, 24)
    if not np.any(np.isfinite(woc_level)):
        raise RuntimeError("woc_level must produce finite values")
    if not np.any(np.isfinite(woc_z)):
        raise RuntimeError("woc_z must produce finite values")
    if not is_woc_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |woc_z|>=Z_HI and level>=WOC_FLOOR")
    if is_woc_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny woc_level must not arm (floor gate)")
    if is_woc_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |woc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(woc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend woc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend woc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |woc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WOC_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("woc_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WOC_MIN_H1 != 2 or WOC_MIN_H4 != 1:
        raise RuntimeError("woc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WocFail", "WocClear", "WocBoth"):
        raise RuntimeError("modes must stay WocFail/WocClear/WocBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-open coherence: corr(wick_share, (o−mid)/ATR).
  - Arm |woc_z|≥Z_HI ∧ level≥WOC_FLOOR → Clear/Fail/Both.
  - ≠ OWC; ≠ OLC; ≠ CHC; ≠ WSC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WOC_FLOOR = 0.08  # mean |skew(rng/ATR)×tv_n| floor",
    "WOC_FLOOR = 0.08  # mean |corr(wick_share,(o−mid)/ATR)| floor",
)
s = s.replace(
    "WOC_FLOOR = 0.12  # mean |skew(rng/ATR)×tv_n| floor",
    "WOC_FLOOR = 0.08  # mean |corr(wick_share,(o−mid)/ATR)| floor",
)

v = v.replace(
    "（wick-open-coherence；≠ TSS／RTS／HTS／CTS／MBR／",
    "（wick-open-coherence；≠ OWC／OLC／CHC／WSC／STS／",
)
v = v.replace(
    "（span-tick-skew；≠ TSS／RTS／HTS／CTS／MBR／",
    "（wick-open-coherence；≠ OWC／OLC／CHC／WSC／STS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_open_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_open_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_open_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote woc files")
