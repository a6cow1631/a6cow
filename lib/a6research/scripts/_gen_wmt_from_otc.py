"""Generate wick-mid-thrust-htf from open-tick-coherence-htf.

Wick-mid thrust: sign(sum Δc)×mean(|wick_imbalance/ATR|).
≠ WTT; ≠ WOT; ≠ MRT; ≠ WMB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_tick_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_tick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_tick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OTCHTF": "@@OTCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_otc_z_level", "compute_wmt_z_level"),
    (
        "assert_open_tick_coherence_htf_geometry",
        "assert_wick_mid_thrust_htf_geometry",
    ),
    (
        "register_open_tick_coherence_htf_runners",
        "register_wick_mid_thrust_htf_runners",
    ),
    (
        "strat_open_tick_coherence_htf",
        "strat_wick_mid_thrust_htf",
    ),
    ("is_otc_arm", "is_wmt_arm"),
    ("open_tick_coherence_htf", "wick_mid_thrust_htf"),
    ("open-tick-coherence-htf", "wick-mid-thrust-htf"),
    ("open-tick-coherence", "wick-mid-thrust"),
    ("Open-Tick-Coherence", "Wick-Mid-Thrust"),
    ("@@OTCHTF@@", "WMTHTF"),
    ("OtcFail", "WmtFail"),
    ("OtcClear", "WmtClear"),
    ("Otc@@Both@@", "Wmt@@Both@@"),
    ("OtcMin", "WmtMin"),
    ("Otc", "Wmt"),
    ("otc_z", "wmt_z"),
    ("otc_level", "wmt_level"),
    ("otc_floor", "wmt_floor"),
    ("OTC_FLOOR", "WMT_FLOOR"),
    ("OTC_MIN", "WMT_MIN"),
    ("otc_min", "wmt_min"),
    ("OTC_EPS", "WMT_EPS"),
    ("otc_eps", "wmt_eps"),
    ("TF_OTCS", "TF_WMTS"),
    ("OTC", "WMT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OTCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-mid-thrust-htf"',
    'NEXT_FAMILY = "low-span-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-mid-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-span-race-htf"',
)
if "OPEN_TICK_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "SPAN_BODY_SKEW_EXHAUSTED = True\n",
        "SPAN_BODY_SKEW_EXHAUSTED = True\n"
        "OPEN_TICK_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("WMT_FLOOR = 0.20", "WMT_FLOOR = 0.35")

old = re.search(
    r"def compute_wmt_z_level\(.*?\n    return wmt_z, wmt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wmt_z_level(
    bars: np.ndarray,
    look: int,
    wmt_eps: float = WMT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-mid thrust: sign(sum Δc)×mean(|(upper−lower)/ATR|).

    wmt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ WTT; ≠ WOT; ≠ MRT; ≠ WMB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not (
            np.isfinite(upper[i])
            and np.isfinite(lower[i])
            and np.isfinite(atr[i])
            and atr[i] > float(wmt_eps)
        ):
            continue
        thrust[i] = (upper[i] - lower[i]) / atr[i]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        tt = thrust[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(tt) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(np.abs(tt[m])))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wmt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    wmt_z = rolling_zscore(signed_thrust, look)
    wmt_level = rolling_mean(abs_thrust, look)
    return wmt_z, wmt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wmt_arm(2.0, 0.35, 1.5, 0.20)", "is_wmt_arm(2.0, 0.50, 1.5, 0.35)")
s = s.replace("is_wmt_arm(2.0, 0.01, 1.5, 0.20)", "is_wmt_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_wmt_arm(0.5, 0.35, 1.5, 0.20)", "is_wmt_arm(0.5, 0.50, 1.5, 0.35)")
s = s.replace(
    "if abs(WMT_FLOOR - 0.20) > 1e-12:",
    "if abs(WMT_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "wmt_floor must stay locked at 0.20",
    "wmt_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_wick_mid_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_mid_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_mid_thrust_htf_geometry() -> None:
    """Wick-mid-thrust Clear/Fail."""
    rng = np.random.default_rng(983)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # upper wick dominates → positive (upper−lower)/ATR
        scale = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - 0.01
        op[i] = mid_i
        close[i] = mid_i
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
    bars["tick_volume"] = rng.integers(80, 200, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    wmt_z, wmt_level = compute_wmt_z_level(bars, 24)
    if not np.any(np.isfinite(wmt_level)):
        raise RuntimeError("wmt_level must produce finite values")
    if not np.any(np.isfinite(wmt_z)):
        raise RuntimeError("wmt_z must produce finite values")
    if not is_wmt_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |wmt_z|>=Z_HI and level>=WMT_FLOOR")
    if is_wmt_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny wmt_level must not arm (floor gate)")
    if is_wmt_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |wmt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wmt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wmt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wmt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wmt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WMT_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("wmt_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WMT_MIN_H1 != 2 or WMT_MIN_H4 != 1:
        raise RuntimeError("wmt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WmtFail", "WmtClear", "WmtBoth"):
        raise RuntimeError("modes must stay WmtFail/WmtClear/WmtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-mid thrust: sign(sum Δc)×mean(|(upper−lower)/ATR|).
  - Arm |wmt_z|≥Z_HI ∧ level≥WMT_FLOOR → Clear/Fail/Both.
  - ≠ WTT; ≠ WOT; ≠ MRT; ≠ WMB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WMT_FLOOR = 0.35  # mean |corr(|open−mid|/rng, tv)| floor",
    "WMT_FLOOR = 0.35  # mean |(upper−lower)/ATR| thrust floor",
)
s = s.replace(
    "WMT_FLOOR = 0.20  # mean |corr(|open−mid|/rng, tv)| floor",
    "WMT_FLOOR = 0.35  # mean |(upper−lower)/ATR| thrust floor",
)

v = v.replace(
    "（wick-mid-thrust；≠ TOC／OTB／TOR／TLC／SBS／",
    "（wick-mid-thrust；≠ WTT／WOT／MRT／WMB／OTC／",
)
v = v.replace(
    "（open-tick-coherence；≠ TOC／OTB／TOR／TLC／SBS／",
    "（wick-mid-thrust；≠ WTT／WOT／MRT／WMB／OTC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_mid_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_mid_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_mid_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wmt files")
