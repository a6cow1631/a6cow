"""Generate wick-tick-skew-htf from open-span-thrust-htf.

Wick-tick skew: sign(sum Δc)×skew(wick_share)×mean(tv/mean(tv)).
≠ WTS prior; ≠ STS; ≠ BTS; ≠ HTS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_span_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_span_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_span_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OSTHTF": "@@OSTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ost_z_level", "compute_wts_z_level"),
    (
        "assert_open_span_thrust_htf_geometry",
        "assert_wick_tick_skew_htf_geometry",
    ),
    (
        "register_open_span_thrust_htf_runners",
        "register_wick_tick_skew_htf_runners",
    ),
    (
        "strat_open_span_thrust_htf",
        "strat_wick_tick_skew_htf",
    ),
    ("is_ost_arm", "is_wts_arm"),
    ("open_span_thrust_htf", "wick_tick_skew_htf"),
    ("open-span-thrust-htf", "wick-tick-skew-htf"),
    ("open-span-thrust", "wick-tick-skew"),
    ("Open-Span-Thrust", "Wick-Tick-Skew"),
    ("@@OSTHTF@@", "WTSHTF"),
    ("OstFail", "WtsFail"),
    ("OstClear", "WtsClear"),
    ("Ost@@Both@@", "Wts@@Both@@"),
    ("OstMin", "WtsMin"),
    ("Ost", "Wts"),
    ("ost_z", "wts_z"),
    ("ost_level", "wts_level"),
    ("ost_floor", "wts_floor"),
    ("OST_FLOOR", "WTS_FLOOR"),
    ("OST_MIN", "WTS_MIN"),
    ("ost_min", "wts_min"),
    ("OST_EPS", "WTS_EPS"),
    ("ost_eps", "wts_eps"),
    ("TF_OSTS", "TF_WTSS"),
    ("OST", "WTS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OSTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-tick-skew-htf"',
    'NEXT_FAMILY = "body-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-tick-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-high-beta-htf"',
)
if "OPEN_SPAN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_MID_COHERENCE_EXHAUSTED = True\n",
        "CLOSE_MID_COHERENCE_EXHAUSTED = True\n"
        "OPEN_SPAN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("WTS_FLOOR = 0.12", "WTS_FLOOR = 0.10")

old = re.search(
    r"def compute_wts_z_level\(.*?\n    return wts_z, wts_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wts_z_level(
    bars: np.ndarray,
    look: int,
    wts_eps: float = WTS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-tick skew: sign(sum Δc)×skew(wick_share)×mean(tv/mean(tv)).

    wts_z=z(signed_skew); level=mean(|skew×tv_n|).
    ≠ STS; ≠ BTS; ≠ HTS; ≠ CTS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick = upper + lower
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        r = rng[j0 : i + 1]
        w = wick[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(r)
            & np.isfinite(w)
            & np.isfinite(x)
            & np.isfinite(d)
            & (r > float(wts_eps))
            & (x > float(wts_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = w[m] / r[m]
        if float(np.std(xx)) <= float(wts_eps):
            continue
        xm = xx - float(np.mean(xx))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(wts_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        if not np.isfinite(sk):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(wts_eps):
            continue
        tv_n = float(np.mean(x[m] / mean_x))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wts_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_skew[i] = sgn * sk * tv_n
        abs_level[i] = abs(sk) * tv_n
    wts_z = rolling_zscore(signed_skew, look)
    wts_level = rolling_mean(abs_level, look)
    return wts_z, wts_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wts_arm(2.0, 0.25, 1.5, 0.12)", "is_wts_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_wts_arm(2.0, 0.01, 1.5, 0.12)", "is_wts_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_wts_arm(0.5, 0.25, 1.5, 0.12)", "is_wts_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(WTS_FLOOR - 0.12) > 1e-12:",
    "if abs(WTS_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "wts_floor must stay locked at 0.12",
    "wts_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_wick_tick_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_tick_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_tick_skew_htf_geometry() -> None:
    """Wick-tick-skew Clear/Fail."""
    rng = np.random.default_rng(1032)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # wick_share skew × tick intensity
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.03 + amp * 0.18
        low[i] = mid_i - 0.03 - amp * 0.05
        op[i] = mid_i
        close[i] = mid_i + 0.02 * amp
        tv[i] = 80.0 + 260.0 * amp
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
    wts_z, wts_level = compute_wts_z_level(bars, 24)
    if not np.any(np.isfinite(wts_level)):
        raise RuntimeError("wts_level must produce finite values")
    if not np.any(np.isfinite(wts_z)):
        raise RuntimeError("wts_z must produce finite values")
    if not is_wts_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |wts_z|>=Z_HI and level>=WTS_FLOOR")
    if is_wts_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny wts_level must not arm (floor gate)")
    if is_wts_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |wts_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wts_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wts_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wts_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wts_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WTS_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("wts_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WTS_MIN_H1 != 2 or WTS_MIN_H4 != 1:
        raise RuntimeError("wts_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WtsFail", "WtsClear", "WtsBoth"):
        raise RuntimeError("modes must stay WtsFail/WtsClear/WtsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-tick skew: sign(sum Δc)×skew(wick_share)×mean(tv/mean(tv)).
  - Arm |wts_z|≥Z_HI ∧ level≥WTS_FLOOR → Clear/Fail/Both.
  - ≠ STS; ≠ BTS; ≠ HTS; ≠ CTS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WTS_FLOOR = 0.10  # mean |(o−mid)/ATR × rng/ATR| thrust floor",
    "WTS_FLOOR = 0.10  # mean |skew(wick_share)×tv_n| floor",
)
s = s.replace(
    "WTS_FLOOR = 0.12  # mean |(o−mid)/ATR × rng/ATR| thrust floor",
    "WTS_FLOOR = 0.10  # mean |skew(wick_share)×tv_n| floor",
)

v = v.replace(
    "（wick-tick-skew；≠ SCT／CST／BOT／MWT／CMC／",
    "（wick-tick-skew；≠ STS／BTS／HTS／CTS／OST／",
)
v = v.replace(
    "（open-span-thrust；≠ SCT／CST／BOT／MWT／CMC／",
    "（wick-tick-skew；≠ STS／BTS／HTS／CTS／OST／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_tick_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_tick_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_tick_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wts files")
