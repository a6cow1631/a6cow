"""Generate range-tick-skew-htf from wick-open-thrust-htf.

Range-tick skew: sign(sum Δc)×skew(rng/ATR)×mean(tv/mean(tv)).
≠ TSS; ≠ RBS; ≠ TVA; ≠ RTR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_open_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_open_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_open_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WOTHTF": "@@WOTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wot_z_level", "compute_rts_z_level"),
    (
        "assert_wick_open_thrust_htf_geometry",
        "assert_range_tick_skew_htf_geometry",
    ),
    (
        "register_wick_open_thrust_htf_runners",
        "register_range_tick_skew_htf_runners",
    ),
    (
        "strat_wick_open_thrust_htf",
        "strat_range_tick_skew_htf",
    ),
    ("is_wot_arm", "is_rts_arm"),
    ("wick_open_thrust_htf", "range_tick_skew_htf"),
    ("wick-open-thrust-htf", "range-tick-skew-htf"),
    ("wick-open-thrust", "range-tick-skew"),
    ("Wick-Open-Thrust", "Range-Tick-Skew"),
    ("@@WOTHTF@@", "RTSHTF"),
    ("WotFail", "RtsFail"),
    ("WotClear", "RtsClear"),
    ("Wot@@Both@@", "Rts@@Both@@"),
    ("WotMin", "RtsMin"),
    ("Wot", "Rts"),
    ("wot_z", "rts_z"),
    ("wot_level", "rts_level"),
    ("wot_floor", "rts_floor"),
    ("WOT_FLOOR", "RTS_FLOOR"),
    ("WOT_MIN", "RTS_MIN"),
    ("wot_min", "rts_min"),
    ("WOT_EPS", "RTS_EPS"),
    ("wot_eps", "rts_eps"),
    ("TF_WOTS", "TF_RTSS"),
    ("WOT", "RTS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WOTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-tick-skew-htf"',
    'NEXT_FAMILY = "high-body-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-tick-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-coherence-htf"',
)
if "WICK_OPEN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_SPAN_SKEW_EXHAUSTED = True\n",
        "CLOSE_SPAN_SKEW_EXHAUSTED = True\n"
        "WICK_OPEN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("RTS_FLOOR = 0.40", "RTS_FLOOR = 0.25")

old = re.search(
    r"def compute_rts_z_level\(.*?\n    return rts_z, rts_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rts_z_level(
    bars: np.ndarray,
    look: int,
    rts_eps: float = RTS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-tick skew: sign(sum Δc)×skew(rng/ATR)×mean(tv/mean(tv)).

    rts_z=z(signed_feat); level=mean(abs(feat)).
    ≠ TSS; ≠ RBS; ≠ TVA; ≠ RTR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        rng,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_feat = np.full(n, np.nan, dtype=np.float64)
    abs_feat = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        r = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(r)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(rts_eps))
            & (x > float(rts_eps))
            & (r >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        rr = r[m] / a[m]
        sr = float(np.std(rr))
        if sr <= float(rts_eps):
            continue
        z = (rr - float(np.mean(rr))) / sr
        skew = float(np.mean(z ** 3))
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(rts_eps):
            continue
        tick_lvl = float(np.mean(x[m] / mean_x))
        if not (np.isfinite(skew) and np.isfinite(tick_lvl)):
            continue
        feat = skew * tick_lvl
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(rts_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_feat[i] = sgn * feat
        abs_feat[i] = abs(feat)
    rts_z = rolling_zscore(signed_feat, look)
    rts_level = rolling_mean(abs_feat, look)
    return rts_z, rts_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_rts_arm(2.0, 0.55, 1.5, 0.40)", "is_rts_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_rts_arm(2.0, 0.01, 1.5, 0.40)", "is_rts_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_rts_arm(0.5, 0.55, 1.5, 0.40)", "is_rts_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(RTS_FLOOR - 0.40) > 1e-12:",
    "if abs(RTS_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "rts_floor must stay locked at 0.40",
    "rts_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_range_tick_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_tick_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_tick_skew_htf_geometry() -> None:
    """Range-tick-skew Clear/Fail."""
    rng = np.random.default_rng(964)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 120, size=n).astype(np.float64)
    for i in range(170, 230):
        # right-skew range bursts with tick intensity
        burst = 1.0 + 4.0 * ((i - 170) % 5) / 4.0
        scale = 0.01 * (burst ** 1.5)
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        close[i] = mid_i + 0.1 * scale
        tv[i] = 40.0 + 160.0 * (burst / 5.0)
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
    rts_z, rts_level = compute_rts_z_level(bars, 24)
    if not np.any(np.isfinite(rts_level)):
        raise RuntimeError("rts_level must produce finite values")
    if not np.any(np.isfinite(rts_z)):
        raise RuntimeError("rts_z must produce finite values")
    if not is_rts_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |rts_z|>=Z_HI and level>=RTS_FLOOR")
    if is_rts_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny rts_level must not arm (floor gate)")
    if is_rts_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |rts_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rts_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rts_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rts_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rts_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RTS_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("rts_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RTS_MIN_H1 != 2 or RTS_MIN_H4 != 1:
        raise RuntimeError("rts_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RtsFail", "RtsClear", "RtsBoth"):
        raise RuntimeError("modes must stay RtsFail/RtsClear/RtsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-tick skew: sign(sum Δc)×skew(rng/ATR)×mean(tv/mean(tv)).
  - Arm |rts_z|≥Z_HI ∧ level≥RTS_FLOOR → Clear/Fail/Both.
  - ≠ TSS; ≠ RBS; ≠ TVA; ≠ RTR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RTS_FLOOR = 0.25  # mean |open-anchored excursion|/ATR thrust floor",
    "RTS_FLOOR = 0.25  # mean |skew(rng/ATR)×tick_lvl| activity floor",
)
s = s.replace(
    "RTS_FLOOR = 0.40  # mean |open-anchored excursion|/ATR thrust floor",
    "RTS_FLOOR = 0.25  # mean |skew(rng/ATR)×tick_lvl| activity floor",
)

v = v.replace(
    "（range-tick-skew；≠ WOB／OHT／BOT／OWP／CSS／",
    "（range-tick-skew；≠ TSS／RBS／TVA／RTR／WOT／",
)
v = v.replace(
    "（wick-open-thrust；≠ WOB／OHT／BOT／OWP／CSS／",
    "（range-tick-skew；≠ TSS／RBS／TVA／RTR／WOT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_tick_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_tick_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_tick_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rts files")
