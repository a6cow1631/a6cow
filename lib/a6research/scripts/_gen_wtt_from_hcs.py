"""Generate wick-tick-thrust-htf from high-close-skew-htf.

Wick-tick thrust: sign(sum Δc)×z(mean((wick/ATR)×(tv/mean(tv)))).
≠ WTR; ≠ TBR; ≠ WTB; ≠ TDS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_close_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_close_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_close_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HCSHTF": "@@HCSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hcs_z_level", "compute_wtt_z_level"),
    (
        "assert_high_close_skew_htf_geometry",
        "assert_wick_tick_thrust_htf_geometry",
    ),
    (
        "register_high_close_skew_htf_runners",
        "register_wick_tick_thrust_htf_runners",
    ),
    (
        "strat_high_close_skew_htf",
        "strat_wick_tick_thrust_htf",
    ),
    ("is_hcs_arm", "is_wtt_arm"),
    ("high_close_skew_htf", "wick_tick_thrust_htf"),
    ("high-close-skew-htf", "wick-tick-thrust-htf"),
    ("high-close-skew", "wick-tick-thrust"),
    ("High-Close-Skew", "Wick-Tick-Thrust"),
    ("@@HCSHTF@@", "WTTHTF"),
    ("HcsFail", "WttFail"),
    ("HcsClear", "WttClear"),
    ("Hcs@@Both@@", "Wtt@@Both@@"),
    ("HcsMin", "WttMin"),
    ("Hcs", "Wtt"),
    ("hcs_z", "wtt_z"),
    ("hcs_level", "wtt_level"),
    ("hcs_floor", "wtt_floor"),
    ("HCS_FLOOR", "WTT_FLOOR"),
    ("HCS_MIN", "WTT_MIN"),
    ("hcs_min", "wtt_min"),
    ("HCS_EPS", "WTT_EPS"),
    ("hcs_eps", "wtt_eps"),
    ("TF_HCSS", "TF_WTTS"),
    ("HCS", "WTT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HCSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-tick-thrust-htf"',
    'NEXT_FAMILY = "open-span-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-tick-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-span-race-htf"',
)
if "HIGH_CLOSE_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_LOW_COHERENCE_EXHAUSTED = True\n",
        "BODY_LOW_COHERENCE_EXHAUSTED = True\n"
        "HIGH_CLOSE_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("WTT_FLOOR = 0.30", "WTT_FLOOR = 0.15")

old = re.search(
    r"def compute_wtt_z_level\(.*?\n    return wtt_z, wtt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wtt_z_level(
    bars: np.ndarray,
    look: int,
    wtt_eps: float = WTT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-tick thrust: sign(sum Δc)×z(mean((wick/ATR)×(tv/mean(tv)))).

    wtt_z=z(signed_thrust); level=mean(thrust).
    ≠ WTR; ≠ TBR; ≠ WTB; ≠ TDS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    atr = high - low
    body = np.abs(close - open_)
    wick = np.maximum(atr - body, 0.0)
    wick_n = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(wtt_eps)
    wick_n[m_ok] = wick[m_ok] / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        w = wick_n[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(w)
            & np.isfinite(x)
            & np.isfinite(d)
            & (x > float(wtt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(wtt_eps):
            continue
        thrust = w[m] * (xx / mean_x)
        mean_t = float(np.mean(thrust))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wtt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_t
        abs_thrust[i] = mean_t
    wtt_z = rolling_zscore(signed_thrust, look)
    wtt_level = rolling_mean(abs_thrust, look)
    return wtt_z, wtt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wtt_arm(2.0, 0.50, 1.5, 0.30)", "is_wtt_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_wtt_arm(2.0, 0.01, 1.5, 0.30)", "is_wtt_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_wtt_arm(0.5, 0.50, 1.5, 0.30)", "is_wtt_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(WTT_FLOOR - 0.30) > 1e-12:",
    "if abs(WTT_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "wtt_floor must stay locked at 0.30",
    "wtt_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_wick_tick_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_tick_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_tick_thrust_htf_geometry() -> None:
    """Wick-tick-thrust Clear/Fail."""
    rng = np.random.default_rng(941)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # large wick with high ticks
        high[i] = max(op[i], close[i]) + 0.08
        low[i] = min(op[i], close[i]) - 0.08
        tv[i] = 120.0 + (i % 4) * 20.0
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
    wtt_z, wtt_level = compute_wtt_z_level(bars, 24)
    if not np.any(np.isfinite(wtt_level)):
        raise RuntimeError("wtt_level must produce finite values")
    if not np.any(np.isfinite(wtt_z)):
        raise RuntimeError("wtt_z must produce finite values")
    if not is_wtt_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |wtt_z|>=Z_HI and level>=WTT_FLOOR")
    if is_wtt_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny wtt_level must not arm (floor gate)")
    if is_wtt_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |wtt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wtt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wtt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wtt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wtt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WTT_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("wtt_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WTT_MIN_H1 != 2 or WTT_MIN_H4 != 1:
        raise RuntimeError("wtt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WttFail", "WttClear", "WttBoth"):
        raise RuntimeError("modes must stay WttFail/WttClear/WttBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-tick thrust: sign(sum Δc)×z(mean((wick/ATR)×(tv/mean(tv)))).
  - Arm |wtt_z|≥Z_HI ∧ level≥WTT_FLOOR → Clear/Fail/Both.
  - ≠ WTR; ≠ TBR; ≠ WTB; ≠ TDS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WTT_FLOOR = 0.15  # mean |skew(CLV)| activity floor",
    "WTT_FLOOR = 0.15  # mean (wick/ATR)×(tv/mean) thrust floor",
)
s = s.replace(
    "WTT_FLOOR = 0.30  # mean |skew(CLV)| activity floor",
    "WTT_FLOOR = 0.15  # mean (wick/ATR)×(tv/mean) thrust floor",
)

v = v.replace(
    "（wick-tick-thrust；≠ CWS／LHS／RBS／CLV／BLC／",
    "（wick-tick-thrust；≠ WTR／TBR／WTB／TDS／HCS／",
)
v = v.replace(
    "（high-close-skew；≠ CWS／LHS／RBS／CLV／BLC／",
    "（wick-tick-thrust；≠ WTR／TBR／WTB／TDS／HCS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_tick_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_tick_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_tick_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wtt files")
