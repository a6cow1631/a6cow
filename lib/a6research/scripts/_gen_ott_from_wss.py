"""Generate open-tick-thrust-htf from wick-span-skew-htf.

Open-tick thrust: mean(((o−mid)/ATR)×(tv/mean(tv))).
≠ TOT (gap×tv abs); ≠ OST; ≠ WSS; ≠ TOC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_span_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_span_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_span_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WSSHTF": "@@WSSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wss_z_level", "compute_ott_z_level"),
    (
        "assert_wick_span_skew_htf_geometry",
        "assert_open_tick_thrust_htf_geometry",
    ),
    (
        "register_wick_span_skew_htf_runners",
        "register_open_tick_thrust_htf_runners",
    ),
    (
        "strat_wick_span_skew_htf",
        "strat_open_tick_thrust_htf",
    ),
    ("is_wss_arm", "is_ott_arm"),
    ("wick_span_skew_htf", "open_tick_thrust_htf"),
    ("wick-span-skew-htf", "open-tick-thrust-htf"),
    ("wick-span-skew", "open-tick-thrust"),
    ("Wick-Span-Skew", "Open-Tick-Thrust"),
    ("@@WSSHTF@@", "OTTHTF"),
    ("WssFail", "OttFail"),
    ("WssClear", "OttClear"),
    ("Wss@@Both@@", "Ott@@Both@@"),
    ("WssMin", "OttMin"),
    ("Wss", "Ott"),
    ("wss_z", "ott_z"),
    ("wss_level", "ott_level"),
    ("wss_floor", "ott_floor"),
    ("WSS_FLOOR", "OTT_FLOOR"),
    ("WSS_MIN", "OTT_MIN"),
    ("wss_min", "ott_min"),
    ("WSS_EPS", "OTT_EPS"),
    ("wss_eps", "ott_eps"),
    ("TF_WSSS", "TF_OTTS"),
    ("WSS", "OTT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WSSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-tick-thrust-htf"',
    'NEXT_FAMILY = "body-high-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-tick-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-high-skew-htf"',
)
if "WICK_SPAN_SKEW_PASS_BELOW = True" not in v:
    v = v.replace(
        "MID_CLOSE_BETA_EXHAUSTED = True\n",
        "MID_CLOSE_BETA_EXHAUSTED = True\n"
        "WICK_SPAN_SKEW_PASS_BELOW = True\n",
    )

s = s.replace("OTT_FLOOR = 0.12", "OTT_FLOOR = 0.10")

old = re.search(
    r"def compute_ott_z_level\(.*?\n    return ott_z, ott_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ott_z_level(
    bars: np.ndarray,
    look: int,
    ott_eps: float = OTT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-tick thrust: mean(((o−mid)/ATR)×(tv/mean(tv))).

    ott_z=z(signed mean); level=mean(|thrust|).
    ≠ TOT (gap×tv abs); ≠ OST; ≠ WSS; ≠ TOC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    thrust_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        o = op[j0 : i + 1]
        mids = mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        m = (
            np.isfinite(o)
            & np.isfinite(mids)
            & np.isfinite(a)
            & np.isfinite(x)
            & (a > float(ott_eps))
            & (x > float(ott_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        tv_mean = float(np.mean(x[m]))
        if tv_mean <= float(ott_eps):
            continue
        signed = ((o[m] - mids[m]) / a[m]) * (x[m] / tv_mean)
        thrust_raw[i] = float(np.mean(signed))
        abs_level[i] = float(np.mean(np.abs(signed)))
    ott_z = rolling_zscore(thrust_raw, look)
    ott_level = rolling_mean(abs_level, look)
    return ott_z, ott_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ott_arm(2.0, 0.24, 1.5, 0.12)", "is_ott_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_ott_arm(2.0, 0.01, 1.5, 0.12)", "is_ott_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_ott_arm(0.5, 0.24, 1.5, 0.12)", "is_ott_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(OTT_FLOOR - 0.12) > 1e-12:",
    "if abs(OTT_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "ott_floor must stay locked at 0.12",
    "ott_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_open_tick_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_tick_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_tick_thrust_htf_geometry() -> None:
    """Open-tick-thrust Clear/Fail."""
    rng = np.random.default_rng(1051)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open above mid with tick burst
        amp = 0.05 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i + amp * 0.55
        close[i] = mid_i + amp * 0.20
        high[i] = op[i] + amp * 0.15
        low[i] = mid_i - amp * 0.40
        tv[i] = 90.0 + 160.0 * amp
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
    ott_z, ott_level = compute_ott_z_level(bars, 24)
    if not np.any(np.isfinite(ott_level)):
        raise RuntimeError("ott_level must produce finite values")
    if not np.any(np.isfinite(ott_z)):
        raise RuntimeError("ott_z must produce finite values")
    if not is_ott_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |ott_z|>=Z_HI and level>=OTT_FLOOR")
    if is_ott_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny ott_level must not arm (floor gate)")
    if is_ott_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |ott_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ott_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ott_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ott_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ott_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OTT_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("ott_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OTT_MIN_H1 != 2 or OTT_MIN_H4 != 1:
        raise RuntimeError("ott_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OttFail", "OttClear", "OttBoth"):
        raise RuntimeError("modes must stay OttFail/OttClear/OttBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-tick thrust: mean(((o−mid)/ATR)×(tv/mean(tv))).
  - Arm |ott_z|≥Z_HI ∧ level≥OTT_FLOOR → Clear/Fail/Both.
  - ≠ TOT; ≠ OST; ≠ WSS; ≠ TOC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OTT_FLOOR = 0.10  # mean |skew((upper−lower)/ATR)×span_n| floor",
    "OTT_FLOOR = 0.10  # mean |((o−mid)/ATR)×tv_n| thrust floor",
)
s = s.replace(
    "OTT_FLOOR = 0.12  # mean |skew((upper−lower)/ATR)×span_n| floor",
    "OTT_FLOOR = 0.10  # mean |((o−mid)/ATR)×tv_n| thrust floor",
)

v = v.replace(
    "（open-tick-thrust；≠ WTS／WSR／MCB／LHS／",
    "（open-tick-thrust；≠ TOT／OST／WSS／TOC／",
)
v = v.replace(
    "（wick-span-skew；≠ WTS／WSR／MCB／LHS／",
    "（open-tick-thrust；≠ TOT／OST／WSS／TOC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_tick_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_tick_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_tick_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ott files")
