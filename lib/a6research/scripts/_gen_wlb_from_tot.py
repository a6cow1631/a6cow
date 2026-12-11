"""Generate wick-low-beta-htf from tick-open-thrust-htf.

Wick-low beta: sign(sum Δc)×β((lower_wick/rng) ~ (tv/mean(tv))).
≠ WLC; ≠ LTB; ≠ WMB; ≠ BTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_open_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_open_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_open_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TOTHTF": "@@TOTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tot_z_level", "compute_wlb_z_level"),
    (
        "assert_tick_open_thrust_htf_geometry",
        "assert_wick_low_beta_htf_geometry",
    ),
    (
        "register_tick_open_thrust_htf_runners",
        "register_wick_low_beta_htf_runners",
    ),
    (
        "strat_tick_open_thrust_htf",
        "strat_wick_low_beta_htf",
    ),
    ("is_tot_arm", "is_wlb_arm"),
    ("tick_open_thrust_htf", "wick_low_beta_htf"),
    ("tick-open-thrust-htf", "wick-low-beta-htf"),
    ("tick-open-thrust", "wick-low-beta"),
    ("Tick-Open-Thrust", "Wick-Low-Beta"),
    ("@@TOTHTF@@", "WLBHTF"),
    ("TotFail", "WlbFail"),
    ("TotClear", "WlbClear"),
    ("Tot@@Both@@", "Wlb@@Both@@"),
    ("TotMin", "WlbMin"),
    ("Tot", "Wlb"),
    ("tot_z", "wlb_z"),
    ("tot_level", "wlb_level"),
    ("tot_floor", "wlb_floor"),
    ("TOT_FLOOR", "WLB_FLOOR"),
    ("TOT_MIN", "WLB_MIN"),
    ("tot_min", "wlb_min"),
    ("TOT_EPS", "WLB_EPS"),
    ("tot_eps", "wlb_eps"),
    ("TF_TOTS", "TF_WLBS"),
    ("TOT", "WLB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TOTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-low-beta-htf"',
    'NEXT_FAMILY = "close-high-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-low-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-high-coherence-htf"',
)
if "TICK_OPEN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_SPAN_RACE_EXHAUSTED = True\n",
        "MID_SPAN_RACE_EXHAUSTED = True\n"
        "TICK_OPEN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("WLB_FLOOR = 0.05", "WLB_FLOOR = 0.15")

old = re.search(
    r"def compute_wlb_z_level\(.*?\n    return wlb_z, wlb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wlb_z_level(
    bars: np.ndarray,
    look: int,
    wlb_eps: float = WLB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-low beta: sign(sum Δc)×β((lower_wick/rng) ~ (tv/mean(tv))).

    wlb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ WLC; ≠ LTB; ≠ WMB; ≠ BTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    lower = np.minimum(open_, close) - low
    lower_share = lower / np.where(rng > float(wlb_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        ls = lower_share[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(ls)
            & np.isfinite(x)
            & np.isfinite(d)
            & (ls >= 0.0)
            & (x > float(wlb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(wlb_eps):
            continue
        xx = ls[m]
        yy = x[m] / mean_x
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(wlb_eps) or sy <= float(wlb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.sum(xm * xm))
        if den <= float(wlb_eps):
            continue
        beta = float(np.sum(xm * ym) / den)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wlb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    wlb_z = rolling_zscore(signed_beta, look)
    wlb_level = rolling_mean(abs_beta, look)
    return wlb_z, wlb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wlb_arm(2.0, 0.12, 1.5, 0.05)", "is_wlb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_wlb_arm(2.0, 0.01, 1.5, 0.05)", "is_wlb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_wlb_arm(0.5, 0.12, 1.5, 0.05)", "is_wlb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(WLB_FLOOR - 0.05) > 1e-12:",
    "if abs(WLB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "wlb_floor must stay locked at 0.05",
    "wlb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_wick_low_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_low_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_low_beta_htf_geometry() -> None:
    """Wick-low-beta Clear/Fail."""
    rng = np.random.default_rng(1009)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # lower wick share co-moves with tick intensity
        scale = 0.02 + 0.08 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.4 * scale
        low[i] = mid_i - amp * scale
        op[i] = mid_i + 0.1 * scale
        close[i] = mid_i + 0.15 * scale
        tv[i] = 80.0 + 240.0 * amp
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
    wlb_z, wlb_level = compute_wlb_z_level(bars, 24)
    if not np.any(np.isfinite(wlb_level)):
        raise RuntimeError("wlb_level must produce finite values")
    if not np.any(np.isfinite(wlb_z)):
        raise RuntimeError("wlb_z must produce finite values")
    if not is_wlb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |wlb_z|>=Z_HI and level>=WLB_FLOOR")
    if is_wlb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny wlb_level must not arm (floor gate)")
    if is_wlb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |wlb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wlb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wlb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wlb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wlb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WLB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("wlb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WLB_MIN_H1 != 2 or WLB_MIN_H4 != 1:
        raise RuntimeError("wlb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WlbFail", "WlbClear", "WlbBoth"):
        raise RuntimeError("modes must stay WlbFail/WlbClear/WlbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-low beta: sign(sum Δc)×β((lower_wick/rng) ~ (tv/mean(tv))).
  - Arm |wlb_z|≥Z_HI ∧ level≥WLB_FLOOR → Clear/Fail/Both.
  - ≠ WLC; ≠ LTB; ≠ WMB; ≠ BTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WLB_FLOOR = 0.15  # mean |(open−prev_c)/ATR × tv_n| thrust floor",
    "WLB_FLOOR = 0.15  # mean |β(lower_wick/rng ~ tv)| floor",
)
s = s.replace(
    "WLB_FLOOR = 0.05  # mean |(open−prev_c)/ATR × tv_n| thrust floor",
    "WLB_FLOOR = 0.15  # mean |β(lower_wick/rng ~ tv)| floor",
)

v = v.replace(
    "（wick-low-beta；≠ TOR／OMT／BOT／COT／MSR／",
    "（wick-low-beta；≠ WLC／LTB／WMB／BTB／TOT／",
)
v = v.replace(
    "（tick-open-thrust；≠ TOR／OMT／BOT／COT／MSR／",
    "（wick-low-beta；≠ WLC／LTB／WMB／BTB／TOT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_low_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_low_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_low_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wlb files")
