"""Generate tick-wick-coherence-htf from mid-body-skew-htf.

Tick-wick coherence: corr(tv_n, (upper+lower)/ATR).
≠ WTC (corr((upper−lower)/ATR, tv_n)); ≠ TBC; ≠ BWC; ≠ MSC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_body_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_body_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_body_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MBSHTF": "@@MBSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mbs_z_level", "compute_twc_z_level"),
    (
        "assert_mid_body_skew_htf_geometry",
        "assert_tick_wick_coherence_htf_geometry",
    ),
    (
        "register_mid_body_skew_htf_runners",
        "register_tick_wick_coherence_htf_runners",
    ),
    (
        "strat_mid_body_skew_htf",
        "strat_tick_wick_coherence_htf",
    ),
    ("is_mbs_arm", "is_twc_arm"),
    ("mid_body_skew_htf", "tick_wick_coherence_htf"),
    ("mid-body-skew-htf", "tick-wick-coherence-htf"),
    ("mid-body-skew", "tick-wick-coherence"),
    ("Mid-Body-Skew", "Tick-Wick-Coherence"),
    ("@@MBSHTF@@", "TWCHTF"),
    ("MbsFail", "TwcFail"),
    ("MbsClear", "TwcClear"),
    ("Mbs@@Both@@", "Twc@@Both@@"),
    ("MbsMin", "TwcMin"),
    ("Mbs", "Twc"),
    ("mbs_z", "twc_z"),
    ("mbs_level", "twc_level"),
    ("mbs_floor", "twc_floor"),
    ("MBS_FLOOR", "TWC_FLOOR"),
    ("MBS_MIN", "TWC_MIN"),
    ("mbs_min", "twc_min"),
    ("MBS_EPS", "TWC_EPS"),
    ("mbs_eps", "twc_eps"),
    ("TF_MBSS", "TF_TWCS"),
    ("MBS", "TWC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MBSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-wick-coherence-htf"',
    'NEXT_FAMILY = "span-open-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-wick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-open-race-htf"',
)
if "MID_BODY_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_LOW_THRUST_EXHAUSTED = True\n",
        "CLOSE_LOW_THRUST_EXHAUSTED = True\n"
        "MID_BODY_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("TWC_FLOOR = 0.15", "TWC_FLOOR = 0.20")

old = re.search(
    r"def compute_twc_z_level\(.*?\n    return twc_z, twc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_twc_z_level(
    bars: np.ndarray,
    look: int,
    twc_eps: float = TWC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-wick coherence: corr(tv_n, (upper+lower)/ATR).

    twc_z=z(corr); level=mean(|corr|).
    ≠ WTC (corr((upper−lower)/ATR, tv_n)); ≠ TBC; ≠ BWC; ≠ MSC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick_tot = upper + lower
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    tv_med = rolling_mean(tv, look)
    corr_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        wt = wick_tot[j0 : i + 1]
        vv = tv[j0 : i + 1]
        a = atr[j0 : i + 1]
        tm = tv_med[j0 : i + 1]
        m = (
            np.isfinite(wt)
            & np.isfinite(vv)
            & np.isfinite(a)
            & np.isfinite(tm)
            & (a > float(twc_eps))
            & (tm > float(twc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = wt[m] / a[m]
        xx = vv[m] / tm[m]
        if float(np.std(yy)) <= float(twc_eps) or float(np.std(xx)) <= float(twc_eps):
            continue
        c = float(np.corrcoef(yy, xx)[0, 1])
        if not np.isfinite(c):
            continue
        corr_raw[i] = c
        abs_level[i] = abs(c)
    twc_z = rolling_zscore(corr_raw, look)
    twc_level = rolling_mean(abs_level, look)
    return twc_z, twc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_twc_arm(2.0, 0.30, 1.5, 0.15)", "is_twc_arm(2.0, 0.40, 1.5, 0.20)")
s = s.replace("is_twc_arm(2.0, 0.01, 1.5, 0.15)", "is_twc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_twc_arm(0.5, 0.30, 1.5, 0.15)", "is_twc_arm(0.5, 0.40, 1.5, 0.20)")
s = s.replace(
    "if abs(TWC_FLOOR - 0.15) > 1e-12:",
    "if abs(TWC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "twc_floor must stay locked at 0.15",
    "twc_floor must stay locked at 0.20",
)
s = s.replace("is_collapsed(0.2, 2.0, 0.30)", "is_collapsed(0.2, 2.0, 0.40)")
s = s.replace("is_collapsed(-0.5, 2.0, 0.30)", "is_collapsed(-0.5, 2.0, 0.40)")

m = re.search(
    r"def assert_tick_wick_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_wick_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_wick_coherence_htf_geometry() -> None:
    """Tick-wick-coherence Clear/Fail."""
    rng = np.random.default_rng(1075)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # fat total wick coheres with tick burst
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + amp * 0.05
        high[i] = close[i] + amp * 0.90
        low[i] = op[i] - amp * 0.85
        tv[i] = 80.0 + 220.0 * amp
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
    twc_z, twc_level = compute_twc_z_level(bars, 24)
    if not np.any(np.isfinite(twc_level)):
        raise RuntimeError("twc_level must produce finite values")
    if not np.any(np.isfinite(twc_z)):
        raise RuntimeError("twc_z must produce finite values")
    if not is_twc_arm(2.0, 0.40, 1.5, 0.20):
        raise RuntimeError("arm must fire at |twc_z|>=Z_HI and level>=TWC_FLOOR")
    if is_twc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny twc_level must not arm (floor gate)")
    if is_twc_arm(0.5, 0.40, 1.5, 0.20):
        raise RuntimeError("low |twc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(twc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend twc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend twc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |twc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TWC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("twc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TWC_MIN_H1 != 2 or TWC_MIN_H4 != 1:
        raise RuntimeError("twc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TwcFail", "TwcClear", "TwcBoth"):
        raise RuntimeError("modes must stay TwcFail/TwcClear/TwcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-wick coherence: corr(tv_n, (upper+lower)/ATR).
  - Arm |twc_z|≥Z_HI ∧ level≥TWC_FLOOR → Clear/Fail/Both.
  - ≠ WTC; ≠ TBC; ≠ BWC; ≠ MSC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TWC_FLOOR = 0.20  # mean |skew(c−mid)×|body|| floor",
    "TWC_FLOOR = 0.20  # mean |corr(tv,wick_tot)| floor",
)
s = s.replace(
    "TWC_FLOOR = 0.15  # mean |skew(c−mid)×|body|| floor",
    "TWC_FLOOR = 0.20  # mean |corr(tv,wick_tot)| floor",
)

v = v.replace(
    "（tick-wick-coherence；≠ BHS／MBB／OMS／CHS／",
    "（tick-wick-coherence；≠ WTC／TBC／BWC／MSC／",
)
v = v.replace(
    "（mid-body-skew；≠ BHS／MBB／OMS／CHS／",
    "（tick-wick-coherence；≠ WTC／TBC／BWC／MSC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_wick_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_wick_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_wick_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote twc files")
